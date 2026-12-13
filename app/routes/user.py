from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import config
from app.auth import login_required, current_user
from app.db import db

bp = Blueprint('user', __name__)


@bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')


@bp.route('/profile/update_name', methods=['POST'])
@login_required
def update_name():
    me = current_user()
    name = request.form.get('name', '').strip()
    if not me or not name:
        flash('Введите имя', 'error')
    elif not db.update_name(me['id'], name):
        flash('Не удалось сохранить', 'error')
    else:
        flash('Имя обновлено', 'success')
    return redirect(url_for('user.profile'))


@bp.route('/profile/update_password', methods=['POST'])
@login_required
def update_password():
    me = current_user()
    old_password = request.form.get('old_password', '')
    new_password = request.form.get('new_password', '')
    if not db.verify_password(me['login'], old_password):
        flash('Текущий пароль неверный', 'error')
    elif len(new_password) < config.MIN_PASSWORD_LENGTH:
        flash(f'Новый пароль должен быть не короче {config.MIN_PASSWORD_LENGTH} символов', 'error')
    elif not db.update_password(me['id'], new_password):
        flash('Не удалось сохранить', 'error')
    else:
        flash('Пароль обновлён', 'success')
    return redirect(url_for('user.profile'))
