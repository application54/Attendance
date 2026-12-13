from functools import wraps

from flask import redirect, session, url_for

from app.db import db


def current_user():
    user_id = session.get('user_id')
    return db.get_user_by_id(user_id) if user_id else None


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user():
            return redirect(url_for('login.login_page'))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return redirect(url_for('login.login_page'))
        if user['role'] != 'admin':
            return redirect(url_for('home.attendance'))
        return f(*args, **kwargs)
    return wrapper
