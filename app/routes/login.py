from flask import Blueprint, redirect, render_template, request, session, url_for

from app.db import db

bp = Blueprint('login', __name__)


@bp.route('/login', methods=['GET', 'POST'])
def login_page():
    error = None
    if request.method == 'POST':
        login = request.form.get('login', '').strip()
        password = request.form.get('password', '')
        if not login or not password:
            error = 'Заполните все поля'
        elif db.verify_password(login, password):
            user = db.get_user_by_login(login)
            session['user_id'] = user['id']
            return redirect(url_for('home.attendance'))
        else:
            error = 'Неверный логин или пароль'
    return render_template('login.html', error=error)


@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login.login_page'))
