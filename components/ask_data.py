"""
"Ask Your Data" conversational Q&A component.
Users type natural-language questions; the analytics engine
interprets and returns data-driven responses.
"""

import streamlit as st
import pandas as pd
from utils.analytics import answer_question


# Predefined example questions shown as quick-select chips
EXAMPLE_QUESTIONS = [
    "Which category has the highest revenue?",
    "Show top 5 products",
    "What trends are visible in the data?",
    "Which column contains outliers?",
    "What is the average profit?",
    "Are there any missing values?",
    "What is the correlation between numeric columns?",
    "How many rows are in the dataset?",
    "Give me a summary of the dataset",
    "Which category has the lowest sales?",
]


def render_ask_data(df: pd.DataFrame) -> None:
    """Render the Ask Your Data conversational interface."""

    st.subheader("Ask Your Data")
    st.write(
        "Type a question in plain English and get instant analytical insights "
        "drawn directly from your uploaded dataset."
    )

    # ----- Example question chips ------------------------------------------
    st.write("**Quick questions:**")
    chip_cols = st.columns(2)
    selected_example = None

    for i, question in enumerate(EXAMPLE_QUESTIONS):
        col_idx = i % 2
        with chip_cols[col_idx]:
            if st.button(question, key=f"chip_{i}", use_container_width=True):
                selected_example = question

    st.markdown("---")

    # ----- Text input -------------------------------------------------------
    user_question = st.text_input(
        "Type your question here",
        value=selected_example if selected_example else "",
        placeholder="e.g. Which product has the highest sales?",
        key="user_question_input",
    )

    ask_btn = st.button("Analyze", type="primary", use_container_width=False)

    if ask_btn or selected_example:
        question_to_answer = user_question if ask_btn else (selected_example or user_question)

        if not question_to_answer.strip():
            st.warning("Please enter a question first.")
            return

        if df.empty:
            st.error("No dataset loaded. Please upload a file first.")
            return

        with st.spinner("Analyzing your data…"):
            answer = answer_question(question_to_answer, df)

        st.markdown("---")
        st.markdown(f"**Q: {question_to_answer}**")
        st.markdown("**Answer:**")
        st.markdown(answer)
        st.markdown("---")

    # ----- Session history --------------------------------------------------
    if "qa_history" not in st.session_state:
        st.session_state["qa_history"] = []

    # Store new answers in history
    if (ask_btn or selected_example) and not df.empty:
        question_to_store = user_question if ask_btn else (selected_example or user_question)
        if question_to_store.strip():
            answer_stored = answer_question(question_to_store, df)
            # Avoid duplicates
            if not st.session_state["qa_history"] or st.session_state["qa_history"][-1]["q"] != question_to_store:
                st.session_state["qa_history"].append({"q": question_to_store, "a": answer_stored})

    if st.session_state["qa_history"]:
        with st.expander(f"Q&A History ({len(st.session_state['qa_history'])} queries)", expanded=False):
            for i, qa in enumerate(reversed(st.session_state["qa_history"][-10:])):
                st.markdown(f"**Q{len(st.session_state['qa_history']) - i}: {qa['q']}**")
                st.markdown(qa["a"])
                st.markdown("---")

        if st.button("Clear History"):
            st.session_state["qa_history"] = []
            st.rerun()
