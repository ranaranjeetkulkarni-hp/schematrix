from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.schema_comparator import SchemaComparator
from src.analysis.breaking_change_detector import (
    BreakingChangeDetector,
)


ROOT = Path(__file__).resolve().parents[2]

RISK_COLORS = {
    "CRITICAL": "#EF4444",
    "HIGH": "#F97316",
    "MEDIUM": "#EAB308",
    "LOW": "#38BDF8",
    "SAFE": "#22C55E",
}


def create_risk_gauge(score, level):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": f"{level} MIGRATION RISK"},
            number={"suffix": "/100"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {
                    "color": RISK_COLORS.get(
                        level, "#6366F1"
                    )
                },
                "steps": [
                    {"range": [0, 40], "color": "#164E63"},
                    {"range": [40, 70], "color": "#854D0E"},
                    {"range": [70, 90], "color": "#9A3412"},
                    {"range": [90, 100], "color": "#991B1B"},
                ],
            },
        )
    )

    fig.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#F1F5F9"},
        margin=dict(l=35, r=35, t=70, b=20),
    )

    return fig


def create_severity_chart(summary):
    labels = [
        level
        for level, count in summary.items()
        if count > 0
    ]

    values = [summary[level] for level in labels]

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.65,
            marker={
                "colors": [
                    RISK_COLORS.get(level, "#6366F1")
                    for level in labels
                ]
            },
            textinfo="label+value",
        )
    )

    fig.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#F1F5F9"},
        margin=dict(l=20, r=20, t=20, b=20),
        showlegend=True,
    )

    return fig


def display_risk_results(report):
    level = report.overall_risk_level.value

    st.divider()
    st.subheader("Migration Risk Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Changes", report.total_changes)
    c2.metric("Breaking Changes", report.breaking_changes)
    c3.metric("Risk Score", f"{report.overall_risk_score}/100")
    c4.metric("Risk Level", level)

    if level == "CRITICAL":
        st.error(
            "Critical migration risks detected. "
            "Review before deployment."
        )
    elif level == "HIGH":
        st.warning(
            "High-risk changes detected. "
            "Review dependent database objects."
        )
    elif level == "MEDIUM":
        st.warning("Migration requires further review.")
    else:
        st.success(
            "No high-risk changes detected by current rules."
        )

    left, right = st.columns(2)

    with left:
        st.subheader("Overall Risk")
        st.plotly_chart(
            create_risk_gauge(
                report.overall_risk_score,
                level,
            ),
            width="stretch",
        )

    with right:
        st.subheader("Severity Distribution")

        if report.total_changes:
            st.plotly_chart(
                create_severity_chart(
                    report.get_summary()
                ),
                width="stretch",
            )
        else:
            st.info("No schema changes detected.")

    rows = []

    for item in report.assessments:
        rows.append(
            {
                "Change": item.change_type,
                "Object": item.object_name,
                "Column": item.column_name or "-",
                "Severity": item.risk_level.value,
                "Score": item.risk_score,
                "Breaking": (
                    "Yes" if item.is_breaking else "No"
                ),
                "Reason": item.reason,
                "Recommendation": item.recommendation,
            }
        )

    if not rows:
        return

    df = pd.DataFrame(rows)

    st.divider()
    st.subheader("Detailed Risk Assessment")

    selected_levels = st.multiselect(
        "Filter by severity",
        options=list(RISK_COLORS),
        default=list(RISK_COLORS),
    )

    filtered = df[
        df["Severity"].isin(selected_levels)
    ]

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Migration Recommendations")

    for item in report.assessments:
        if item.risk_level.value not in selected_levels:
            continue

        target = item.object_name

        if item.column_name:
            target += f".{item.column_name}"

        with st.expander(
            f"{item.risk_level.value} | "
            f"{target} | {item.risk_score}/100"
        ):
            st.write("**Change:**", item.change_type)
            st.write("**Reason:**", item.reason)
            st.write(
                "**Recommendation:**",
                item.recommendation,
            )

    st.download_button(
        label="Download Risk Report (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="schematrix_risk_report.csv",
        mime="text/csv",
    )

    st.caption(
        "Risk scores are rule-based estimates, "
        "not guarantees of migration safety."
    )


def render_risk_page():
    st.title("Migration Risk Intelligence")

    st.caption(
        "Detect potentially breaking database changes "
        "before deploying a schema migration."
    )

    dialect = st.selectbox(
        "SQL Dialect",
        ["postgres", "mysql", "sqlite", "tsql"],
    )

    method = st.radio(
        "Choose input method",
        [
            "Use Sample Schemas",
            "Upload SQL Files",
            "Enter SQL Manually",
        ],
        horizontal=True,
    )

    old_sql = ""
    new_sql = ""

    if method == "Use Sample Schemas":
        old_sql = (
            ROOT / "sample_data" / "sample_schema.sql"
        ).read_text(encoding="utf-8")

        new_sql = (
            ROOT / "sample_data" / "new_schema.sql"
        ).read_text(encoding="utf-8")

        st.success("Sample schemas loaded.")

        with st.expander("Preview SQL Schemas"):
            left, right = st.columns(2)

            with left:
                st.markdown("**Original Schema**")
                st.code(old_sql, language="sql")

            with right:
                st.markdown("**Proposed Schema**")
                st.code(new_sql, language="sql")

    elif method == "Upload SQL Files":
        left, right = st.columns(2)

        with left:
            old_file = st.file_uploader(
                "Original Schema",
                type=["sql"],
                key="risk_old_file",
            )

        with right:
            new_file = st.file_uploader(
                "Proposed Schema",
                type=["sql"],
                key="risk_new_file",
            )

        try:
            if old_file:
                old_sql = old_file.getvalue().decode("utf-8-sig")

            if new_file:
                new_sql = new_file.getvalue().decode("utf-8-sig")

        except UnicodeDecodeError:
            st.error("Please upload UTF-8 encoded SQL files.")
            return

    else:
        left, right = st.columns(2)

        with left:
            old_sql = st.text_area(
                "Original SQL Schema",
                height=300,
            )

        with right:
            new_sql = st.text_area(
                "Proposed SQL Schema",
                height=300,
            )

    if st.button(
        "Analyze Migration Risk",
        type="primary",
        width="stretch",
    ):
        st.session_state.pop("risk_report", None)

        if not old_sql.strip() or not new_sql.strip():
            st.error("Please provide both SQL schemas.")
            return

        try:
            with st.spinner("Analyzing migration risks..."):
                parser = SQLSchemaParser(dialect=dialect)

                old_schema = parser.parse(old_sql)
                new_schema = parser.parse(new_sql)

                comparison = SchemaComparator().compare(
                    old_schema,
                    new_schema,
                )

                report = BreakingChangeDetector().analyze(
                    comparison
                )

                st.session_state["risk_report"] = (
                    old_sql, new_sql, dialect, report
                )

        except Exception as error:
            st.error(f"Analysis failed: {error}")

    saved = st.session_state.get("risk_report")

    if saved and saved[:3] == (old_sql, new_sql, dialect):
        display_risk_results(saved[3])