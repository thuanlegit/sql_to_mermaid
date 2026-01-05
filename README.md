# SQL to Mermaid ERD Converter

[![Buy Me A Coffee](https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png)](https://www.buymeacoffee.com/ryleth)

A Python program that converts SQL CREATE TABLE statements to Mermaid Entity Relationship Diagram (ERD) syntax.

**Works great with Supabase database schemas!** Export your Supabase schema and convert it to a visual ERD.

## Features

- Parses PostgreSQL-style CREATE TABLE statements
- Extracts tables, columns, data types, and constraints
- Handles:
  - Column types (uuid, character varying, text, integer, boolean, date, timestamp, etc.)
  - NOT NULL constraints
  - DEFAULT values
  - PRIMARY KEY constraints (inline and standalone)
  - FOREIGN KEY constraints with relationship rendering
- Supports schema prefixes (e.g., `public.books`, `auth.users`)
- Generates clean Mermaid ERD syntax with proper relationships
- Output includes Mermaid light theme configuration by default

## Requirements

- Python 3.7 or higher
- No external dependencies (uses Python standard library only)

## Installation

1. Clone or download this repository
2. Create a virtual environment:

```bash
python3 -m venv .venv
```

3. Activate the virtual environment:

**macOS/Linux:**
```bash
source .venv/bin/activate
```

**Windows:**
```bash
.venv\Scripts\activate
```

## Usage

### Basic Usage

Convert a SQL file to Mermaid ERD:

```bash
python main.py input.sql output.mermaid
```

### Default Output File

If you don't specify an output file, it defaults to `output.mermaid`:

```bash
python main.py input.sql
```

### Using Named Arguments

You can also use named arguments:

```bash
python main.py --input input.sql --output diagram.mermaid
```

### Light Mode

Include Mermaid light theme configuration in the output:

```bash
python main.py input.sql output.mermaid --light-mode
```

### Help

View all available options:

```bash
python main.py --help
```

## Example

### Input SQL (`input.sql`)

```sql
CREATE TABLE public.books (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  title character varying NOT NULL,
  author character varying,
  released_date date,
  CONSTRAINT books_pkey PRIMARY KEY (id)
);

CREATE TABLE public.chapters (
  id uuid NOT NULL DEFAULT uuid_generate_v4(),
  book_id uuid,
  title character varying NOT NULL,
  content text NOT NULL,
  CONSTRAINT chapters_pkey PRIMARY KEY (id),
  CONSTRAINT chapters_book_id_fkey FOREIGN KEY (book_id) REFERENCES public.books(id)
);
```

### Output Mermaid ERD (`output.mermaid`)

**Without light mode** (default):
```mermaid
erDiagram
```

**With light mode** (`--light-mode` flag):
```mermaid
---
config:
  theme: mc
---
erDiagram
    books {
        id uuid
        title character_varying
        author character_varying
        released_date date
    }
    chapters {
        id uuid
        book_id uuid
        title character_varying
        content text
    }
    chapters ||--o{ books: "chapters_book_id_fkey"
```

Note: Data types with spaces (e.g., `character varying`, `timestamp with time zone`) are converted to use underscores (`character_varying`, `timestamp_with_time_zone`) for Mermaid compatibility.

Note: Primary keys and foreign keys are indicated through the relationship syntax (`||--o{`), not by column markers.

## Relationship Types

The converter automatically determines relationship types:

| Relationship Type | Mermaid Syntax | Description |
|-------------------|----------------|-------------|
| One-to-One | `||--||` | Each record in table A relates to exactly one record in table B |
| One-to-Many | `||--o{` | Each record in table A can relate to multiple records in table B |
| Many-to-One | `}o--||` | Multiple records in table A can relate to one record in table B |
| Many-to-Many | `}o--o{` | Multiple records in table A can relate to multiple records in table B |

## Project Structure

```
sql_to_mermaid/
├── .venv/                 # Virtual environment (created automatically)
├── input.sql              # Input SQL schema file
├── input.example.sql       # Example SQL schema for testing
├── output.mermaid         # Generated Mermaid ERD file
├── main.py                # Main entry point with CLI
├── sql_parser.py          # SQL parsing logic
├── mermaid_generator.py   # Mermaid ERD generation logic
├── README.md              # This file
└── .gitignore            # Ignores .venv directory
```

## Limitations

- Currently optimized for PostgreSQL syntax
- Foreign key references to tables not in the input file will still be shown in relationships
- Complex nested data types may not be fully supported
- UNIQUE constraints are shown inline with column definitions

## Viewing Mermaid Diagrams

You can view the generated Mermaid ERD in:

1. **Mermaid Live Editor**: https://mermaid.live/
2. **GitHub**: Include the mermaid code in a markdown file with ` ```mermaid ` code block
3. **VS Code**: Install the "Mermaid Preview" extension
4. **Notion**: Paste the mermaid code in a mermaid block
5. **Other tools**: Any tool that supports Mermaid.js

## Development

### Running Tests

```bash
python main.py input.sql output.mermaid
```

### Module Documentation

- [`sql_parser.py`](sql_parser.py) - SQL parsing logic with data structures for Table, Column, PrimaryKey, and ForeignKey
- [`mermaid_generator.py`](mermaid_generator.py) - Mermaid ERD generation from parsed SQL schema
- [`main.py`](main.py) - CLI interface with argparse

## License

This project is provided as-is for educational and development purposes.
