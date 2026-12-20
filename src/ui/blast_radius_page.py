from pathlib import Path

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.dependency_graph import DependencyGraph
from src.analysis.blast_radius import BlastRadiusAnalyzer


ROOT = Path(__file__).resolve().parents[2]

COLORS = {
    "SOURCE": "#EF4444",
    "DIRECT": "#F97316",
    "INDIRECT": "#EAB308",
    "UNAFFECTED": "#64748B",
}


def create_impact_graph(graph, result):

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.5,
        iterations=100,
    )

    impact_map = {
        item.object_name: item.impact_type.value
        for item in result.impacted_objects
    }

    impact_map[result.source_object] = "SOURCE"

    fig = go.Figure()

    edge_x = []
    edge_y = []

    for source, target in graph.edges():

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.2,
            arrowwidth=1.5,
            arrowcolor="#64748B",
            standoff=18,
            startstandoff=18,
        )

    fig.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                width=1,
                color="#475569",
            ),
            hoverinfo="none",
            showlegend=False,
        )
    )

    for category, color in COLORS.items():

        nodes = [
            node
            for node in graph.nodes()
            if impact_map.get(
                node, "UNAFFECTED"
            ) == category
        ]

        if not nodes:
            continue

        fig.add_trace(
            go.Scatter(
                x=[
                    positions[node][0]
                    for node in nodes
                ],
                y=[
                    positions[node][1]
                    for node in nodes
                ],
                mode="markers+text",
                text=nodes,
                textposition="top center",
                name=category,
                hovertemplate=(
                    "%{text}<br>"
                    + category
                    + "<extra></extra>"
                ),
                marker=dict(
                    size=36 if category == "SOURCE" else 28,
                    color=color,
                    line=dict(
                        width=2,
                        color="#CBD5E1",
                    ),
                ),
                textfont=dict(
                    size=13,
                    color="#F1F5F9",
                ),
            )
        )

    fig.update_layout(
        height=550,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F1F5F9"),
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis=dict(
            visible=False,
            showgrid=False,
        ),
        yaxis=dict(
            visible=False,
            showgrid=False,
        ),
        legend=dict(
            orientation="h",
            y=-0.05,
        ),
        hovermode="closest",
        dragmode="pan",
    )

    return fig


def create_blast_gauge(percentage):

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=percentage,
            number={"suffix": "%"},
            title={"text": "Blast Radius"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#F97316"},
                "steps": [
                    {
                        "range": [0, 25],
                        "color": "#14532D",
                    },
                    {
                        "range": [25, 50],
                        "color": "#854D0E",
                    },
                    {
                        "range": [50, 75],
                        "color": "#9A3412",
                    },
                    {
                        "range": [75, 100],
                        "color": "#991B1B",
                    },
                ],
            },
        )
    )

    fig.update_layout(
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F1F5F9"),
        margin=dict(l=30, r=30, t=65, b=20),
    )

    return fig


