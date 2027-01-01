
import pytest

from website import create_app, db
from website.models import User
from werkzeug.security import generate_password_hash


@pytest.fixture
def app(tmp_path):
    database_file = tmp_path / "test.db"

    upload_folder = tmp_path / "uploads"

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_file.as_posix()}",
        "UPLOAD_FOLDER": str(upload_folder),
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.drop_all()
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def create_user(app):
    def _create_user(username, password="Password123!", role="user"):
        with app.app_context():
            user = User(
                username=username,
                password=generate_password_hash(password),
                role=role
            )
            db.session.add(user)
            db.session.commit()
            return user.id

    return _create_user