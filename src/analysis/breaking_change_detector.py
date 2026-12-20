
from src.models.risk_models import (
    RiskLevel,
    RiskAssessment,
    RiskReport,
)


class BreakingChangeDetector:
    """Classify database schema migration risks."""

    RULES = {
        "TABLE_REMOVED": (
            RiskLevel.CRITICAL, 100, True,
            "An existing table has been removed.",
            "Check dependent objects and back up data."
        ),

        "TABLE_ADDED": (
            RiskLevel.LOW, 10, False,
            "A new table has been introduced.",
            "Review naming and database constraints."
        ),

        "COLUMN_REMOVED": (
            RiskLevel.HIGH, 85, True,
            "An existing column has been removed.",
            "Update dependent queries before removal."
        ),

        "COLUMN_ADDED": (
            RiskLevel.MEDIUM, 45, False,
            "A new column may affect existing inserts.",
            "Check nullability and default values."
        ),

        "DATA_TYPE_CHANGED": (
            RiskLevel.HIGH, 80, True,
            "A column data type has changed.",
            "Validate existing data and type compatibility."
        ),

        "NULLABILITY_CHANGED": (
            RiskLevel.HIGH, 75, True,
            "Column nullability has changed.",
            "Check existing NULL values and insert queries."
        ),

        "DEFAULT_CHANGED": (
            RiskLevel.MEDIUM, 50, False,
            "A column default value has changed.",
            "Review application behavior and insert logic."
        ),

        "PRIMARY_KEY_CHANGED": (
            RiskLevel.CRITICAL, 95, True,
            "The primary key definition has changed.",
            "Review all referencing foreign keys."
        ),

        "FOREIGN_KEY_ADDED": (
            RiskLevel.MEDIUM, 60, False,
            "A new referential constraint was introduced.",
            "Validate existing rows against the constraint."
        ),

        "FOREIGN_KEY_REMOVED": (
            RiskLevel.HIGH, 70, True,
            "An existing referential constraint was removed.",
            "Review data integrity requirements."
        ),

        "VIEW_ADDED": (
            RiskLevel.LOW, 10, False,
            "A new database view has been introduced.",
            "Validate the view definition."
        ),

        "VIEW_REMOVED": (
            RiskLevel.HIGH, 85, True,
            "An existing database view has been removed.",
            "Update dependent queries and applications."
        ),

        "VIEW_MODIFIED": (
            RiskLevel.HIGH, 75, True,
            "An existing view definition has changed.",
            "Check output columns and dependent queries."
        ),
    }

    def assess_change(self, change) -> RiskAssessment:
        """Assess an individual schema change."""

        change_type = change.change_type.value

        rule = self.RULES.get(
            change_type,
            (
                RiskLevel.MEDIUM,
                50,
                False,
                "This change requires manual review.",
                "Inspect the migration before deployment."
            )
        )

        level, score, breaking, reason, recommendation = rule

        return RiskAssessment(
            change_type=change_type,
            object_name=change.object_name,
            column_name=change.column_name,
            risk_level=level,
            risk_score=score,
            is_breaking=breaking,
            reason=reason,
            recommendation=recommendation
        )

    def analyze(self, comparison_result) -> RiskReport:
        """Generate a complete migration risk report."""

        assessments = [
            self.assess_change(change)
            for change in comparison_result.changes
        ]

        assessments.sort(
            key=lambda item: item.risk_score,
            reverse=True
        )

        return RiskReport(
            assessments=assessments
        )
