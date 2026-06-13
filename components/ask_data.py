"""
Ask Your Data — conversational analytics interface.
Renders responses as structured Key Finding / Supporting Metrics /
Business Insight cards.
"""

import streamlit as st
import pandas as pd
from utils.analytics import answer_question, StructuredAnswer


EXAMPLE_QUESTIONS = [
    "Which product generated the highest sales?",
    "Which category performed best?",
    "What is the total revenue?",
    "Show the monthly trend",
    "Show top 5 products",
    "Show top 10 products",
    "Which region generated the most profit?",
    "Are there any outliers?",
    "What insights can you provide?",
    "Are there any missing values?",
    "What is the average sales value?",
    "What is the profit margin?",
]


def _render_answer_card(answer: StructuredAnswer) -> None:
    """Render a structured analytics answer as a styled card."""
    color = answer.get("color", "blue")
    border_colors = {
        "blue":   "#2E86AB",
        "green":  "#28A745",
        "orange": "#FD7E14",
        "purple": "#6F42C1",
        "teal":   "#20C997",
        "red":    "#DC3545",
    }
    border = border_colors.get(color, "#2E86AB")

    # Card wrapper
    st.markdown(
        f'<div class="answer-card {color}" style="border-left-color:{border}">',
        unsafe_allow_html=True,
    )

    # Section: Key Finding
    st.markdown(
        '<div class="ac-section">'
        '  <div class="ac-label">🔍 Key Finding</div>'
        f' <div class="ac-highlight">{answer["finding"]}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Section: Supporting Metrics
    if answer.get("metrics"):
        st.markdown(
            '<div class="ac-section"><div class="ac-label">📊 Supporting Metrics</div></div>',
            unsafe_allow_html=True,
        )
        for line in answer["metrics"].split("\n"):
            if line.strip():
                st.markdown(line.strip())

    # Section: Business Insight
    if answer.get("insight"):
        st.markdown(
            '<div class="ac-section">'
            '  <div class="ac-label">💡 Business Insight</div>'
            f' <div class="ac-content">{answer["insight"]}</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def render_ask_data(df: pd.DataFrame) -> None:
    """Render the Ask Your Data Q&A interface."""

    st.write(
        "Type a question in plain English and receive a structured analytical response "
        "with a key finding, supporting metrics, and a business insight."
    )

    # ── Quick question chips ──────────────────────────────────────────────────
    st.markdown("**Quick questions — click any to run instantly:**")
    n_cols = 3
    rows   = [EXAMPLE_QUESTIONS[i : i + n_cols] for i in range(0, len(EXAMPLE_QUESTIONS), n_cols)]
    selected_chip = None

    for row in rows:
        cols = st.columns(n_cols)
        for widget_col, question in zip(cols, row):
            with widget_col:
                st.markdown('<div class="chip-btn">', unsafe_allow_html=True)
                if st.button(question, key=f"chip_{hash(question)}", use_container_width=True):
                    selected_chip = question
                st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # ── Free-text input ───────────────────────────────────────────────────────
    default = selected_chip or st.session_state.get("last_chip", "")
    if selected_chip:
        st.session_state["last_chip"] = selected_chip

    user_q  = st.text_input(
        "Or type your own question",
        value=default,
        placeholder="e.g. Which region has the highest profit?",
        key="ask_input",
    )
    ask_btn = st.button("🔍 Analyze", type="primary", key="ask_btn")

    # Resolve the question to answer
    question_to_run: str | None = None
    if ask_btn and user_q.strip():
        question_to_run = user_q.strip()
    elif selected_chip:
        question_to_run = selected_chip

    if question_to_run:
        if df.empty:
            st.error("No dataset loaded. Please upload a file first.")
        else:
            st.markdown(
                f'<div style="margin-top:14px;font-size:0.85rem;color:#5A6474">'
                f'Analysing: <em>"{question_to_run}"</em></div>',
                unsafe_allow_html=True,
            )
            with st.spinner("Analysing data…"):
                answer = answer_question(question_to_run, df)
            _render_answer_card(answer)

            # Persist in history
            if "qa_history" not in st.session_state:
                st.session_state["qa_history"] = []
            history = st.session_state["qa_history"]
            if not history or history[-1]["q"] != question_to_run:
                history.append({"q": question_to_run, "a": answer})
            st.session_state["last_chip"] = ""

    # ── Q&A history ───────────────────────────────────────────────────────────
    history = st.session_state.get("qa_history", [])
    if len(history) > 1:
        st.markdown("---")
        with st.expander(
            f"📜 Analysis History — {len(history)} quer{'y' if len(history)==1 else 'ies'}",
            expanded=False,
        ):
            for i, qa in enumerate(reversed(history[-8:])):
                n = len(history) - i
                st.markdown(
                    f'<div style="font-size:0.8rem;color:#5A6474;margin-bottom:4px">'
                    f'Query {n}: <strong>{qa["q"]}</strong></div>',
                    unsafe_allow_html=True,
                )
                _render_answer_card(qa["a"])
                st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🗑 Clear History", key="clear_history"):
            st.session_state["qa_history"] = []
            st.rerun()
