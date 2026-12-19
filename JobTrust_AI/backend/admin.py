import csv
import io
import json
from datetime import datetime
from flask import Blueprint, Response, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .analytics import get_stats
from .models import (AdminLog, Application, Company, CompanyVerification, FraudAnalysis, Job, PlacementDrive,
                     Recruiter, Student, User)
from .utils import log_admin, notify, role_required
from ai_engine.company_verify import verify_company

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/dashboard")
@role_required("admin")
def dashboard():
    return render_template("admin/dashboard.html", s=get_stats())


@bp.route("/api/stats")
@role_required("admin")
def api_stats():
    return jsonify(get_stats())


@bp.route("/users")
@role_required("admin")
def users():
    role = request.args.get("role", "")
    q = User.query.filter(User.role != "admin")
    if role in ("student", "recruiter"):
        q = q.filter_by(role=role)
    return render_template("admin/users.html", users=q.order_by(User.created_at.desc()).all(), role=role)


@bp.route("/users/<int:uid>/toggle", methods=["POST"])
@role_required("admin")
def toggle_user(uid):
    u = db.get_or_404(User, uid)
    if u.role == "admin":
        abort(403)
    u.is_active = not u.is_active
    log_admin("toggle_user", f"{u.email} active={u.is_active}")
    db.session.commit()
    flash(f"{u.email} {'enabled' if u.is_active else 'disabled'}.", "info")
    return redirect(request.referrer or url_for("admin.users"))


@bp.route("/companies")
@role_required("admin")
def companies():
    return render_template("admin/companies.html", companies=Company.query.order_by(Company.created_at.desc()).all())


@bp.route("/companies/<int:cid>", methods=["GET", "POST"])
@role_required("admin")
def company_detail(cid):
    c = db.get_or_404(Company, cid)
    rec = c.recruiters[0] if c.recruiters else None
    if request.method == "POST":
        action = request.form.get("action")
        if action == "run_checks":
            res = verify_company(c.name, c.website, rec.user.email if rec else "", rec.phone if rec else "")
            CompanyVerification.query.filter_by(company_id=c.id).delete()
            for ch in res["checks"]:
                db.session.add(CompanyVerification(company_id=c.id, **ch))
            log_admin("run_verification", c.name)
            flash(f"Automated checks complete (indicator {res['score']}/100). Review and decide manually.", "info")
        elif action in ("verify", "reject"):
            c.verification_status = "verified" if action == "verify" else "rejected"
            log_admin(action + "_company", c.name)
            for r in c.recruiters:
                notify(r.user_id, f"Your company '{c.name}' was {c.verification_status} by the TPO/Admin.")
            flash(f"Company {c.verification_status}.", "success")
        db.session.commit()
        return redirect(url_for("admin.company_detail", cid=c.id))
    return render_template("admin/company_detail.html", c=c, rec=rec, checks=c.checks)


@bp.route("/jobs")
@role_required("admin")
def jobs():
    st = request.args.get("status", "")
    q = Job.query
    if st:
        q = q.filter_by(status=st)
    return render_template("admin/jobs.html", jobs=q.order_by(Job.created_at.desc()).all(), st=st)


@bp.route("/jobs/<int:jid>", methods=["GET", "POST"])
@role_required("admin")
def job_review(jid):
    job = db.get_or_404(Job, jid)
    fa = FraudAnalysis.query.filter_by(job_id=job.id).order_by(FraudAnalysis.created_at.desc()).first()
    if request.method == "POST":
        action = request.form.get("action")
        if action in ("approve", "reject"):
            job.status = "approved" if action == "approve" else "rejected"
            if fa:
                fa.reviewed = True
            log_admin(action + "_job", f"{job.title} (#{job.id}) risk={job.risk_score}")
            notify(job.recruiter.user_id, f"Your job '{job.title}' was {job.status}.")
            db.session.commit()
            flash(f"Job {job.status}.", "success")
        return redirect(url_for("admin.jobs", status="pending"))
    return render_template("admin/job_review.html", job=job, fa=fa, signals=json.loads(fa.signals) if fa else [])


@bp.route("/applications")
@role_required("admin")
def applications():
    st = request.args.get("status", "")
    q = Application.query
    if st:
        q = q.filter_by(status=st)
    return render_template("admin/applications.html", apps=q.order_by(Application.created_at.desc()).limit(300).all(), st=st)


@bp.route("/drives", methods=["GET", "POST"])
@role_required("admin")
def drives():
    if request.method == "POST":
        f = request.form
        try:
            d = datetime.strptime(f.get("drive_date", ""), "%Y-%m-%d").date()
        except ValueError:
            flash("Enter a valid date.", "danger")
            return redirect(url_for("admin.drives"))
        cid = f.get("company_id", type=int)
        if not f.get("title", "").strip():
            flash("Title required.", "danger")
            return redirect(url_for("admin.drives"))
        db.session.add(PlacementDrive(title=f["title"].strip()[:160], company_id=cid or None, drive_date=d,
                                      venue=f.get("venue", "")[:160], description=f.get("description", "")[:2000],
                                      created_by=current_user.id))
        log_admin("create_drive", f["title"])
        db.session.commit()
        flash("Placement drive created.", "success")
        return redirect(url_for("admin.drives"))
    return render_template("admin/drives.html", drives=PlacementDrive.query.order_by(PlacementDrive.drive_date.desc()).all(),
                           companies=Company.query.filter_by(verification_status="verified").all())


@bp.route("/fraud")
@role_required("admin")
def fraud():
    rows = FraudAnalysis.query.order_by(FraudAnalysis.risk_score.desc(), FraudAnalysis.created_at.desc()).limit(200).all()
    return render_template("admin/fraud.html", rows=rows, s=get_stats())


@bp.route("/logs")
@role_required("admin")
def logs():
    return render_template("admin/logs.html", rows=AdminLog.query.order_by(AdminLog.created_at.desc()).limit(200).all())


def _csv(name, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    for r in rows:
        w.writerow([("'" + str(c)) if isinstance(c, str) and c[:1] in "=+-@" else c for c in r])  # CSV-injection safe
    return Response(buf.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename={name}"})


@bp.route("/reports/<kind>.csv")
@role_required("admin")
def report(kind):
    if kind == "placement":
        s = get_stats()
        log_admin("download_report", "placement")
        db.session.commit()
        return _csv("placement_summary.csv", ["metric", "value"],
                    [(k, v) for k, v in s.items() if not isinstance(v, dict)])
    if kind == "applications":
        rows = [(a.id, a.student.user.name, a.student.user.email, a.job.title, a.job.company.name, a.status, a.match_score,
                 a.created_at.strftime("%Y-%m-%d")) for a in Application.query.all()]
        return _csv("applications.csv", ["id", "student", "email", "job", "company", "status", "skill_match_%", "applied_on"], rows)
    if kind == "fraud":
        rows = [(f.id, f.risk_score, f.risk_level, f.rule_score, f.ml_score, f.model_version, f.reviewed,
                 f.created_at.strftime("%Y-%m-%d %H:%M")) for f in FraudAnalysis.query.all()]
        return _csv("fraud_analysis.csv", ["id", "risk_score", "risk_level", "rule_score", "ml_score", "model", "reviewed", "date"], rows)
    abort(404)
