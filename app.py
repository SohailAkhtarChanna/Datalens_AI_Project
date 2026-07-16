import streamlit as st
import pandas as pd
import time
from utils.data_analyzer import DataAnalyzer
from utils.gemini_narrator import GeminiNarrator
from utils.report_generator import generate_pdf_report
from components.charts import render_charts
from components.summary_cards import render_summary_cards
from components.sidebar import render_sidebar

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject CSS ────────────────────────────────────────────────────────────────
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "df" not in st.session_state:
    st.session_state.df = None
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "narrative" not in st.session_state:
    st.session_state.narrative = None
if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# ── Sidebar ───────────────────────────────────────────────────────────────────
render_sidebar()

# ── Hero header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">AI-POWERED ANALYSIS</div>
    <h1 class="hero-title">DataLens <span class="accent">AI</span></h1>
    <p class="hero-sub">Upload any CSV. Get charts, statistics, and an AI-written story about your data — in seconds.</p>
</div>
""", unsafe_allow_html=True)

# ── Upload zone ───────────────────────────────────────────────────────────────
col_upload, col_demo = st.columns([3, 1], gap="large")

with col_upload:
    uploaded_file = st.file_uploader(
        "Drop your CSV file here",
        type=["csv"],
        help="Any CSV file up to 200 MB",
        label_visibility="collapsed",
    )

with col_demo:
    st.markdown('<div class="demo-hint">No file? Try a demo dataset →</div>', unsafe_allow_html=True)
    demo_choice = st.selectbox(
        "Demo datasets",
        ["— select —", "Titanic", "Iris", "House Prices"],
        label_visibility="collapsed",
    )

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_demo(name):
    urls = {
        "Titanic":      "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv",
        "Iris":         "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv",
        "House Prices": "https://raw.githubusercontent.com/selva86/datasets/master/BostonHousing.csv",
    }
    return pd.read_csv(urls[name])

if uploaded_file is not None:
    st.session_state.df = pd.read_csv(uploaded_file)
    st.session_state.analysis = None
    st.session_state.narrative = None
elif demo_choice != "— select —":
    with st.spinner(f"Loading {demo_choice} dataset…"):
        st.session_state.df = load_demo(demo_choice)
    st.session_state.analysis = None
    st.session_state.narrative = None

# ── Main analysis flow ────────────────────────────────────────────────────────
if st.session_state.df is not None:
    df = st.session_state.df

    # Raw preview
    with st.expander("📋 Raw data preview", expanded=False):
        st.dataframe(df.head(50), use_container_width=True)

    # Analyze button
    if st.session_state.analysis is None:
        if st.button("✦ Analyze this dataset", type="primary", use_container_width=True):
            with st.spinner("Running analysis…"):
                analyzer = DataAnalyzer(df)
                st.session_state.analysis = analyzer.run()

    # Show results
    if st.session_state.analysis is not None:
        analysis = st.session_state.analysis

        st.markdown('<div class="section-label">DATASET OVERVIEW</div>', unsafe_allow_html=True)
        render_summary_cards(analysis)

        st.markdown('<div class="section-label">VISUAL EXPLORATION</div>', unsafe_allow_html=True)
        render_charts(df, analysis)

        # AI Narrative
        st.markdown('<div class="section-label">AI DATA STORY</div>', unsafe_allow_html=True)

        if st.session_state.narrative is None:
            api_key = st.session_state.get("api_key", "")
            if not api_key:
                st.warning("⚠️ Enter your Gemini API key in the sidebar to generate the AI narrative.")
            else:
                if st.button("✦ Generate AI Narrative", type="primary"):
                    with st.spinner("Gemini is reading your data…"):
                        narrator = GeminiNarrator(api_key)
                        st.session_state.narrative = narrator.narrate(df, analysis)

        if st.session_state.narrative:
            st.markdown(f"""
            <div class="narrative-card">
                <div class="narrative-icon">✦</div>
                <div class="narrative-text">{st.session_state.narrative}</div>
            </div>
            """, unsafe_allow_html=True)

        # PDF Export
        st.markdown('<div class="section-label">EXPORT</div>', unsafe_allow_html=True)
        if st.button("⬇ Download PDF Report", use_container_width=True):
            with st.spinner("Generating report…"):
                pdf_bytes = generate_pdf_report(df, analysis, st.session_state.narrative or "")
                st.download_button(
                    label="📄 Click to save PDF",
                    data=pdf_bytes,
                    file_name="datalens_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

else:
    # Empty state
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">⬆</div>
        <div class="empty-text">Upload a CSV or choose a demo dataset above to begin</div>
    </div>
    """, unsafe_allow_html=True)
