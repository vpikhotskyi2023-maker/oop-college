import json
import sqlite3

import pytest

from app import create_app, export_tasks, init_db


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


@pytest.mark.integration
def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json()["title"] == "Вивчити pytest"
    with sqlite3.connect(db_path) as connection:
        row = connection.execute("SELECT title FROM tasks").fetchone()
    assert row == ("Вивчити pytest",)
    assert json.loads(export_path.read_text(encoding="utf-8"))[0]["title"] == "Вивчити pytest"


@pytest.mark.integration
def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Перше завдання",
        "Друге завдання",
    ]


@pytest.mark.integration
def test_create_task_requires_title(resources):
    client, _, export_path = resources

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    assert not export_path.exists()


@pytest.mark.integration
def test_create_task_without_title_field(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"description": "Завдання без поля title"})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Поле title є обов'язковим"}
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks").fetchall()
    assert rows == []
    assert not export_path.exists()


@pytest.mark.integration
def test_two_tasks_order_in_db(resources):
    client, db_path, _ = resources
    first = client.post("/tasks", json={"title": "Перше завдання"})
    second = client.post("/tasks", json={"title": "Друге завдання"})

    assert first.status_code == 201
    assert second.status_code == 201
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    assert rows == [(1, "Перше завдання"), (2, "Друге завдання")]


@pytest.mark.integration
def test_export_tasks_empty_list(tmp_path):
    db_path = tmp_path / "empty.db"
    export_path = tmp_path / "empty.json"
    init_db(db_path)

    export_tasks(db_path, export_path)

    assert export_path.exists()
    assert json.loads(export_path.read_text(encoding="utf-8")) == []


@pytest.mark.integration
def test_corrupted_json_file(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "corrupted.json"
    init_db(db_path)
    export_path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        json.loads(export_path.read_text(encoding="utf-8"))

    export_tasks(db_path, export_path)
    assert json.loads(export_path.read_text(encoding="utf-8")) == []


@pytest.mark.integration
def test_delete_task(resources):
    client, db_path, export_path = resources
    first = client.post("/tasks", json={"title": "Перше завдання"})
    second = client.post("/tasks", json={"title": "Друге завдання"})
    first_id = first.get_json()["id"]
    second_id = second.get_json()["id"]

    response = client.delete(f"/tasks/{first_id}")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": first_id}
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    assert rows == [(second_id, "Друге завдання")]
    exported = json.loads(export_path.read_text(encoding="utf-8"))
    assert exported == [{"id": second_id, "title": "Друге завдання"}]
    get_response = client.get("/tasks")
    assert get_response.status_code == 200
    assert get_response.get_json() == [{"id": second_id, "title": "Друге завдання"}]


@pytest.mark.integration
def test_delete_nonexistent_task(resources):
    client, _, export_path = resources

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Завдання не знайдено"}
    assert not export_path.exists()
