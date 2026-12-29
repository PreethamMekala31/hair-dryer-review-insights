"""The demo app, with a stand-in for the agent."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import agent
from config import DB

pytest.importorskip("streamlit")
import streamlit as st
from streamlit.testing.v1 import AppTest

pytestmark = pytest.mark.skipif(not DB.exists(), reason="run python run.py first")


@pytest.fixture
def calls(monkeypatch):
    st.cache_resource.clear()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setenv("QUESTIONS_PER_DAY", "2")
    made = []

    def fake(question, on_step=None):
        made.append(question)
        return agent.Result(question, answer="Sparks [R3CP9VZ16QQPYZ, R2GHPIYAG7KDM0].", citations=["R3CP9VZ16QQPYZ", "R2GHPIYAG7KDM0"],
                            finished=True, citations_checked=True)
    monkeypatch.setattr(agent, "ask", fake)
    yield made
    st.cache_resource.clear()


def visit(question):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.text_input[0].input(question)
    next(b for b in app.button if b.label == "Ask").click().run()
    assert not app.exception
    return app


def test_citations_become_numbers(calls):
    app = visit("Any sparks?")
    assert any(m.value == r"Sparks \[1, 2\]." for m in app.markdown)
    assert app.expander[0].label.startswith("1. Fire hazard (1 star, not verified, 2010)")


def test_repeat_question_is_saved_and_daily_limit_holds(calls):
    visit("First?")
    assert "Saved answer" in " ".join(c.value for c in visit("first").caption)
    visit("Second?")
    assert "limit for today" in visit("Third?").warning[0].value
    assert calls == ["First?", "Second?"]


def test_example_button_asks_straight_away(calls):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.button[0].click().run()
    assert not app.exception and len(calls) == 1
