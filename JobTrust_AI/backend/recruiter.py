from datetime import datetime
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .models import Application, Interview, Job
from .utils import notify, role_required, store_analysis
from ai_engine.company_verify import extract_domain
from ai_engine.predictor import predict

bp = Blueprint("recruiter", __name__, url_prefix="/recruiter")
STATUSES = ("shortlisted", "selected", "rejected")


def _rec():
    return current_user.recruiter


@bp.route("/dashboard")
@role_required("recruiter")
def dashboard():
    r = _rec()
    jobs = Job.query.filter_by(company_id=r.company_id).order_by(Job.created_at.desc()).all()
    apps = Application.query.join(Job).filter(Job.company_id == r.company_id).all()
    return render_template("recruiter/dashboard.html", company=r.company, jobs=jobs, apps=apps)


@bp.route("/company", methods=["GET", "POST"])
@role_required("recruiter")
def company():
    c = _rec().company
    if request.method == "POST":
        f = request.form
        c.name, c.industry = f.get("name", c.name).strip()[:160], f.get("industry", "")[:100]
        c.description = f.get("description", "")[:3000]
        site = f.get("website", "").strip()[:255]
        if site != (c.website or ""):
            c.website, c.domain = site, extract_domain(site)
            if c.verification_status == "verified":
                c.verification_status = "pending"
                flash("Website changed - company needs re-verification.", "warning")
        _rec().phone = f.get("phone", "")[:20]
        db.session.commit()
        flash("Company profile saved.", "success")
        return redirect(url_for("recruiter.company"))
    return render_template("recruiter/company.html", c=c, r=_rec())


@bp.route("/jobs/new", methods=["GET", "POST"])
@role_required("recruiter")
def post_job():
    r = _rec()
    if r.company.verification_status != "verified":
        flash("Your company must be verified by the TPO/Admin before posting jobs.", "warning")
        return redirect(url_for("recruiter.dashboard"))
    if request.method == "POST":
        f = request.form
        title, desc = f.get("title", "").strip(), f.get("description", "").strip()
        if len(title) < 3 or len(desc) < 30:
            flash("Title (3+ chars) and description (30+ chars) are required.", "danger")
            return render_template("recruiter/post_job.html", form=f), 400
        email = f.get("contact_email", current_user.email).strip()[:160]
        res = predict(title, desc, r.company.name, email, r.company.website or "")
        job = Job(company_id=r.company_id, recruiter_id=r.id, title=title[:160], description=desc[:10000],
                  requirements=",".join(x.strip().lower() for x in f.get("requirements", "").split(",") if x.strip())[:500],
                  job_type="internship" if f.get("job_type") == "internship" else "job",
                  location=f.get("location", "")[:120], salary=f.get("salary", "")[:80], contact_email=email,
                  status="pending", risk_score=res["risk_score"], risk_level=res["risk_level"])
        db.session.add(job)
        db.session.flush()
        store_analysis(res, current_user.id, f"{title}\n{desc}", job.id)
        db.session.commit()
        flash(f"Job submitted for TPO approval. Automated risk indicator: {res['risk_level']} ({res['risk_score']}/100).", "success")
        return redirect(url_for("recruiter.dashboard"))
    return render_template("recruiter/post_job.html", form={})


@bp.route("/jobs/<int:job_id>/close", methods=["POST"])
@role_required("recruiter")
def close_job(job_id):
    job = db.get_or_404(Job, job_id)
    if job.company_id != _rec().company_id:
        abort(403)
    job.status = "closed"
    db.session.commit()
    flash("Job closed.", "info")
    return redirect(url_for("recruiter.dashboard"))


@bp.route("/jobs/<int:job_id>/applications")
@role_required("recruiter")
def applications(job_id):
    job = db.get_or_404(Job, job_id)
    if job.company_id != _rec().company_id:
        abort(403)
    apps = Application.query.filter_by(job_id=job.id).order_by(Application.match_score.desc()).all()
    return render_template("recruiter/applications.html", job=job, apps=apps)


@bp.route("/applications/<int:app_id>/status", methods=["POST"])
@role_required("recruiter")
def set_status(app_id):
    a = db.get_or_404(Application, app_id)
    if a.job.company_id != _rec().company_id:
        abort(403)
    st = request.form.get("status")
    if st not in STATUSES:
        abort(400)
    a.status = st
    if st == "selected":
        a.student.placed = True
    notify(a.student.user_id, f"Your application for {a.job.title} is now: {st}")
    db.session.commit()
    flash(f"Marked {st}.", "success")
    return redirect(url_for("recruiter.applications", job_id=a.job_id))


@bp.route("/applications/<int:app_id>/interview", methods=["POST"])
@role_required("recruiter")
def schedule(app_id):
    a = db.get_or_404(Application, app_id)
    if a.job.company_id != _rec().company_id:
        abort(403)
    try:
        when = datetime.strptime(request.form.get("scheduled_at", ""), "%Y-%m-%dT%H:%M")
    except ValueError:
        flash("Enter a valid date and time.", "danger")
        return redirect(url_for("recruiter.applications", job_id=a.job_id))
    db.session.add(Interview(application_id=a.id, scheduled_at=when, mode=request.form.get("mode", "online")[:20],
                             location_or_link=request.form.get("location", "")[:255], notes=request.form.get("notes", "")[:500]))
    if a.status == "applied":
        a.status = "shortlisted"
    notify(a.student.user_id, f"Interview scheduled for {a.job.title} on {when:%d %b %Y %H:%M}")
    db.session.commit()
    flash("Interview scheduled.", "success")
    return redirect(url_for("recruiter.applications", job_id=a.job_id))
