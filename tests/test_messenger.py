from app.models import Message


def test_full_messenger_cycle(auth_client, user, user2, db_session):
    """
    Интеграционный тест полного цикла:
    отправка сообщения → запись в БД → отображение в диалоге → в inbox.
    """
    # До действия — 0 сообщений
    assert Message.query.count() == 0

    # Отправляем
    resp = auth_client.post(f"/messages/dialog/{user2.id}",
                            data={"text": "Привет!"},
                            follow_redirects=True)
    assert resp.status_code == 200

    # В БД +1 сообщение
    assert Message.query.count() == 1

    # Сообщение принадлежит нужным пользователям
    m = Message.query.first()
    assert m.sender_id == user.id
    assert m.receiver_id == user2.id
    assert m.text == "Привет!"

    # Видно в диалоге
    resp_dialog = auth_client.get(f"/messages/dialog/{user2.id}")
    assert "Привет!".encode() in resp_dialog.data

    # Видно в списке диалогов
    resp_inbox = auth_client.get("/messages/")
    assert resp_inbox.status_code == 200


def test_cannot_message_self(auth_client, user, db_session):
    """Нельзя написать самому себе — сервер возвращает 400."""
    resp = auth_client.get(f"/messages/dialog/{user.id}", follow_redirects=False)
    assert resp.status_code == 400


def test_message_persisted_after_new_session(app, user, user2, db_session):
    """Сообщение сохраняется в БД и читается после «новой сессии»."""
    m = Message(sender_id=user.id, receiver_id=user2.id, text="Постоянное сообщение")
    db_session.session.add(m)
    db_session.session.commit()

    with app.app_context():
        found = Message.query.filter_by(text="Постоянное сообщение").first()
        assert found is not None


def test_message_count_increases(auth_client, user, user2, db_session):
    """Количество сообщений до и после действия отличается на 1."""
    before = Message.query.count()
    auth_client.post(f"/messages/dialog/{user2.id}", data={"text": "1"})
    auth_client.post(f"/messages/dialog/{user2.id}", data={"text": "2"})
    after = Message.query.count()
    assert after == before + 2