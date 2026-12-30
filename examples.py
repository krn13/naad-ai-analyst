# examples.py
# The "library" for RAG: example questions with their correct SQL.
# Before writing new SQL, the agent finds the most similar examples here
# and shows them to Claude, so it can copy the right pattern.
# Add more examples over time -> the agent gets better.

EXAMPLES = [
    {
        "question": "How many Pro customers do we have?",
        "sql": "SELECT COUNT(*) AS total FROM customers WHERE plan = 'Pro'",
    },
    {
        "question": "How many customers are on each plan?",
        "sql": "SELECT plan, COUNT(*) AS total FROM customers GROUP BY plan ORDER BY total DESC",
    },
    {
        "question": "What was the total revenue in November 2026?",
        "sql": "SELECT ROUND(SUM(amount), 2) AS revenue FROM payments WHERE date LIKE '2026-11-%'",
    },
    {
        "question": "Which tool is used the most?",
        "sql": "SELECT tool, COUNT(*) AS uses FROM tool_usage GROUP BY tool ORDER BY uses DESC LIMIT 1",
    },
    {
        "question": "Which country has the most customers?",
        "sql": "SELECT country, COUNT(*) AS total FROM customers GROUP BY country ORDER BY total DESC LIMIT 1",
    },
    {
        "question": "Who are the top 5 customers by number of mixes?",
        "sql": (
            "SELECT c.name, COUNT(*) AS mixes FROM tool_usage t "
            "JOIN customers c ON c.customer_id = t.customer_id "
            "WHERE t.tool = 'Mix' GROUP BY c.customer_id ORDER BY mixes DESC LIMIT 5"
        ),
    },
    {
        "question": "How much revenue does each plan bring in?",
        "sql": "SELECT plan, ROUND(SUM(amount), 2) AS revenue FROM payments GROUP BY plan ORDER BY revenue DESC",
    },
    {
        "question": "How many people signed up in December 2026?",
        "sql": "SELECT COUNT(*) AS total FROM customers WHERE signup_date LIKE '2026-12-%'",
    },
    {
        "question": "Which customers have 0 credits left?",
        "sql": "SELECT name, plan FROM customers WHERE credits = 0",
    },
    {
        "question": "How many credits were used per tool?",
        "sql": "SELECT tool, SUM(credits_used) AS credits FROM tool_usage GROUP BY tool ORDER BY credits DESC",
    },
]
