"""Unit tests for read-only SQL guards, row isolation, and PII scrubbing."""

import pytest

from src.agent import ask_finance_agent, build_offline_sqlite_db
from src.sql_guard import strip_pii, validate_readonly_sql


def test_blocks_mutating_sql() -> None:
    with pytest.raises(ValueError):
        validate_readonly_sql("DELETE FROM transactions WHERE id = 1")


def test_strip_pii_from_question() -> None:
    assert "alice@example.com" not in strip_pii("Show spending for alice@example.com")


def test_row_isolation_between_users() -> None:
    conn = build_offline_sqlite_db()
    a = ask_finance_agent(conn, "What is my total dining spend?", user_id="user_a")
    b = ask_finance_agent(conn, "What is my total dining spend?", user_id="user_b")
    assert a["rows"][0]["total_dining"] == 80.0
    assert b["rows"][0]["total_dining"] == 310.0
