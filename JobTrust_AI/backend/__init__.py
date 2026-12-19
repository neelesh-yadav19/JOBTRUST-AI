import os
import click
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_object="config.Config"):
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    app = Flask(
        __name__,
        template_folder=os.path.join(base, "frontend", "templates"),
        static_folder=os.path.join(base, "frontend", "static"),
    )
    app.config.from_object(config_object)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["REPORT_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from .models import User

    @login_manager.user_loader
    def load_user(uid):
        return db.session.get(User, int(uid))

    from .auth import bp as auth_bp
    from .student import bp as student_bp
    from .recruiter import bp as recruiter_bp
    from .admin import bp as admin_bp
    from .api import bp as api_bp
    for b in (auth_bp, student_bp, recruiter_bp, admin_bp, api_bp):
        app.register_blueprint(b)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403, msg="Access denied for your role."), 403

    @app.errorhandler(404)
    def notfound(e):
        return render_template("error.html", code=404, msg="Page not found."), 404

    @app.errorhandler(413)
    def toolarge(e):
        return render_template("error.html", code=413, msg="File too large (max 5 MB)."), 413

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return resp

    @app.cli.command("init-db")
    def init_db():
        """Create all tables (use database/schema.sql for MySQL if you prefer)."""
        db.create_all()
        click.echo("Tables created.")

    @app.cli.command("seed")
    def seed_cmd():
        """Create admin + demo data."""
        from database.seed import seed
        seed()
        click.echo("Seed complete.")

    return app
