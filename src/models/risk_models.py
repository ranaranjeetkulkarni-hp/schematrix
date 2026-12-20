from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class RiskLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    SAFE = "SAFE"


@dataclass
class RiskAssessment:
    change_type: str
    object_name: str
    column_name: Optional[str]
    risk_level: RiskLevel
    risk_score: int
    is_breaking: bool
    reason: str
    recommendation: str


@dataclass
class RiskReport:
    assessments: list[RiskAssessment] = field(
        default_factory=list
    )

    @property
    def total_changes(self) -> int:
        return len(self.assessments)

    @property
    def breaking_changes(self) -> int:
        return sum(
            1 for item in self.assessments
            if item.is_breaking
        )

    @property
    def overall_risk_score(self) -> int:
        return max(
            (
                item.risk_score
                for item in self.assessments
            ),
            default=0,
        )

    @property
    def overall_risk_level(self) -> RiskLevel:
        score = self.overall_risk_score

        if score >= 90:
            return RiskLevel.CRITICAL

        if score >= 70:
            return RiskLevel.HIGH

        if score >= 40:
            return RiskLevel.MEDIUM

        if score > 0:
            return RiskLevel.LOW

        return RiskLevel.SAFE

    def get_summary(self) -> dict[str, int]:
        summary = {
            level.value: 0
            for level in RiskLevel
        }

        for item in self.assessments:
            summary[item.risk_level.value] += 1

        return summary