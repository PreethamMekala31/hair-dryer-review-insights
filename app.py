"""Demo app: streamlit run app.py"""
import os
import re
import sqlite3
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from agent import ask  # noqa: E402
from analyze import LABELS  # noqa: E402
from citations import REVIEW_ID  # noqa: E402
from config import DB, REPORTS  # noqa: E402

LIMIT = int(os.environ.get("QUESTIONS_PER_VISIT", 5))
DAILY_LIMIT = int(os.environ.get("QUESTIONS_PER_DAY", 40))    # for all visitors together
SAVED_ANSWERS = 200
REPO = "https://github.com/PreethamMekala31/hair-dryer-review-insights"
BLUE = "#338ced"      # readable on both the light and the dark theme
EXAMPLES = {
    "Safety: count or rate?": "Which dryer has the highest number of safety complaints, and which has the highest percentage among "
                              "products with at least 100 reviews? Do both hold for verified buyers?",
    "What people say about cords": "What do customers say about retractable cords? Cite examples.",
    "A question it can't answer": "What percent of buyers returned their dryer?",
}

st.set_page_config(page_title="AI Product Intelligence Agent", page_icon=":material/search_insights:", layout="wide")


@st.cache_resource(show_spinner="Preparing the data. This happens once and takes under a minute.")
def prepare():
    if not DB.exists():
        subprocess.run([sys.executable, str(ROOT / "run.py")], check=True)
    return True


@st.cache_resource
def shared():
    """Shared by every visitor: today's question count and saved answers. Starts again if the app restarts."""
    return {"day": None, "count": 0, "lock": threading.Lock(), "answers": {}}


def take_daily_slot():
    """Count one question against today's limit. Returns False when the limit is reached."""
    state, today = shared(), datetime.now(timezone.utc).date()
    with state["lock"]:
        if state["day"] != today:
            state["day"], state["count"] = today, 0
        if state["count"] >= DAILY_LIMIT:
            return False
        state["count"] += 1
        return True


def question_key(question):
    return re.sub(r"\W+", " ", question).strip().lower()


def save_answer(question, result):
    """Keep only clean answers, so a warning or a failure is never replayed."""
    answers = shared()["answers"]
    if result.finished and not result.warnings and len(answers) < SAVED_ANSWERS:
        answers[question_key(question)] = result


def api_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return True
    try:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
        return True
    except (KeyError, FileNotFoundError):
        return False


def get_answer(question):
    """Return (result, was it saved), or (None, False) after telling the visitor why not."""
    saved = shared()["answers"].get(question_key(question))
    if saved:
        return saved, True
    if st.session_state.get("asked", 0) >= LIMIT:
        st.warning(f"This demo allows {LIMIT} new questions per visit. Questions already asked by anyone still work.")
        return None, False
    if not take_daily_slot():
        st.warning(f"This demo has reached its limit for today. You can read [sample answers on GitHub]({REPO}/blob/main/eval/agent_answers_final.md).")
        return None, False
    st.session_state["asked"] = st.session_state.get("asked", 0) + 1
    names = {"run_sql": "Querying the database", "search_reviews": "Searching the reviews",
             "check_verified": "Comparing verified and unverified buyers", "flag_for_human": "Flagging reviews for a person"}
    with st.status("Choosing where to look", expanded=True) as status:
        try:
            result = ask(question, on_step=lambda s: st.write(names.get(s["tool"], s["tool"]) + (" (failed, trying again)" if s["error"] else "")))
        except Exception as error:
            status.update(label="Something went wrong", state="error")
            print("Agent error:", error, file=sys.stderr)
            st.error("The agent could not reach the AI service. Try again in a minute.")
            return None, False
        status.update(label=f"Answered in {result.seconds:.0f} seconds using {len(result.steps)} tool call{'' if len(result.steps) == 1 else 's'}", state="complete", expanded=False)
    save_answer(question, result)
    return result, False


def show_answer(result, saved):
    ids = list(dict.fromkeys(REVIEW_ID.findall(result.answer) + result.citations))
    number = {review_id: n for n, review_id in enumerate(ids, 1)}
    # Long review ids become short numbers that match the list of sources below.
    text = re.sub(r"\[([^\[\]]*)\]", lambda m: rf"\[{m.group(1)}\]" if REVIEW_ID.search(m.group(1)) else m.group(0), result.answer)
    text = REVIEW_ID.sub(lambda m: str(number.get(m.group(), m.group())), text).replace("$", r"\$")
    with st.container(border=True):
        if not result.can_answer:
            st.markdown(":orange-badge[Not in this data]")
        st.markdown(text or "The agent did not reach an answer.")
    notes = ["Saved answer to the same question asked earlier" if saved else f"Cost ${result.cost:.3f}"]
    if result.citations_checked and ids:
        notes.append("a second model checked each citation against its review")
    st.caption(". ".join(n[0].upper() + n[1:] for n in notes) + ".")
    for warning in result.warnings:
        st.warning(warning)

    if ids:
        st.subheader("Sources")
        with sqlite3.connect(DB) as con:
            for review_id in ids:
                row = con.execute("SELECT title, star_rating, verified, review_date, headline, body FROM reviews WHERE review_id = ?", [review_id]).fetchone()
                if not row:
                    continue
                title, stars, verified, date, headline, body = row
                label = f"{number[review_id]}. {headline or 'No headline'} ({stars} star{'' if stars == 1 else 's'}, {'verified' if verified else 'not verified'}, {date[:4]})"
                with st.expander(label.replace("$", r"\$").replace("[", "(").replace("]", ")")):
                    st.text(body)
                    st.caption(f"{title} | {review_id}")
    if result.steps:
        with st.expander("How the agent got there"):
            for step in result.steps:
                st.markdown(f"**{step['tool']}**")
                st.json(step["input"])
                st.code(step["output"][:1500], language="json")


