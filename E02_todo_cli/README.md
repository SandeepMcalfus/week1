# E02 – Class-based to-do CLI

A command-line to-do list built around a `Task` dataclass and a `TodoList` class. Tasks are saved to `todos.json` so they persist between runs.

## Run
```bash
python todo.py add "Finish E03" --priority high
python todo.py add "Read pandas docs"
python todo.py list          # pending tasks, high priority first
python todo.py done 1
python todo.py list --all    # include completed
python todo.py delete 2
```
Use `--file other.json` (before the command) to keep a separate list.

## Test
```bash
pip install pytest && pytest
```

## Design
- `Task` (dataclass): id, title, priority, done, created timestamp
- `TodoList`: load/save JSON, add, complete, delete, pending (sorted by priority)
- Errors (unknown id, empty title, corrupt file) print a message and exit non-zero.
