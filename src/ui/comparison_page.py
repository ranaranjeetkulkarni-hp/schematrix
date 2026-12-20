
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.schema_comparator import SchemaComparator


SAMPLE_DIR = (
    Path(__file__).resolve().parents[2]
    / "sample_data"
)


def render_comparison_page(dialect="postgres"):

    st.header("Migration Comparison")

    st.caption(
        "Compare database schemas and identify "
        "structural changes before migration."
    )

    method = st.radio(
        "Choose input method",
        [
            "Upload SQL Files",
            "Use Sample Migration",
            "Enter SQL Manually",
        ],
        horizontal=True,
        key="comparison_method",
    )

    old_sql = ""
    new_sql = ""

    # Input method 1: Upload files

    if method == "Upload SQL Files":

        left, right = st.columns(2)

        with left:

            old_file = st.file_uploader(
                "Upload Old Schema",
                type=["sql"],
                key="old_schema_upload",
            )

        with right:

            new_file = st.file_uploader(
                "Upload New Schema",
                type=["sql"],
                key="new_schema_upload",
            )

        try:

            if old_file is not None:
                old_sql = old_file.getvalue().decode(
                    "utf-8-sig"
                )

            if new_file is not None:
                new_sql = new_file.getvalue().decode(
                    "utf-8-sig"
                )

        except UnicodeDecodeError:

            st.error("Please upload UTF-8 encoded SQL files.")
            return

    # Input method 2: Sample migration

    elif method == "Use Sample Migration":

        old_sql = (
            SAMPLE_DIR / "sample_schema.sql"
        ).read_text(encoding="utf-8")

        new_sql = (
            SAMPLE_DIR / "new_schema.sql"
        ).read_text(encoding="utf-8")

        st.success("Sample migration loaded successfully.")

    # Input method 3: Manual SQL

    else:

        left, right = st.columns(2)

        with left:

            old_sql = st.text_area(
                "Old SQL Schema",
                height=250,
                key="old_sql_manual",
            )

        with right:

            new_sql = st.text_area(
                "New SQL Schema",
                height=250,
                key="new_sql_manual",
            )

    # SQL preview

    if old_sql and new_sql:

        with st.expander("Preview SQL Schemas"):

            left, right = st.columns(2)

            with left:
                st.subheader("Old Schema")
                st.code(old_sql, language="sql")

            with right:
                st.subheader("New Schema")
                st.code(new_sql, language="sql")

    # Comparison button

    if st.button(
        "Compare Schemas",
        type="primary",
        use_container_width=True,
    ):

        st.session_state.pop(
            "comparison_result", None
        )

        if not old_sql.strip() or not new_sql.strip():

            st.warning("Please provide both SQL schemas.")
            return

        try:

            parser = SQLSchemaParser(dialect=dialect)

            old_schema = parser.parse(old_sql)
            new_schema = parser.parse(new_sql)

            result = SchemaComparator().compare(
                old_schema,
                new_schema,
            )

            st.session_state["comparison_result"] = (
                result
            )

            st.session_state["comparison_inputs"] = (
                old_sql, new_sql, dialect
            )

        except Exception as error:

            st.error(f"Comparison failed: {error}")
            return

    # Display results only for matching inputs

    if (
        "comparison_result" in st.session_state
        and st.session_state.get("comparison_inputs")
        == (old_sql, new_sql, dialect)
    ):

        display_comparison_results(
            st.session_state["comparison_result"]
        )


def display_comparison_results(result):

    st.divider()
    st.subheader("Migration Analysis Results")

    if result.total_changes == 0:

        st.success("No structural changes detected.")
        return

    rows = []

    for change in result.changes:

        change_type = change.change_type.value

        if change_type.endswith("_ADDED"):
            category = "Added"

        elif change_type.endswith("_REMOVED"):
            category = "Removed"

        else:
            category = "Modified"

        rows.append({
            "Category": category,
            "Change Type": change_type,
            "Object": change.object_name,
            "Column": change.column_name or "-",
            "Old Value": change.old_value or "-",
            "New Value": change.new_value or "-",
            "Description": change.description,
        })

    df = pd.DataFrame(rows)

    added = int((df["Category"] == "Added").sum())
    removed = int((df["Category"] == "Removed").sum())
    modified = int((df["Category"] == "Modified").sum())

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Changes", result.total_changes)
    c2.metric("Added", added)
    c3.metric("Removed", removed)
    c4.metric("Modified", modified)

    # Interactive chart

    chart_data = pd.DataFrame({
        "Category": ["Added", "Removed", "Modified"],
        "Count": [added, removed, modified],
    })

    fig = px.pie(
        chart_data,
        names="Category",
        values="Count",
        hole=0.65,
        color="Category",
        color_discrete_map={
            "Added": "#22C55E",
            "Removed": "#EF4444",
            "Modified": "#F59E0B",
        },
        title="Migration Change Distribution",
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # Filterable change table

    st.subheader("Detailed Schema Changes")

    categories = st.multiselect(
        "Filter changes",
        ["Added", "Removed", "Modified"],
        default=["Added", "Removed", "Modified"],
    )

    filtered = df[
        df["Category"].isin(categories)
    ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    # Download report

    st.download_button(
        label="Download Migration Report (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="schematrix_migration_report.csv",
        mime="text/csv",
        use_container_width=True,
    )
