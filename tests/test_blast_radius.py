from pathlib import Path

import networkx as nx
import pytest

from src.models.impact_models import ImpactType
from src.analysis.blast_radius import BlastRadiusAnalyzer
from src.analysis.dependency_graph import DependencyGraph
from src.parser.sql_parser import SQLSchemaParser


@pytest.fixture
def sample_graph():
    graph = nx.DiGraph()

    graph.add_node("departments", type="table")
    graph.add_node("employees", type="table")
    graph.add_node("projects", type="table")
    graph.add_node("employee_directory", type="view")

    graph.add_edges_from([
        ("departments", "employees"),
        ("employees", "projects"),
        ("employees", "employee_directory"),
    ])

    return graph


def test_direct_impact(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    assert len(result.direct_impacts) == 1
    assert result.direct_impacts[0].object_name == "employees"


def test_indirect_impact(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    names = {
        item.object_name
        for item in result.indirect_impacts
    }

    assert names == {"projects", "employee_directory"}


def test_total_affected(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    assert result.total_affected == 3


def test_blast_radius_percentage(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    assert result.blast_radius_percentage == 75.0


def test_max_depth(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    assert result.max_depth == 2


def test_dependency_path(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    project = next(
        item
        for item in result.impacted_objects
        if item.object_name == "projects"
    )

    assert project.dependency_path == [
        "departments",
        "employees",
        "projects",
    ]


def test_impact_type(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    impacts = {
        item.object_name: item.impact_type
        for item in result.impacted_objects
    }

    assert impacts["employees"] == ImpactType.DIRECT
    assert impacts["projects"] == ImpactType.INDIRECT


def test_no_dependents(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "projects"
    )

    assert result.total_affected == 0
    assert result.blast_radius_percentage == 0.0
    assert result.max_depth == 0


def test_unknown_object(sample_graph):
    analyzer = BlastRadiusAnalyzer(sample_graph)

    with pytest.raises(ValueError):
        analyzer.analyze("unknown_table")


def test_empty_graph():
    analyzer = BlastRadiusAnalyzer(nx.DiGraph())

    with pytest.raises(ValueError):
        analyzer.analyze("employees")


def test_circular_dependency():
    graph = nx.DiGraph()

    graph.add_edges_from([
        ("a", "b"),
        ("b", "c"),
        ("c", "a"),
    ])

    result = BlastRadiusAnalyzer(graph).analyze("a")

    assert result.total_affected == 2
    assert result.max_depth == 2

    assert "a" not in {
        item.object_name
        for item in result.impacted_objects
    }


def test_multiple_sources(sample_graph):
    analyzer = BlastRadiusAnalyzer(sample_graph)

    results = analyzer.analyze_multiple([
        "departments",
        "employees",
    ])

    assert len(results) == 2


def test_duplicate_sources(sample_graph):
    analyzer = BlastRadiusAnalyzer(sample_graph)

    results = analyzer.analyze_multiple([
        "departments",
        "departments",
    ])

    assert len(results) == 1


def test_unique_affected_objects(sample_graph):
    analyzer = BlastRadiusAnalyzer(sample_graph)

    affected = analyzer.get_affected_objects([
        "departments",
        "employees",
    ])

    assert set(affected) == {
        "employees",
        "projects",
        "employee_directory",
    }


def test_object_type(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "employees"
    )

    types = {
        item.object_name: item.object_type
        for item in result.impacted_objects
    }

    assert types["projects"] == "table"
    assert types["employee_directory"] == "view"


def test_shortest_dependency_path():
    graph = nx.DiGraph()

    graph.add_edges_from([
        ("a", "b"),
        ("b", "c"),
        ("a", "c"),
    ])

    result = BlastRadiusAnalyzer(graph).analyze("a")

    target = next(
        item
        for item in result.impacted_objects
        if item.object_name == "c"
    )

    assert target.distance == 1
    assert target.impact_type == ImpactType.DIRECT
    assert target.dependency_path == ["a", "c"]


def test_disconnected_objects(sample_graph):
    sample_graph.add_node("independent_table")

    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    assert result.total_affected == 3
    assert result.total_database_objects == 5
    assert result.blast_radius_percentage == 60.0


def test_summary(sample_graph):
    result = BlastRadiusAnalyzer(sample_graph).analyze(
        "departments"
    )

    summary = result.get_summary()

    assert summary["source_object"] == "departments"
    assert summary["direct_impacts"] == 1
    assert summary["indirect_impacts"] == 2
    assert summary["total_affected"] == 3
    assert summary["blast_radius_percentage"] == 75.0
    assert summary["max_depth"] == 2


def test_real_schema_integration():
    root = Path(__file__).resolve().parents[1]

    sql = (
        root / "sample_data" / "sample_schema.sql"
    ).read_text(encoding="utf-8")

    schema = SQLSchemaParser().parse(sql)

    dependency_engine = DependencyGraph()
    graph = dependency_engine.build(schema)

    result = BlastRadiusAnalyzer(graph).analyze(
        "departments"
    )

    assert result.total_affected == 3
    assert len(result.direct_impacts) == 1
    assert len(result.indirect_impacts) == 2
    assert result.blast_radius_percentage == 75.0