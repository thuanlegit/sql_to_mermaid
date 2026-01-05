"""
Mermaid ERD Generator Module

Generates Mermaid Entity Relationship Diagram syntax from parsed SQL schema.
"""

from typing import List
from sql_parser import Table, Column, ForeignKey


class MermaidGenerator:
    """Generates Mermaid ERD syntax from SQL tables."""

    def __init__(self):
        self.tables: List[Table] = []

    def generate(self, tables: List[Table], light_mode: bool = False) -> str:
        """
        Generate Mermaid ERD syntax from a list of tables.

        Args:
            tables: List of Table objects
            light_mode: Whether to include Mermaid light theme configuration

        Returns:
            Mermaid ERD syntax as string
        """
        self.tables = tables

        lines = []
        if light_mode:
            lines.extend([
                "---",
                "config:",
                "  theme: mc",
                "---"
            ])
        lines.append("erDiagram")

        # Generate table definitions
        for table in tables:
            lines.append(self._render_table(table))

        # Generate relationships
        lines.append(self._render_relationships(tables))

        return "\n".join(lines)

    def _render_table(self, table: Table) -> str:
        """
        Render a single table definition.

        Args:
            table: Table object

        Returns:
            Mermaid table definition as string
        """
        lines = [f"    {table.name} {{"]

        for column in table.columns:
            column_line = self._render_column(column)
            lines.append(column_line)

        lines.append("    }")

        return "\n".join(lines)

    def _render_column(self, column: Column) -> str:
        """
        Render a single column definition.

        Args:
            column: Column object

        Returns:
            Mermaid column definition as string
        """
        # Replace spaces with underscores for Mermaid compatibility
        data_type = column.data_type.replace(' ', '_')
        return f"        {column.name} {data_type}"

    def _is_foreign_key_column(self, column: Column) -> bool:
        """Check if a column is part of any foreign key."""
        for table in self.tables:
            for fk in table.foreign_keys:
                if column.name in fk.columns:
                    return True
        return False

    def _render_relationships(self, tables: List[Table]) -> str:
        """
        Render all foreign key relationships.

        Args:
            tables: List of Table objects

        Returns:
            Mermaid relationship definitions as string
        """
        lines = []

        # Create a table name to table mapping
        table_map = {table.name: table for table in tables}

        for table in tables:
            for fk in table.foreign_keys:
                # Determine relationship type
                # Default to one-to-many (||--o{)
                relationship = "||--o{"

                # Check if it's a one-to-one relationship
                if self._is_one_to_one(table, fk, table_map):
                    relationship = "||--||"
                # Check if it's a many-to-one relationship
                elif self._is_many_to_one(table, fk):
                    relationship = "}o--||"

                # Create relationship label
                label = f': "{fk.name}"' if fk.name else ""

                # Render the relationship
                ref_table = fk.ref_table
                line = f"    {table.name} {relationship} {ref_table}{label}"
                lines.append(line)

        return "\n".join(lines)

    def _is_one_to_one(self, table: Table, fk: ForeignKey, table_map: dict) -> bool:
        """
        Determine if a foreign key represents a one-to-one relationship.

        A one-to-one relationship is indicated by:
        - The foreign key column is unique
        - Or there's only one foreign key column and it's not a typical one-to-many pattern

        Args:
            table: The table with the foreign key
            fk: The foreign key constraint
            table_map: Mapping of table names to Table objects

        Returns:
            True if one-to-one, False otherwise
        """
        # Check if any column in the foreign key is marked as unique
        for col in table.columns:
            if col.name in fk.columns:
                # This is a simplified check - in a full implementation,
                # we would parse UNIQUE constraints
                if "unique" in col.name.lower():
                    return True

        # Check if it's a self-referencing foreign key
        if fk.ref_table == table.name:
            return False

        # Check if the referenced table has a foreign key back to this table
        ref_table = table_map.get(fk.ref_table)
        if ref_table:
            for ref_fk in ref_table.foreign_keys:
                if ref_fk.ref_table == table.name:
                    # This could be many-to-many, not one-to-one
                    return False

        return False

    def _is_many_to_one(self, table: Table, fk: ForeignKey) -> bool:
        """
        Determine if a foreign key represents a many-to-one relationship.

        This is typically the default for foreign keys, but we can
        identify it more specifically if there are multiple foreign keys
        pointing to the same table.

        Args:
            table: The table with the foreign key
            fk: The foreign key constraint

        Returns:
            True if many-to-one, False otherwise
        """
        # Count how many foreign keys point to the same reference table
        fk_count = sum(1 for f in table.foreign_keys if f.ref_table == fk.ref_table)

        # If there are multiple FKs to the same table, it's likely many-to-one
        return fk_count > 1


def generate_mermaid(tables: List[Table], light_mode: bool = False) -> str:
    """
    Generate Mermaid ERD syntax from a list of tables.

    Args:
        tables: List of Table objects
        light_mode: Whether to include Mermaid light theme configuration

    Returns:
        Mermaid ERD syntax as string
    """
    generator = MermaidGenerator()
    return generator.generate(tables, light_mode=light_mode)


def render_table(table: Table) -> str:
    """
    Render a single table as Mermaid ERD syntax.

    Args:
        table: Table object

    Returns:
        Mermaid table definition as string
    """
    generator = MermaidGenerator()
    return generator._render_table(table)


def render_relationships(tables: List[Table]) -> str:
    """
    Render all relationships as Mermaid ERD syntax.

    Args:
        tables: List of Table objects

    Returns:
        Mermaid relationship definitions as string
    """
    generator = MermaidGenerator()
    return generator._render_relationships(tables)
