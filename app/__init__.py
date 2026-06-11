from flask import Flask
from .config import Config
from .extensions import db, migrate, jwt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    from app.models import organization
    from app.models import user
    
    @app.route("/")
    def home():
        return {"message": "Welcome to the Flask API"}
    
    return app