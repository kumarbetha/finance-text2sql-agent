"""Text-to-SQL agent with automatic error-retry loop, read-only guard, and row-level isolation."""

from pathlib import Path
import sqlite3
from typing import Any

from src.sql_guard import enforce_row_level_isolation, strip_pii

SAMPLE_SQL = Path(__file__).resolve().parent.parent / "sample_data" / "seed_transactions.sql"


def build_offline_sqlite_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SAMPLE_SQL.read_text(encoding="utf-8"))
    return conn


def _generate_candidate_sql(question: str, last_error: str | None = None) -> str:
    """Offline deterministic NL->SQL mapper (swapped with LangChain SQL toolkit in prod)."""
    q = question.lower()
    if "total" in q and "dining" in q:
        return "SELECT ROUND(SUM(amount), 2) AS total_dining FROM transactions WHERE category = 'Dining'"
    if "category" in q or "breakdown" in q:
        return (
            "SELECT category, ROUND(SUM(amount), 2) AS total_spend "
            "FROM transactions GROUP BY category ORDER BY total_spend DESC"
        )
    if "largest" in q or "highest" in q:
        return (
            "SELECT merchant, category, amount, txn_date FROM transactions "
            "ORDER BY amount DESC LIMIT 1"
        )
    if last_error:
        return "SELECT COUNT(*) AS txn_count FROM transactions"
    return "SELECT COUNT(*) AS txn_count FROM transactions"


def ask_finance_agent(
    conn: sqlite3.Connection,
    question: str,
    user_id: str,
    max_retries: int = 2,
    override_sql: str | None = None,
) -> dict[str, Any]:
    """Run guarded read-only SQL with row-level isolation and automatic retry on SQL errors."""
    sanitized_q = strip_pii(question)
    last_error: str | None = None
    attempts = 0

    for attempt in range(max_retries + 1):
        attempts = attempt + 1
        candidate = (
            override_sql if (override_sql and attempt == 0) else _generate_candidate_sql(sanitized_q, last_error)
        )
        try:
            isolated_sql = enforce_row_level_isolation(candidate, user_id=user_id)
            rows = [dict(r) for r in conn.execute(isolated_sql).fetchall()]
            return {
                "question": sanitized_q,
                "user_id": user_id,
                "sql": isolated_sql,
                "rows": rows,
                "attempts": attempts,
                "summary": f"Returned {len(rows)} row(s) scoped strictly to user '{user_id}'.",
            }
        except Exception as exc:
            last_error = str(exc)

    raise RuntimeError(f"Query failed after {attempts} attempt(s): {last_error}")
