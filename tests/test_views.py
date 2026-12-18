from app.models import db, User, Message


# ---------- HTTP-статусы для анонима ----------

def test_public_pages_return_200(client):
    """Публичные страницы доступны гостю."""
    assert client.get("/").status_code == 200
    assert client.get("/search").status_code == 200
    assert client.get("/gallery").status_code == 200


def test_login_page_200(client):
    assert client.get("/login").status_code == 200


def test_register_page_200(client):
    assert client.get("/register").status_code == 200


def test_nonexistent_page_404(client):
    """Несуществующая страница — 404."""
    assert client.get("/no-such-page").status_code == 404


# ---------- Редиректы ----------

def test_login_redirects_to_index(client, user):
    resp = client.post("/login", data={"username": "alex", "password": "123456"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")


def test_logout_redirects(client, auth_client):
    resp = auth_client.get("/logout", follow_redirects=False)
    assert resp.status_code == 302


# ---------- CRUD через view ----------

def test_create_via_register_view(client, db_session):
    """CREATE: регистрация через view создаёт запись."""
    before = User.query.count()
    client.post("/register", data={
        "username": "cruduser",
        "email": "crud@mail.ru",
        "password": "123456",
    })
    assert User.query.count() == before + 1


def test_read_profile_view(auth_client):
    """READ: страница профиля доступна авторизованному."""
    resp = auth_client.get("/profile")
    assert resp.status_code == 200
    assert "Моя анкета".encode() in resp.data


def test_update_profile_view(auth_client, user, db_session):
    """UPDATE: сохранение анкеты меняет данные в БД."""
    auth_client.post("/profile", data={
        "age": 30,
        "city": "Санкт-Петербург",
        "about": "Люблю книги",
    }, follow_redirects=True)

    updated = User.query.get(user.id)
    assert updated.age == 30
    assert updated.city == "Санкт-Петербург"
    assert updated.about == "Люблю книги"


def test_create_and_read_message(auth_client, user, user2, db_session):
    """CREATE + READ: отправка сообщения через view и чтение диалога."""
    resp = auth_client.post(f"/messages/dialog/{user2.id}", data={
        "text": "Привет, Анна!"
    }, follow_redirects=True)
    assert resp.status_code == 200
    msg = Message.query.filter_by(sender_id=user.id, receiver_id=user2.id).first()
    assert msg is not None
    assert msg.text == "Привет, Анна!"


def test_delete_message_directly(db_session, user, user2):
    """DELETE: удаление сообщения из БД (проверяем ORM-удаление)."""
    m = Message(sender_id=user.id, receiver_id=user2.id, text="Удалить меня")
    db_session.session.add(m)
    db_session.session.commit()
    mid = m.id

    db_session.session.delete(m)
    db_session.session.commit()
    assert Message.query.get(mid) is None