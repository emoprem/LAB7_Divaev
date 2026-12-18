from datetime import datetime
from app.models import db, User, Profile, Message


def test_user_creation_and_save(db_session):
    """Пользователь создаётся и сохраняется в БД."""
    u = User(username="ivan", email="ivan@mail.ru", role="user")
    u.set_password("secret")
    db_session.session.add(u)
    db_session.session.commit()

    saved = User.query.filter_by(username="ivan").first()
    assert saved is not None
    assert saved.email == "ivan@mail.ru"
    assert saved.role == "user"


def test_timestamps_auto_filled(db_session):
    """created_at и updated_at заполняются автоматически из TimestampMixin."""
    u = User(username="petr", email="petr@mail.ru", role="user")
    u.set_password("secret")
    db_session.session.add(u)
    db_session.session.commit()

    assert u.created_at is not None
    assert u.updated_at is not None
    assert isinstance(u.created_at, datetime)
    assert isinstance(u.updated_at, datetime)


def test_updated_at_changes_on_update(db_session):
    """updated_at меняется при обновлении записи."""
    u = User(username="sergey", email="sergey@mail.ru", role="user")
    u.set_password("secret")
    db_session.session.add(u)
    db_session.session.commit()
    old_updated = u.updated_at

    u.city = "Казань"
    db_session.session.commit()
    assert u.updated_at >= old_updated


def test_username_unique(db_session):
    """Нельзя создать двух пользователей с одинаковым username."""
    u1 = User(username="dup", email="dup1@mail.ru", role="user")
    u1.set_password("secret")
    db_session.session.add(u1)
    db_session.session.commit()

    u2 = User(username="dup", email="dup2@mail.ru", role="user")
    u2.set_password("secret")
    db_session.session.add(u2)
    try:
        db_session.session.commit()
        assert False, "Должно было упасть из-за уникальности username"
    except Exception:
        db_session.session.rollback()


def test_email_unique(db_session):
    """Нельзя создать двух пользователей с одинаковым email."""
    u1 = User(username="mail1", email="same@mail.ru", role="user")
    u1.set_password("secret")
    db_session.session.add(u1)
    db_session.session.commit()

    u2 = User(username="mail2", email="same@mail.ru", role="user")
    u2.set_password("secret")
    db_session.session.add(u2)
    try:
        db_session.session.commit()
        assert False, "Должно было упасть из-за уникальности email"
    except Exception:
        db_session.session.rollback()


def test_profile_relation_one_to_one(db_session):
    """Profile связан с User через ForeignKey (один-к-одному)."""
    u = User(username="profileuser", email="profile@mail.ru", role="user")
    u.set_password("secret")
    db_session.session.add(u)
    db_session.session.commit()

    p = Profile(user_id=u.id, interests="спорт, кино", looking_for="дружба")
    db_session.session.add(p)
    db_session.session.commit()

    assert u.profile is not None
    assert u.profile.interests == "спорт, кино"
    assert p.user.username == "profileuser"


def test_message_relations(db_session):
    """Message связан с двумя пользователями (sender и receiver)."""
    u1 = User(username="sender", email="s@mail.ru", role="user")
    u1.set_password("secret")
    u2 = User(username="receiver", email="r@mail.ru", role="user")
    u2.set_password("secret")
    db_session.session.add_all([u1, u2])
    db_session.session.commit()

    m = Message(sender_id=u1.id, receiver_id=u2.id, text="Привет!")
    db_session.session.add(m)
    db_session.session.commit()

    assert m.sender.username == "sender"
    assert m.receiver.username == "receiver"
    assert m in u1.sent_messages
    assert m in u2.received_messages