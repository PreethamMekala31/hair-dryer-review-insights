"""Agent tests with a scripted stand-in for the API. They check the code, not the model."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import agent
import citations
import eval_agent
import tools
from config import DB, EVAL

pytestmark = pytest.mark.skipif(not DB.exists(), reason="run python run.py first")


class Script:
    """Replays a list of turns. Each turn is a list of (tool, input), or a function of the messages so far."""
    def __init__(self, *turns):
        self.turns, self.seen, self.verdicts = list(turns), [], []
        self.messages = NS(create=self.create)

    def create(self, **kwargs):
        if "output_config" in kwargs:       # the citation checker; approves everything unless told otherwise
            bad = self.verdicts.pop(0) if self.verdicts else {}
            ids = dict.fromkeys(citations.REVIEW_ID.findall(kwargs["messages"][0]["content"].split("</answer>")[0]))
            text = json.dumps({"citations": [{"review_id": i, "reason": bad.get(i, "fine"), "supported": i not in bad} for i in ids]})
            return NS(stop_reason="end_turn", content=[NS(type="text", text=text)], usage=NS(input_tokens=1000, output_tokens=100))
        self.seen.append(json.dumps(kwargs["messages"], default=str))
        turn = self.turns.pop(0)
        blocks = [NS(type="tool_use", id=f"t{len(self.seen)}_{i}", name=n, input=a) for i, (n, a) in enumerate(turn)]
        return NS(stop_reason="tool_use" if blocks else "end_turn", content=blocks, usage=NS(input_tokens=10, output_tokens=5))


def submit(answer, citations=(), can_answer=True):
    return [("submit_answer", {"answer": answer, "citations": list(citations), "can_answer": can_answer})]


@pytest.mark.parametrize("query", [
    "DELETE FROM reviews", "DROP TABLE reviews", "SELECT * FROM llm_cache", "SELECT * FROM sqlite_master",
    "ATTACH DATABASE '/tmp/x.db' AS x", "PRAGMA table_info(reviews)", "SELECT 1; SELECT 2",
    "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT COUNT(*) FROM c"])
def test_unsafe_or_endless_sql_is_refused(query, monkeypatch):
    monkeypatch.setattr(tools, "SECONDS_LIMIT", 0.2)
    _, is_error = tools.call("run_sql", {"query": query})
    assert is_error


def test_sql_and_verified_check():
    out = tools.run_sql("SELECT COUNT(*) AS n FROM reviews r LEFT JOIN tags t USING (review_id)")
    assert out["rows"][0][0] >= 11112
    check = tools.check_verified(919751065, "safety")["this_product"]
    assert (check["verified"]["mentions"], check["verified"]["reviews"], check["all"]["mentions"]) == (4, 98, 35)


def test_search_filters_and_odd_input():
    found = tools.search_reviews("sparks", max_stars=2, verified_only=True, limit=5)["reviews"]
    assert found and all(r["star_rating"] <= 2 and r["verified"] for r in found)
    assert tools.call("search_reviews", {"words": '"; DROP -- AND ('})[1] is False
    assert tools.call("search_reviews", {"words": "!!!"})[1] is True


def test_agent_answers():
    client = Script([("run_sql", {"query": "SELECT COUNT(*) FROM reviews"})], submit("There are 11,112 reviews."))
    result = agent.ask("How many?", client)
    assert result.finished and not result.warnings and len(result.steps) == 1


def test_made_up_citation_and_number_are_sent_back_then_reported():
    bad = submit("74% agree [RFAKE1234567].", ["RFAKE1234567"])
    client = Script(bad, bad)
    result = agent.ask("Anything?", client)
    assert "Not accepted" in client.seen[1]
    assert len(result.warnings) == 2


def test_tool_error_goes_back_to_the_model():
    client = Script([("run_sql", {"query": "SELECT nope FROM reviews"})], submit("No data.", can_answer=False))
    result = agent.ask("x", client)
    assert result.steps[0]["error"] and "no such column" in client.seen[1]


def test_agent_stops_when_it_never_submits():
    result = agent.ask("x", Script(*[[]] * agent.MAX_STEPS))
    assert not result.finished and result.warnings


def test_every_gold_query_and_evidence_topic_works():
    for q in json.loads((EVAL / "agent_questions.json").read_text()):
        if "gold_sql" in q:
            assert all(v is not None for v in eval_agent.gold(q)), q["id"]
        if "must_match" in q:
            words = q["must_match"].replace("|", " ")
            assert q["kind"] in ("evidence", "triage") and words


def run_of(**kwargs):
    base = agent.Result("q", finished=True)
    for key, value in kwargs.items():
        setattr(base, key, value)
    return base


def test_grading():
    number = {"kind": "number", "question": "q", "gold_sql": "SELECT 11112"}
    assert eval_agent.grade(number, run_of(answer="11,112 reviews"))[0]
    assert not eval_agent.grade(number, run_of(answer="about 11,000"))[0]
    missing = {"kind": "unanswerable", "question": "q"}
    assert eval_agent.grade(missing, run_of(can_answer=False))[0]
    assert not eval_agent.grade(missing, run_of(answer="$30"))[0]
    ids = [r["review_id"] for r in tools.search_reviews("sparks", limit=3)["reviews"]]
    evidence = {"kind": "evidence", "question": "q", "must_match": "spark", "min_citations": 2}
    assert eval_agent.grade(evidence, run_of(citations=ids))[0]
    assert not eval_agent.grade(evidence, run_of(citations=ids[:1]))[0]


def cited_run(*verdicts):
    search = [("search_reviews", {"words": "sparks", "limit": 2})]
    review = tools.search_reviews("sparks", limit=2)["reviews"][0]["review_id"]
    client = Script(search, submit(f"It smoked [{review}].", [review]), submit(f"It sparked [{review}].", [review]))
    client.verdicts = [{review: v} if v else {} for v in verdicts]
    return agent.ask("x", client), client


def test_unsupported_citation_is_sent_back_and_fixed():
    result, client = cited_run("no smoke mentioned", None)
    assert "no smoke mentioned" in client.seen[2]
    assert result.answer.startswith("It sparked") and not result.warnings
    assert result.first_problems and not result.final_problems


def test_citation_still_wrong_is_shown_as_a_warning():
    result, _ = cited_run("no smoke mentioned", "still wrong")
    assert result.final_problems and "still wrong" in result.warnings[0]


def test_broken_checker_does_not_lose_the_answer(monkeypatch):
    def fail(*_):
        raise RuntimeError("down")
    monkeypatch.setattr(agent, "check_support", fail)
    result = agent.ask("x", Script(submit("Fine.")))
    assert result.finished and result.answer == "Fine." and not result.citations_checked


def test_citation_pairs_point_at_real_reviews():
    pairs = json.loads((EVAL / "citation_pairs.json").read_text())
    assert len(citations.review_texts([p["review_id"] for p in pairs])) == len(pairs)
    assert "Caught 0 of 8" in _score_with_yes_man()


def _score_with_yes_man():
    saved = citations.EVAL / "citation_checker_results.md"
    before = saved.read_text() if saved.exists() else None
    try:
        return citations.score_checker(Script())
    finally:
        saved.write_text(before) if before is not None else saved.unlink()


def test_premise_grading_needs_figures_and_a_correction():
    q = next(q for q in json.loads((EVAL / "agent_questions.json").read_text()) if q["kind"] == "premise")
    a, b = eval_agent.gold(q)
    assert eval_agent.grade(q, run_of(answer=f"They rose, from {a:.2f} to {b:.2f}."))[0]
    assert not eval_agent.grade(q, run_of(answer=f"Because of quality: {a:.2f} and {b:.2f}."))[0]


def test_report_runs():
    questions = json.loads((EVAL / "agent_questions.json").read_text())[:2]
    text = eval_agent.report("dev", [(q, run_of(answer="x"), True, "") for q in questions])
    assert "2 of 2 passed" in text and "Citation support" in text


def test_accurate_answer_from_a_real_run_passes():
    """The first grader failed this answer although every citation was right: its word list was too narrow."""
    q = next(q for q in json.loads((EVAL / "agent_questions.json").read_text()) if q["id"] == "q39")
    ids = ["R2CTYGGIPZ071G", "RILLS8F2CLOI0", "R3L94GIYX4NVDT", "R2DE58X1TTX40M", "RHSCFKQAEDAGW",
           "R23ZGZ25FC4FWR", "R35QL2ZACGT6DC", "R2T1D727B5DOI", "R191FT1J8FIKED"]
    assert eval_agent.grade(q, run_of(citations=ids))[0]


def test_report_counts_a_problem_even_if_the_citation_was_removed():
    q = json.loads((EVAL / "agent_questions.json").read_text())[0]
    fixed = run_of(answer="No citation now.", citations_checked=True, first_problems=[{"review_id": "R1", "problem": "x"}])
    assert "1 in the first draft, 0 after" in eval_agent.report("dev", [(q, fixed, True, "")])


def test_checker_sees_the_same_details_as_the_agent():
    found = tools.search_reviews("sparks", limit=1)["reviews"][0]
    shown = citations.review_texts([found["review_id"]])[0]
    assert shown["review_date"] == found["review_date"] and shown["stars"] == found["star_rating"]
