import json
import os
from flask import (Blueprint, abort, current_app, flash, redirect, render_template, request,
                   send_file, url_for)
from flask_login import current_user
from sqlalchemy import or_

from . import db
from .models import Application, Company, FraudAnalysis, Interview, Job, Notification, Recruiter, Resume
from .utils import notify, role_required, save_pdf, store_analysis
from ai_engine.predictor import predict
from ai_engine.resume_analyzer import analyze_text, extract_text, skill_gap

bp = Blueprint("student", __name__, url_prefix="/student")


def _me():
    return current_user.student


@bp.route("/dashboard")
@role_required("student")
def dashboard():
    s = _me()
    apps = Application.query.filter_by(student_id=s.id).order_by(Application.created_at.desc()).all()
    counts = {k: sum(1 for a in apps if a.status == k) for k in ("applied", "shortlisted", "selected", "rejected")}
    jobs = Job.query.filter_by(status="approved").order_by(Job.created_at.desc()).limit(5).all()
    unread = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    return render_template("student/dashboard.html", apps=apps[:5], counts=counts, jobs=jobs, unread=unread,
                           has_resume=bool(s.resumes))


@bp.route("/profile", methods=["GET", "POST"])
@role_required("student")
def profile():
    s = _me()
    if request.method == "POST":
        f = request.form
        try:
            cgpa = float(f.get("cgpa") or 0)
            year = int(f.get("graduation_year") or 0)
        except ValueError:
            flash("CGPA / graduation year must be numbers.", "danger")
            return render_template("student/profile.html", s=s), 400
        if not (0 <= cgpa <= 10) or (year and not 2000 <= year <= 2100):
            flash("Enter a valid CGPA (0-10) and graduation year.", "danger")
            return render_template("student/profile.html", s=s), 400
        current_user.name = f.get("name", current_user.name).strip()[:100] or current_user.name
        s.college, s.branch = f.get("college", "")[:160], f.get("branch", "")[:80]
        s.cgpa, s.graduation_year, s.phone = cgpa or None, year or None, f.get("phone", "")[:20]
        s.skills = ",".join(sorted({x.strip().lower() for x in f.get("skills", "").split(",") if x.strip()}))[:1000]
        s.education = f.get("education", "")[:2000]
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("student.profile"))
    return render_template("student/profile.html", s=s)


@bp.route("/jobs")
@role_required("student")
def jobs():
    q, jt, hide = request.args.get("q", "").strip(), request.args.get("type", ""), request.args.get("safe")
    query = Job.query.join(Company).filter(Job.status == "approved")
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Job.title.ilike(like), Job.description.ilike(like), Job.requirements.ilike(like),
                                 Company.name.ilike(like), Job.location.ilike(like)))
    if jt in ("job", "internship"):
        query = query.filter(Job.job_type == jt)
    if hide:
        query = query.filter(Job.risk_level == "Low")
    return render_template("student/jobs.html", jobs=query.order_by(Job.created_at.desc()).all(), q=q, jt=jt, safe=hide)


@bp.route("/jobs/<int:job_id>")
@role_required("student")
def job_detail(job_id):
    job = db.get_or_404(Job, job_id)
    if job.status != "approved":
        abort(404)
    s = _me()
    gap = skill_gap(job.requirements, s.skills)
    applied = Application.query.filter_by(job_id=job.id, student_id=s.id).first()
    return render_template("student/job_detail.html", job=job, gap=gap, applied=applied)


@bp.route("/jobs/<int:job_id>/apply", methods=["POST"])
@role_required("student")
def apply(job_id):
    job = db.get_or_404(Job, job_id)
    s = _me()
    if job.status != "approved":
        abort(404)
    resume = Resume.query.filter_by(student_id=s.id).order_by(Resume.created_at.desc()).first()
    if not resume:
        flash("Upload your resume before applying.", "warning")
        return redirect(url_for("student.resume"))
    if Application.query.filter_by(job_id=job.id, student_id=s.id).first():
        flash("You already applied for this job.", "info")
        return redirect(url_for("student.applications"))
    gap = skill_gap(job.requirements, resume.skills)
    db.session.add(Application(job_id=job.id, student_id=s.id, resume_id=resume.id, match_score=gap["match"]))
    notify(job.recruiter.user_id, f"New application from {current_user.name} for {job.title}")
    notify(current_user.id, f"You applied for {job.title} at {job.company.name}")
    db.session.commit()
    flash("Application submitted.", "success")
    return redirect(url_for("student.applications"))


