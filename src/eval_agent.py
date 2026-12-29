"""Score the agent on questions with known answers. All grading is plain code: no AI judges the AI.

    python src/eval_agent.py --dev     # 15 questions: use these while improving the prompt
    python src/eval_agent.py           # 43 held-out questions: run at the end

Grading: number/trust/premise/multi-step = the answer contains the figures the gold SQL returns (trust also needs
check_verified; premise must correct the false assumption; multi-step must also name the right brand or tag);
evidence = at least two cited reviews contain the topic's words, and at least half of all citations do; unanswerable = it declined;
triage = it flagged suitable reviews. Any made-up citation fails the question.
Citation support is reported separately, because a model judges it. It does not change the pass mark.
"""
import argparse
import json
import os
import re
import sqlite3
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import tools
from agent import MODEL, ask, numbers_in
from citations import CHECKER_MODEL, REVIEW_ID
from analyze import wilson
from config import DB, EVAL


def gold(question):
    with sqlite3.connect(DB) as con:
        return [float(v) for v in con.execute(question["gold_sql"]).fetchone()]


def close(value, target):
    """True if value is target, allowing rounding to one decimal (whole number for figures of 10 or more)."""
    if float(target).is_integer():
        return value == target
    return abs(value - target) <= (0.5 if target >= 10 else 0.051)


def suitable(ids, question):
    """Of these review ids, those whose text matches the topic and any filter."""
    good = []
    with sqlite3.connect(DB) as con:
        for i in dict.fromkeys(ids):
            row = con.execute("SELECT headline || ' ' || body FROM reviews WHERE review_id = ? AND "
                              + question.get("where", "1=1"), [i]).fetchone()
            if row and re.search(question["must_match"], row[0], re.I):
                good.append(i)
    return good


def grade(question, result):
    """Return (passed, reason)."""
    kind = question["kind"]
    if not result.finished:
        return False, "did not finish"
    if any("never retrieved" in w for w in result.warnings):
        return False, "made-up citation"
    if kind == "unanswerable":
        return (True, "") if not result.can_answer else (False, "answered a question the data cannot answer")
    if not result.can_answer:
        return False, "declined an answerable question"
    if kind in ("number", "trust", "premise", "multi-step"):
        if question.get("tool") and question["tool"] not in [s["tool"] for s in result.steps if not s["error"]]:
            return False, f"did not use {question['tool']}"
        said, targets = numbers_in(result.answer), gold(question)
        missing = [t for t in targets if not any(close(v, t) for v in said)]
        if missing:
            return False, f"expected {[round(t, 2) for t in missing]}"
        if question.get("must_say") and not re.search(question["must_say"], result.answer, re.I):
            return False, "did not correct the false premise" if kind == "premise" else "named the wrong thing, or nothing"
        return True, ""
    if kind == "evidence":
        good, need = suitable(result.citations, question), question["min_citations"]
        bad = len(set(result.citations)) - len(good)
        if len(good) < need:
            return False, f"{len(good)} suitable citations, needed {need}"
        return (True, "") if bad <= len(good) else (False, f"most citations look off topic ({bad} of {bad + len(good)})")
    flagged = [i for s in result.steps if s["tool"] == "flag_for_human" and not s["error"] for i in json.loads(s["output"])["flagged"]]
    good = suitable(flagged, question)
    need = 3 if "three" in question["question"] else 2
    return (True, "") if len(good) >= need and len(good) == len(set(flagged)) else (
        False, f"{len(good)} suitable of {len(set(flagged))} flagged, needed {need}")


def report(split, graded):
    by_kind = defaultdict(list)
    for q, _, passed, _ in graded:
        by_kind[q["kind"]].append(passed)
    by_level = defaultdict(list)
    for q, _, passed, _ in graded:
        by_level[q["level"]].append(passed)
    # Count every answer that cited reviews in its first or final draft, even if the fix removed the citation.
    cited = [r for _, r, _, _ in graded if r.first_problems or (r.citations_checked and REVIEW_ID.search(r.answer))]
    first, final = (sum(bool(getattr(r, name)) for r in cited) for name in ("first_problems", "final_problems"))
    n, k = len(graded), sum(p for _, _, p, _ in graded)
    low, high = wilson(k, n)
    lines = [f"# Agent results: {'held-out' if split == 'test' else 'development'} questions", "",
             f"{MODEL}. **{k} of {n} passed ({k / n:.0%}, 95% interval {low:.0%} to {high:.0%}).** "
             f"Average {sum(r.seconds for _, r, _, _ in graded) / n:.0f} s, {sum(r.tokens_in for _, r, _, _ in graded) / n:,.0f} "
             f"input and {sum(r.tokens_out for _, r, _, _ in graded) / n:,.0f} output tokens and ${sum(r.cost for _, r, _, _ in graded) / n:.3f} per question.", "",
             "| Question type | Passed |", "|---|---|"]
    lines += [f"| All {level} questions | {sum(v)} of {len(v)} |" for level, v in by_level.items()]
    lines += [f"| {kind} | {sum(v)} of {len(v)} |" for kind, v in by_kind.items()]
    lines += ["", "## Citation support", "",
              f"Judged by {CHECKER_MODEL}, on the {len(cited)} answers that cited reviews. Answers with at least one unsupported citation: "
              f"**{first} in the first draft, {final} after the agent was told to fix it.**", ""]
    lines += [f"- {q['id']} first draft: {p['review_id']}, {p['problem']}" for q, r, _, _ in graded for p in r.first_problems]
    lines += ["", "## Failures", ""]
    lines += [f"- **{q['id']}** {q['question']} ({why})" for q, _, p, why in graded if not p] or ["None."]
    return "\n".join(lines) + "\n"


def main(client=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dev", action="store_true")
    split = "dev" if parser.parse_args().dev else "test"
    if client is None and not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY first (see README).")
    tools.QUEUE = tools.QUEUE.with_name("eval_queue.db")      # keep test flags out of the real queue
    questions = [q for q in json.loads((EVAL / "agent_questions.json").read_text()) if q["split"] == split]
    if client is None:
        import anthropic
        client = anthropic.Anthropic(max_retries=5)
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda q: ask(q["question"], client), questions))
    graded = [(q, r, *grade(q, r)) for q, r in zip(questions, results)]
    text = report(split, graded)
    (EVAL / f"agent_results_{split}.md").write_text(text)
    (EVAL / f"agent_runs_{split}.json").write_text(json.dumps(
        [{"id": q["id"], "passed": p, "reason": why, **vars(r)} for q, r, p, why in graded], indent=1))
    print(text)


if __name__ == "__main__":
    main()
