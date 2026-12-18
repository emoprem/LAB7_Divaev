from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import db, User

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Главная страница (доступна гостю)."""
    return render_template("index.html")


@main_bp.route("/search")
def search():
    """Поиск анкет: фильтрация по городу и возрасту."""
    city = request.args.get("city", "").strip()
    age_min = request.args.get("age_min", type=int)
    age_max = request.args.get("age_max", type=int)

    query = User.query.filter(User.role == "user")
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))
    if age_min is not None:
        query = query.filter(User.age >= age_min)
    if age_max is not None:
        query = query.filter(User.age <= age_max)

    users = query.order_by(User.created_at.desc()).all()
    return render_template("search.html", users=users, city=city,
                           age_min=age_min, age_max=age_max)


@main_bp.route("/gallery")
def gallery():
    """Галерея анкет."""
    users = User.query.filter(User.role == "user").all()
    return render_template("gallery.html", users=users)


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Анкета текущего пользователя: просмотр и сохранение."""
    if request.method == "POST":
        current_user.age = request.form.get("age", type=int)
        current_user.city = request.form.get("city", "").strip()
        current_user.about = request.form.get("about", "").strip()
        db.session.commit()
        flash("Анкета сохранена!")
        return redirect(url_for("main.profile"))

    return render_template("profile.html")