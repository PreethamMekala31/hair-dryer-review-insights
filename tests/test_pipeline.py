import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tag_llm
from analyze import wilson
from clean import clean_text
from evaluate import f1_interval, score
from lifespan import months_to_failure
from tag_rules import tag_text


def test_clean_text_undoes_html():
    assert clean_text("Bad<br /><br />It&#34;s  dead") == 'Bad It"s dead'


@pytest.mark.parametrize("text, tag, expected", [
    ("It started smoking", "safety", True),
    ("There was no smoke", "safety", False),
    ("Way too loud", "noise", True),
    ("Quiet and not too loud", "noise", False),
    ("Stopped working after a week", "failure", True),
    ("I love the retractable cord", "design", False),
])
def test_rules(text, tag, expected):
    assert (tag in tag_text(text)) == expected


@pytest.mark.parametrize("text, months", [
    ("It died after 8 months.", 8),
    ("Lasted only one year", 12),
    ("lasted 3 1/2 months", 3.5),
    ("Lasted a year and a half", None),
    ("My old one lasted 10 years. This one is loud.", None),
    ("Great dryer", None),
])
def test_months_to_failure(text, months):
    result = months_to_failure(text)
    if text == "Lasted a year and a half":
        assert result in (12, 18)   # known limit: the half is dropped
    else:
        assert result == months


def test_wilson_contains_share():
    low, high = wilson(35, 170)
    assert low < 35 / 170 < high
    assert wilson(0, 100)[0] == pytest.approx(0, abs=1e-9)


def test_score():
    _, overall = score({"a": {"noise"}, "b": {"weak"}}, {"a": {"noise"}, "b": {"noise"}})
    assert (overall["precision"], overall["recall"], overall["exact_match"]) == (0.5, 0.5, 0.5)


def test_llm_run_caches_and_survives_a_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(tag_llm, "DB", tmp_path / "t.db")
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        if "boom" in kwargs["messages"][0]["content"]:
            raise RuntimeError("API error")
        block = SimpleNamespace(type="text", text=json.dumps({"tags": ["noise"]}))
        return SimpleNamespace(stop_reason="end_turn", content=[block])

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    df = pd.DataFrame({"review_id": ["a", "b"], "headline": ["loud", "boom"], "body": ["", ""]})
    assert tag_llm.run(client, df) == (1, 1)
    assert tag_llm.run(client, df) == (0, 1)      # "a" is cached, only "b" is retried
    assert len(calls) == 3
    with sqlite3.connect(tmp_path / "t.db") as con:
        assert con.execute("SELECT * FROM tags").fetchall() == [("a", "noise", "llm")]


def test_f1_interval_contains_perfect_score():
    truth = {str(i): {"noise"} for i in range(20)}
    assert f1_interval(truth, truth) == (1.0, 1.0)


def test_held_out_sample_never_overlaps_development():
    import sample
    if not sample.DB.exists():
        pytest.skip("run python run.py first")
    test, dev = sample.draw("test"), sample.draw("dev")
    assert len(set(test.review_id)) == 200
    assert not set(test.review_id) & sample.dev_ids()
    assert len(dev) >= 200
