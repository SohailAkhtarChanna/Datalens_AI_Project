import streamlit as st


def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <span class="logo-dot">✦</span> DataLens AI
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        st.markdown("**Gemini API Key**")
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            placeholder="AIza...",
            label_visibility="collapsed",
            help="Get your free key at aistudio.google.com",
        )
        if api_key:
            st.session_state.api_key = api_key
            st.success("✓ API key saved")
        else:
            st.caption("🔑 [Get free key →](https://aistudio.google.com/app/apikey)")

        st.markdown("---")
        st.markdown("**About**")
        st.caption(
            "DataLens AI performs automated exploratory data analysis "
            "and uses Google Gemini to generate plain-English insights "
            "about your dataset."
        )

        st.markdown("---")
        st.markdown("**Built with**")
        st.caption("Python · Streamlit · Plotly · Gemini API · ReportLab")

        st.markdown("---")
        st.caption("© 2025 DataLens AI")
