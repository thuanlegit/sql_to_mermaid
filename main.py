#!/usr/bin/env python3
"""
SQL to Mermaid ERD Converter

Converts SQL CREATE TABLE statements to Mermaid Entity Relationship Diagram syntax.
"""

import argparse
import sys
from pathlib import Path

from sql_parser import parse_sql_file
from mermaid_generator import generate_mermaid


def main():
    """Main entry point for the SQL to Mermaid converter."""
    parser = argparse.ArgumentParser(
        description='Convert SQL CREATE TABLE statements to Mermaid ERD syntax',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py input.sql output.mermaid
  python main.py schema.sql
  python main.py --input input.sql --output diagram.mermaid
        """
    )

    parser.add_argument(
        'input',
        help='Input SQL file path'
    )

    parser.add_argument(
        'output',
        nargs='?',
        help='Output Mermaid file path (default: output.mermaid)'
    )

    parser.add_argument(
        '-i', '--input',
        dest='input_file',
        help='Input SQL file path (alternative positional argument)'
    )

    parser.add_argument(
        '-o', '--output',
        dest='output_file',
        help='Output Mermaid file path (alternative positional argument)'
    )

    parser.add_argument(
        '--light-mode',
        action='store_true',
        help='Include Mermaid light theme configuration in output'
    )

    args = parser.parse_args()

    # Determine input file
    input_file = args.input_file or args.input

    # Determine output file
    if args.output_file:
        output_file = args.output_file
    elif args.output:
        output_file = args.output
    else:
        output_file = 'output.mermaid'

    # Validate input file exists
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"Error: Input file '{input_file}' not found.", file=sys.stderr)
        sys.exit(1)

    if not input_path.is_file():
        print(f"Error: '{input_file}' is not a file.", file=sys.stderr)
        sys.exit(1)

    try:
        # Parse SQL file
        print(f"Parsing SQL file: {input_file}")
        tables = parse_sql_file(input_file)

        if not tables:
            print("Warning: No tables found in the SQL file.", file=sys.stderr)
        else:
            print(f"Found {len(tables)} table(s)")

        # Generate Mermaid ERD
        mermaid_content = generate_mermaid(tables, light_mode=args.light_mode)

        # Write output file
        output_path = Path(output_file)
        output_path.write_text(mermaid_content, encoding='utf-8')

        print(f"Mermaid ERD written to: {output_file}")

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"Error: Permission denied - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
