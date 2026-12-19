import re
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from . import db
from .models import Company, Recruiter, Student, User
from ai_engine.company_verify import extract_domain

bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def home_for(user):
    return url_for({"student": "student.dashboard", "admin": "admin.dashboard",
                    "recruiter": "recruiter.dashboard"}[user.role])


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))
    return render_template("home.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))
    if request.method == "POST":
        f = request.form
        name, email = f.get("name", "").strip(), f.get("email", "").strip().lower()
        pw, role = f.get("password", ""), f.get("role", "student")
        errors = []
        if len(name) < 2 or len(name) > 100:
            errors.append("Name must be 2-100 characters.")
        if not EMAIL_RE.match(email) or len(email) > 160:
            errors.append("Enter a valid email address.")
        if len(pw) < 8 or not re.search(r"[A-Za-z]", pw) or not re.search(r"\d", pw):
            errors.append("Password must be 8+ characters with letters and digits.")
        if pw != f.get("confirm", ""):
            errors.append("Passwords do not match.")
        if role not in ("student", "recruiter"):
            errors.append("Invalid role.")
        if User.query.filter_by(email=email).first():
            errors.append("Email already registered.")
        company_name = f.get("company_name", "").strip()
        website = f.get("website", "").strip()
        if role == "recruiter" and (len(company_name) < 2 or not website):
            errors.append("Recruiters must provide company name and website.")
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("auth/register.html", form=f), 400
        u = User(name=name, email=email, role=role)
        u.set_password(pw)
        db.session.add(u)
        db.session.flush()
        if role == "student":
            db.session.add(Student(user_id=u.id, college=f.get("college", "").strip()[:160]))
        else:
            comp = Company(name=company_name[:160], website=website[:255], domain=extract_domain(website))
            db.session.add(comp)
            db.session.flush()
            db.session.add(Recruiter(user_id=u.id, company_id=comp.id, designation=f.get("designation", "")[:100],
                                     phone=f.get("phone", "")[:20]))
        db.session.commit()
        flash("Registration successful. Please log in." + (" Your company will be reviewed by the TPO/Admin before you can post jobs." if role == "recruiter" else ""), "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form={})


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))
    if request.method == "POST":
        u = User.query.filter_by(email=request.form.get("email", "").strip().lower()).first()
        if u and u.check_password(request.form.get("password", "")):
            if not u.is_active:
                flash("Your account is disabled. Contact the TPO.", "danger")
                return render_template("auth/login.html"), 403
            login_user(u)
            return redirect(home_for(u))
        flash("Invalid email or password.", "danger")
        return render_template("auth/login.html"), 401
    return render_template("auth/login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.", "info")
    return redirect(url_for("auth.login"))
