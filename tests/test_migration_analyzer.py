import json
from pathlib import Path

import pytest

from src.analysis.migration_analyzer import MigrationAnalyzer


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_schemas():

    old_sql = (
        ROOT / "sample_data" / "sample_schema.sql"
    ).read_text(encoding="utf-8")

    new_sql = (
        ROOT / "sample_data" / "new_schema.sql"
    ).read_text(encoding="utf-8")

    return old_sql, new_sql


@pytest.fixture
def migration_report(sample_schemas):

    old_sql, new_sql = sample_schemas

    return MigrationAnalyzer().analyze(
        old_sql,
        new_sql,
    )


def test_migration_analysis(migration_report):

    assert migration_report is not None


def test_total_changes(migration_report):

    assert migration_report.total_changes == 6


def test_changed_objects(migration_report):

    assert set(
        migration_report.changed_objects
    ) == {
        "attendance",
        "employees",
        "employee_directory",
    }


def test_affected_objects(migration_report):

    assert set(
        migration_report.affected_objects
    ) == {
        "projects",
        "employee_directory",
    }


def test_total_affected(migration_report):

    assert migration_report.total_affected == 2


def test_risk_score_range(migration_report):

    assert 0 <= migration_report.risk_score <= 100


def test_risk_level(migration_report):

    assert migration_report.risk_level in {
        "SAFE",
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL",
    }


def test_breaking_changes(migration_report):

    assert migration_report.risk_report.breaking_changes > 0


def test_impact_reports(migration_report):

    assert "employees" in migration_report.impact_reports


def test_employee_impact(migration_report):

    impact = migration_report.impact_reports[
        "employees"
    ]

    assert impact.total_affected == 2


def test_employee_blast_radius(migration_report):

    impact = migration_report.impact_reports[
        "employees"
    ]

    assert impact.blast_radius_percentage == 50.0


def test_new_table_not_in_old_graph(migration_report):

    assert "attendance" not in (
        migration_report.impact_reports
    )


def test_no_duplicate_affected_objects(migration_report):

    objects = migration_report.affected_objects

    assert len(objects) == len(set(objects))


def test_report_dictionary(migration_report):

    data = migration_report.to_dict()

    assert isinstance(data, dict)

    assert data["total_changes"] == 6
    assert data["total_affected"] == 2

    assert "risk_score" in data
    assert "risk_level" in data
    assert "impact_reports" in data


def test_json_serialization(migration_report):

    data = migration_report.to_dict()

    json_text = json.dumps(
        data,
        indent=2,
    )

    restored = json.loads(json_text)

    assert restored["total_changes"] == 6


def test_identical_schemas(sample_schemas):

    old_sql, _ = sample_schemas

    report = MigrationAnalyzer().analyze(
        old_sql,
        old_sql,
    )

    assert report.total_changes == 0
    assert report.total_affected == 0
    assert report.risk_score == 0
    assert report.changed_objects == []


def test_added_table():

    old_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY
    );
    """

    new_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY
    );

    CREATE TABLE products (
        id INT PRIMARY KEY
    );
    """

    report = MigrationAnalyzer().analyze(
        old_sql,
        new_sql,
    )

    assert report.total_changes == 1
    assert report.total_affected == 0
    assert "products" in report.changed_objects


def test_removed_table():

    old_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY
    );

    CREATE TABLE products (
        id INT PRIMARY KEY
    );
    """

    new_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY
    );
    """

    report = MigrationAnalyzer().analyze(
        old_sql,
        new_sql,
    )

    assert report.total_changes == 1
    assert "products" in report.changed_objects
    assert report.risk_report.breaking_changes >= 1


def test_foreign_key_dependency_impact():

    old_sql = """
    CREATE TABLE departments (
        id INT PRIMARY KEY
    );

    CREATE TABLE employees (
        id INT PRIMARY KEY,
        department_id INT,
        FOREIGN KEY (department_id)
            REFERENCES departments(id)
    );
    """

    new_sql = """
    CREATE TABLE departments (
        id INT PRIMARY KEY,
        name VARCHAR(100)
    );

    CREATE TABLE employees (
        id INT PRIMARY KEY,
        department_id INT,
        FOREIGN KEY (department_id)
            REFERENCES departments(id)
    );
    """

    report = MigrationAnalyzer().analyze(
        old_sql,
        new_sql,
    )

    assert "departments" in report.changed_objects
    assert "employees" in report.affected_objects


def test_empty_old_schema():

    with pytest.raises(ValueError):

        MigrationAnalyzer().analyze(
            "",
            "CREATE TABLE users (id INT);",
        )


def test_empty_new_schema():

    with pytest.raises(ValueError):

        MigrationAnalyzer().analyze(
            "CREATE TABLE users (id INT);",
            "",
        )


def test_mysql_dialect():

    old_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY
    );
    """

    new_sql = """
    CREATE TABLE users (
        id INT PRIMARY KEY,
        name VARCHAR(100)
    );
    """

    report = MigrationAnalyzer(
        dialect="mysql"
    ).analyze(
        old_sql,
        new_sql,
    )

    assert report.total_changes == 1