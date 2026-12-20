
import networkx as nx
import sqlglot

from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope

from src.models.schema_models import DatabaseSchema


class DependencyGraph:

    def __init__(self):

        self.graph = nx.DiGraph()

    def build(self, schema: DatabaseSchema) -> nx.DiGraph:

        self.graph.clear()

        self._add_tables(schema)
        self._add_views(schema)
        self._add_foreign_keys(schema)
        self._add_view_dependencies(schema)

        return self.graph

    def _add_tables(self, schema):

        for name, table in schema.tables.items():

            self.graph.add_node(
                name,
                object_type="TABLE",
                column_count=len(table.columns),
            )

    def _add_views(self, schema):

        for name in schema.views:

            self.graph.add_node(
                name,
                object_type="VIEW",
            )

    def _add_dependency(
        self, source, target, relationship, **details
    ):

        if source not in self.graph:

            self.graph.add_node(
                source,
                object_type="EXTERNAL",
            )

        if self.graph.has_edge(source, target):

            self.graph[source][target]["relationships"].append(
                {
                    "type": relationship,
                    **details,
                }
            )

        else:

            self.graph.add_edge(
                source,
                target,
                relationships=[
                    {
                        "type": relationship,
                        **details,
                    }
                ],
            )

    def _add_foreign_keys(self, schema):

        for table_name, table in schema.tables.items():

            for fk in table.foreign_keys:

                self._add_dependency(
                    fk.referenced_table,
                    table_name,
                    "FOREIGN_KEY",
                    columns=list(fk.columns),
                    referenced_columns=list(
                        fk.referenced_columns
                    ),
                )

    def _add_view_dependencies(self, schema):

        for view_name, view in schema.views.items():

            statement = sqlglot.parse_one(
                view.definition,
                read=schema.dialect,
            )

            query = (
                statement.expression
                if isinstance(statement, exp.Create)
                else statement
            )

            if query is None:
                continue

            references = set()

            for scope in traverse_scope(query):

                for source in scope.sources.values():

                    if isinstance(source, exp.Table):

                        name = ".".join(
                            part.name for part in source.parts
                        )

                        references.add(name)

            for name in sorted(references):

                self._add_dependency(
                    name,
                    view_name,
                    "VIEW_DEPENDENCY",
                )

    def get_direct_dependents(self, object_name):

        if object_name not in self.graph:
            return []

        return sorted(
            self.graph.successors(object_name)
        )

    def get_all_dependents(self, object_name):

        if object_name not in self.graph:
            return []

        return sorted(
            nx.descendants(self.graph, object_name)
        )

    def get_dependencies(self, object_name):

        if object_name not in self.graph:
            return []

        return sorted(
            self.graph.predecessors(object_name)
        )

    def get_cycles(self):

        return list(
            nx.simple_cycles(self.graph)
        )

    def get_statistics(self):

        return {
            "tables": sum(
                data.get("object_type") == "TABLE"
                for _, data in self.graph.nodes(data=True)
            ),
            "views": sum(
                data.get("object_type") == "VIEW"
                for _, data in self.graph.nodes(data=True)
            ),
            "external_objects": sum(
                data.get("object_type") == "EXTERNAL"
                for _, data in self.graph.nodes(data=True)
            ),
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "has_cycles": not nx.is_directed_acyclic_graph(
                self.graph
            ),
        }
