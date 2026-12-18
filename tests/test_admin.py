from io import BytesIO
from openpyxl import load_workbook
from app.models import User, Message


def test_admin_report_xlsx(admin_client, user, user2, db_session):
    """Экспорт XLSX возвращает файл с выбранной таблицей и колонками."""
    resp = admin_client.post("/admin/report", data={
        "tables": ["users"],
        "fields_users": ["username", "email"],
    })

    assert resp.status_code == 200
    assert resp.mimetype == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    wb = load_workbook(BytesIO(resp.data))
    assert "users" in wb.sheetnames

    ws = wb["users"]
    headers = [c.value for c in ws[1]]
    assert headers == ["username", "email"]

    # В файле есть имена пользователей
    all_values = [c.value for row in ws.iter_rows(min_row=2) for c in row]
    assert "alex" in all_values
    assert "anna" in all_values


def test_admin_report_only_selected_fields(admin_client, user, db_session):
    """В отчёт попадают только выбранные поля."""
    resp = admin_client.post("/admin/report", data={
        "tables": ["users"],
        "fields_users": ["username"],
    })

    wb = load_workbook(BytesIO(resp.data))
    ws = wb["users"]
    headers = [c.value for c in ws[1]]
    assert headers == ["username"]
    assert "email" not in headers


def test_admin_report_multiple_tables(admin_client, user, user2, db_session):
    """Можно выбрать несколько таблиц — в XLSX будет несколько листов."""
    m = Message(sender_id=user.id, receiver_id=user2.id, text="test")
    db_session.session.add(m)
    db_session.session.commit()

    resp = admin_client.post("/admin/report", data={
        "tables": ["users", "messages"],
        "fields_users": ["username"],
        "fields_messages": ["text"],
    })

    wb = load_workbook(BytesIO(resp.data))
    assert "users" in wb.sheetnames
    assert "messages" in wb.sheetnames


def test_non_admin_cannot_download_report(auth_client):
    """Обычный пользователь не может скачать отчёт (403)."""
    resp = auth_client.post("/admin/report", data={"tables": ["users"]})
    assert resp.status_code == 403