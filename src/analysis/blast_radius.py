import networkx as nx

from src.models.impact_models import (
    ImpactType,
    ImpactedObject,
    BlastRadiusResult,
)


class BlastRadiusAnalyzer:

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph

    def analyze(
        self,
        source_object: str,
    ) -> BlastRadiusResult:

        if source_object not in self.graph:
            raise ValueError(
                f"Unknown database object: {source_object}"
            )

        paths = nx.single_source_shortest_path(
            self.graph,
            source_object,
        )

        impacted_objects = []

        for object_name, path in paths.items():

            if object_name == source_object:
                continue

            distance = len(path) - 1

            impact_type = (
                ImpactType.DIRECT
                if distance == 1
                else ImpactType.INDIRECT
            )

            attributes = self.graph.nodes[object_name]

            object_type = attributes.get(
                "object_type",
                attributes.get("type", "unknown"),
            )

            impacted_objects.append(
                ImpactedObject(
                    object_name=object_name,
                    object_type=object_type,
                    impact_type=impact_type,
                    distance=distance,
                    dependency_path=path,
                )
            )

        impacted_objects.sort(
            key=lambda item: (
                item.distance,
                item.object_name,
            )
        )

        return BlastRadiusResult(
            source_object=source_object,
            impacted_objects=impacted_objects,
            total_database_objects=(
                self.graph.number_of_nodes()
            ),
        )

    def analyze_multiple(
        self,
        source_objects: list[str],
    ) -> list[BlastRadiusResult]:

        return [
            self.analyze(source)
            for source in dict.fromkeys(source_objects)
        ]

    def get_affected_objects(
        self,
        source_objects: list[str],
    ) -> list[str]:

        affected = set()

        for result in self.analyze_multiple(
            source_objects
        ):
            affected.update(
                item.object_name
                for item in result.impacted_objects
            )

        return sorted(affected)