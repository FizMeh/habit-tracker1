
from flask import Flask
from app.models import init_db
from app.routes import api


def create_app():
    app = Flask(__name__)

    init_db()

    app.register_blueprint(api)

    @app.route("/")
    def home():
        return {
            "message": "Habit Tracker API работает",
            "status": "success"
        }

    return app
