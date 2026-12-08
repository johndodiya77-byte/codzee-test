"""Tiny in-memory task list used for Codzee practice."""

_tasks: list[dict] = []
_next_id = 1


def add_task(title: str) -> dict:
    """Add a task and return it. (A practice branch will add validation.)"""
    global _next_id
    if not isinstance(title, str):
        raise TypeError("title must be text")
    if not title.strip() or len(title) > 120:
        raise ValueError("title must contain 1 to 120 non-space characters")
    task = {"id": _next_id, "title": title, "done": False}
    _tasks.append(task)
    _next_id += 1
    return task


def list_tasks() -> list[dict]:
    """Return a copy of all tasks."""
    return [task.copy() for task in _tasks]


def complete_task(task_id: int) -> bool:
    """Mark a task complete; return whether it existed."""
    for task in _tasks:
        if task["id"] == task_id:
            task["done"] = True
            return True
    return False


def clear_tasks() -> None:
    """Reset state for examples and tests."""
    global _next_id
    _tasks.clear()
    _next_id = 1
