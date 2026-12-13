from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import config
from app.auth import admin_required, current_user
from app.db import db

bp = Blueprint('admin', __name__)


@bp.route('/admin')
@admin_required
def admin_panel():
    return render_template('admin.html', users=db.get_all_users())


@bp.route('/admin/create', methods=['POST'])
@admin_required
def create_user():
    login = request.form.get('login', '').strip()
    password = request.form.get('password', '')
    name = request.form.get('name', '').strip()
    if not login or not password or not name:
        flash('Заполните все поля', 'error')
    elif len(password) < config.MIN_PASSWORD_LENGTH:
        flash(f'Пароль должен быть не короче {config.MIN_PASSWORD_LENGTH} символов', 'error')
    elif db.create_user(login, password, name) is None:
        flash('Логин уже занят', 'error')
    else:
        flash('Учитель добавлен', 'success')
    return redirect(url_for('admin.admin_panel'))


@bp.route('/admin/<int:user_id>/reset_password', methods=['POST'])
@admin_required
def reset_password(user_id):
    new_password = request.form.get('new_password', '')
    if len(new_password) < config.MIN_PASSWORD_LENGTH:
        flash(f'Пароль должен быть не короче {config.MIN_PASSWORD_LENGTH} символов', 'error')
    elif not db.update_password(user_id, new_password):
        flash('Пользователь не найден', 'error')
    else:
        flash('Пароль обновлён', 'success')
    return redirect(url_for('admin.admin_panel'))


@bp.route('/admin/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    me = current_user()
    if me and me['id'] == user_id:
        flash('Нельзя удалить свой аккаунт', 'error')
    elif not db.delete_user(user_id):
        flash('Пользователь не найден или это администратор', 'error')
    else:
        flash('Пользователь удалён', 'success')
    return redirect(url_for('admin.admin_panel'))
