from app.models import User, Message


def test_password_is_hashed(db_session):
    """Пароль хранится в виде хеша, а не открытым текстом."""
    u = User(username="hashuser", email="hash@mail.ru", role="user")
    u.set_password("123456")
    db_session.session.add(u)
    db_session.session.commit()

    assert u.password_hash != "123456"
    assert "123456" not in u.password_hash
    assert u.check_password("123456") is True
    assert u.check_password("wrong") is False


def test_sql_injection_in_search(client, db_session):
    """SQL-инъекция в поиске не ломает приложение."""
    u = User(username="safeuser", email="safe@mail.ru", role="user", city="Москва", age=25)
    u.set_password("123456")
    db_session.session.add(u)
    db_session.session.commit()

    resp = client.get("/search?city=' OR 1=1 --")
    assert resp.status_code == 200
    # Инъекция не должна вернуть всех пользователей
    assert b"safeuser" not in resp.data


def test_xss_escaped_in_message(auth_client, user, user2, db_session):
    """XSS в сообщении экранируется — script не попадает в ответ как тег."""
    payload = "<script>alert('XSS')</script>"
    auth_client.post(f"/messages/dialog/{user2.id}", data={"text": payload})

    resp = auth_client.get(f"/messages/dialog/{user2.id}")
    assert b"<script>alert" not in resp.data
    assert b"&lt;script&gt;" in resp.data


def test_xss_escaped_in_username(db_session):
    """XSS в имени пользователя экранируется при выводе в поиске."""
    from app import create_app
    # Проверяем через прямое создание записи с HTML
    u = User(username="<b>bad</b>", email="bad@mail.ru", role="user", city="Москва")
    u.set_password("123456")
    db_session.session.add(u)
    db_session.session.commit()

    client = create_app().test_client()
    resp = client.get("/search?city=Москва")
    assert b"<b>bad</b>" not in resp.data
    assert b"&lt;b&gt;" in resp.data