
import pytest
from app import create_app
import app.models as models


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        models, "DATABASE", str(tmp_path / "test_habits.db")
    )

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json["status"] == "success"


def test_get_habits(client):
    response = client.get("/habits")
    assert response.status_code == 200
    assert response.json == []


def test_add_habit(client):
    response = client.post("/habits", json={
        "name": "Спорт",
        "description": "Тренироваться каждый день"
    })

    assert response.status_code == 201
    assert response.json["name"] == "Спорт"


def test_add_habit_without_name(client):
    response = client.post("/habits", json={
        "description": "Описание"
    })

    assert response.status_code == 400


def test_update_habit(client):
    habit = client.post("/habits", json={
        "name": "Чтение"
    }).json

    response = client.put(
        f"/habits/{habit['id']}",
        json={"name": "Читать книги"}
    )

    assert response.status_code == 200
    assert response.json["message"] == "Привычка обновлена"


def test_delete_habit(client):
    habit = client.post("/habits", json={
        "name": "Бег"
    }).json

    response = client.delete(f"/habits/{habit['id']}")

    assert response.status_code == 200
    assert response.json["message"] == "Привычка удалена"


def test_complete_habit(client):
    habit = client.post("/habits", json={
        "name": "Зарядка"
    }).json

    response = client.patch(
        f"/habits/{habit['id']}/complete"
    )

    assert response.status_code == 200

    habits = client.get("/habits").json
    assert habits[0]["completed"] == 1


def test_update_missing_habit(client):
    response = client.put(
        "/habits/999",
        json={"name": "Несуществующая"}
    )

    assert response.status_code == 404


def test_delete_missing_habit(client):
    response = client.delete("/habits/999")

    assert response.status_code == 404
