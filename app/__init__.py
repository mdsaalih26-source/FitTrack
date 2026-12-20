from flask import Flask
from pathlib import Path
from .database import db

def create_app():
    project_folder = Path(__file__).resolve().parent.parent

    app = Flask(
        __name__,
        template_folder=str(project_folder / "templates"),
        static_folder=str(project_folder / "static")
    )

    app.config["SECRET_KEY"] = "fittrack-secret-key"
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///" + (project_folder / "fittrack.db").as_posix()
    )

    db.init_app(app)

    from . import models

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return "FitTrack is running!"

    return app