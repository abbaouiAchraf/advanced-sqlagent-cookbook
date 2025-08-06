from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class TableSchema(BaseModel):
    """Schema information for a database table"""
    name: str = Field(description="Table name")
    columns: List[Dict[str, str]] = Field(description="Column information with name and type")
    primary_keys: List[str] = Field(default_factory=list, description="Primary key columns")
    foreign_keys: List[Dict[str, str]] = Field(default_factory=list, description="Foreign key relationships")
    row_count: Optional[int] = Field(default=None, description="Approximate row count")


class DatabaseSchema(BaseModel):
    """Complete database schema information"""
    tables: List[TableSchema] = Field(description="List of table schemas")
    relationships: List[Dict[str, str]] = Field(default_factory=list, description="Table relationships")
    sample_queries: List[Dict[str, str]] = Field(default_factory=list, description="Example queries")

    @property
    def table_names(self) -> List[str]:
        """Get list of table names"""
        return [table.name for table in self.tables]

    @property
    def schema_info(self) -> str:
        """Get formatted schema information"""
        schema_text = "Database Schema:\n"
        for table in self.tables:
            schema_text += f"\nTable: {table.name}\n"
            for col in table.columns:
                schema_text += f"  - {col['name']}: {col['type']}\n"
            if table.primary_keys:
                schema_text += f"  Primary Keys: {', '.join(table.primary_keys)}\n"
        return schema_text