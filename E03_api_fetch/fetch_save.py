"""E03 - REST API fetch-and-save script.

Fetches JSON from a REST endpoint (default: JSONPlaceholder posts),
handles errors/retries, and saves the result as JSON and CSV.

Usage: python fetch_save.py [--url URL] [--out output] [--limit N]
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

import requests

DEFAULT_URL = "https://jsonplaceholder.typicode.com/posts"


def fetch_json(url, params=None, retries=3, timeout=10, backoff=1.0):
    """GET a URL and return the parsed JSON, retrying on temporary failures.

    Retry rules:
        - Connection errors, timeouts and 5xx server errors are retried,
          because they are often temporary.
        - 4xx client errors (e.g. 404 Not Found) are raised straight away,
          because sending the same request again won't change the result.
        - Waits between attempts double each time (exponential backoff):
          with backoff=1.0 that is 1s, then 2s, then 4s ...

    Args:
        url: the API endpoint to call.
        params: optional dict of query-string parameters.
        retries: maximum number of attempts in total.
        timeout: seconds to wait for each response before giving up.
        backoff: base wait time in seconds between attempts.

    Returns:
        The response body decoded from JSON (usually a list or dict).

    Raises:
        requests.HTTPError: for 4xx responses.
        RuntimeError: if every attempt failed with a retryable error.
        ValueError: if the response body is not valid JSON.
    """
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, params=params, timeout=timeout)
            if resp.status_code >= 500:
                raise requests.HTTPError(f"Server error {resp.status_code}", response=resp)
            resp.raise_for_status()  # raises HTTPError for 4xx
            return resp.json()
        except requests.HTTPError as e:
            if e.response is not None and e.response.status_code < 500:
                raise  # client errors won't fix themselves
            last_error = e
        except (requests.ConnectionError, requests.Timeout) as e:
            last_error = e
        # Don't sleep after the final attempt - just fall through and fail.
        if attempt < retries:
            time.sleep(backoff * 2 ** (attempt - 1))
    raise RuntimeError(f"Failed after {retries} attempts: {last_error}")


def save_json(data, path):
    """Save data to a JSON file with indentation so it's easy to read.

    Args:
        data: any JSON-serialisable value (list, dict, ...).
        path: Path of the file to write. Existing content is replaced.

    ensure_ascii=False keeps non-English characters as they are instead
    of turning them into \\u escape codes.
    """
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def save_csv(records, path):
    """Save a list of dicts to a CSV file.

    - The header is every key found in any record, sorted alphabetically,
      so records with different keys still fit in one table (missing
      values are left blank).
    - Values that are dicts or lists (nested data) are stored as JSON text,
      because a CSV cell can only hold a flat value.
    - An empty list produces an empty file.

    Args:
        records: list of dicts, one per row.
        path: Path of the file to write. Existing content is replaced.
    """
    if not records:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({k for r in records for k in r})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            w.writerow({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in r.items()})


def main(argv=None):
    """Command-line entry point.

    Steps:
        1. Read --url, --out and --limit from the command line.
        2. Fetch the JSON with fetch_json().
        3. If the API returned a single object, wrap it in a list so it
           can be saved the same way as a list of records.
        4. Keep only the first N records if --limit was given.
        5. Create the output folder and write data.json and data.csv.

    Args:
        argv: list of arguments to parse. None means "use sys.argv";
            tests can pass a list instead.

    Exits with a one-line error message if the request fails.
    """
    p = argparse.ArgumentParser(description="Fetch JSON from an API and save it")
    p.add_argument("--url", default=DEFAULT_URL)
    p.add_argument("--out", default="output", help="output folder")
    p.add_argument("--limit", type=int, help="keep only the first N records")
    args = p.parse_args(argv)

    try:
        data = fetch_json(args.url)
    except (requests.RequestException, RuntimeError, ValueError) as e:
        sys.exit(f"Error fetching {args.url}: {e}")

    records = data if isinstance(data, list) else [data]
    if args.limit:
        records = records[: args.limit]

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    save_json(records, out / "data.json")
    save_csv(records, out / "data.csv")
    print(f"Saved {len(records)} records to {out}/data.json and {out}/data.csv")


if __name__ == "__main__":
    main()
