import os

from flask import Flask
from dotenv import load_dotenv


def create_app():
    load_dotenv()

    app = Flask(__name__, instance_relative_config=False)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-change-me")

    from .routes import bp as routes_bp

    app.register_blueprint(routes_bp)

    return app

