
from __future__ import annotations

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from src.models.schema_models import (
    ColumnInfo,
    ForeignKeyInfo,
    TableInfo,
    ViewInfo,
    DatabaseSchema,
)


class SQLSchemaParser:

    def __init__(self, dialect: str = "postgres"):
        self.dialect = dialect

    def parse(self, sql_text: str) -> DatabaseSchema:

        if not sql_text.strip():
            raise ValueError("SQL input cannot be empty.")

        try:
            statements = sqlglot.parse(
                sql_text,
                read=self.dialect
            )
        except ParseError as error:
            raise ValueError(
                f"Invalid SQL: {error}"
            ) from error

        schema = DatabaseSchema(dialect=self.dialect)

        for statement in statements:

            if not isinstance(statement, exp.Create):
                continue

            kind = str(
                statement.args.get("kind", "")
            ).upper()

            if kind == "TABLE":
                table = self._parse_table(statement)
                schema.tables[table.name] = table

            elif kind == "VIEW":
                view = self._parse_view(statement)
                schema.views[view.name] = view

        return schema

    def _parse_table(self, statement):

        target = statement.this

        if not isinstance(target, exp.Schema):
            raise ValueError(
                "Only explicit table definitions are supported."
            )

        table = TableInfo(
            name=target.this.sql(dialect=self.dialect)
        )

        for item in target.expressions:

            if isinstance(item, exp.ColumnDef):
                self._parse_column(item, table)

            elif isinstance(item, exp.Constraint):

                for constraint in item.expressions:
                    self._parse_constraint(
                        constraint, table
                    )

            else:
                self._parse_constraint(item, table)

        return table

    def _parse_column(self, node, table):

        data_type = node.args.get("kind")

        column = ColumnInfo(
            name=node.name,
            data_type=(
                data_type.sql(dialect=self.dialect)
                if data_type is not None
                else "UNKNOWN"
            )
        )

        for constraint in node.args.get(
            "constraints", []
        ):

            kind = constraint.args.get("kind")

            if isinstance(
                kind, exp.PrimaryKeyColumnConstraint
            ):
                table.primary_keys.append(column.name)
                column.nullable = False

            elif isinstance(
                kind, exp.NotNullColumnConstraint
            ):
                column.nullable = False

            elif isinstance(
                kind, exp.DefaultColumnConstraint
            ):
                if kind.this is not None:
                    column.default = kind.this.sql(
                        dialect=self.dialect
                    )

            elif isinstance(kind, exp.Reference):
                foreign_key = self._parse_reference(
                    [column.name], kind
                )

                table.foreign_keys.append(foreign_key)

        table.columns.append(column)

    def _parse_constraint(self, node, table):

        if isinstance(node, exp.PrimaryKey):

            for column in node.expressions:
                if column.name not in table.primary_keys:
                    table.primary_keys.append(column.name)

        elif isinstance(node, exp.ForeignKey):

            columns = [
                column.name
                for column in node.expressions
            ]

            reference = node.args.get("reference")

            if reference is not None:

                foreign_key = self._parse_reference(
                    columns, reference
                )

                table.foreign_keys.append(foreign_key)

    def _parse_reference(self, columns, reference):

        target = reference.this

        if isinstance(target, exp.Schema):

            referenced_table = target.this.sql(
                dialect=self.dialect
            )

            referenced_columns = [
                column.name
                for column in target.expressions
            ]

        else:

            referenced_table = target.sql(
                dialect=self.dialect
            )

            referenced_columns = []

        return ForeignKeyInfo(
            columns=columns,
            referenced_table=referenced_table,
            referenced_columns=referenced_columns
        )

    def _parse_view(self, statement):

        target = statement.this

        if isinstance(target, exp.Schema):
            target = target.this

        query = statement.args.get("expression")

        return ViewInfo(
            name=target.sql(dialect=self.dialect),
            definition=(
                query.sql(dialect=self.dialect)
                if query is not None
                else ""
            )
        )
