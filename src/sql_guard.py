"""SQL safety guards: read-only enforcement, row-level isolation, and zero-PII redaction."""

import re

_FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)
_PII_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|\b\d{3}-\d{2}-\d{4}\b")


def strip_pii(text: str) -> str:
    return _PII_RE.sub("[REDACTED_PII]", text)


def validate_readonly_sql(sql: str) -> str:
    """Allow only single SELECT statements."""
    cleaned = sql.strip().rstrip(";")
    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not permitted.")
    if not cleaned.lower().startswith("select"):
        raise ValueError("Only read-only SELECT queries are allowed.")
    if _FORBIDDEN_SQL.search(cleaned):
        raise ValueError("Mutating or DDL SQL keyword detected.")
    return cleaned


def enforce_row_level_isolation(sql: str, user_id: str) -> str:
    """Wrap generated SELECT queries inside a row-isolated CTE scoped to user_id."""
    safe_sql = validate_readonly_sql(sql)
    # Reject untrusted user_id characters
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", user_id):
        raise ValueError("Invalid user_id format.")
    if "from transactions" not in safe_sql.lower():
        raise ValueError("Query must target the authorized 'transactions' table.")
    return re.sub(
        r"\bFROM\s+transactions\b",
        f"FROM (SELECT id, user_id, category, merchant, amount, txn_date FROM transactions WHERE user_id = '{user_id}') AS transactions",
        safe_sql,
        flags=re.IGNORECASE,
    )