def bars(data, category, value, title, percent=True, height=300, label_width=230):
    axis = alt.Axis(format=".0%" if percent else ",d", tickCount=5)
    base = alt.Chart(data).encode(
        y=alt.Y(f"{category}:N", sort="-x", title=None, axis=alt.Axis(labelLimit=label_width)),
        x=alt.X(f"{value}:Q", title=title, axis=axis),
        tooltip=[alt.Tooltip(f"{category}:N", title="Name"), alt.Tooltip(f"{value}:Q", title=title, format=".1%" if percent else ",d")])
    st.altair_chart(base.mark_bar(color=BLUE, cornerRadiusEnd=4, height=alt.RelativeBandSize(0.65)).properties(height=height), width="stretch")


def explore():
    complaints = pd.read_csv(REPORTS / "complaints.csv")
    complaints["complaint"] = complaints["tag"].map(LABELS)
    products = pd.read_csv(REPORTS / "products.csv")
    st.caption("From keyword rules, which make some mistakes. These are shares of reviews, not failure rates.")

    st.subheader("What low-star reviews complain about")
    bars(complaints, "complaint", "share", "Share of 1 to 3 star reviews")

    st.subheader("Most safety complaints: by count and by percentage")
    st.write("These are different questions. A popular dryer can have many complaints and still a low rate. "
             "Products with at least 100 reviews.")
    left, right = st.columns(2)
    with left:
        bars(products.nlargest(6, "safety_n"), "name", "safety_n", "Safety complaints", percent=False, height=260, label_width=170)
    with right:
        bars(products.nlargest(6, "safety_rate"), "name", "safety_rate", "Share of its reviews", height=260, label_width=170)

    st.subheader("All products with at least 100 reviews")
    table = products.assign(verified_safety_rate=products.safety_verified_n / products.verified)[
        ["name", "reviews", "avg_stars", "failure_n", "failure_rate", "safety_n", "safety_rate", "verified_safety_rate"]]
    share = st.column_config.NumberColumn
    st.dataframe(table, hide_index=True, width="stretch", column_config={
        "name": "Product", "reviews": "Reviews", "avg_stars": share("Average stars", format="%.2f"),
        "failure_n": "Failure count", "failure_rate": share("Failure rate", format="percent"),
        "safety_n": "Safety count", "safety_rate": share("Safety rate", format="percent"),
        "verified_safety_rate": share("Safety rate, verified buyers", format="percent")})


def sidebar():
    with st.sidebar:
        st.header("About")
        st.write("An AI agent that answers product questions by choosing between SQL, review search and a verified-buyer check.")
        st.metric("Held-out test questions passed", "43 of 43")
        st.caption("The questions were written with the same AI assistant that helped build the agent, so this shows it handles "
                   "the kinds of question it was built for.")
        st.markdown(f"[Code and full results on GitHub]({REPO})")
        st.divider()
        st.subheader("Good to know")
        st.markdown("- 11,112 Amazon hair dryer reviews, 2002 to 2015\n- No prices, sales or returns\n"
                    "- A safety mention is a customer's account, not a confirmed defect\n"
                    f"- {LIMIT} new questions per visit. Repeat questions are free")


prepare()
sidebar()
st.title("AI Product Intelligence Agent")
st.write("Ask a question about 11,112 Amazon hair dryer reviews. The agent queries the data, reads reviews and cites them.")
ask_tab, explore_tab = st.tabs(["Ask the agent", "Explore the data"])

with explore_tab:
    explore()

with ask_tab:
    if not api_key():
        st.info("Add ANTHROPIC_API_KEY as an environment variable or a Streamlit secret to ask questions.")
        st.stop()
    clicked = None
    for column, (label, example) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
        if column.button(label, help=example, width="stretch"):
            st.session_state["question"], clicked = example, example
    with st.form("ask", border=False):
        question = st.text_input("Your question", key="question", max_chars=300, placeholder="For example: which brand has the most noise complaints?")
        sent = st.form_submit_button("Ask", type="primary")
    if (sent or clicked) and question.strip():
        result, saved = get_answer(question.strip())
        st.session_state["shown"] = (result, saved) if result else None
    if st.session_state.get("shown"):
        show_answer(*st.session_state["shown"])
