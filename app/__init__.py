from pathlib import Path

from flask import Flask, render_template

from app import config
from app.db import db

APP_DIR = Path(__file__).resolve().parent


def create_app():
    app = Flask(
        __name__,
        template_folder=str(APP_DIR / 'templates'),
        static_folder=str(APP_DIR / 'static'),
    )
    app.config['SECRET_KEY'] = config.SECRET_KEY

    db.init_db()

    from app.routes.login import bp as login_bp
    from app.routes.home import bp as home_bp
    from app.routes.students import bp as students_bp
    from app.routes.summary import bp as summary_bp
    from app.routes.admin import bp as admin_bp
    from app.routes.user import bp as user_bp

    app.register_blueprint(login_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(summary_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)

    @app.context_processor
    def inject_globals():
        from app.auth import current_user
        return {'current_user': current_user()}

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('not_found.html'), 404

    return app
