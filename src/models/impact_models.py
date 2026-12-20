from dataclasses import dataclass, field
from enum import Enum


class ImpactType(str, Enum):
    SOURCE = "SOURCE"
    DIRECT = "DIRECT"
    INDIRECT = "INDIRECT"


@dataclass
class ImpactedObject:
    object_name: str
    object_type: str
    impact_type: ImpactType
    distance: int
    dependency_path: list[str] = field(
        default_factory=list
    )


@dataclass
class BlastRadiusResult:
    source_object: str
    impacted_objects: list[ImpactedObject] = field(
        default_factory=list
    )
    total_database_objects: int = 0

    @property
    def direct_impacts(self) -> list[ImpactedObject]:
        return [
            item for item in self.impacted_objects
            if item.impact_type == ImpactType.DIRECT
        ]

    @property
    def indirect_impacts(self) -> list[ImpactedObject]:
        return [
            item for item in self.impacted_objects
            if item.impact_type == ImpactType.INDIRECT
        ]

    @property
    def total_affected(self) -> int:
        return len({
            item.object_name
            for item in self.impacted_objects
            if item.impact_type != ImpactType.SOURCE
        })

    @property
    def blast_radius_percentage(self) -> float:
        if self.total_database_objects == 0:
            return 0.0

        return round(
            self.total_affected
            / self.total_database_objects
            * 100,
            2,
        )

    @property
    def max_depth(self) -> int:
        return max(
            (
                item.distance
                for item in self.impacted_objects
            ),
            default=0,
        )

    def get_summary(self) -> dict:
        return {
            "source_object": self.source_object,
            "direct_impacts": len(self.direct_impacts),
            "indirect_impacts": len(self.indirect_impacts),
            "total_affected": self.total_affected,
            "blast_radius_percentage":
                self.blast_radius_percentage,
            "max_depth": self.max_depth,
        }