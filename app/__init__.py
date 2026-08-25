from flask import Flask, jsonify, render_template, request

from . import db
from .config import Config
from .errors import AppError


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.register(app)

    from .blueprints import api, auth, dashboard, products

    app.register_blueprint(auth.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(products.bp)
    app.register_blueprint(api.bp)

    register_error_handlers(app)

    @app.template_filter("money")
    def money(value):
        return f"{value:,.2f} EUR".replace(",", " ")

    return app


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": error.message}), error.status_code
        return render_template("error.html", message=error.message), error.status_code

    @app.errorhandler(404)
    def handle_404(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Not found"}), 404
        return render_template("error.html", message="Page not found."), 404

    @app.errorhandler(500)
    def handle_500(error):
        app.logger.exception("Unhandled error on %s", request.path)
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error"}), 500
        return render_template("error.html", message="Something went wrong."), 500
