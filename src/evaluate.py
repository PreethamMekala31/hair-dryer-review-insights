"""Score each tagger against human labels of the held-out sample (eval/human_labels.csv).

Without human labels it reports how far the keyword rules AGREE with Claude's tags.
That is agreement between two machines. It is not accuracy.
"""
import json
import random
import sqlite3

import pandas as pd

from config import DB, EVAL, SAMPLE_SIZE, TAXONOMY
from sample import dev_ids, draw

HUMAN = EVAL / "human_labels.csv"
CHAT = EVAL / "tags_claude_chat.csv"


def read_tags(path):
    df = pd.read_csv(path, keep_default_na=False)
    unknown = {t for tags in df.tags for t in tags.split(";") if t} - set(TAXONOMY)
    if unknown:
        raise ValueError(f"{path.name} has unknown tags: {unknown}")
    return {r.review_id: {t for t in r.tags.split(";") if t} for r in df.itertuples()}


def score(truth, predicted):
    """Precision, recall and F1 per tag, plus micro F1 and exact-match rate."""
    ids = [i for i in truth if i in predicted]
    rows, total = [], [0, 0, 0]
    for tag in TAXONOMY:
        tp = sum(tag in truth[i] and tag in predicted[i] for i in ids)
        fp = sum(tag not in truth[i] and tag in predicted[i] for i in ids)
        fn = sum(tag in truth[i] and tag not in predicted[i] for i in ids)
        total = [a + b for a, b in zip(total, (tp, fp, fn))]
        rows.append({"tag": tag, "n": tp + fn, **prf(tp, fp, fn)})
    exact = sum(truth[i] == predicted[i] for i in ids) / len(ids)
    return pd.DataFrame(rows), {"reviews": len(ids), **prf(*total), "exact_match": exact}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0}


def f1_interval(truth, predicted, rounds=2000):
    """95% bootstrap interval for micro F1: resample reviews and score again."""
    ids = [i for i in truth if i in predicted]
    counts = [(len(truth[i] & predicted[i]), len(predicted[i] - truth[i]), len(truth[i] - predicted[i])) for i in ids]
    rng = random.Random(0)
    scores = sorted(prf(*map(sum, zip(*rng.choices(counts, k=len(counts)))))["f1"] for _ in range(rounds))
    return scores[int(0.025 * rounds)], scores[int(0.975 * rounds) - 1]


def check_labels(truth):
    if set(truth) & dev_ids():
        raise SystemExit("human_labels.csv contains development reviews, which influenced the rules. "
                         "Label the reviews in the current eval/label_reviews.html instead.")
    if set(truth) - set(draw().review_id):
        raise SystemExit("human_labels.csv contains reviews that are not in the held-out sample.")


def table(df):
    lines = ["| Tag | Reviews with tag | Precision | Recall | F1 |", "|---|---|---|---|---|"]
    lines += [f"| {r.tag} | {r.n} | {r.precision:.2f} | {r.recall:.2f} | {r.f1:.2f} |" for r in df.itertuples()]
    return "\n".join(lines)


def main():
    chat = read_tags(CHAT)
    truth = read_tags(HUMAN) if HUMAN.exists() else chat
    if HUMAN.exists():
        check_labels(truth)
    ids = set(truth)
    predictions = {"Keyword rules": {i: set() for i in ids}, "Claude (tagged in chat)": chat}
    with sqlite3.connect(DB) as con:
        for rid, tag in con.execute("SELECT review_id, tag FROM tags WHERE source = 'rules'"):
            if rid in ids:
                predictions["Keyword rules"][rid].add(tag)
        if con.execute("SELECT 1 FROM sqlite_master WHERE name = 'llm_cache'").fetchone():
            for (version,) in con.execute("SELECT DISTINCT version FROM llm_cache").fetchall():
                rows = con.execute("SELECT review_id, tags FROM llm_cache WHERE version = ?", [version])
                predictions[f"LLM {version}"] = {r: set(json.loads(t)) for r, t in rows if r in ids}

    if HUMAN.exists():
        predictions.pop("Claude (tagged in chat)")   # covers the development sample only
        out = ["# Tagger accuracy on held-out reviews", "",
               f"Scored against human labels for {len(truth)} of {SAMPLE_SIZE} held-out reviews. None of them were "
               "used to write the keyword rules.", ""]
    else:
        truth = predictions.pop("Claude (tagged in chat)")
        out = ["# Tagger agreement (no human labels yet)", "",
               "There is no `eval/human_labels.csv`, so nothing here measures accuracy. The table shows how "
               "closely the keyword rules agree with Claude's tags on the development sample, which was read before the "
               "rules were written, so it flatters them.", ""]
    for name, predicted in predictions.items():
        if not set(truth) & set(predicted):
            continue
        per_tag, overall = score(truth, predicted)
        low, high = f1_interval(truth, predicted)
        out += [f"## {name}", "",
                f"{overall['reviews']} reviews. Precision {overall['precision']:.2f}, recall "
                f"{overall['recall']:.2f}, F1 {overall['f1']:.2f} (95% interval {low:.2f} to {high:.2f}). All tags right on "
                f"{overall['exact_match']:.0%} of reviews.", "", table(per_tag), ""]
    (EVAL / "results.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
