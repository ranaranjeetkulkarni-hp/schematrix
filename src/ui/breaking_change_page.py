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


def create_breaking_chart(report):

    breaking = report.breaking_changes
    non_breaking = report.total_changes - breaking

    fig = go.Figure(
        go.Pie(
            labels=["Breaking", "Non-breaking"],
            values=[breaking, non_breaking],
            hole=0.72,
            marker={
                "colors": ["#EF4444", "#22C55E"]
            },
            textinfo="label+value",
        )
    )

    fig.update_layout(
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#F8FAFC"},
        margin=dict(l=20, r=20, t=30, b=20),
        annotations=[
            {
                "text": str(report.total_changes),
                "x": 0.5,
                "y": 0.5,
                "font_size": 32,
                "showarrow": False,
            }
        ],
    )

    return fig


def display_breaking_results(report):

    breaking = report.breaking_changes
    non_breaking = report.total_changes - breaking

    percentage = (
        round(breaking / report.total_changes * 100, 1)
        if report.total_changes
        else 0
    )

    st.divider()

    st.subheader("Breaking Change Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Changes",
        report.total_changes,
    )

    c2.metric(
        "Breaking Changes",
        breaking,
    )

    c3.metric(
        "Non-breaking Changes",
        non_breaking,
    )

    c4.metric(
        "Breaking Change Ratio",
        f"{percentage}%",
    )

    if breaking:
        st.error(
            f"{breaking} potentially breaking "
            "schema changes detected."
        )
    elif report.total_changes:
        st.success(
            "No breaking changes detected "
            "by the current analysis rules."
        )
    else:
        st.info("No schema changes detected.")

    if not report.assessments:
        return

    left, right = st.columns([1, 1])

    with left:

        st.subheader("Change Classification")

        st.plotly_chart(
            create_breaking_chart(report),
            width="stretch",
        )

    with right:

        st.subheader("Affected Database Objects")

        affected_objects = sorted({
            item.object_name
            for item in report.assessments
            if item.is_breaking
        })

        st.metric(
            "Objects With Breaking Changes",
            len(affected_objects),
        )

        if affected_objects:

            for name in affected_objects:
                st.warning(name)

        else:
            st.success(
                "No objects flagged as breaking."
            )

    rows = []

    for item in report.assessments:

        rows.append(
            {
                "Change": item.change_type,
                "Object": item.object_name,
                "Column": item.column_name or "-",
                "Classification": (
                    "Breaking"
                    if item.is_breaking
                    else "Non-breaking"
                ),
                "Reason": item.reason,
                "Recommendation": item.recommendation,
            }
        )

    df = pd.DataFrame(rows)

    st.divider()

    st.subheader("Change Detection Report")

    selected = st.radio(
        "Filter changes",
        [
            "All Changes",
            "Breaking Only",
            "Non-breaking Only",
        ],
        horizontal=True,
        key="breaking_filter",
    )

    filtered = df

    if selected == "Breaking Only":

        filtered = df[
            df["Classification"] == "Breaking"
        ]

    elif selected == "Non-breaking Only":

        filtered = df[
            df["Classification"] == "Non-breaking"
        ]

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True,
    )

    st.divider()

    st.subheader("Breaking Change Details")

    for item in report.assessments:

        if not item.is_breaking:
            continue

        target = item.object_name

        if item.column_name:
            target += f".{item.column_name}"

        with st.expander(
            f"⚠️ {target} | {item.change_type}"
        ):

            st.write(
                "**Affected object:**",
                item.object_name,
            )

            st.write(
                "**Affected column:**",
                item.column_name or "-",
            )

            st.write(
                "**Change type:**",
                item.change_type,
            )

            st.write(
                "**Why it may break:**",
                item.reason,
            )

            st.write(
                "**Suggested resolution:**",
                item.recommendation,
            )

    st.download_button(
        label="Download Breaking Change Report (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="schematrix_breaking_changes.csv",
        mime="text/csv",
        key="breaking_download",
    )

    st.caption(
        "Breaking changes are identified using static "
        "schema analysis rules. Application-level "
        "compatibility is not guaranteed."
    )


def render_breaking_change_page():

    st.title("Breaking Change Detection")

    st.caption(
        "Identify potentially destructive database "
        "schema changes before deployment."
    )

    dialect = st.selectbox(
        "SQL Dialect",
        ["postgres", "mysql", "sqlite", "tsql"],
        key="breaking_dialect",
    )

    method = st.radio(
        "Choose input method",
        [
            "Use Sample Schemas",
            "Upload SQL Files",
            "Enter SQL Manually",
        ],
        horizontal=True,
        key="breaking_input_method",
    )

    old_sql = ""
    new_sql = ""

    if method == "Use Sample Schemas":

        try:

            old_sql = (
                ROOT / "sample_data" / "sample_schema.sql"
            ).read_text(encoding="utf-8")

            new_sql = (
                ROOT / "sample_data" / "new_schema.sql"
            ).read_text(encoding="utf-8")

        except OSError as error:

            st.error(
                f"Unable to load sample schemas: {error}"
            )
            return

        st.success("Sample schemas loaded.")

        with st.expander("Preview SQL Schemas"):

            left, right = st.columns(2)

            with left:

                st.markdown("**Original Schema**")

                st.code(
                    old_sql,
                    language="sql",
                )

            with right:

                st.markdown("**Proposed Schema**")

                st.code(
                    new_sql,
                    language="sql",
                )

    elif method == "Upload SQL Files":

        left, right = st.columns(2)

        with left:

            old_file = st.file_uploader(
                "Original Schema",
                type=["sql"],
                key="breaking_old_file",
            )

        with right:

            new_file = st.file_uploader(
                "Proposed Schema",
                type=["sql"],
                key="breaking_new_file",
            )

        try:

            if old_file:
                old_sql = old_file.getvalue().decode(
                    "utf-8-sig"
                )

            if new_file:
                new_sql = new_file.getvalue().decode(
                    "utf-8-sig"
                )

        except UnicodeDecodeError:

            st.error(
                "Please upload UTF-8 encoded SQL files."
            )

            return

    else:

        left, right = st.columns(2)

        with left:

            old_sql = st.text_area(
                "Original SQL Schema",
                height=300,
                key="breaking_old_sql",
            )

        with right:

            new_sql = st.text_area(
                "Proposed SQL Schema",
                height=300,
                key="breaking_new_sql",
            )

    if st.button(
        "Detect Breaking Changes",
        type="primary",
        width="stretch",
        key="detect_breaking_button",
    ):

        st.session_state.pop(
            "breaking_report",
            None,
        )

        if not old_sql.strip() or not new_sql.strip():

            st.error("Please provide both SQL schemas.")

            return

        try:

            with st.spinner(
                "Detecting breaking schema changes..."
            ):

                parser = SQLSchemaParser(
                    dialect=dialect
                )

                old_schema = parser.parse(old_sql)

                new_schema = parser.parse(new_sql)

                comparison = SchemaComparator().compare(
                    old_schema,
                    new_schema,
                )

                report = BreakingChangeDetector().analyze(
                    comparison
                )

                st.session_state["breaking_report"] = (
                    old_sql,
                    new_sql,
                    dialect,
                    report,
                )

        except Exception as error:

            st.error(f"Analysis failed: {error}")

    saved = st.session_state.get("breaking_report")

    if saved and saved[:3] == (
        old_sql,
        new_sql,
        dialect,
    ):

        display_breaking_results(saved[3])