"""Application factory (creates and wires the Flask app)."""
from flask import Flask, g
from config import Config
from models.db import close_db, init_db
from controllers import auth, customer, mechanic, admin
from controllers.helpers import load_current_user


def create_app(config=Config):
    app = Flask(__name__)
    app.config.from_object(config)
    app.teardown_appcontext(close_db)
    app.before_request(load_current_user)
    for module in (auth, customer, mechanic, admin):
        app.register_blueprint(module.bp)

    @app.context_processor
    def inject_user():
        return {"current_user": g.get("user")}

    with app.app_context():
        init_db()
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
