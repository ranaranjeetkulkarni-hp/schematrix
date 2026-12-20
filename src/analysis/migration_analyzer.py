from dataclasses import dataclass, field

from src.parser.sql_parser import SQLSchemaParser
from src.analysis.schema_comparator import SchemaComparator
from src.analysis.breaking_change_detector import BreakingChangeDetector
from src.analysis.dependency_graph import DependencyGraph
from src.analysis.blast_radius import BlastRadiusAnalyzer


@dataclass
class MigrationReport:

    comparison: object
    risk_report: object

    impact_reports: dict = field(default_factory=dict)
    affected_objects: list = field(default_factory=list)
    changed_objects: list = field(default_factory=list)

    @property
    def total_changes(self):
        return self.comparison.total_changes

    @property
    def total_affected(self):
        return len(self.affected_objects)

    @property
    def risk_score(self):
        return self.risk_report.overall_risk_score

    @property
    def risk_level(self):
        return self.risk_report.overall_risk_level.value

    def to_dict(self):

        return {
            "total_changes": self.total_changes,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "total_affected": self.total_affected,
            "changed_objects": self.changed_objects,
            "affected_objects": self.affected_objects,
            "changes": [
                {
                    "type": change.change_type.value,
                    "object": change.object_name,
                    "column": change.column_name,
                }
                for change in self.comparison.changes
            ],
            "impact_reports": {
                name: {
                    "blast_radius_percentage":
                        report.blast_radius_percentage,
                    "total_affected":
                        report.total_affected,
                    "max_depth":
                        report.max_depth,
                    "affected_objects": [
                        item.object_name
                        for item in report.impacted_objects
                    ],
                }
                for name, report in self.impact_reports.items()
            },
        }


class MigrationAnalyzer:

    def __init__(self, dialect="postgres"):

        self.dialect = dialect

    def analyze(self, old_sql, new_sql):

        parser = SQLSchemaParser(
            dialect=self.dialect
        )

        old_schema = parser.parse(old_sql)
        new_schema = parser.parse(new_sql)

        comparison = SchemaComparator().compare(
            old_schema,
            new_schema,
        )

        risk_report = BreakingChangeDetector().analyze(
            comparison
        )

        dependency_engine = DependencyGraph()

        graph = dependency_engine.build(
            old_schema
        )

        blast_analyzer = BlastRadiusAnalyzer(
            graph
        )

        changed_objects = sorted({
            change.object_name
            for change in comparison.changes
        })

        impact_reports = {}
        affected_objects = set()

        for object_name in changed_objects:

            if object_name not in graph:
                continue

            impact = blast_analyzer.analyze(
                object_name
            )

            impact_reports[object_name] = impact

            for item in impact.impacted_objects:

                affected_objects.add(
                    item.object_name
                )

        return MigrationReport(
            comparison=comparison,
            risk_report=risk_report,
            impact_reports=impact_reports,
            affected_objects=sorted(
                affected_objects
            ),
            changed_objects=changed_objects,
        )