"""
SQL Schema Parser Module

Parses SQL CREATE TABLE statements and extracts table definitions,
columns, primary keys, and foreign keys.
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Column:
    """Represents a column in a table."""
    name: str
    data_type: str
    nullable: bool = True
    default: Optional[str] = None
    is_primary_key: bool = False


@dataclass
class PrimaryKey:
    """Represents a primary key constraint."""
    name: Optional[str] = None
    columns: List[str] = field(default_factory=list)


@dataclass
class ForeignKey:
    """Represents a foreign key constraint."""
    name: Optional[str] = None
    columns: List[str] = field(default_factory=list)
    ref_table: str = ""
    ref_columns: List[str] = field(default_factory=list)


@dataclass
class Table:
    """Represents a database table."""
    name: str
    schema: str = "public"
    columns: List[Column] = field(default_factory=list)
    primary_key: Optional[PrimaryKey] = None
    foreign_keys: List[ForeignKey] = field(default_factory=list)


class SQLParser:
    """Parser for SQL CREATE TABLE statements."""

    # Regex patterns for parsing
    CREATE_TABLE_PATTERN = re.compile(
        r'CREATE\s+TABLE\s+(?:([a-zA-Z_][a-zA-Z0-9_]*)\.)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\(',
        re.IGNORECASE
    )
    COLUMN_PATTERN = re.compile(
        r'\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+([a-zA-Z][a-zA-Z0-9\s\(\)]+?)(?:\s+(NOT\s+NULL|UNIQUE|DEFAULT\s+[^\s,]+|PRIMARY\s+KEY))*\s*(?:,|$)',
        re.IGNORECASE
    )
    NOT_NULL_PATTERN = re.compile(r'NOT\s+NULL', re.IGNORECASE)
    UNIQUE_PATTERN = re.compile(r'UNIQUE', re.IGNORECASE)
    DEFAULT_PATTERN = re.compile(r'DEFAULT\s+([^\s,]+)', re.IGNORECASE)
    PRIMARY_KEY_INLINE_PATTERN = re.compile(r'PRIMARY\s+KEY', re.IGNORECASE)
    CONSTRAINT_PATTERN = re.compile(
        r'CONSTRAINT\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+(PRIMARY\s+KEY|FOREIGN\s+KEY)\s*\(([^)]+)\)',
        re.IGNORECASE
    )
    FOREIGN_KEY_PATTERN = re.compile(
        r'FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+(?:([a-zA-Z_][a-zA-Z0-9_]*)\.)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]+)\)',
        re.IGNORECASE
    )
    PRIMARY_KEY_PATTERN = re.compile(r'PRIMARY\s+KEY\s*\(([^)]+)\)', re.IGNORECASE)

    def __init__(self):
        self.tables: List[Table] = []

    def parse_file(self, filepath: str) -> List[Table]:
        """Parse SQL file and return list of tables."""
        with open(filepath, 'r') as f:
            content = f.read()
        return self.parse_content(content)

    def parse_content(self, content: str) -> List[Table]:
        """Parse SQL content and return list of tables."""
        self.tables = []

        # Remove comments
        content = self._remove_comments(content)

        # Extract CREATE TABLE statements
        table_statements = self._extract_create_table_statements(content)

        for statement in table_statements:
            table = self._parse_create_table(statement)
            if table:
                self.tables.append(table)

        return self.tables

    def _remove_comments(self, content: str) -> str:
        """Remove SQL comments from content."""
        # Remove single-line comments (-- ...)
        content = re.sub(r'--.*$', '', content, flags=re.MULTILINE)
        # Remove multi-line comments (/* ... */)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        return content

    def _extract_create_table_statements(self, content: str) -> List[str]:
        """Extract individual CREATE TABLE statements from SQL content."""
        statements = []
        depth = 0
        start = None
        i = 0

        while i < len(content):
            if content[i:i + 12].upper() == 'CREATE TABLE':
                start = i
                depth = 0  # Start at 0, will increment when we find '('
                i += 12
            elif start is not None:
                if content[i] == '(':
                    depth += 1
                elif content[i] == ')':
                    depth -= 1
                    if depth == 0:
                        statements.append(content[start:i + 1].strip())
                        start = None
                i += 1
            else:
                i += 1

        return statements

    def _parse_create_table(self, statement: str) -> Optional[Table]:
        """Parse a single CREATE TABLE statement."""
        # Extract table name
        match = self.CREATE_TABLE_PATTERN.search(statement)
        if not match:
            return None

        schema = match.group(1) or "public"
        table_name = match.group(2)

        table = Table(name=table_name, schema=schema)

        # Extract the content between parentheses
        paren_match = re.search(r'\((.*)\)', statement, re.DOTALL)
        if not paren_match:
            return None

        content = paren_match.group(1)

        # Parse columns and constraints
        self._parse_table_content(content, table)

        return table

    def _parse_table_content(self, content: str, table: Table):
        """Parse the content of a CREATE TABLE (columns and constraints)."""
        # Split by comma, but be careful with nested parentheses
        items = self._split_by_top_level_comma(content)

        for item in items:
            item = item.strip()
            if not item:
                continue

            # Check if it's a constraint
            if self._is_constraint(item):
                self._parse_constraint(item, table)
            else:
                # It's a column definition
                column = self._parse_column(item)
                if column:
                    table.columns.append(column)

    def _split_by_top_level_comma(self, content: str) -> List[str]:
        """Split content by commas at the top level (not inside parentheses)."""
        items = []
        depth = 0
        start = 0

        for i, char in enumerate(content):
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
            elif char == ',' and depth == 0:
                items.append(content[start:i].strip())
                start = i + 1

        if start < len(content):
            items.append(content[start:].strip())

        return items

    def _is_constraint(self, item: str) -> bool:
        """Check if an item is a constraint definition."""
        return item.upper().startswith('CONSTRAINT') or \
               'PRIMARY KEY' in item.upper() or \
               'FOREIGN KEY' in item.upper()

    def _parse_column(self, definition: str) -> Optional[Column]:
        """Parse a column definition."""
        match = self.COLUMN_PATTERN.match(definition)
        if not match:
            return None

        name = match.group(1)
        data_type = match.group(2).strip()

        # Check for NOT NULL
        nullable = not bool(self.NOT_NULL_PATTERN.search(definition))

        # Check for DEFAULT
        default_match = self.DEFAULT_PATTERN.search(definition)
        default = default_match.group(1) if default_match else None

        # Check for inline PRIMARY KEY
        is_primary_key = bool(self.PRIMARY_KEY_INLINE_PATTERN.search(definition))

        return Column(
            name=name,
            data_type=data_type,
            nullable=nullable,
            default=default,
            is_primary_key=is_primary_key
        )

    def _parse_constraint(self, item: str, table: Table):
        """Parse a constraint definition."""
        item_upper = item.upper()

        # Check for FOREIGN KEY constraint
        fk_match = self.FOREIGN_KEY_PATTERN.search(item)
        if fk_match:
            self._parse_foreign_key(item, fk_match, table)
            return

        # Check for PRIMARY KEY constraint
        pk_match = self.PRIMARY_KEY_PATTERN.search(item)
        if pk_match:
            self._parse_primary_key(item, pk_match, table)
            return

    def _parse_foreign_key(self, item: str, match: re.Match, table: Table):
        """Parse a foreign key constraint."""
        columns = [c.strip() for c in match.group(1).split(',')]
        ref_schema = match.group(2)
        ref_table = match.group(3)
        ref_columns = [c.strip() for c in match.group(4).split(',')]

        # Extract constraint name if present
        constraint_match = re.match(r'CONSTRAINT\s+([a-zA-Z_][a-zA-Z0-9_]*)', item, re.IGNORECASE)
        constraint_name = constraint_match.group(1) if constraint_match else None

        fk = ForeignKey(
            name=constraint_name,
            columns=columns,
            ref_table=ref_table,
            ref_columns=ref_columns
        )
        table.foreign_keys.append(fk)

    def _parse_primary_key(self, item: str, match: re.Match, table: Table):
        """Parse a primary key constraint."""
        columns = [c.strip() for c in match.group(1).split(',')]

        # Extract constraint name if present
        constraint_match = re.match(r'CONSTRAINT\s+([a-zA-Z_][a-zA-Z0-9_]*)', item, re.IGNORECASE)
        constraint_name = constraint_match.group(1) if constraint_match else None

        table.primary_key = PrimaryKey(name=constraint_name, columns=columns)

        # Mark columns as primary key
        for col in table.columns:
            if col.name in columns:
                col.is_primary_key = True


def parse_sql_file(filepath: str) -> List[Table]:
    """
    Parse a SQL file and return a list of tables.

    Args:
        filepath: Path to the SQL file

    Returns:
        List of Table objects
    """
    parser = SQLParser()
    return parser.parse_file(filepath)


def parse_sql_content(content: str) -> List[Table]:
    """
    Parse SQL content and return a list of tables.

    Args:
        content: SQL content as string

    Returns:
        List of Table objects
    """
    parser = SQLParser()
    return parser.parse_content(content)
