# Finance Text-to-SQL Agent

Read-only personal finance natural-language-to-SQL assistant using LangChain SQL patterns, MySQL/SQLite support, row-level isolation, zero-PII prompting, and an accuracy benchmark suite.

![Status](https://img.shields.io/badge/status-active-brightgreen) ![License](https://img.shields.io/badge/license-MIT-blue) ![CI](https://github.com/kumarbetha/finance-text2sql-agent/actions/workflows/ci.yml/badge.svg)

## Overview

Connecting an LLM directly to a SQL database introduces three serious risks: destructive writes, cross-user data leakage, and PII exposure. This assistant wraps generated SQL in a read-only `SELECT` validator, rewrites `FROM transactions` into a row-isolated subquery scoped to the authenticated `user_id`, scrubs PII before prompting, retries automatically on SQL errors, and exposes a clean Streamlit UI.

## Live Demo & Screenshots

- **One-Click UI Deploy (Streamlit Community Cloud):** Connect `kumarbetha/finance-text2sql-agent` on [share.streamlit.io](https://share.streamlit.io) with main file path `src/app.py` (runs offline SQLite mode out of the box—no API keys needed).

```mermaid
flowchart LR
  User["User Question + user_id"] --> PII["PII Scrubber"]
  PII --> LLM["NL-to-SQL Generator (LangChain / Mock)"]
  LLM --> Guard["Read-Only + Row-Isolation Guard"]
  Guard --> DB["MySQL (Prod) / SQLite (CI)"]
  DB -->|SQL Error| Retry["Auto-Retry Loop"]
  Retry --> LLM
  DB -->|Rows| UI["Streamlit UI + Plain-Language Summary"]
```

## Tech Stack

- **Agent & Data:** Python 3.11, LangChain SQL Toolkit (MySQL via `pymysql` / SQLAlchemy), SQLite offline benchmark mode
- **UI:** Streamlit
- **Safety & Quality:** Read-only SQL AST/regex guard, row-level isolation, Docker, GitHub Actions CI, `pytest`, `ruff`

## Key Features & Engineering Decisions

- **Read-Only Statement Enforcement:** Blocks multi-statement payloads and DDL/DML keywords (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`) (`src/sql_guard.py`).
- **Row-Level User Isolation:** Scopes every `transactions` query strictly to the authenticated `user_id` before execution.
- **Automatic SQL Error Retry Loop:** Captures database errors and retries generation automatically up to `MAX_SQL_RETRIES` (`src/agent.py`).
- **Zero-PII Prompting:** Masks emails and SSNs from natural-language questions before model calls.

## Evaluation & Outcomes

`python -m eval.run_eval` verifies exact user-scoped sums (`user_a` dining = `$80.00`, `user_b` dining = `$310.00`), automatic recovery from a broken SQL column error in 2 attempts, and rejection of `DROP TABLE`.

## Getting Started

```bash
git clone https://github.com/kumarbetha/finance-text2sql-agent.git
cd finance-text2sql-agent
cp .env.example .env
pip install -r requirements.txt
pytest -v
python -m eval.run_eval
streamlit run src/app.py
```

## Project Structure

```text
finance-text2sql-agent/
├── .github/workflows/ci.yml
├── eval/run_eval.py
├── sample_data/seed_transactions.sql
├── src/{agent.py,app.py,sql_guard.py}
├── tests/test_sql_agent.py
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

## What I Learned

- Combining a read-only database user with query-time row-level isolation creates defense-in-depth against both prompt injection and accidental cross-tenant reads.
- An automatic error-retry loop turns occasional column-name hallucinations into reliable self-healing queries.
