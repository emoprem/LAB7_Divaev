import pytest
from app import create_app
from app.models import db, User, Profile, Message


@pytest.fixture(scope="session")
def app():
    import os
    os.environ["DATABASE_URL"] = "postgresql://loveuser:lovepass@db:5432/lovedb_test"

    application = create_app()
    application.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": os.environ["DATABASE_URL"],
    })

    with application.app_context():
        db.drop_all()
        db.create_all()
        yield application
        db.drop_all()


@pytest.fixture(scope="function")
def db_session(app):
    """Чистая БД перед каждым тестом."""
    with app.app_context():
        db.session.remove()
        db.drop_all()
        db.create_all()
        yield db
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app, db_session):
    """Тестовый клиент — зависит от db_session, чтобы таблицы существовали."""
    return app.test_client()


@pytest.fixture
def user(db_session):
    u = User(username="alex", email="alex@mail.ru", role="user", age=25, city="Москва")
    u.set_password("123456")
    db_session.session.add(u)
    db_session.session.commit()
    return u


@pytest.fixture
def admin(db_session):
    a = User(username="admin", email="admin@loveconnect.ru", role="admin")
    a.set_password("admin123")
    db_session.session.add(a)
    db_session.session.commit()
    return a


@pytest.fixture
def user2(db_session):
    u = User(username="anna", email="anna@mail.ru", role="user", age=24, city="Москва")
    u.set_password("123456")
    db_session.session.add(u)
    db_session.session.commit()
    return u


@pytest.fixture
def auth_client(client, user):
    client.post("/login", data={"username": "alex", "password": "123456"})
    return client


@pytest.fixture
def admin_client(client, admin):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    return client