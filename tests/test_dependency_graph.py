
from pathlib import Path

import pytest

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.dependency_graph import DependencyGraph


@pytest.fixture
def dependency_engine():
    path = (
        Path(__file__).resolve().parents[1]
        / "sample_data"
        / "sample_schema.sql"
    )

    sql = path.read_text(encoding="utf-8")
    schema = SQLSchemaParser().parse(sql)

    engine = DependencyGraph()
    engine.build(schema)

    return engine


def test_total_nodes(dependency_engine):
    assert dependency_engine.graph.number_of_nodes() == 4


def test_total_edges(dependency_engine):
    assert dependency_engine.graph.number_of_edges() == 3


def test_table_nodes(dependency_engine):
    graph = dependency_engine.graph

    assert graph.nodes["departments"]["object_type"] == "TABLE"
    assert graph.nodes["employees"]["object_type"] == "TABLE"
    assert graph.nodes["projects"]["object_type"] == "TABLE"


def test_view_nodes(dependency_engine):
    graph = dependency_engine.graph

    assert (
        graph.nodes["employee_directory"]["object_type"]
        == "VIEW"
    )


def test_foreign_key_dependency(dependency_engine):
    graph = dependency_engine.graph

    assert graph.has_edge("departments", "employees")
    assert graph.has_edge("employees", "projects")


def test_view_dependency(dependency_engine):
    assert dependency_engine.graph.has_edge(
        "employees",
        "employee_directory",
    )


def test_direct_dependents(dependency_engine):
    assert dependency_engine.get_direct_dependents(
        "departments"
    ) == ["employees"]


def test_all_dependents(dependency_engine):
    assert dependency_engine.get_all_dependents(
        "departments"
    ) == [
        "employee_directory",
        "employees",
        "projects",
    ]


def test_dependencies(dependency_engine):
    assert dependency_engine.get_dependencies(
        "employees"
    ) == ["departments"]


def test_no_cycles(dependency_engine):
    assert dependency_engine.get_cycles() == []


def test_unknown_object(dependency_engine):
    assert dependency_engine.get_all_dependents(
        "unknown_table"
    ) == []



def test_empty_schema():
    from src.models.schema_models import DatabaseSchema

    schema = DatabaseSchema()

    engine = DependencyGraph()
    engine.build(schema)

    assert engine.graph.number_of_nodes() == 0
    assert engine.graph.number_of_edges() == 0
  


def test_statistics(dependency_engine):
    stats = dependency_engine.get_statistics()

    assert stats["tables"] == 3
    assert stats["views"] == 1
    assert stats["total_edges"] == 3
    assert stats["has_cycles"] is False


def test_circular_dependencies():
    sql = """
    CREATE TABLE table_a (
        id INT PRIMARY KEY,
        b_id INT REFERENCES table_b(id)
    );

    CREATE TABLE table_b (
        id INT PRIMARY KEY,
        a_id INT REFERENCES table_a(id)
    );
    """

    schema = SQLSchemaParser().parse(sql)

    engine = DependencyGraph()
    engine.build(schema)

    assert engine.get_statistics()["has_cycles"] is True
    assert len(engine.get_cycles()) == 1


def test_external_dependency():
    sql = """
    CREATE TABLE orders (
        id INT PRIMARY KEY,
        customer_id INT REFERENCES customers(id)
    );
    """

    schema = SQLSchemaParser().parse(sql)

    engine = DependencyGraph()
    engine.build(schema)

    assert (
        engine.graph.nodes["customers"]["object_type"]
        == "EXTERNAL"
    )

    assert engine.graph.has_edge("customers", "orders")
