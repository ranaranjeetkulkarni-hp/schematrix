
from pathlib import Path

import pytest

from src.parser.sql_parser import SQLSchemaParser


SAMPLE_FILE = (
    Path(__file__).resolve().parents[1]
    / "sample_data"
    / "sample_schema.sql"
)


@pytest.fixture
def schema():
    sql = SAMPLE_FILE.read_text(encoding="utf-8")
    return SQLSchemaParser().parse(sql)


def test_table_extraction(schema):
    assert set(schema.tables) == {
        "departments",
        "employees",
        "projects",
    }


def test_column_extraction(schema):
    columns = schema.tables["employees"].columns

    assert [column.name for column in columns] == [
        "employee_id",
        "employee_name",
        "email",
        "salary",
        "department_id",
    ]


def test_data_types(schema):
    columns = {
        column.name: column.data_type
        for column in schema.tables["employees"].columns
    }

    assert columns["employee_id"] == "INT"
    assert columns["salary"] == "DECIMAL(10, 2)" or (
        columns["salary"] == "DECIMAL(10,2)"
    )


def test_primary_keys(schema):
    assert schema.tables["employees"].primary_keys == [
        "employee_id"
    ]


def test_foreign_keys(schema):
    foreign_keys = schema.tables["employees"].foreign_keys

    assert len(foreign_keys) == 1

    fk = foreign_keys[0]

    assert fk.columns == ["department_id"]
    assert fk.referenced_table == "departments"
    assert fk.referenced_columns == ["department_id"]


def test_inline_foreign_keys(schema):
    foreign_keys = schema.tables["projects"].foreign_keys

    assert len(foreign_keys) == 1
    assert foreign_keys[0].columns == ["employee_id"]
    assert foreign_keys[0].referenced_table == "employees"
    assert foreign_keys[0].referenced_columns == ["employee_id"]


def test_view_extraction(schema):
    assert "employee_directory" in schema.views

    view = schema.views["employee_directory"]

    assert "FROM employees" in view.definition


def test_composite_primary_key():
    sql = """
    CREATE TABLE enrollment (
        student_id INT,
        course_id INT,
        PRIMARY KEY (student_id, course_id)
    );
    """

    result = SQLSchemaParser().parse(sql)

    assert result.tables["enrollment"].primary_keys == [
        "student_id",
        "course_id",
    ]


def test_empty_sql():
    with pytest.raises(ValueError):
        SQLSchemaParser().parse("")


def test_invalid_sql():
    with pytest.raises(ValueError):
        SQLSchemaParser().parse("CREATE TABLE ;")
