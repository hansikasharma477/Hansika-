"""
Ask Your Data — conversational Q&A interface with example question chips.
"""

import streamlit as st
import pandas as pd
from utils.analytics import answer_question


EXAMPLE_QUESTIONS = [
    "Which product generated the highest sales?",
    "Which category performed best?",
    "What is the total revenue?",
    "Show the monthly trend",
    "Show top 5 products",
    "Show top 10 products",
    "Are there any missing values?",
    "Which column contains outliers?",
    "What is the average sales value?",
    "Give me a summary of the dataset",
    "How many duplicate records are there?",
    "What is the correlation between sales and profit?",
]


def render_ask_data(df: pd.DataFrame) -> None:
    st.write(
        "Type any question in plain English and get instant data-driven insights "
        "drawn directly from your dataset."
    )

    # ── Quick question chips ─────────────────────────────────────────────────
    st.markdown("**Quick questions — click any to run instantly:**")
    n_cols = 3
    chip_rows = [EXAMPLE_QUESTIONS[i:i+n_cols] for i in range(0, len(EXAMPLE_QUESTIONS), n_cols)]
    selected_chip = None
    for row in chip_rows:
        cols = st.columns(n_cols)
        for col_widget, question in zip(cols, row):
            with col_widget:
                st.markdown('<div class="chip-btn">', unsafe_allow_html=True)
                if st.button(question, key=f"chip_{question[:20]}", use_container_width=True):
                    selected_chip = question
                st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # ── Text input ────────────────────────────────────────────────────────────
    default_val = selected_chip if selected_chip else st.session_state.get("last_chip", "")
    if selected_chip:
        st.session_state["last_chip"] = selected_chip

    user_q = st.text_input(
        "Or type your own question",
        value=default_val,
        placeholder="e.g. Which region has the highest profit?",
        key="ask_input",
    )
    ask_btn = st.button("🔍 Analyze", type="primary")

    # Determine which question to answer
    final_question = None
    if ask_btn and user_q.strip():
        final_question = user_q.strip()
    elif selected_chip:
        final_question = selected_chip

    if final_question:
        if df.empty:
            st.error("No dataset loaded. Please upload a file first.")
        else:
            with st.spinner("Analyzing…"):
                answer = answer_question(final_question, df)

            st.markdown(
                f"""
                <div class="section-card" style="border-left:4px solid #2E86AB;margin-top:16px">
                    <div style="font-size:0.9rem;color:#5A6474;margin-bottom:8px">
                        💬 <strong>Question:</strong> {final_question}
                    </div>
                    <div style="font-size:1rem;color:#1A1A2E">
                """,
                unsafe_allow_html=True,
            )
            st.markdown(answer)
            st.markdown("</div></div>", unsafe_allow_html=True)

            # Store in history
            if "qa_history" not in st.session_state:
                st.session_state["qa_history"] = []
            history = st.session_state["qa_history"]
            if not history or history[-1]["q"] != final_question:
                history.append({"q": final_question, "a": answer})
            st.session_state["last_chip"] = ""

    # ── Q&A history ───────────────────────────────────────────────────────────
    history = st.session_state.get("qa_history", [])
    if history:
        st.markdown("---")
        with st.expander(f"📜 History — {len(history)} quer{'y' if len(history)==1 else 'ies'}", expanded=False):
            for i, qa in enumerate(reversed(history[-10:])):
                n = len(history) - i
                st.markdown(f"**Q{n}: {qa['q']}**")
                st.markdown(qa["a"])
                if i < len(history) - 1:
                    st.markdown("---")
        if st.button("🗑 Clear History", key="clear_hist"):
            st.session_state["qa_history"] = []
            st.rerun()
