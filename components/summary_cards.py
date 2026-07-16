import streamlit as st


def render_summary_cards(analysis):
    total_missing = sum(v["count"] for v in analysis.missing_summary.values())
    total_outliers = sum(v["count"] for v in analysis.outlier_summary.values())
    missing_pct = round(total_missing / (analysis.shape[0] * analysis.shape[1]) * 100, 1) if analysis.shape[0] > 0 else 0

    quality_score = max(0, 100
        - missing_pct * 1.5
        - (analysis.duplicate_rows / analysis.shape[0] * 100 if analysis.shape[0] > 0 else 0)
        - (total_outliers / analysis.shape[0] * 10 if analysis.shape[0] > 0 else 0)
    )
    quality_score = round(min(100, quality_score))

    cards = [
        ("📐", f"{analysis.shape[0]:,}", "Rows"),
        ("📊", str(analysis.shape[1]), "Columns"),
        ("🔢", str(len(analysis.numeric_cols)), "Numeric"),
        ("🏷️", str(len(analysis.categorical_cols)), "Categorical"),
        ("⚠️", f"{missing_pct}%", "Missing Data"),
        ("🔁", str(analysis.duplicate_rows), "Duplicates"),
        ("📦", f"{analysis.memory_mb} MB", "Memory"),
        ("✅", f"{quality_score}/100", "Quality Score"),
    ]

    cols = st.columns(len(cards))
    for col, (icon, value, label) in zip(cols, cards):
        with col:
            is_warning = (label == "Missing Data" and missing_pct > 10) or \
                         (label == "Duplicates" and analysis.duplicate_rows > 0)
            card_class = "metric-card warning" if is_warning else "metric-card"
            st.markdown(f"""
            <div class="{card_class}">
                <div class="metric-icon">{icon}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)
