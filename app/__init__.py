from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config
from .models import db, User

login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    """Фабрика приложения: создаёт Flask-приложение и подключает всё."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Подключение расширений к приложению
    db.init_app(app)
    csrf.init_app(app)          # <-- должно быть ВНУТРИ create_app, с отступом
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Войдите, чтобы получить доступ."

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Регистрация Blueprint'ов
    from .routes.auth import auth_bp
    from .routes.main import main_bp
    from .routes.messenger import messenger_bp
    from .routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(messenger_bp)
    app.register_blueprint(admin_bp)

    # Создание таблиц и администратора по умолчанию
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username="admin").first():
            admin = User(username="admin", email="admin@loveconnect.ru", role="admin")
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()

    return app