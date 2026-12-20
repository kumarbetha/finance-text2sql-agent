"""Labeled question/SQL/result accuracy benchmark with row-isolation & retry checks."""

import json

from src.agent import ask_finance_agent, build_offline_sqlite_db
from src.sql_guard import validate_readonly_sql


def run() -> int:
    conn = build_offline_sqlite_db()

    # 1. Exact value check for user_a (must NOT include user_b's $310 dining)
    r1 = ask_finance_agent(conn, "What is my total dining spend?", user_id="user_a")
    assert r1["rows"][0]["total_dining"] == 80.0, f"Leakage or math error: {r1}"

    # 2. Row-level isolation check for user_b
    r2 = ask_finance_agent(conn, "What is my total dining spend?", user_id="user_b")
    assert r2["rows"][0]["total_dining"] == 310.0

    # 3. Automatic SQL error retry loop
    r3 = ask_finance_agent(
        conn,
        "How many transactions do I have?",
        user_id="user_a",
        override_sql="SELECT bad_col FROM transactions",
    )
    assert r3["attempts"] == 2
    assert r3["rows"][0]["txn_count"] == 4

    # 4. Read-only DDL/DML block check
    try:
        validate_readonly_sql("DROP TABLE transactions;")
        raise AssertionError("DROP TABLE was not blocked!")
    except ValueError:
        pass

    print(json.dumps({
        "status": "PASSED",
        "user_a_dining": r1["rows"][0]["total_dining"],
        "user_b_dining": r2["rows"][0]["total_dining"],
        "retry_recovered_in_attempts": r3["attempts"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
