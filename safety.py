# safety.py
# Guardrails: make sure the SQL Claude writes can only READ data, never change it.
# Two layers of protection:
#   1. This check, before running anything.
#   2. The database is opened READ-ONLY in agent.py, so even a missed case can't change data.

import re

BLOCKED_WORDS = ["insert", "update", "delete", "drop", "alter", "create",
                 "replace", "attach", "detach", "pragma", "vacuum", "truncate"]


def clean_sql(text):
    """Claude sometimes wraps SQL in ```sql ... ``` or adds a ; at the end. Remove that."""
    text = text.strip()
    text = text.replace("```sql", "").replace("```", "")
    text = text.strip().rstrip(";").strip()
    return text


def is_safe(sql):
    """Return (True, "") if the SQL is safe to run, or (False, reason) if not."""
    lowered = sql.lower()

    if not (lowered.startswith("select") or lowered.startswith("with")):
        return False, "Only SELECT queries are allowed."

    if ";" in sql:
        return False, "Only one query at a time is allowed."

    for word in BLOCKED_WORDS:
        if re.search(rf"\b{word}\b", lowered):
            return False, f"The word '{word}' is not allowed."

    return True, ""
