
from src.models.schema_models import DatabaseSchema

from src.models.change_models import (
    ChangeType,
    SchemaChange,
    ComparisonResult,
)


class SchemaComparator:

    def compare(
        self,
        old_schema: DatabaseSchema,
        new_schema: DatabaseSchema,
    ) -> ComparisonResult:

        if old_schema.dialect != new_schema.dialect:
            raise ValueError(
                "Both schemas must use the same SQL dialect."
            )

        result = ComparisonResult()

        old_tables = set(old_schema.tables)
        new_tables = set(new_schema.tables)

        # Detect added tables

        for name in sorted(new_tables - old_tables):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.TABLE_ADDED,
                    object_name=name,
                    description=f"Table '{name}' was added.",
                )
            )

        # Detect removed tables

        for name in sorted(old_tables - new_tables):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.TABLE_REMOVED,
                    object_name=name,
                    description=f"Table '{name}' was removed.",
                )
            )

        # Compare existing tables

        for name in sorted(old_tables & new_tables):

            self._compare_table(
                old_schema.tables[name],
                new_schema.tables[name],
                result,
            )

        # Compare views

        self._compare_views(
            old_schema,
            new_schema,
            result,
        )

        return result

    def _compare_table(self, old, new, result):

        old_columns = {
            col.name: col for col in old.columns
        }

        new_columns = {
            col.name: col for col in new.columns
        }

        old_names = set(old_columns)
        new_names = set(new_columns)

        # Added columns

        for name in sorted(new_names - old_names):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.COLUMN_ADDED,
                    object_name=new.name,
                    column_name=name,
                    new_value=new_columns[name].data_type,
                    description=f"Column '{name}' was added.",
                )
            )

        # Removed columns

        for name in sorted(old_names - new_names):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.COLUMN_REMOVED,
                    object_name=old.name,
                    column_name=name,
                    old_value=old_columns[name].data_type,
                    description=f"Column '{name}' was removed.",
                )
            )

        # Modified columns

        for name in sorted(old_names & new_names):

            before = old_columns[name]
            after = new_columns[name]

            attributes = [
                ("data_type", ChangeType.DATA_TYPE_CHANGED),
                ("nullable", ChangeType.NULLABILITY_CHANGED),
                ("default", ChangeType.DEFAULT_CHANGED),
            ]

            for attribute, change_type in attributes:

                old_value = getattr(before, attribute)
                new_value = getattr(after, attribute)

                if old_value != new_value:

                    result.changes.append(
                        SchemaChange(
                            change_type=change_type,
                            object_name=old.name,
                            column_name=name,
                            old_value=str(old_value),
                            new_value=str(new_value),
                            description=(
                                f"{attribute} changed "
                                f"for column '{name}'."
                            ),
                        )
                    )

        # Primary key changes

        if old.primary_keys != new.primary_keys:

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.PRIMARY_KEY_CHANGED,
                    object_name=old.name,
                    old_value=", ".join(old.primary_keys),
                    new_value=", ".join(new.primary_keys),
                    description="Primary key definition changed.",
                )
            )

        # Foreign key changes

        self._compare_foreign_keys(old, new, result)

    def _compare_foreign_keys(self, old, new, result):

        def signature(fk):

            return (
                tuple(fk.columns),
                fk.referenced_table,
                tuple(fk.referenced_columns),
            )

        old_keys = {
            signature(fk) for fk in old.foreign_keys
        }

        new_keys = {
            signature(fk) for fk in new.foreign_keys
        }

        for key in sorted(old_keys - new_keys):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.FOREIGN_KEY_REMOVED,
                    object_name=old.name,
                    old_value=str(key),
                    description="Foreign key was removed.",
                )
            )

        for key in sorted(new_keys - old_keys):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.FOREIGN_KEY_ADDED,
                    object_name=new.name,
                    new_value=str(key),
                    description="Foreign key was added.",
                )
            )

    def _compare_views(self, old, new, result):

        old_views = set(old.views)
        new_views = set(new.views)

        for name in sorted(new_views - old_views):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.VIEW_ADDED,
                    object_name=name,
                    description=f"View '{name}' was added.",
                )
            )

        for name in sorted(old_views - new_views):

            result.changes.append(
                SchemaChange(
                    change_type=ChangeType.VIEW_REMOVED,
                    object_name=name,
                    description=f"View '{name}' was removed.",
                )
            )

        for name in sorted(old_views & new_views):

            before = old.views[name].definition
            after = new.views[name].definition

            if before != after:

                result.changes.append(
                    SchemaChange(
                        change_type=ChangeType.VIEW_MODIFIED,
                        object_name=name,
                        old_value=before,
                        new_value=after,
                        description=f"View '{name}' was modified.",
                    )
                )
