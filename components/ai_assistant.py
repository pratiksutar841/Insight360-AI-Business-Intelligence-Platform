"""
====================================================
DecisionAI AI Assistant
====================================================

Interactive AI Business Assistant.

Author: DecisionAI
"""

import hashlib

import streamlit as st

from utils.ai_context import build_ai_context
from utils.chart_assistant import (
    is_chart_request,
    build_chart_spec_prompt,
    parse_chart_spec,
    fallback_chart_spec,
    build_figure_from_spec,
)
from utils.prompt_builder import build_business_prompt
from utils.gpt_engine import ask_llm, is_gemini_configured, transcribe_audio


def render_ai_assistant(df):
    """
    Render DecisionAI AI Assistant.
    """

    st.header("🤖 DecisionAI Business Assistant")

    st.caption(
        "Ask questions about your dataset and receive AI-powered business insights."
    )

    # --------------------------------------------------
    # API Key Validation
    # --------------------------------------------------

   

    # --------------------------------------------------
    # Build Business Context
    # --------------------------------------------------

    context = build_ai_context(df)

    # --------------------------------------------------
    # Initialize Chat History
    # --------------------------------------------------

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # --------------------------------------------------
    # Display Previous Messages
    # --------------------------------------------------

    for idx, message in enumerate(st.session_state.chat_history):

        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("chart_spec"):
                fig, plot_df = build_figure_from_spec(df, message["chart_spec"])
                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True, key=f"chat_chart_{idx}")
                    if plot_df is not None and not plot_df.empty:
                        with st.expander("📋 View Chart Data"):
                            st.dataframe(plot_df, use_container_width=True, hide_index=True)

    # --------------------------------------------------
    # Quick AI Actions
    # --------------------------------------------------

    st.subheader("⚡ Quick AI Actions")

    col1, col2 = st.columns(2)

    with col1:

        if st.button("📊 Explain Dashboard"):
            st.session_state.quick_prompt = (
                "Explain the dashboard and summarize the most important findings."
            )

        if st.button("📈 Growth Opportunities"):
            st.session_state.quick_prompt = (
                "Identify growth opportunities from this dataset."
            )

        if st.button("⚠ Risk Analysis"):
            st.session_state.quick_prompt = (
                "Identify business risks and suggest mitigation strategies."
            )

    with col2:

        if st.button("📄 CEO Report"):
            st.session_state.quick_prompt = (
                "Generate an executive report for senior management."
            )

        if st.button("💰 Financial Analysis"):
            st.session_state.quick_prompt = (
                "Provide a financial performance analysis."
            )

        if st.button("🎯 Marketing Strategy"):
            st.session_state.quick_prompt = (
                "Suggest marketing recommendations based on this dataset."
            )

        if st.button("📊 Auto Chart (Top Breakdown)"):
            st.session_state.quick_prompt = (
                "Show a bar chart of the top 10 categories"
            )

    # --------------------------------------------------
    # Voice Question Input
    # --------------------------------------------------

    with st.expander("🎙️ Ask by Voice", expanded=False):
        audio_input = st.audio_input("Record your business or chart question")
        if audio_input is not None:
            audio_bytes = audio_input.getvalue()
            audio_hash = hashlib.sha256(audio_bytes).hexdigest()
            if audio_hash != st.session_state.get("last_audio_hash"):
                st.session_state["last_audio_hash"] = audio_hash
                with st.spinner("Transcribing your voice question..."):
                    transcript, voice_err = transcribe_audio(
                        audio_bytes,
                        mime_type=getattr(audio_input, "type", "audio/wav") or "audio/wav",
                    )
                if voice_err:
                    st.warning(voice_err)
                elif transcript:
                    st.info(f"🎙️ Transcribed: **{transcript}**")
                    st.session_state.quick_prompt = transcript

    # --------------------------------------------------
    # Chat Input
    # --------------------------------------------------

    prompt = st.chat_input("Ask DecisionAI anything (or say 'plot a bar chart of...')")

    if "quick_prompt" in st.session_state:
        prompt = st.session_state.pop("quick_prompt")

    if prompt:

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        chart_spec = None
        with st.chat_message("assistant"):

            with st.spinner("Analyzing your business data..."):

                if is_chart_request(prompt):
                    if is_gemini_configured():
                        raw_spec = ask_llm(build_chart_spec_prompt(df, prompt))
                        chart_spec = parse_chart_spec(raw_spec, df)

                    if chart_spec is None:
                        chart_spec = fallback_chart_spec(df, prompt)

                    if chart_spec is not None:
                        fig, plot_df = build_figure_from_spec(df, chart_spec)
                        if fig is not None:
                            response = chart_spec.get("insight") or f"Generated **{chart_spec['title']}**."
                            st.markdown(response)
                            st.plotly_chart(
                                fig,
                                use_container_width=True,
                                key=f"chat_chart_live_{len(st.session_state.chat_history)}",
                            )
                            if plot_df is not None and not plot_df.empty:
                                with st.expander("📋 View Chart Data"):
                                    st.dataframe(plot_df, use_container_width=True, hide_index=True)
                        else:
                            chart_spec = None
                            response = "I couldn't build a chart from the available columns for that request."
                            st.warning(response)
                    else:
                        response = "I couldn't find suitable columns to plot for that request."
                        st.warning(response)
                else:
                    business_prompt = build_business_prompt(
                        context=context,
                        user_question=prompt
                    )

                    response = ask_llm(business_prompt)

                    st.markdown(response)

        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": response,
                "chart_spec": chart_spec,
            }
        )

    # --------------------------------------------------
    # Clear Chat
    # --------------------------------------------------

    st.divider()

    if st.button("🗑 Clear Conversation"):

        st.session_state.chat_history = []

        st.rerun()