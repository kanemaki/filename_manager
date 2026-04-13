import os

from flask import Flask

from config import config_by_name
from .extensions import db
from .routes.main import main_bp



def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)

    env_name = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config_by_name.get(env_name, config_by_name["development"]))

    db.init_app(app)

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app
