from pathlib import Path
from types import SimpleNamespace

import pytest

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.schema_comparator import SchemaComparator
from src.analysis.breaking_change_detector import (
    BreakingChangeDetector,
)
from src.models.risk_models import RiskLevel


def make_change(change_type):
    return SimpleNamespace(
        change_type=SimpleNamespace(value=change_type),
        object_name="employees",
        column_name=None,
    )


def analyze_sql(old_sql, new_sql):
    parser = SQLSchemaParser()

    old_schema = parser.parse(old_sql)
    new_schema = parser.parse(new_sql)

    comparison = SchemaComparator().compare(
        old_schema,
        new_schema
    )

    return BreakingChangeDetector().analyze(
        comparison
    )


@pytest.mark.parametrize(
    "change_type, level, score, breaking",
    [
        ("TABLE_REMOVED", RiskLevel.CRITICAL, 100, True),
        ("TABLE_ADDED", RiskLevel.LOW, 10, False),
        ("COLUMN_REMOVED", RiskLevel.HIGH, 85, True),
        ("COLUMN_ADDED", RiskLevel.MEDIUM, 45, False),
        ("DATA_TYPE_CHANGED", RiskLevel.HIGH, 80, True),
        ("NULLABILITY_CHANGED", RiskLevel.HIGH, 75, True),
        ("DEFAULT_CHANGED", RiskLevel.MEDIUM, 50, False),
        ("PRIMARY_KEY_CHANGED", RiskLevel.CRITICAL, 95, True),
        ("FOREIGN_KEY_ADDED", RiskLevel.MEDIUM, 60, False),
        ("FOREIGN_KEY_REMOVED", RiskLevel.HIGH, 70, True),
        ("VIEW_ADDED", RiskLevel.LOW, 10, False),
        ("VIEW_REMOVED", RiskLevel.HIGH, 85, True),
        ("VIEW_MODIFIED", RiskLevel.HIGH, 75, True),
    ],
)
def test_risk_classification(
    change_type, level, score, breaking
):
    detector = BreakingChangeDetector()

    result = detector.assess_change(
        make_change(change_type)
    )

    assert result.risk_level == level
    assert result.risk_score == score
    assert result.is_breaking == breaking


def test_unknown_change():
    detector = BreakingChangeDetector()

    result = detector.assess_change(
        make_change("UNKNOWN_CHANGE")
    )

    assert result.risk_level == RiskLevel.MEDIUM
    assert result.risk_score == 50


def test_no_changes():
    sql = "CREATE TABLE users (id INT PRIMARY KEY);"

    report = analyze_sql(sql, sql)

    assert report.total_changes == 0
    assert report.breaking_changes == 0
    assert report.overall_risk_score == 0
    assert report.overall_risk_level == RiskLevel.SAFE


def test_risk_sorting():
    comparison = SimpleNamespace(
        changes=[
            make_change("TABLE_ADDED"),
            make_change("TABLE_REMOVED"),
            make_change("COLUMN_REMOVED"),
        ]
    )

    report = BreakingChangeDetector().analyze(
        comparison
    )

    scores = [
        item.risk_score
        for item in report.assessments
    ]

    assert scores == [100, 85, 10]


def test_overall_risk():
    comparison = SimpleNamespace(
        changes=[
            make_change("TABLE_ADDED"),
            make_change("PRIMARY_KEY_CHANGED"),
        ]
    )

    report = BreakingChangeDetector().analyze(
        comparison
    )

    assert report.overall_risk_score == 95
    assert report.overall_risk_level == RiskLevel.CRITICAL
    assert report.breaking_changes == 1


def test_risk_summary():
    comparison = SimpleNamespace(
        changes=[
            make_change("TABLE_ADDED"),
            make_change("COLUMN_REMOVED"),
            make_change("DATA_TYPE_CHANGED"),
        ]
    )

    report = BreakingChangeDetector().analyze(
        comparison
    )

    summary = report.get_summary()

    assert summary["LOW"] == 1
    assert summary["HIGH"] == 2
    assert summary["CRITICAL"] == 0
    assert sum(summary.values()) == 3


def test_sample_migration():
    root = Path(__file__).resolve().parents[1]

    old_sql = (
        root / "sample_data" / "sample_schema.sql"
    ).read_text(encoding="utf-8")

    new_sql = (
        root / "sample_data" / "new_schema.sql"
    ).read_text(encoding="utf-8")

    report = analyze_sql(old_sql, new_sql)

    assert report.total_changes == 6
    assert report.breaking_changes == 4
    assert report.overall_risk_score == 85
    assert report.overall_risk_level == RiskLevel.HIGH