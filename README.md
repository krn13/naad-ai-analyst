# 📊 NAAD Mix AI Analyst

Ask business questions in plain English, like *"How many Pro customers do we have?"*, and get the answer from a database.

A **text-to-SQL agent** built with **Python, SQLite, the Claude API and Streamlit**. Uses **fake data** only.

## Features

- **Text-to-SQL:** Claude turns a plain-English question into a SQL query, using the database schema
- **RAG:** before writing SQL, the agent retrieves the most similar example questions (word vectors + cosine similarity) and shows them to Claude
- **Safety guardrails:** only `SELECT` queries, one query at a time, blocked keywords, and a **read-only** database
- **Self-correction:** if a query fails, the error is sent back to Claude to fix (up to 3 tries)
- **Editable SQL:** see the SQL Claude wrote, edit it, and run it yourself
- **Evals:** a test set of questions with known answers, scored with and without RAG
- **Cost protection:** daily question limit and question length limit

## How it works

```
question
  → RAG: find similar example questions
  → Claude writes a SQL query (schema + examples)
  → safety check
  → run on a READ-ONLY database
  → if it fails: send the error back to Claude to fix it
  → Claude explains the result in plain English
```

## Files

| File | What it does |
|---|---|
| `streamlit_app.py` | The web page + daily question limit |
| `agent.py` | The agent: Claude + database + self-correction |
| `rag.py` | Finds the most similar example questions |
| `examples.py` | Example questions + correct SQL (the RAG library) |
| `safety.py` | Guardrails for the SQL |
| `load_data.py` | Loads the CSV files into SQLite |
| `evals.py` | Measures accuracy, with vs without RAG |
| `make_fake_data.py` | Makes the fake data |

## Run it yourself

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
python evals.py                 # accuracy test
streamlit run streamlit_app.py  # the web page
```
