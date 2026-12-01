from csv_stats import load_csv, summarize


def test_summary():
    """sample.csv: age is numeric (max 41), salary has 1 blank cell, and
    Engineering is the most common department."""
    cols, rows = load_csv("sample.csv")
    s = summarize(cols, rows)
    assert s["age"]["type"] == "numeric" and s["age"]["max"] == 41
    assert s["salary"]["missing"] == 1
    assert s["department"]["top"] == "Engineering"
