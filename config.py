import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Настройки подключения к PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Секретный ключ для сессий и CSRF-защиты
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")