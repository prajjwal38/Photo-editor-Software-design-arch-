# filename: app.py
from flask import Flask
from config import UPLOAD_FOLDER, PROCESSED_FOLDER, SECRET_KEY, MAX_CONTENT_LENGTH
from interfaces.web.controllers import web_blueprint


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
    app.config["PROCESSED_FOLDER"] = PROCESSED_FOLDER
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

    app.register_blueprint(web_blueprint)

    return app


if __name__ == "__main__":
    app = create_app()
    # debug=True only for development
    app.run(host="127.0.0.1", port=5000, debug=True)
