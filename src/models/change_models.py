
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ChangeType(str, Enum):

    TABLE_ADDED = "TABLE_ADDED"
    TABLE_REMOVED = "TABLE_REMOVED"

    COLUMN_ADDED = "COLUMN_ADDED"
    COLUMN_REMOVED = "COLUMN_REMOVED"

    DATA_TYPE_CHANGED = "DATA_TYPE_CHANGED"
    NULLABILITY_CHANGED = "NULLABILITY_CHANGED"
    DEFAULT_CHANGED = "DEFAULT_CHANGED"

    PRIMARY_KEY_CHANGED = "PRIMARY_KEY_CHANGED"

    FOREIGN_KEY_ADDED = "FOREIGN_KEY_ADDED"
    FOREIGN_KEY_REMOVED = "FOREIGN_KEY_REMOVED"

    VIEW_ADDED = "VIEW_ADDED"
    VIEW_REMOVED = "VIEW_REMOVED"
    VIEW_MODIFIED = "VIEW_MODIFIED"


@dataclass
class SchemaChange:

    change_type: ChangeType
    object_name: str
    column_name: Optional[str] = None

    old_value: Optional[str] = None
    new_value: Optional[str] = None

    description: str = ""


@dataclass
class ComparisonResult:

    changes: list[SchemaChange] = field(
        default_factory=list
    )

    @property
    def total_changes(self) -> int:

        return len(self.changes)
