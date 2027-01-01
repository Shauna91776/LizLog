
import os
from pathlib import Path

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from datetime import timedelta

db = SQLAlchemy()
csrf = CSRFProtect()



def create_app(test_config=None):
    app = Flask(__name__)
    
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
    

    # Secure session cookie configuration
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SECURE"] = (
        os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"
    )
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes =30)
    app.config["SESSION_REFRESH_EACH_REQUEST"] = True

    # Default development database
    database_path = Path(app.root_path).parent / "lizlog_flask.db"
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"sqlite:///{database_path.as_posix()}"
    )
    
    # Image upload configuration
    app.config["UPLOAD_FOLDER"] = str(
        Path(app.instance_path) / "uploads"
    )

    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    # Override defaults when running tests
    if test_config:
        app.config.update(test_config)
        
    # Create the upload folder if it does not exist
    Path(app.config["UPLOAD_FOLDER"]).mkdir(
        parents=True,
        exist_ok=True
)
        
        
    # Ensure a secret key is always configured
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY environment variable must be set.")

    # Initialise extensions
    db.init_app(app)
    csrf.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    # Import models and create database tables
    from .models import User, Issue

    with app.app_context():
        db.create_all()

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from .auth import auth
    app.register_blueprint(auth, url_prefix="/")

    from .views import views
    app.register_blueprint(views)

    from .admin import admin
    app.register_blueprint(admin)

    return app
