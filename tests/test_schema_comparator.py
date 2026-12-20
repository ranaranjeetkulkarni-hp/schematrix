
from pathlib import Path

import pytest

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.schema_comparator import SchemaComparator
from src.models.change_models import ChangeType


def compare(old_sql, new_sql):

    parser = SQLSchemaParser()

    old_schema = parser.parse(old_sql)
    new_schema = parser.parse(new_sql)

    return SchemaComparator().compare(
        old_schema,
        new_schema,
    )


def test_identical_schemas():

    sql = "CREATE TABLE users (id INT PRIMARY KEY);"

    result = compare(sql, sql)

    assert result.total_changes == 0


def test_table_added():

    old = "CREATE TABLE users (id INT);"

    new = """
    CREATE TABLE users (id INT);
    CREATE TABLE orders (id INT);
    """

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.TABLE_ADDED
    assert result.changes[0].object_name == "orders"


def test_table_removed():

    old = """
    CREATE TABLE users (id INT);
    CREATE TABLE orders (id INT);
    """

    new = "CREATE TABLE users (id INT);"

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.TABLE_REMOVED
    assert result.changes[0].object_name == "orders"


def test_column_added():

    old = "CREATE TABLE users (id INT);"

    new = """
    CREATE TABLE users (
        id INT,
        email VARCHAR(100)
    );
    """

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.COLUMN_ADDED
    assert result.changes[0].column_name == "email"


def test_column_removed():

    old = """
    CREATE TABLE users (
        id INT,
        email VARCHAR(100)
    );
    """

    new = "CREATE TABLE users (id INT);"

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.COLUMN_REMOVED
    assert result.changes[0].column_name == "email"


def test_data_type_changed():

    old = "CREATE TABLE users (id INT);"

    new = "CREATE TABLE users (id BIGINT);"

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.DATA_TYPE_CHANGED


def test_nullability_changed():

    old = "CREATE TABLE users (email VARCHAR(100));"

    new = """
    CREATE TABLE users (
        email VARCHAR(100) NOT NULL
    );
    """

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.NULLABILITY_CHANGED


def test_default_changed():

    old = "CREATE TABLE users (score INT DEFAULT 0);"

    new = "CREATE TABLE users (score INT DEFAULT 10);"

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.DEFAULT_CHANGED


def test_primary_key_changed():

    old = """
    CREATE TABLE users (
        id INT,
        code INT,
        PRIMARY KEY (id)
    );
    """

    new = """
    CREATE TABLE users (
        id INT,
        code INT,
        PRIMARY KEY (code)
    );
    """

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.PRIMARY_KEY_CHANGED


@pytest.mark.parametrize(
    "reverse, expected_type",
    [
        (False, ChangeType.FOREIGN_KEY_ADDED),
        (True, ChangeType.FOREIGN_KEY_REMOVED),
    ],
)
def test_foreign_key_changes(reverse, expected_type):

    old = """
    CREATE TABLE users (id INT PRIMARY KEY);
    CREATE TABLE orders (user_id INT);
    """

    new = """
    CREATE TABLE users (id INT PRIMARY KEY);
    CREATE TABLE orders (
        user_id INT REFERENCES users(id)
    );
    """

    if reverse:
        old, new = new, old

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == expected_type


def test_view_modified():

    old = """
    CREATE TABLE users (id INT, name VARCHAR(100));
    CREATE VIEW user_view AS SELECT id FROM users;
    """

    new = """
    CREATE TABLE users (id INT, name VARCHAR(100));
    CREATE VIEW user_view AS SELECT id, name FROM users;
    """

    result = compare(old, new)

    assert result.total_changes == 1
    assert result.changes[0].change_type == ChangeType.VIEW_MODIFIED


def test_sample_migration():

    folder = (
        Path(__file__).resolve().parents[1]
        / "sample_data"
    )

    old = (folder / "sample_schema.sql").read_text(
        encoding="utf-8"
    )

    new = (folder / "new_schema.sql").read_text(
        encoding="utf-8"
    )

    result = compare(old, new)

    assert result.total_changes == 6

    actual = {
        (c.change_type, c.object_name, c.column_name)
        for c in result.changes
    }

    expected = {
        (ChangeType.TABLE_ADDED, "attendance", None),
        (ChangeType.COLUMN_ADDED, "employees", "phone"),
        (ChangeType.COLUMN_REMOVED, "employees", "email"),
        (ChangeType.DATA_TYPE_CHANGED, "employees", "employee_name"),
        (ChangeType.DATA_TYPE_CHANGED, "employees", "salary"),
        (ChangeType.VIEW_MODIFIED, "employee_directory", None),
    }

    assert actual == expected
