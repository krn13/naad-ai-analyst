# streamlit_app.py
# The public demo page, built with Streamlit (runs free on Streamlit Community Cloud).
# Left side: ask a question in plain English.
# Right side: see the SQL Claude wrote, edit it, and run it yourself.
# Uses FAKE NAAD Mix data only, so it's safe to share publicly.

import os
import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

st.set_page_config(page_title="NAAD Mix AI Analyst", page_icon="📊", layout="wide")

# ---------- the API key ----------
# On Streamlit Cloud the key lives in the app's Secrets (never in the code).
try:
    os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    st.error("The API key is missing. Add ANTHROPIC_API_KEY in the app's Secrets.")
    st.stop()

from load_data import load_all


@st.cache_resource
def setup_database():
    """Build the database from the CSV files once, when the app starts."""
    load_all()
    return True


setup_database()

from agent import ask, run_sql            # import after the database exists
from safety import clean_sql, is_safe

# ---------- protect the API money ----------
MAX_QUESTIONS_PER_DAY = int(os.environ.get("MAX_QUESTIONS_PER_DAY", "100"))
MAX_QUESTION_LENGTH = 300


@st.cache_resource
def get_usage():
    """One shared counter for ALL visitors (not per person)."""
    return {"day": date.today(), "total": 0}


usage = get_usage()

EXAMPLES = [
    "How many Pro customers do we have?",
    "Which tool is used the most?",
    "What was the total revenue in December 2026?",
    "Which country has the most customers?",
    "Who are the top 5 customers by number of mixes?",
]

# ---------- remember things between clicks ----------
for key, start in [("answer", ""), ("sql_box", ""), ("table", None), ("status", ""), ("question", "")]:
    if key not in st.session_state:
        st.session_state[key] = start


def use_example(text):
    """Clicking an example fills the question box and asks it."""
    st.session_state["question"] = text
    st.session_state["ask_now"] = True


def answer_question(question):
    """Check the limits, ask the agent, and save the answer, SQL and table."""
    question = question.strip()
    if not question:
        st.session_state["answer"] = "Type a question first 🙂"
        return
    if len(question) > MAX_QUESTION_LENGTH:
        st.session_state["answer"] = f"Please keep questions under {MAX_QUESTION_LENGTH} characters."
        return

    # New day -> reset the counter
    if usage["day"] != date.today():
        usage["day"] = date.today()
        usage["total"] = 0
    if usage["total"] >= MAX_QUESTIONS_PER_DAY:
        st.session_state["answer"] = "This demo has reached today's question limit. Please try again tomorrow!"
        return
    usage["total"] = usage["total"] + 1

    result = ask(question)
    st.session_state["answer"] = result["answer"]
    st.session_state["tries"] = result["tries"]
    st.session_state["sql_box"] = result["sql"]          # shows up in the SQL box on the right
    st.session_state["table"] = pd.DataFrame(result["rows"]) if result["rows"] else None
    st.session_state["status"] = ""


def run_edited_sql(sql):
    """Run SQL the user typed or edited. No Claude call, so it costs nothing."""
    sql = clean_sql(sql or "")
    if not sql:
        st.session_state["status"] = "Type some SQL first."
        return
    safe, reason = is_safe(sql)
    if not safe:
        st.session_state["status"] = f"⛔ Blocked: {reason}"
        return
    try:
        rows = run_sql(sql)
    except sqlite3.Error as e:
        st.session_state["status"] = f"⚠️ SQL error: {e}"
        return
    st.session_state["status"] = f"✅ {len(rows)} row(s)"
    st.session_state["table"] = pd.DataFrame(rows) if rows else None


# ---------- the page ----------
st.title("📊 NAAD Mix AI Analyst")
st.write(
    "Ask a business question in plain English. Claude writes the SQL, the agent checks it is "
    "safe and runs it. **You can edit the SQL on the right and run it again.**"
)
st.caption("Demo with fake data: customers, payments and tool usage for an online mixing website.")

left, right = st.columns(2)

with left:
    st.subheader("💬 Ask")
    question = st.text_input("Your question", key="question",
                             placeholder="e.g. How many Pro customers do we have?")
    asked = st.button("Ask", type="primary")

    st.write("**Try an example:**")
    for ex in EXAMPLES:
        st.button(ex, on_click=use_example, args=(ex,), key=f"ex_{ex}")

    if asked or st.session_state.pop("ask_now", False):
        with st.spinner("Claude is writing the SQL..."):
            answer_question(st.session_state["question"])

    if st.session_state["answer"]:
        st.markdown(f"### {st.session_state['answer']}")
        if st.session_state.get("tries", 1) > 1:
            st.caption(f"The agent fixed its own SQL: it took {st.session_state['tries']} tries.")

with right:
    st.subheader("🧾 SQL (you can edit this)")
    sql_text = st.text_area("SQL", key="sql_box", height=150, label_visibility="collapsed")
    if st.button("▶ Run edited SQL"):
        run_edited_sql(sql_text)

    if st.session_state["status"]:
        st.write(st.session_state["status"])
    if st.session_state["table"] is not None:
        st.dataframe(st.session_state["table"])

st.divider()
st.markdown(
    "**How it works:** RAG finds similar example questions → Claude writes SQL → "
    "safety check (SELECT only, read-only database) → if the SQL fails, the agent reads the "
    "error and fixes it (self-correction) → Claude explains the result.\n\n"
    "**Tables:** `customers` (customer_id, name, country, plan, signup_date, credits) · "
    "`payments` (payment_id, customer_id, date, amount, plan) · "
    "`tool_usage` (usage_id, customer_id, date, tool, credits_used)"
)
