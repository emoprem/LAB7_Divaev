from io import BytesIO
from flask import Blueprint, render_template, request, send_file, abort
from flask_login import login_required, current_user
from openpyxl import Workbook
from ..models import db, User, Profile, Message

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Разрешённые таблицы и их поля (белый список — защита от инъекций)
ALLOWED = {
    "users": {
        "model": User,
        "fields": ["id", "username", "email", "role", "age", "city", "created_at", "updated_at"],
    },
    "profiles": {
        "model": Profile,
        "fields": ["id", "user_id", "interests", "looking_for", "created_at", "updated_at"],
    },
    "messages": {
        "model": Message,
        "fields": ["id", "sender_id", "receiver_id", "text", "is_read", "created_at", "updated_at"],
    },
}


@admin_bp.before_request
@login_required
def restrict():
    """Доступ только администратору."""
    if not current_user.is_admin():
        abort(403)


@admin_bp.route("/")
def panel():
    """Главная страница админ-панели."""
    stats = {
        "users": User.query.count(),
        "messages": Message.query.count(),
        "profiles": Profile.query.count(),
    }
    return render_template("admin.html", stats=stats, tables=ALLOWED)


@admin_bp.route("/report", methods=["POST"])
def report():
    """Генерация XLSX-отчёта по выбранным таблицам и полям."""
    selected_tables = request.form.getlist("tables")
    wb = Workbook()
    wb.remove(wb.active)

    for tname in selected_tables:
        if tname not in ALLOWED:      # защита от подмены имени таблицы
            continue
        cfg = ALLOWED[tname]
        model = cfg["model"]
        # Поля берём только из белого списка
        fields = request.form.getlist(f"fields_{tname}") or cfg["fields"]
        fields = [f for f in fields if f in cfg["fields"]]

        ws = wb.create_sheet(title=tname[:31])
        ws.append(fields)  # заголовки

        for row in model.query.all():
            ws.append([str(getattr(row, f)) for f in fields])

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name="report.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")