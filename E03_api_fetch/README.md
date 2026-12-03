# E03 – REST API fetch-and-save script

Fetches JSON from a REST API with `requests` and saves it to `output/data.json` and `output/data.csv`.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
python fetch_save.py                       # JSONPlaceholder /posts
python fetch_save.py --limit 10
python fetch_save.py --url https://jsonplaceholder.typicode.com/users --out users
```

## Test (no network needed – requests is mocked)
```bash
pip install pytest && pytest
```

## Error handling
- Timeout (10s) on every request
- Retries up to 3 times with exponential backoff on connection errors, timeouts and 5xx
- 4xx errors fail immediately (retrying won't help)
- Nested values (dicts/lists) are JSON-encoded in the CSV
