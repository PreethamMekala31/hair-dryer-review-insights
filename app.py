"""Demo app: streamlit run app.py"""
import os
import re
import sqlite3
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from agent import ask  # noqa: E402
from config import DB  # noqa: E402

LIMIT = int(os.environ.get("QUESTIONS_PER_VISIT", 5))
DAILY_LIMIT = int(os.environ.get("QUESTIONS_PER_DAY", 40))    # for all visitors together
EXAMPLES = ["Which dryer gets the most safety complaints, and does that hold for verified buyers?",
            "What do customers say about retractable cords? Cite examples.",
            "What percent of buyers returned their dryer?"]

st.set_page_config(page_title="AI Product Intelligence Agent")
st.title("AI Product Intelligence Agent")
st.write("Ask about 11,112 Amazon hair dryer reviews from 2002 to 2015. The agent queries the data, reads reviews and cites them.")


@st.cache_resource(show_spinner="Preparing the data. This happens once.")
def prepare():
    if not DB.exists():
        subprocess.run([sys.executable, str(ROOT / "run.py")], check=True)
    return True


@st.cache_resource
def usage():
    """One counter shared by every visitor. It starts again if the app restarts."""
    return {"day": None, "count": 0, "lock": threading.Lock()}


def take_daily_slot():
    """Count one question against today's limit. Returns False when the limit is reached."""
    counter, today = usage(), datetime.now(timezone.utc).date()
    with counter["lock"]:
        if counter["day"] != today:
            counter["day"], counter["count"] = today, 0
        if counter["count"] >= DAILY_LIMIT:
            return False
        counter["count"] += 1
        return True


def api_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return True
    try:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
        return True
    except (KeyError, FileNotFoundError):
        return False


prepare()
if not api_key():
    st.info("Add ANTHROPIC_API_KEY as an environment variable or a Streamlit secret to ask questions.")
    st.stop()

asked = st.session_state.setdefault("asked", 0)
for example in EXAMPLES:
    if st.button(example):
        st.session_state["question"] = example
question = st.text_input("Your question", key="question", max_chars=300)

if st.button("Ask", type="primary") and question.strip():
    if asked >= LIMIT:
        st.warning(f"This demo allows {LIMIT} questions per visit.")
        st.stop()
    if not take_daily_slot():
        st.warning("This demo has reached its limit for today. Please try again tomorrow, or see the sample answers on GitHub.")
        st.stop()
    st.session_state["asked"] = asked + 1
    with st.status("Working on it", expanded=True) as status:
        try:
            result = ask(question, on_step=lambda s: st.write(f"Used `{s['tool']}`" + (" (failed, retrying)" if s["error"] else "")))
        except Exception as error:
            status.update(label="Something went wrong", state="error")
            print("Agent error:", error, file=sys.stderr)
            st.error("The agent could not reach the AI service. Try again in a minute.")
            st.stop()
        status.update(label=f"Done in {result.seconds:.0f} s with {len(result.steps)} tool calls", state="complete", expanded=False)
    if not result.can_answer:
        st.caption("The data cannot answer this.")
    st.markdown((result.answer or "The agent did not reach an answer.").replace("$", r"\$"))
    st.caption(f"Cost ${result.cost:.3f}. "
               + ("Each citation was checked against the review." if result.citations_checked and result.citations else ""))
    for warning in result.warnings:
        st.warning(warning)

    ids = list(dict.fromkeys(result.citations + re.findall(r"\bR[A-Z0-9]{9,14}\b", result.answer)))
    if ids:
        st.subheader("Reviews cited")
        with sqlite3.connect(DB) as con:
            for i in ids:
                row = con.execute("SELECT title, star_rating, verified, review_date, headline, body FROM reviews WHERE review_id = ?", [i]).fetchone()
                if row:
                    with st.expander(f"{i}: {row[1]} {'star' if row[1] == 1 else 'stars'}, {'verified' if row[2] else 'not verified'}, {row[3]}"):
                        st.caption(row[0])
                        st.text(f"{row[4]}\n\n{row[5]}")
    with st.expander("How the agent got there"):
        for step in result.steps:
            st.write(f"**{step['tool']}**")
            st.json(step["input"])
            st.code(step["output"][:1500], language="json")
