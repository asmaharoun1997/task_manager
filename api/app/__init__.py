import os

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .models import db


def create_app():
    """Application factory : construit et configure l'application Flask."""
    app = Flask(__name__)

    # L'URL de la base vient de l'environnement (fournie par docker-compose).
    # Valeur de repli en SQLite pour pouvoir lancer l'appli/les tests en local.
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///local.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    # Erreurs renvoyées en JSON (et non en HTML) : c'est une API REST.
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return jsonify(error=error.description), error.code

    # Création des tables au démarrage (suffisant pour un projet pédagogique ;
    # en production on utiliserait des migrations, ex. Alembic).
    with app.app_context():
        db.create_all()

    return app
