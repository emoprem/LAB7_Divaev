from app.models import db, User


def test_guest_redirected_from_profile(client):
    """Гость → /profile перенаправляется на /login."""
    resp = client.get("/profile", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_guest_redirected_from_messages(client):
    """Гость → /messages перенаправляется на /login."""
    resp = client.get("/messages/", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_guest_forbidden_admin(client):
    """Гость → /admin не пускает (302 на login или 403)."""
    resp = client.get("/admin/", follow_redirects=False)
    assert resp.status_code in (302, 403)


def test_user_can_access_profile(auth_client):
    """Обычный пользователь → /profile доступен (200)."""
    assert auth_client.get("/profile").status_code == 200


def test_user_can_access_messages(auth_client):
    assert auth_client.get("/messages/").status_code == 200


def test_user_forbidden_admin(auth_client):
    """Обычный пользователь → /admin получает 403."""
    resp = auth_client.get("/admin/", follow_redirects=False)
    assert resp.status_code == 403


def test_admin_can_access_admin_panel(admin_client):
    """Админ → /admin получает 200."""
    resp = admin_client.get("/admin/", follow_redirects=False)
    assert resp.status_code == 200


def test_admin_panel_contains_stats(admin_client):
    resp = admin_client.get("/admin/")
    assert b"users" in resp.data or "Пользовател".encode() in resp.data