def display_impact_results(graph, result):

    st.divider()

    st.subheader("Blast-Radius Overview")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Blast Radius",
        f"{result.blast_radius_percentage}%",
    )

    c2.metric(
        "Affected Objects",
        result.total_affected,
    )

    c3.metric(
        "Direct Impact",
        len(result.direct_impacts),
    )

    c4.metric(
        "Indirect Impact",
        len(result.indirect_impacts),
    )

    c5.metric(
        "Maximum Depth",
        result.max_depth,
    )

    if result.total_affected == 0:
        st.success(
            "No dependent objects were found "
            "in the current graph."
        )
    else:
        st.warning(
            f"{result.total_affected} database objects "
            "could be affected by changes to "
            f"'{result.source_object}'."
        )

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Impact Network")

        st.plotly_chart(
            create_impact_graph(graph, result),
            width="stretch",
        )

    with right:

        st.subheader("Impact Percentage")

        st.plotly_chart(
            create_blast_gauge(
                result.blast_radius_percentage
            ),
            width="stretch",
        )

        st.markdown("### Selected Object")

        st.code(result.source_object)

        st.write(
            "Total graph objects:",
            result.total_database_objects,
        )

    st.divider()

    st.subheader("Affected Database Objects")

    rows = []

    for item in result.impacted_objects:

        rows.append({
            "Object": item.object_name,
            "Type": item.object_type,
            "Impact": item.impact_type.value,
            "Distance": item.distance,
            "Dependency Path": " -> ".join(
                item.dependency_path
            ),
        })

    if not rows:

        st.info(
            "No affected objects to display."
        )

        return

    df = pd.DataFrame(rows)

    selected = st.multiselect(
        "Filter impact type",
        ["DIRECT", "INDIRECT"],
        default=["DIRECT", "INDIRECT"],
    )

    filtered = df[
        df["Impact"].isin(selected)
    ]

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Dependency Paths")

    for item in result.impacted_objects:

        if item.impact_type.value not in selected:
            continue

        with st.expander(
            f"{item.impact_type.value} | "
            f"{item.object_name}"
        ):

            st.write(
                "Object type:",
                item.object_type,
            )

            st.write(
                "Dependency distance:",
                item.distance,
            )

            st.code(
                " -> ".join(item.dependency_path),
                language="text",
            )

    st.download_button(
        "Download Impact Report (CSV)",
        data=df.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="schematrix_blast_radius.csv",
        mime="text/csv",
        width="stretch",
    )

    st.caption(
        "Results represent potential object-level "
        "dependency impact, not guaranteed breakage. "
        "External dependency nodes, if present, "
        "are included in the graph percentage."
    )


def render_blast_radius_page():

    st.title("Blast-Radius Intelligence")

    st.caption(
        "Visualize how database schema changes "
        "could propagate across dependent objects."
    )

    dialect = st.selectbox(
        "SQL Dialect",
        ["postgres", "mysql", "sqlite", "tsql"],
    )

    method = st.radio(
        "Choose input method",
        [
            "Use Sample Database",
            "Upload SQL File",
            "Enter SQL Manually",
        ],
        horizontal=True,
    )

    sql_text = ""

    if method == "Use Sample Database":

        sql_text = (
            ROOT
            / "sample_data"
            / "sample_schema.sql"
        ).read_text(encoding="utf-8")

        st.success("Sample database loaded.")

        with st.expander("Preview SQL Schema"):

            st.code(
                sql_text,
                language="sql",
            )

    elif method == "Upload SQL File":

        uploaded = st.file_uploader(
            "Upload SQL Schema",
            type=["sql"],
            key="blast_radius_upload",
        )

        if uploaded:

            try:

                sql_text = uploaded.getvalue().decode(
                    "utf-8-sig"
                )

            except UnicodeDecodeError:

                st.error(
                    "Please upload a UTF-8 SQL file."
                )

                return

    else:

        sql_text = st.text_area(
            "Enter SQL Schema",
            height=300,
        )

    if not sql_text.strip():

        st.info(
            "Provide a SQL schema to continue."
        )

        return

    try:

        parser = SQLSchemaParser(
            dialect=dialect
        )

        schema = parser.parse(sql_text)

        dependency_engine = DependencyGraph()

        graph = dependency_engine.build(schema)

    except Exception as error:

        st.error(
            f"Unable to process schema: {error}"
        )

        return

    if graph.number_of_nodes() == 0:

        st.warning(
            "No database objects found."
        )

        return

    st.divider()

    st.subheader("Configure Impact Analysis")

    source = st.selectbox(
        "Select the database object to analyze",
        sorted(graph.nodes()),
    )

    if st.button(
        "Analyze Blast Radius",
        type="primary",
        width="stretch",
    ):

        analyzer = BlastRadiusAnalyzer(graph)

        result = analyzer.analyze(source)

        st.session_state["blast_radius_result"] = (
            sql_text,
            dialect,
            source,
            result,
        )

    saved = st.session_state.get(
        "blast_radius_result"
    )

    if saved and saved[:3] == (
        sql_text,
        dialect,
        source,
    ):

        display_impact_results(
            graph,
            saved[3],
        )