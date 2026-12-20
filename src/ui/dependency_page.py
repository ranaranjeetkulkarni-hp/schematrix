
from pathlib import Path

import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import pandas as pd

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.dependency_graph import DependencyGraph


SAMPLE_PATH = (
    Path(__file__).resolve().parents[2]
    / "sample_data"
    / "sample_schema.sql"
)


def create_graph_figure(graph, selected, affected):
    """Create an interactive Plotly dependency graph."""

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.5,
        iterations=100
    )

    edge_x = []
    edge_y = []
    arrows = []

    for source, target in graph.edges():
        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

        arrows.append(
            dict(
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
                arrowsize=1.5,
                arrowwidth=1.5,
                arrowcolor="#64748B",
                standoff=22
            )
        )

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(
            width=1.5,
            color="#475569"
        ),
        hoverinfo="none"
    )

    node_x = []
    node_y = []
    node_labels = []
    node_colors = []
    hover_text = []

    for node in graph.nodes():
        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)
        node_labels.append(node)

        if node == selected:
            color = "#6366F1"
        elif node in affected:
            color = "#F59E0B"
        else:
            color = "#334155"

        node_colors.append(color)

        hover_text.append(
            f"<b>{node}</b><br>"
            f"Dependencies: {graph.in_degree(node)}<br>"
            f"Dependents: {graph.out_degree(node)}"
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_labels,
        textposition="top center",
        textfont=dict(
            size=13,
            color="#F1F5F9"
        ),
        hovertext=hover_text,
        hoverinfo="text",
        marker=dict(
            size=42,
            color=node_colors,
            line=dict(
                width=2,
                color="#94A3B8"
            )
        )
    )

    fig = go.Figure(
        data=[edge_trace, node_trace]
    )

    fig.update_layout(
        height=600,
        showlegend=False,
        hovermode="closest",
        dragmode="pan",
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        font=dict(color="#F1F5F9"),
        margin=dict(l=30, r=30, t=40, b=30),
        annotations=arrows,
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False
        )
    )

    return fig


def render_dependency_page():
    """Render the dependency analysis dashboard."""

    st.title("Dependency Graph")

    st.caption(
        "Visualize database relationships and "
        "identify downstream dependencies."
    )

    st.divider()

    dialect = st.selectbox(
        "SQL Dialect",
        ["postgres", "mysql", "sqlite", "tsql"]
    )

    input_method = st.radio(
        "Choose schema input",
        [
            "Use Sample Database",
            "Upload SQL File",
            "Enter SQL Manually"
        ],
        horizontal=True
    )

    sql_text = ""

    if input_method == "Use Sample Database":
        sql_text = SAMPLE_PATH.read_text(
            encoding="utf-8"
        )

        with st.expander("View Sample SQL"):
            st.code(sql_text, language="sql")

    elif input_method == "Upload SQL File":
        uploaded_file = st.file_uploader(
            "Upload SQL schema",
            type=["sql"]
        )

        if uploaded_file is not None:
            try:
                sql_text = uploaded_file.getvalue().decode(
                    "utf-8-sig"
                )
            except UnicodeDecodeError:
                st.error("Please upload a UTF-8 SQL file.")
                return

    else:
        sql_text = st.text_area(
            "Enter your SQL schema",
            height=250
        )

    if st.button(
        "Generate Dependency Graph",
        type="primary",
        use_container_width=True
    ):
        if not sql_text.strip():
            st.warning("Please provide a SQL schema.")
            return

        try:
            parser = SQLSchemaParser(dialect=dialect)
            schema = parser.parse(sql_text)

            engine = DependencyGraph()
            engine.build(schema)

            st.session_state["dependency_engine"] = engine
            st.session_state["dependency_schema"] = schema

        except Exception as error:
            st.session_state.pop("dependency_engine", None)
            st.session_state.pop("dependency_schema", None)
            st.error(f"Analysis failed: {error}")
            return

    if "dependency_engine" not in st.session_state:
        return

    engine = st.session_state["dependency_engine"]
    schema = st.session_state["dependency_schema"]

    graph = engine.graph

    if graph.number_of_nodes() == 0:
        st.warning("No database objects were found.")
        return

    st.divider()
    st.subheader("Database Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Tables", len(schema.tables))
    c2.metric("Views", len(schema.views))
    c3.metric("Objects", graph.number_of_nodes())
    c4.metric("Relationships", graph.number_of_edges())

    if not nx.is_directed_acyclic_graph(graph):
        st.warning("Circular dependencies detected.")

    st.subheader("Interactive Dependency Map")

    selected = st.selectbox(
        "Select a database object",
        sorted(graph.nodes())
    )

    direct = set(graph.successors(selected))
    affected = nx.descendants(graph, selected)
    indirect = affected - direct

    figure = create_graph_figure(
        graph,
        selected,
        affected
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displaylogo": False
        }
    )

    st.caption(
        "Purple: Selected object | "
        "Orange: Potentially affected | "
        "Grey: Other objects"
    )

    st.divider()
    st.subheader("Dependency Impact Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric("Direct Impact", len(direct))
    c2.metric("Indirect Impact", len(indirect))
    c3.metric("Total Impact", len(affected))

    if affected:
        rows = []

        for node in sorted(affected):
            rows.append({
                "Database Object": node,
                "Object Type": (
                    "View" if node in schema.views
                    else "Table" if node in schema.tables
                    else "External"
                ),
                "Impact": (
                    "Direct" if node in direct
                    else "Indirect"
                ),
                "Distance": nx.shortest_path_length(
                    graph,
                    selected,
                    node
                )
            })

        impact_df = pd.DataFrame(rows)

        st.dataframe(
            impact_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Impact Report",
            data=impact_df.to_csv(index=False),
            file_name="dependency_impact.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "This object has no downstream dependencies."
        )

    st.caption(
        "Impact represents potential object-level "
        "dependencies, not confirmed migration failures."
    )
