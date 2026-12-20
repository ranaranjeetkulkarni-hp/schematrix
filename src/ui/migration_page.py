import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.analysis.migration_analyzer import MigrationAnalyzer
from src.ui.risk_page import (
    create_risk_gauge,
    create_severity_chart,
)


ROOT = Path(__file__).resolve().parents[2]


def display_migration_results(report):

    risk = report.risk_report

    st.divider()
    st.subheader("Migration Intelligence Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Changes",
        report.total_changes,
    )

    c2.metric(
        "Breaking Changes",
        risk.breaking_changes,
    )

    c3.metric(
        "Affected Objects",
        report.total_affected,
    )

    c4.metric(
        "Risk Score",
        f"{report.risk_score}/100",
    )

    if report.risk_level == "CRITICAL":
        st.error(
            "Critical migration risks detected."
        )

    elif report.risk_level == "HIGH":
        st.warning(
            "High-risk migration. Review before deployment."
        )

    elif report.risk_level == "MEDIUM":
        st.warning(
            "Migration requires further review."
        )

    else:
        st.success(
            "No high-risk changes detected by current rules."
        )

    left, right = st.columns(2)

    with left:

        st.plotly_chart(
            create_risk_gauge(
                report.risk_score,
                report.risk_level,
            ),
            width="stretch",
        )

    with right:

        if risk.total_changes:

            st.plotly_chart(
                create_severity_chart(
                    risk.get_summary()
                ),
                width="stretch",
            )

        else:
            st.info("No schema changes detected.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Schema Changes",
        "Risk Assessment",
        "Blast Radius",
        "Export Report",
    ])

    with tab1:

        st.subheader("Detected Schema Changes")

        rows = [
            {
                "Change": change.change_type.value,
                "Object": change.object_name,
                "Column": change.column_name or "-",
            }
            for change in report.comparison.changes
        ]

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                width="stretch",
                hide_index=True,
            )

        else:
            st.info("Both schemas are identical.")

    with tab2:

        st.subheader("Breaking-Change Assessment")

        for item in risk.assessments:

            target = item.object_name

            if item.column_name:
                target += f".{item.column_name}"

            with st.expander(
                f"{item.risk_level.value} | "
                f"{target} | "
                f"{item.risk_score}/100"
            ):

                st.write(
                    "**Change:**",
                    item.change_type,
                )

                st.write(
                    "**Potentially breaking:**",
                    "Yes" if item.is_breaking else "No",
                )

                st.write(
                    "**Reason:**",
                    item.reason,
                )

                st.write(
                    "**Recommendation:**",
                    item.recommendation,
                )

        if not risk.assessments:
            st.info("No risk assessments required.")

    with tab3:

        st.subheader("Automatic Blast-Radius Analysis")

        st.write(
            "**Changed objects:**",
            ", ".join(report.changed_objects) or "None",
        )

        st.write(
            "**Potentially affected objects:**",
            ", ".join(report.affected_objects) or "None",
        )

        for name, impact in report.impact_reports.items():

            with st.expander(
                f"{name} | "
                f"{impact.total_affected} affected | "
                f"{impact.blast_radius_percentage}%"
            ):

                a, b, c = st.columns(3)

                a.metric(
                    "Direct Impact",
                    len(impact.direct_impacts),
                )

                b.metric(
                    "Indirect Impact",
                    len(impact.indirect_impacts),
                )

                c.metric(
                    "Maximum Depth",
                    impact.max_depth,
                )

                impact_rows = [
                    {
                        "Object": item.object_name,
                        "Type": item.object_type,
                        "Impact": item.impact_type.value,
                        "Distance": item.distance,
                        "Dependency Path": " -> ".join(
                            item.dependency_path
                        ),
                    }
                    for item in impact.impacted_objects
                ]

                if impact_rows:

                    st.dataframe(
                        pd.DataFrame(impact_rows),
                        width="stretch",
                        hide_index=True,
                    )

                else:
                    st.info("No dependent objects found.")

        if not report.impact_reports:
            st.info("No existing changed objects to analyze.")

    with tab4:

        st.subheader("Export Migration Intelligence")

        report_data = report.to_dict()

        report_data["risk_assessments"] = [
            {
                "change": item.change_type,
                "object": item.object_name,
                "column": item.column_name,
                "severity": item.risk_level.value,
                "score": item.risk_score,
                "breaking": item.is_breaking,
                "reason": item.reason,
                "recommendation": item.recommendation,
            }
            for item in risk.assessments
        ]

        report_data["dependency_paths"] = [
            {
                "source": source,
                "object": item.object_name,
                "impact": item.impact_type.value,
                "distance": item.distance,
                "path": item.dependency_path,
            }
            for source, impact in report.impact_reports.items()
            for item in impact.impacted_objects
        ]

        st.download_button(
            "Download Complete Report (JSON)",
            data=json.dumps(
                report_data,
                indent=4,
            ).encode("utf-8"),
            file_name="schematrix_migration_report.json",
            mime="application/json",
            width="stretch",
        )

        if report_data["risk_assessments"]:

            df = pd.DataFrame(
                report_data["risk_assessments"]
            )

            st.download_button(
                "Download Risk Assessment (CSV)",
                data=df.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="schematrix_risk_assessment.csv",
                mime="text/csv",
                width="stretch",
            )

        with st.expander("Preview Complete Report"):

            st.json(report_data)

    st.caption(
        "SCHEMATRIX performs static, object-level "
        "dependency analysis. Risk scores and impact "
        "predictions do not guarantee migration safety."
    )


def render_migration_page():

    st.title("Migration Command Center")

    st.caption(
        "Compare schemas, detect breaking changes, "
        "predict dependency impact and generate reports."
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

        st.success("Sample schemas loaded successfully.")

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
                "Upload Original Schema",
                type=["sql"],
                key="migration_old",
            )

        with right:

            new_file = st.file_uploader(
                "Upload Proposed Schema",
                type=["sql"],
                key="migration_new",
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
            )

        with right:

            new_sql = st.text_area(
                "Proposed SQL Schema",
                height=300,
            )

    if st.button(
        "Run Complete Migration Analysis",
        type="primary",
        width="stretch",
    ):

        st.session_state.pop(
            "migration_report",
            None,
        )

        if not old_sql.strip() or not new_sql.strip():

            st.error("Please provide both SQL schemas.")

            return

        try:

            with st.spinner(
                "Analyzing migration and dependencies..."
            ):

                analyzer = MigrationAnalyzer(
                    dialect=dialect
                )

                report = analyzer.analyze(
                    old_sql,
                    new_sql,
                )

                st.session_state["migration_report"] = (
                    old_sql,
                    new_sql,
                    dialect,
                    report,
                )

        except Exception as error:

            st.error(
                f"Migration analysis failed: {error}"
            )

    saved = st.session_state.get(
        "migration_report"
    )

    if saved and saved[:3] == (
        old_sql,
        new_sql,
        dialect,
    ):

        display_migration_results(saved[3])