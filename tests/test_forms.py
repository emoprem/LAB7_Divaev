from app.models import User


def test_register_valid_data(client, db_session):
    """Регистрация с корректными данными создаёт пользователя и редиректит."""
    resp = client.post("/register", data={
        "username": "newuser",
        "email": "newuser@mail.ru",
        "password": "123456",
    }, follow_redirects=True)

    assert resp.status_code == 200
    assert User.query.filter_by(username="newuser").first() is not None


def test_register_duplicate_username(client, user, db_session):
    """Регистрация с занятым логином не создаёт дубль."""
    resp = client.post("/register", data={
        "username": "alex",
        "email": "other@mail.ru",
        "password": "123456",
    }, follow_redirects=True)

    assert (b"already" in resp.data.lower()
            or "существует".encode() in resp.data.lower()
            or "занят".encode() in resp.data.lower())
    assert User.query.filter_by(username="alex").count() == 1


def test_register_empty_fields(client, db_session):
    """Пустые поля — регистрация не проходит."""
    resp = client.post("/register", data={
        "username": "",
        "email": "",
        "password": "",
    }, follow_redirects=True)

    assert resp.status_code == 200
    assert User.query.count() == 0


def test_register_short_password(client, db_session):
    """Слишком короткий пароль — регистрация не проходит."""
    resp = client.post("/register", data={
        "username": "shortpass",
        "email": "short@mail.ru",
        "password": "12",
    }, follow_redirects=True)

    assert User.query.filter_by(username="shortpass").first() is None


def test_login_valid_credentials(client, user):
    """Вход с правильными данными — редирект на главную."""
    resp = client.post("/login", data={
        "username": "alex",
        "password": "123456",
    }, follow_redirects=False)

    assert resp.status_code == 302
    assert "/" in resp.headers["Location"] or "index" in resp.headers["Location"]


def test_login_invalid_credentials(client, user):
    """Вход с неверным паролем — пользователь не залогинен."""
    resp = client.post("/login", data={
        "username": "alex",
        "password": "wrongpass",
    }, follow_redirects=True)

    assert resp.status_code == 200