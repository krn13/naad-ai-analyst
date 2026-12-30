# agent.py
# The heart of the AI Analyst: a text-to-SQL agent.
#
#   question  ->  find similar examples (RAG)  ->  Claude writes SQL
#             ->  safety check  ->  run on the database
#             ->  if it fails: send the error back so Claude fixes it (self-correction)
#             ->  Claude explains the result in plain English

import os
import sqlite3
from datetime import date

import anthropic

from rag import find_similar
from safety import clean_sql, is_safe

DB_FILE = "naadmix.db"
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-6")
MAX_TRIES = 3      # how many times Claude may fix its own SQL
MAX_ROWS = 50      # never send more than this many rows back

# The API key is read from the ANTHROPIC_API_KEY environment variable (never put it in the code!)
client = anthropic.Anthropic()


# ---------- talking to Claude ----------

def call_claude(system, user):
    """Send one message to Claude and return its text reply."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    # The reply can contain several blocks (e.g. a "thinking" block first),
    # so keep only the text blocks
    return "".join(block.text for block in response.content if block.type == "text")


# ---------- the database ----------

def open_db():
    """Open the database READ-ONLY (second safety layer)."""
    db = sqlite3.connect(f"file:{DB_FILE}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def get_schema():
    """Describe every table and its columns, so Claude knows what exists."""
    db = open_db()
    lines = []
    tables = db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
    for t in tables:
        name = t["name"]
        columns = db.execute(f"PRAGMA table_info({name})").fetchall()
        column_text = ", ".join(f"{c['name']} ({c['type']})" for c in columns)
        lines.append(f"- {name}: {column_text}")
    db.close()
    return "\n".join(lines)


def run_sql(sql):
    """Run the SQL and return the rows as a list of dictionaries."""
    db = open_db()
    try:
        rows = db.execute(sql).fetchmany(MAX_ROWS)
        return [dict(r) for r in rows]
    finally:
        db.close()


# ---------- the agent ----------

SQL_SYSTEM = """You are a data analyst for NAAD Mix, an online mixing and mastering website.
Write ONE SQLite SELECT query that answers the user's question.
Rules:
- Only use the tables and columns listed in the schema.
- Return only the SQL. No explanation, no markdown.
- Dates are text in YYYY-MM-DD format.
Today's date is {today}.

Database schema:
{schema}"""

ANSWER_SYSTEM = """You explain data results to the owner of NAAD Mix.
Answer the question in 1-3 short, plain sentences using only the result given.
If the result is empty, say no data matched."""


def ask(question, use_rag=True):
    """Answer a question in plain English. Returns a dictionary with the details."""
    system = SQL_SYSTEM.format(today=date.today().isoformat(), schema=get_schema())

    # 1. RAG: find similar example questions and their correct SQL
    examples = find_similar(question) if use_rag else []
    prompt = ""
    if examples:
        prompt = prompt + "Similar questions and their correct SQL:\n"
        for ex in examples:
            prompt = prompt + f"Q: {ex['question']}\nSQL: {ex['sql']}\n\n"
    prompt = prompt + f"Question: {question}"

    sql = ""
    rows = None
    error = ""

    # 2. Write SQL -> check -> run, with self-correction
    for attempt in range(1, MAX_TRIES + 1):
        sql = clean_sql(call_claude(system, prompt))

        safe, reason = is_safe(sql)
        if not safe:
            error = reason
        else:
            try:
                rows = run_sql(sql)
                error = ""
                break                      # it worked, stop trying
            except sqlite3.Error as e:
                error = str(e)

        # Self-correction: show Claude its SQL and the error, ask for a fix
        prompt = prompt + f"\n\nYour SQL:\n{sql}\nFailed with: {error}\nWrite a corrected query."

    if rows is None:
        return {"question": question, "sql": sql, "rows": [], "answer":
                f"Sorry, I couldn't answer that. Last error: {error}", "tries": attempt}

    # 3. Explain the result in plain English
    answer = call_claude(ANSWER_SYSTEM, f"Question: {question}\nSQL: {sql}\nResult: {rows}")

    return {"question": question, "sql": sql, "rows": rows, "answer": answer, "tries": attempt}


# Try it from the terminal:  python agent.py
if __name__ == "__main__":
    while True:
        q = input("\nAsk a question (or 'quit'): ")
        if q.strip().lower() == "quit":
            break
        result = ask(q)
        print("SQL:   ", result["sql"])
        print("Rows:  ", result["rows"][:5])
        print("Answer:", result["answer"])
