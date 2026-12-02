import pytest
from todo import TodoList


def test_add_complete_delete(tmp_path):
    """Full flow: pending() puts high priority first, a completed task is
    still done after saving and reloading, and a deleted id can't be found."""
    f = tmp_path / "t.json"
    todo = TodoList(f)
    todo.add("low one", "low"); todo.add("urgent", "high")
    assert [t.title for t in todo.pending()] == ["urgent", "low one"]
    todo.complete(1); todo.save()
    reloaded = TodoList(f)
    assert reloaded.get(1).done
    reloaded.delete(2)
    with pytest.raises(KeyError):
        reloaded.get(2)


def test_rejects_empty(tmp_path):
    """A title that is only spaces is rejected with ValueError."""
    with pytest.raises(ValueError):
        TodoList(tmp_path / "t.json").add("  ")
