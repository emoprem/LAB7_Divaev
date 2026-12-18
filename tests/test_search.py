from app.models import User


def test_search_by_city(client, db_session):
    """Поиск по городу возвращает только совпадения."""
    u1 = User(username="moscow1", email="m1@mail.ru", role="user", city="Москва", age=25)
    u1.set_password("123456")
    u2 = User(username="spb1", email="s1@mail.ru", role="user", city="Санкт-Петербург", age=28)
    u2.set_password("123456")
    db_session.session.add_all([u1, u2])
    db_session.session.commit()

    resp = client.get("/search?city=Москва")
    assert b"moscow1" in resp.data
    assert b"spb1" not in resp.data


def test_search_by_age_range(client, db_session):
    """Фильтр по возрасту от/до."""
    u1 = User(username="young", email="y@mail.ru", role="user", age=20, city="Москва")
    u1.set_password("123456")
    u2 = User(username="adult", email="o@mail.ru", role="user", age=40, city="Москва")
    u2.set_password("123456")
    db_session.session.add_all([u1, u2])
    db_session.session.commit()

    resp = client.get("/search?age_min=18&age_max=25")
    assert b"young" in resp.data
    assert b"adult" not in resp.data


def test_search_no_results(client, db_session):
    """Если никого не нашли — страница открывается, пусто."""
    resp = client.get("/search?city=Нигдегород")
    assert resp.status_code == 200


def test_search_excludes_admin(client, admin, db_session):
    """Админы не должны попадать в результаты поиска обычных пользователей."""
    resp = client.get("/search")
    assert b"admin" not in resp.data