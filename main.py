"""Simple command-line task tracker that stores tasks in a JSON file."""

import argparse
import json
import sys
import os
from pathlib import Path

DEFAULT_FILE = Path("tasks.json")


def load_tasks(path):
    """Return the saved tasks, or an empty list if no file exists yet."""
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path} is not valid JSON") from error


def save_tasks(path, tasks):
    path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def add_task(tasks, title):
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty")
    next_id = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": next_id, "title": title, "done": False}
    tasks.append(task)
    return task


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise ValueError(f"No task with ID {task_id}")


def complete_task(tasks, task_id):
    find_task(tasks, task_id)["done"] = True


def delete_task(tasks, task_id):
    tasks.remove(find_task(tasks, task_id))


def format_tasks(tasks):
    if not tasks:
        return "No tasks yet."
    return "\n".join(
        f"[{'x' if task['done'] else ' '}] {task['id']}: {task['title']}"
        for task in tasks
    )


def build_parser():
    parser = argparse.ArgumentParser(description="Simple task tracker")
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE, help="task file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("add", help="add a task").add_argument("title")
    commands.add_parser("list", help="view all tasks")
    done = commands.add_parser("done", help="mark a task as completed")
    done.add_argument("id", type=int)
    delete = commands.add_parser("delete", help="delete a task")
    delete.add_argument("id", type=int)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        tasks = load_tasks(args.file)
        if args.command == "list":
            print(format_tasks(tasks))
            return 0
        if args.command == "add":
            task = add_task(tasks, args.title)
            message = f"Added task {task['id']}"
        elif args.command == "done":
            complete_task(tasks, args.id)
            message = f"Completed task {args.id}"
        else:
            delete_task(tasks, args.id)
            message = f"Deleted task {args.id}"
        save_tasks(args.file, tasks)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
