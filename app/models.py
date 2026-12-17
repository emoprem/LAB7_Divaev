from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class TimestampMixin:
    """Абстрактная базовая модель: общие поля времени создания и обновления."""
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)


class User(TimestampMixin, UserMixin, db.Model):
    """Пользователь: гость/обычный пользователь/админ."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)  # пароль в зашифрованном виде
    role = db.Column(db.String(20), default="user", nullable=False)  # 'user' | 'admin'
    age = db.Column(db.Integer)
    city = db.Column(db.String(100))
    about = db.Column(db.Text)
    avatar = db.Column(db.String(255), default="images/avatar1.jpg")

    # Связи
    sent_messages = db.relationship("Message", foreign_keys="Message.sender_id",
                                    backref="sender", lazy=True)
    received_messages = db.relationship("Message", foreign_keys="Message.receiver_id",
                                        backref="receiver", lazy=True)
    profile = db.relationship("Profile", backref="user", uselist=False, lazy=True)

    def set_password(self, password: str):
        """Хеширование пароля перед сохранением в БД."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self) -> bool:
        return self.role == "admin"


class Profile(TimestampMixin, db.Model):
    """Анкета пользователя (связана с User один-к-одному)."""
    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    interests = db.Column(db.String(255))
    looking_for = db.Column(db.String(255))


class Message(TimestampMixin, db.Model):
    """Сообщение мессенджера (связь User -> User)."""
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)