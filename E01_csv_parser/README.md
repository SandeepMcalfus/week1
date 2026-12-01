# E01 – CSV parser with summary stats

Reads any CSV with a header row and prints per-column stats using only the standard library (`csv`, `statistics`, `argparse`).

- Numeric columns: count, missing, min, max, mean, median, stdev
- Text columns: count, missing, unique values, most common value

## Run
```bash
python csv_stats.py sample.csv
python csv_stats.py data.tsv --delimiter $'\t'
```

## Test
```bash
pip install pytest && pytest
```

## Notes
- Blank cells count as missing and are ignored in the stats.
- A column is numeric only if every non-blank value parses as a number.
- Missing file / bad CSV exits with a clear error message instead of a traceback.
