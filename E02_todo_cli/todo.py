"""E02 - Class-based to-do CLI with JSON persistence.

Usage:
  python todo.py add "Buy milk" [--priority high]
  python todo.py list [--all]
  python todo.py done 1
  python todo.py delete 1
"""
import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

# Allowed priority values, from lowest to highest.
PRIORITIES = ("low", "medium", "high")


@dataclass
class Task:
    """One item on the to-do list.

    Attributes:
        id: unique number used to refer to the task (e.g. `done 3`).
        title: what needs to be done.
        priority: "low", "medium" or "high" (default "medium").
        done: True once the task has been completed.
        created: when the task was added, as an ISO date-time string.
            default_factory is used so the time is taken when each Task is
            created, not once when the class is defined.
    """
    id: int
    title: str
    priority: str = "medium"
    done: bool = False
    created: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


class TodoList:
    """A list of Task objects that is stored in a JSON file.

    Tasks are loaded from the file when the object is created. Changes
    (add / complete / delete) only happen in memory until save() is called.
    """

    def __init__(self, path="todos.json"):
        """Create the list and load any existing tasks.

        Args:
            path: JSON file to read from and save to. If it doesn't exist
                yet, the list simply starts empty.
        """
        self.path = Path(path)
        self.tasks = self._load()

    def _load(self):
        """Read tasks from the JSON file.

        Returns:
            A list of Task objects, or an empty list if the file doesn't exist.

        Raises:
            ValueError: if the file isn't valid JSON or the data doesn't
                match the Task fields.
        """
        if not self.path.exists():
            return []
        try:
            # Each saved dict is turned back into a Task with Task(**dict).
            return [Task(**t) for t in json.loads(self.path.read_text(encoding="utf-8"))]
        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError(f"Corrupt todo file {self.path}: {e}")

    def save(self):
        """Write all tasks to the JSON file, replacing its old contents.

        asdict() turns each Task into a plain dict so json can store it.
        """
        self.path.write_text(json.dumps([asdict(t) for t in self.tasks], indent=2), encoding="utf-8")

    def add(self, title, priority="medium"):
        """Add a new task to the list.

        The new id is one more than the highest existing id (or 1 for the
        first task), so ids stay unique even after deletes.

        Args:
            title: task description. Leading/trailing spaces are removed.
            priority: one of PRIORITIES.

        Returns:
            The Task that was created.

        Raises:
            ValueError: if the title is empty or the priority is not allowed.
        """
        if not title.strip():
            raise ValueError("Title cannot be empty")
        if priority not in PRIORITIES:
            raise ValueError(f"Priority must be one of {PRIORITIES}")
        task = Task(id=max((t.id for t in self.tasks), default=0) + 1, title=title.strip(), priority=priority)
        self.tasks.append(task)
        return task

    def get(self, task_id):
        """Find a task by its id.

        Args:
            task_id: the id to look for.

        Returns:
            The matching Task.

        Raises:
            KeyError: if no task has that id.
        """
        for t in self.tasks:
            if t.id == task_id:
                return t
        raise KeyError(f"No task with id {task_id}")

    def complete(self, task_id):
        """Mark a task as done.

        Args:
            task_id: id of the task to complete.

        Returns:
            The updated Task.

        Raises:
            KeyError: if no task has that id.
        """
        task = self.get(task_id)
        task.done = True
        return task

    def delete(self, task_id):
        """Remove a task from the list.

        Args:
            task_id: id of the task to delete.

        Returns:
            The Task that was removed (so the caller can show its title).

        Raises:
            KeyError: if no task has that id.
        """
        task = self.get(task_id)
        self.tasks.remove(task)
        return task

    def pending(self):
        """Return the tasks that are not done yet, most important first.

        Tasks are sorted by priority (high, then medium, then low) and,
        for the same priority, by id so older tasks come first.

        Returns:
            A new sorted list of Task objects.
        """
        # Builds {"high": 0, "medium": 1, "low": 2} so a lower number sorts first.
        order = {p: i for i, p in enumerate(reversed(PRIORITIES))}
        return sorted((t for t in self.tasks if not t.done), key=lambda t: (order[t.priority], t.id))


def main(argv=None):
    """Command-line entry point.

    Sub-commands:
        add TITLE [--priority low|medium|high]  add a task
        list [--all]                            show pending (or all) tasks
        done ID                                 mark a task as completed
        delete ID                               remove a task

    The global option --file chooses which JSON file to use.

    Args:
        argv: list of arguments to parse. None means "use sys.argv";
            tests can pass a list instead.

    Any KeyError / ValueError (unknown id, empty title, corrupt file) is
    shown as a one-line error and the program exits with a non-zero code.
    """
    p = argparse.ArgumentParser(description="Simple to-do list")
    p.add_argument("--file", default="todos.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("title"); a.add_argument("--priority", default="medium", choices=PRIORITIES)
    l = sub.add_parser("list"); l.add_argument("--all", action="store_true")
    # "done" and "delete" both take a single task id.
    for name in ("done", "delete"):
        sub.add_parser(name).add_argument("id", type=int)
    args = p.parse_args(argv)

    try:
        todo = TodoList(args.file)
        if args.cmd == "add":
            t = todo.add(args.title, args.priority); print(f"Added #{t.id}: {t.title}")
        elif args.cmd == "done":
            t = todo.complete(args.id); print(f"Completed #{t.id}: {t.title}")
        elif args.cmd == "delete":
            t = todo.delete(args.id); print(f"Deleted #{t.id}: {t.title}")
        elif args.cmd == "list":
            tasks = todo.tasks if args.all else todo.pending()
            if not tasks:
                print("Nothing to do.")
            for t in tasks:
                print(f"{'[x]' if t.done else '[ ]'} #{t.id} ({t.priority}) {t.title}")
        todo.save()
    except (KeyError, ValueError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
