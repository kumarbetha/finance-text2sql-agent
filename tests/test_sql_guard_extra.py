"""Additional safety tests for SQL injection, user_id validation, and table scoping."""

import pytest

from src.sql_guard import enforce_row_level_isolation, validate_readonly_sql


def test_blocks_multi_statement_sql_injection() -> None:
    with pytest.raises(ValueError, match="Multiple SQL statements"):
        validate_readonly_sql("SELECT * FROM transactions; DROP TABLE transactions")


def test_blocks_invalid_user_id_characters() -> None:
    with pytest.raises(ValueError, match="Invalid user_id"):
        enforce_row_level_isolation("SELECT amount FROM transactions", user_id="user_a' OR '1'='1")


def test_blocks_unauthorized_table_access() -> None:
    with pytest.raises(ValueError, match="authorized 'transactions' table"):
        enforce_row_level_isolation("SELECT * FROM users", user_id="user_a")
