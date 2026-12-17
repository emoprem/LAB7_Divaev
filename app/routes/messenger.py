from flask import Blueprint, render_template, request, redirect, url_for, abort
from flask_login import login_required, current_user
from ..models import db, User, Message

messenger_bp = Blueprint("messenger", __name__, url_prefix="/messages")


@messenger_bp.route("/")
@login_required
def inbox():
    """Список диалогов текущего пользователя."""
    # Получаем всех пользователей, с которыми есть переписка
    msgs = Message.query.filter(
        (Message.sender_id == current_user.id) |
        (Message.receiver_id == current_user.id)
    ).order_by(Message.created_at.desc()).all()

    partners = {}
    for m in msgs:
        other_id = m.receiver_id if m.sender_id == current_user.id else m.sender_id
        if other_id not in partners:
            partners[other_id] = {"user": User.query.get(other_id), "last": m}
    return render_template("messages.html", partners=partners.values())


@messenger_bp.route("/dialog/<int:user_id>", methods=["GET", "POST"])
@login_required
def dialog(user_id):
    """Диалог с конкретным пользователем + отправка сообщения."""
    other = User.query.get_or_404(user_id)
    if other.id == current_user.id:
        abort(400)

    if request.method == "POST":
        text = request.form.get("text", "").strip()
        if text:
            msg = Message(sender_id=current_user.id,
                          receiver_id=other.id, text=text)
            db.session.add(msg)
            db.session.commit()
        return redirect(url_for("messenger.dialog", user_id=user_id))

    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == other.id)) |
        ((Message.sender_id == other.id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at.asc()).all()

    return render_template("dialog.html", other=other, messages=messages)