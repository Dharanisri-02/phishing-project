import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from database import init_db
from routes.api import api_bp


load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "development-only-key"),
        DATABASE_PATH=os.getenv("DATABASE_PATH", "backend/data/phishguard.db"),
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_CONTENT_LENGTH", "5242880")),
    )

    if test_config:
        app.config.update(test_config)

    allowed_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    CORS(
        app,
        resources={r"/api/*": {"origins": [origin.strip() for origin in allowed_origins]}},
        supports_credentials=True,
    )

    init_db(app.config["DATABASE_PATH"])
    app.register_blueprint(api_bp)

    @app.errorhandler(413)
    def file_too_large(_error):
        return jsonify({"error": "Uploaded file exceeds the size limit"}), 413

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Endpoint not found"}), 404

    @app.errorhandler(500)
    def server_error(_error):
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error"}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