@bp.route("/applications")
@role_required("student")
def applications():
    apps = Application.query.filter_by(student_id=_me().id).order_by(Application.created_at.desc()).all()
    return render_template("student/applications.html", apps=apps)


@bp.route("/check-job", methods=["GET", "POST"])
@role_required("student")
def check_job():
    result, form = None, request.form
    if request.method == "POST":
        desc = form.get("description", "").strip()
        if len(desc) < 20:
            flash("Paste at least 20 characters of the job advertisement.", "danger")
            return render_template("student/check_job.html", result=None, form=form), 400
        result = predict(form.get("title", "")[:160], desc[:10000], form.get("company", "")[:160],
                         form.get("email", "")[:160], form.get("website", "")[:255])
        store_analysis(result, current_user.id, f"{form.get('title','')}\n{desc}")
        db.session.commit()
    return render_template("student/check_job.html", result=result, form=form)


@bp.route("/my-checks")
@role_required("student")
def my_checks():
    rows = FraudAnalysis.query.filter_by(user_id=current_user.id).order_by(FraudAnalysis.created_at.desc()).limit(30).all()
    return render_template("student/my_checks.html", rows=rows)


@bp.route("/resume", methods=["GET", "POST"])
@role_required("student")
def resume():
    s = _me()
    if request.method == "POST":
        f = request.files.get("resume")
        if not f or not f.filename:
            flash("Choose a PDF file.", "danger")
        else:
            stored = save_pdf(f)
            if not stored:
                flash("Only genuine PDF files are allowed.", "danger")
            else:
                path = os.path.join(current_app.config["UPLOAD_FOLDER"], stored)
                try:
                    text = extract_text(path)
                except Exception:
                    os.remove(path)
                    flash("Could not read this PDF. Is it corrupted or password protected?", "danger")
                    return redirect(url_for("student.resume"))
                if len(text) < 30:
                    os.remove(path)
                    flash("No readable text found (scanned image PDFs are not supported).", "danger")
                    return redirect(url_for("student.resume"))
                a = analyze_text(text)
                db.session.add(Resume(student_id=s.id, original_name=os.path.basename(f.filename)[:200], stored_name=stored,
                                      text=text[:30000], skills=",".join(a["skills"]), education=", ".join(a["education"]),
                                      experience_years=a["experience_years"]))
                merged = {x for x in (s.skills or "").split(",") if x} | set(a["skills"])
                s.skills = ",".join(sorted(merged))
                db.session.commit()
                flash("Resume uploaded and analysed.", "success")
        return redirect(url_for("student.resume"))
    resumes = Resume.query.filter_by(student_id=s.id).order_by(Resume.created_at.desc()).all()
    jobs = Job.query.filter_by(status="approved").all()
    latest = resumes[0] if resumes else None
    gaps = []
    if latest:
        for j in jobs:
            g = skill_gap(j.requirements, latest.skills)
            if j.requirements:
                gaps.append((j, g))
        gaps.sort(key=lambda x: -x[1]["match"])
    return render_template("student/resume.html", resumes=resumes, gaps=gaps[:8])


@bp.route("/resume/<int:rid>/download")
@role_required("student", "admin", "recruiter")
def resume_file(rid):
    r = db.get_or_404(Resume, rid)
    ok = current_user.role == "admin" or (current_user.role == "student" and r.student.user_id == current_user.id)
    if current_user.role == "recruiter":
        ok = db.session.query(Application.id).join(Job).filter(
            Application.resume_id == r.id, Job.company_id == current_user.recruiter.company_id).first() is not None
    if not ok:
        abort(403)
    return send_file(os.path.join(current_app.config["UPLOAD_FOLDER"], r.stored_name), mimetype="application/pdf",
                     download_name=r.original_name or "resume.pdf")


@bp.route("/interviews")
@role_required("student")
def interviews():
    rows = (Interview.query.join(Application).filter(Application.student_id == _me().id)
            .order_by(Interview.scheduled_at).all())
    return render_template("student/interviews.html", rows=rows)


@bp.route("/notifications", methods=["GET", "POST"])
@role_required("student", "recruiter", "admin")
def notifications():
    if request.method == "POST":
        Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
        db.session.commit()
        return redirect(url_for("student.notifications"))
    rows = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(50).all()
    return render_template("notifications.html", rows=rows)
