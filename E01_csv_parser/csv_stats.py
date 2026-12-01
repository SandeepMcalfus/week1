"""E01 - CSV parser with summary stats.

Usage: python csv_stats.py data.csv [--delimiter ,]
Prints count / missing / min / max / mean / median / stdev for numeric
columns and count / unique / top value for text columns.
"""
import argparse
import csv
import statistics
import sys
from collections import Counter


def to_number(value):
    """Try to turn a cell value into a float.

    Args:
        value: the raw cell text, e.g. "42", "3.5" or "abc".

    Returns:
        The value as a float if it looks like a number, otherwise None.
        Returning None (instead of raising) lets the caller check a whole
        column in one go and decide if it is numeric or text.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_csv(path, delimiter=","):
    """Read a CSV file and return its header and rows.

    Args:
        path: path to the CSV file.
        delimiter: the character that separates columns ("," by default,
            pass "\\t" for tab-separated files).

    Returns:
        A tuple (columns, rows):
        - columns is the list of header names from the first line.
        - rows is a list of dicts, one per data line, mapping
          column name -> cell text.

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if the file is empty / has no header row.
    """
    # newline="" is what the csv module expects, so quoted values that
    # contain line breaks are read correctly.
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        if not reader.fieldnames:
            raise ValueError("CSV has no header row")
        return reader.fieldnames, list(reader)


def summarize(columns, rows):
    """Work out summary statistics for every column.

    For each column the blank cells are counted as "missing" and left out.
    If every remaining value is a number, the column is treated as numeric;
    otherwise it is treated as text.

    Args:
        columns: list of column names (from load_csv).
        rows: list of row dicts (from load_csv).

    Returns:
        A dict mapping column name -> stats dict.
        Numeric columns: type, count, missing, min, max, mean, median, stdev.
        Text columns: type, count, missing, unique, top, top_count.
    """
    summary = {}
    for col in columns:
        # `or ""` handles short rows where the cell is None.
        values = [(r.get(col) or "").strip() for r in rows]
        present = [v for v in values if v != ""]
        missing = len(values) - len(present)
        numbers = [to_number(v) for v in present]

        if present and all(n is not None for n in numbers):
            summary[col] = {
                "type": "numeric", "count": len(numbers), "missing": missing,
                "min": min(numbers), "max": max(numbers),
                "mean": statistics.mean(numbers),
                "median": statistics.median(numbers),
                # stdev needs at least 2 values, so use 0.0 for a single value.
                "stdev": statistics.stdev(numbers) if len(numbers) > 1 else 0.0,
            }
        else:
            # most_common(1) gives [(value, how_many)] for the most frequent value.
            top, top_n = Counter(present).most_common(1)[0] if present else ("", 0)
            summary[col] = {
                "type": "text", "count": len(present), "missing": missing,
                "unique": len(set(present)), "top": top, "top_count": top_n,
            }
    return summary


def print_summary(summary, n_rows):
    """Print the stats from summarize() in a readable format.

    Args:
        summary: the dict returned by summarize().
        n_rows: total number of data rows in the file (shown at the top).

    Numbers are rounded to 2 decimal places for display only; the values
    in `summary` are not changed.
    """
    print(f"Rows: {n_rows}\n")
    for col, s in summary.items():
        print(f"[{col}] ({s['type']})")
        if s["type"] == "numeric":
            print(f"  count={s['count']} missing={s['missing']} min={s['min']:.2f} "
                  f"max={s['max']:.2f} mean={s['mean']:.2f} median={s['median']:.2f} "
                  f"stdev={s['stdev']:.2f}")
        else:
            print(f"  count={s['count']} missing={s['missing']} unique={s['unique']} "
                  f"top='{s['top']}' ({s['top_count']}x)")


def main(argv=None):
    """Command-line entry point.

    Reads the file path and optional --delimiter from the command line,
    loads the CSV, and prints the summary.

    Args:
        argv: list of arguments to parse. None means "use sys.argv", which
            is the normal case; tests can pass a list instead.

    Exits with a short error message (instead of a full traceback) if the
    file is missing or can't be read as CSV.
    """
    p = argparse.ArgumentParser(description="Summary stats for a CSV file")
    p.add_argument("path")
    p.add_argument("--delimiter", default=",")
    args = p.parse_args(argv)
    try:
        columns, rows = load_csv(args.path, args.delimiter)
    except FileNotFoundError:
        sys.exit(f"Error: file not found: {args.path}")
    except (ValueError, csv.Error, UnicodeDecodeError) as e:
        sys.exit(f"Error reading CSV: {e}")
    print_summary(summarize(columns, rows), len(rows))


if __name__ == "__main__":
    main()
