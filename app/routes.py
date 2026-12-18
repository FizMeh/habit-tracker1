
from flask import Blueprint, request, jsonify
from app.models import get_db_connection

api = Blueprint("api", __name__)


@api.route("/habits", methods=["GET"])
def get_habits():
    conn = get_db_connection()
    habits = conn.execute("SELECT * FROM habits").fetchall()
    conn.close()

    return jsonify([dict(habit) for habit in habits])


@api.route("/habits", methods=["POST"])
def add_habit():
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"error": "Название привычки обязательно"}), 400

    conn = get_db_connection()

    cursor = conn.execute(
        "INSERT INTO habits (name, description) VALUES (?, ?)",
        (data["name"], data.get("description", ""))
    )

    conn.commit()
    habit_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": habit_id,
        "name": data["name"],
        "description": data.get("description", ""),
        "completed": 0
    }), 201


@api.route("/habits/<int:habit_id>", methods=["PUT"])
def update_habit(habit_id):
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"error": "Название привычки обязательно"}), 400

    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE habits SET name = ?, description = ? WHERE id = ?",
        (data["name"], data.get("description", ""), habit_id)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Привычка обновлена"}) if cursor.rowcount else (
        jsonify({"error": "Привычка не найдена"}), 404
    )


@api.route("/habits/<int:habit_id>", methods=["DELETE"])
def delete_habit(habit_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM habits WHERE id = ?", (habit_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Привычка не найдена"}), 404

    return jsonify({"message": "Привычка удалена"})


@api.route("/habits/<int:habit_id>/complete", methods=["PATCH"])
def complete_habit(habit_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE habits SET completed = 1 - completed WHERE id = ?",
        (habit_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Привычка не найдена"}), 404

    return jsonify({"message": "Статус выполнения изменён"})
