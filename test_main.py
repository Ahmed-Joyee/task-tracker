import pytest

from main import add_task, complete_task, delete_task, load_tasks, main, save_tasks


def test_add_task_assigns_increasing_ids():
    tasks = []
    add_task(tasks, "first")
    add_task(tasks, "second")
    assert [task["id"] for task in tasks] == [1, 2]
    assert tasks[0]["done"] is False


def test_add_task_rejects_blank_title():
    with pytest.raises(ValueError):
        add_task([], "   ")


def test_complete_task():
    tasks = []
    add_task(tasks, "write report")
    complete_task(tasks, 1)
    assert tasks[0]["done"] is True


def test_delete_task():
    tasks = []
    add_task(tasks, "first")
    add_task(tasks, "second")
    delete_task(tasks, 1)
    assert [task["title"] for task in tasks] == ["second"]


@pytest.mark.parametrize("action", [complete_task, delete_task])
def test_unknown_id_is_rejected(action):
    with pytest.raises(ValueError):
        action([], 99)


def test_save_and_load(tmp_path):
    path = tmp_path / "tasks.json"
    tasks = [{"id": 1, "title": "persist me", "done": False}]
    save_tasks(path, tasks)
    assert load_tasks(path) == tasks


def test_load_missing_file(tmp_path):
    assert load_tasks(tmp_path / "none.json") == []


def test_cli_add_then_list(tmp_path, capsys):
    path = str(tmp_path / "tasks.json")
    assert main(["--file", path, "add", "demo"]) == 0
    assert main(["--file", path, "list"]) == 0
    assert "[ ] 1: demo" in capsys.readouterr().out


def test_cli_reports_corrupt_file(tmp_path, capsys):
    path = tmp_path / "tasks.json"
    path.write_text("{broken", encoding="utf-8")
    assert main(["--file", str(path), "list"]) == 1
    assert "not valid JSON" in capsys.readouterr().err
