"""Streamlit UI for the Personal Finance Text-to-SQL Agent."""

import streamlit as st

from src.agent import ask_finance_agent, build_offline_sqlite_db

st.set_page_config(page_title="Finance Text-to-SQL Agent", layout="centered")
st.title("Finance Text-to-SQL Agent")
st.caption("Read-only, row-isolated spending assistant with zero PII sent to the LLM.")

user_id = st.selectbox("Signed-in user", ["user_a", "user_b"])
question = st.text_input("Ask a question about your spending", "What is my spending breakdown by category?")

if st.button("Run Query"):
    conn = build_offline_sqlite_db()
    result = ask_finance_agent(conn, question=question, user_id=user_id)
    st.success(result["summary"])
    st.code(result["sql"], language="sql")
    st.dataframe(result["rows"])
