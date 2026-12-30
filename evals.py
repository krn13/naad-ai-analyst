# evals.py
# Evals = tests for AI. We ask questions where we KNOW the correct answer,
# and measure how often the agent gets it right, with and without RAG.
# Run:  python evals.py
#
# Note: these questions are worded differently from examples.py on purpose,
# so we test whether the agent can handle new wording.

from agent import ask, run_sql

TESTS = [
    {"question": "How many customers are on the Studio plan?",
     "correct_sql": "SELECT COUNT(*) FROM customers WHERE plan = 'Studio'"},
    {"question": "What's our total revenue in December 2026?",
     "correct_sql": "SELECT ROUND(SUM(amount), 2) FROM payments WHERE date LIKE '2026-12-%'"},
    {"question": "What is the most popular tool?",
     "correct_sql": "SELECT tool FROM tool_usage GROUP BY tool ORDER BY COUNT(*) DESC LIMIT 1"},
    {"question": "How many customers are from Canada?",
     "correct_sql": "SELECT COUNT(*) FROM customers WHERE country = 'Canada'"},
    {"question": "How many times was Autotune used?",
     "correct_sql": "SELECT COUNT(*) FROM tool_usage WHERE tool = 'Autotune'"},
    {"question": "Which plan earns the most money?",
     "correct_sql": "SELECT plan FROM payments GROUP BY plan ORDER BY SUM(amount) DESC LIMIT 1"},
    {"question": "How many people joined in November 2026?",
     "correct_sql": "SELECT COUNT(*) FROM customers WHERE signup_date LIKE '2026-11-%'"},
    {"question": "How many customers have no credits?",
     "correct_sql": "SELECT COUNT(*) FROM customers WHERE credits = 0"},
]


def values_of(rows):
    """Turn rows into a simple set of values, so column names don't matter."""
    result = set()
    for r in rows:
        for v in r.values():
            result.add(round(v, 2) if isinstance(v, float) else v)
    return result


def run_evals(use_rag):
    total = 0
    for t in TESTS:
        expected = values_of(run_sql(t["correct_sql"]))
        got = ask(t["question"], use_rag=use_rag)
        passed = expected.issubset(values_of(got["rows"]))   # correct values must be in the result
        if passed:
            total = total + 1
        mark = "PASS" if passed else "FAIL"
        print(f"  {mark}  {t['question']}  (tries: {got['tries']})")
    score = round(total / len(TESTS) * 100)
    print(f"  Score: {total}/{len(TESTS)} = {score}%\n")
    return score


if __name__ == "__main__":
    print("Without RAG:")
    without = run_evals(use_rag=False)
    print("With RAG:")
    with_rag = run_evals(use_rag=True)
    print(f"RAG changed accuracy from {without}% to {with_rag}%")
