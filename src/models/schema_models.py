
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ColumnInfo:
    name: str
    data_type: str
    nullable: Optional[bool] = None
    default: Optional[str] = None


@dataclass
class ForeignKeyInfo:
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]


@dataclass
class TableInfo:
    name: str
    columns: list[ColumnInfo] = field(default_factory=list)
    primary_keys: list[str] = field(default_factory=list)
    foreign_keys: list[ForeignKeyInfo] = field(default_factory=list)


@dataclass
class ViewInfo:
    name: str
    definition: str


@dataclass
class DatabaseSchema:
    tables: dict[str, TableInfo] = field(default_factory=dict)
    views: dict[str, ViewInfo] = field(default_factory=dict)
    dialect: str = "postgres"
