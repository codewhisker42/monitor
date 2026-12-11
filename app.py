from flask import Flask, jsonify, request, session, url_for, redirect
from config import SECRET_KEY, DB_URI, API_KEY
from extensions import db
from routes.auth import auth_bp
from routes.api import api_bp
from routes.health import health_bp
from routes.monitor import monitor_bp
from utils.auth import require_key

def create_app():
    app = Flask(__name__)

    # Configuration
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = DB_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = False  # mettre True si HTTPS

    db.init_app(app)

    # Enregistrement des blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(monitor_bp)

    # Middleware "gatekeeper"
    @app.before_request
    def gatekeeper():
        endpoint = (request.endpoint or "").split(".")[-1]

        public_endpoints = {"login", "static", "mfa_setup"}
        api_endpoints = {"addDevice", "update"}

        if endpoint == "healthcheck" and request.remote_addr in {"127.0.0.1", "::1"}:
            return

        if endpoint in public_endpoints:
            return

        if endpoint in api_endpoints:
            if not require_key(request):
                return jsonify({"error": "Unauthorized"}), 401
            return

        if not session.get("user"):
            return redirect(url_for("auth.login"))

    return app

app = create_app()

if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000, debug=True)
