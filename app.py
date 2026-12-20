
import json
from pathlib import Path
from dataclasses import asdict

import pandas as pd
import streamlit as st

from src.ui.home_page import render_home_page

from src.ui.theme import (
    apply_theme,
    render_sidebar_brand,
)

from src.parser.sql_parser import SQLSchemaParser


# PAGE CONFIGURATION

st.set_page_config(
    page_title="SCHEMATRIX",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()
render_sidebar_brand()

render_home_page()


# CUSTOM STYLING

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0B1120;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stMetric"] {
        background-color: #172033;
        padding: 20px;
        border: 1px solid #334155;
        border-radius: 14px;
    }

    h1, h2, h3 {
        color: #F1F5F9;
    }

    .subtitle {
        color: #94A3B8;
        font-size: 17px;
        margin-bottom: 25px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# SIDEBAR

with st.sidebar:


    st.divider()

    st.subheader("Configuration")

    dialect = st.selectbox(
        "SQL Dialect",
        ["postgres"],
    )

    st.info(
        "Version 0.1 — SQL Schema Parser"
    )

    st.divider()

    st.caption("Modules")

    st.write("✅ SQL Schema Parser")
    st.write("⏳ Schema Comparison")
    st.write("⏳ Dependency Graph")
    st.write("⏳ Breaking-Change Detection")
    st.write("⏳ Blast-Radius Analysis")


# MAIN HEADER

st.title("SCHEMATRIX")

st.markdown(
    """
    <p class="subtitle">
    Schema Migration & Breaking-Change
    Blast-Radius Mapper
    </p>
    """,
    unsafe_allow_html=True,
)

st.divider()

st.header("SQL Schema Analyzer")

st.write(
    "Upload your SQL schema to extract tables, "
    "columns, data types, keys and views."
)


# INPUT SECTION

input_method = st.radio(
    "Choose input method",
    [
        "Upload SQL File",
        "Use Sample Database",
        "Enter SQL Manually",
    ],
    horizontal=True,
)

sql_text = ""


if input_method == "Upload SQL File":

    uploaded_file = st.file_uploader(
        "Upload your SQL schema",
        type=["sql"],
    )

    if uploaded_file is not None:

        try:
            sql_text = uploaded_file.getvalue().decode(
                "utf-8-sig"
            )

            st.success(
                f"Loaded: {uploaded_file.name}"
            )

        except UnicodeDecodeError:
            st.error("Please upload a UTF-8 SQL file.")


elif input_method == "Use Sample Database":

    sample_path = (
        Path(__file__).resolve().parent
        / "sample_data"
        / "sample_schema.sql"
    )

    sql_text = sample_path.read_text(
        encoding="utf-8"
    )

    st.success("Sample database loaded successfully.")


else:

    sql_text = st.text_area(
        "Enter SQL statements",
        height=250,
        placeholder="CREATE TABLE users (id INT PRIMARY KEY);",
    )


# SQL PREVIEW

if sql_text.strip():

    with st.expander("Preview SQL"):

        st.code(sql_text, language="sql")


# ANALYSIS BUTTON

if st.button(
    "Analyze Schema",
    type="primary",
    use_container_width=True,
):

    st.session_state.pop("schema", None)

    if not sql_text.strip():

        st.warning("Please provide a SQL schema first.")

    else:

        try:

            with st.spinner("Analyzing database schema..."):

                parser = SQLSchemaParser(
                    dialect=dialect
                )

                schema = parser.parse(sql_text)

                st.session_state["schema"] = schema

        except ValueError as error:

            st.error(str(error))


# DISPLAY ANALYSIS RESULTS

if "schema" in st.session_state:

    schema = st.session_state["schema"]

    st.divider()

    st.header("Analysis Results")

    if not schema.tables and not schema.views:
        st.warning("No supported table or view definitions found.")
    else:
        st.success("Schema analyzed successfully.")

    total_columns = sum(
        len(table.columns)
        for table in schema.tables.values()
    )

    total_foreign_keys = sum(
        len(table.foreign_keys)
        for table in schema.tables.values()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Tables", len(schema.tables))
    col2.metric("Columns", total_columns)
    col3.metric("Foreign Keys", total_foreign_keys)
    col4.metric("Views", len(schema.views))


    # RESULT TABS

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Tables",
            "Columns",
            "Primary Keys",
            "Foreign Keys",
            "Views",
        ]
    )


    with tab1:

        st.subheader("Database Tables")

        rows = []

        for table in schema.tables.values():

            rows.append({
                "Table": table.name,
                "Columns": len(table.columns),
                "Primary Keys": len(table.primary_keys),
                "Foreign Keys": len(table.foreign_keys),
            })

        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
        )


    with tab2:

        st.subheader("Column Information")

        rows = []

        for table in schema.tables.values():

            for column in table.columns:

                rows.append({
                    "Table": table.name,
                    "Column": column.name,
                    "Data Type": column.data_type,
                    "Nullable": column.nullable,
                    "Default": column.default,
                })

        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
        )


    with tab3:

        st.subheader("Primary Keys")

        rows = []

        for table in schema.tables.values():

            for key in table.primary_keys:

                rows.append({
                    "Table": table.name,
                    "Primary Key": key,
                })

        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
        )


    with tab4:

        st.subheader("Foreign Key Relationships")

        rows = []

        for table in schema.tables.values():

            for fk in table.foreign_keys:

                rows.append({
                    "Source Table": table.name,
                    "Source Columns": ", ".join(fk.columns),
                    "Referenced Table": fk.referenced_table,
                    "Referenced Columns": ", ".join(
                        fk.referenced_columns
                    ),
                })

        st.dataframe(
            pd.DataFrame(rows),
            width="stretch",
            hide_index=True,
        )


    with tab5:

        st.subheader("Database Views")

        if not schema.views:

            st.info("No views found.")

        for view in schema.views.values():

            with st.expander(view.name):

                st.code(
                    view.definition,
                    language="sql",
                )


    # EXPORT SECTION

    st.divider()

    st.subheader("Export Results")

    json_data = json.dumps(
        asdict(schema),
        indent=4,
    )

    st.download_button(
        label="Download Schema JSON",
        data=json_data,
        file_name="schematrix_schema.json",
        mime="application/json",
    )


# FOOTER

st.divider()

st.caption(
    "SCHEMATRIX | Database Schema Intelligence | v0.1"
)
