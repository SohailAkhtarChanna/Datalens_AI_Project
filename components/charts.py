import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
import pandas as pd
import numpy as np

PALETTE = ["#6C63FF", "#48BFE3", "#56CFE1", "#64DFDF", "#72EFDD", "#80FFDB"]
BG      = "#0F0F1A"
PAPER   = "#16162A"
GRID    = "#1E1E38"
TEXT    = "#E0E0F0"

def _base_layout(fig, title=""):
    fig.update_layout(
        title=dict(text=title, font=dict(color=TEXT, size=13, family="Inter, sans-serif")),
        paper_bgcolor=PAPER,
        plot_bgcolor=BG,
        font=dict(color=TEXT, family="Inter, sans-serif", size=11),
        margin=dict(l=16, r=16, t=40, b=16),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID),
    )
    return fig


def render_charts(df: pd.DataFrame, analysis):
    numeric_cols    = analysis.numeric_cols
    cat_cols        = analysis.categorical_cols
    missing_summary = analysis.missing_summary
    correlations    = analysis.correlations

    charts_rendered = 0

    # ── Row 1: Distribution histograms ───────────────────────────────────────
    if numeric_cols:
        st.markdown("**Distributions**")
        show_cols = numeric_cols[:4]
        cols = st.columns(len(show_cols))
        for i, col in enumerate(show_cols):
            with cols[i]:
                fig = px.histogram(
                    df, x=col, nbins=30,
                    color_discrete_sequence=[PALETTE[i % len(PALETTE)]],
                )
                _base_layout(fig, col)
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True, key=f"hist_{col}")
        charts_rendered += 1

    # ── Row 2: Correlation heatmap + Boxplots ─────────────────────────────────
    row2_cols = st.columns(2, gap="medium")

    with row2_cols[0]:
        if correlations is not None and len(numeric_cols) >= 2:
            st.markdown("**Correlation Matrix**")
            corr_data = correlations.round(2)
            fig = go.Figure(go.Heatmap(
                z=corr_data.values,
                x=corr_data.columns.tolist(),
                y=corr_data.index.tolist(),
                colorscale=[[0, "#E74C3C"], [0.5, PAPER], [1, "#6C63FF"]],
                zmin=-1, zmax=1,
                text=corr_data.values.round(2),
                texttemplate="%{text}",
                showscale=True,
            ))
            _base_layout(fig, "")
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True, key="heatmap")
            charts_rendered += 1

    with row2_cols[1]:
        if numeric_cols:
            st.markdown("**Box Plots — Spread & Outliers**")
            show_box = numeric_cols[:6]
            fig = go.Figure()
            for i, col in enumerate(show_box):
                fig.add_trace(go.Box(
                    y=df[col].dropna(),
                    name=col,
                    marker_color=PALETTE[i % len(PALETTE)],
                    line_color=PALETTE[i % len(PALETTE)],
                    fillcolor="rgba(108,99,255,0.15)",
                ))
            _base_layout(fig, "")
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key="boxplots")
            charts_rendered += 1

    # ── Row 3: Categorical bar charts ─────────────────────────────────────────
    if cat_cols and analysis.value_counts:
        st.markdown("**Categorical Distributions**")
        show_cats = [c for c in cat_cols if c in analysis.value_counts][:3]
        if show_cats:
            cols = st.columns(len(show_cats))
            for i, col in enumerate(show_cats):
                with cols[i]:
                    vc = analysis.value_counts[col].reset_index()
                    vc.columns = [col, "count"]
                    fig = px.bar(
                        vc, x="count", y=col, orientation="h",
                        color_discrete_sequence=[PALETTE[i % len(PALETTE)]],
                    )
                    _base_layout(fig, col)
                    fig.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(fig, use_container_width=True, key=f"bar_{col}")
            charts_rendered += 1

    # ── Row 4: Missing values bar ─────────────────────────────────────────────
    if missing_summary:
        st.markdown("**Missing Values**")
        miss_df = pd.DataFrame([
            {"column": col, "missing_%": info["pct"]}
            for col, info in missing_summary.items()
        ]).sort_values("missing_%", ascending=True)

        fig = px.bar(
            miss_df, x="missing_%", y="column", orientation="h",
            color="missing_%",
            color_continuous_scale=["#6C63FF", "#E74C3C"],
            range_color=[0, 100],
        )
        _base_layout(fig, "")
        fig.update_layout(height=max(200, len(miss_df) * 32), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True, key="missing_bar")
        charts_rendered += 1

    # ── Row 5: Scatter matrix (if <= 5 numeric cols) ──────────────────────────
    if 2 <= len(numeric_cols) <= 5:
        st.markdown("**Scatter Matrix — Pairwise Relationships**")
        fig = px.scatter_matrix(
            df[numeric_cols].dropna(),
            dimensions=numeric_cols,
            color_discrete_sequence=[PALETTE[0]],
        )
        fig.update_traces(marker=dict(size=3, opacity=0.5))
        _base_layout(fig, "")
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True, key="scatter_matrix")
        charts_rendered += 1

    if charts_rendered == 0:
        st.info("No numeric columns found — upload a dataset with numbers to see charts.")
