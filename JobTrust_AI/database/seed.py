"""Creates tables, the admin account and a small demo dataset. CHANGE demo passwords before deploying."""
import os
from backend import db
from backend.models import Company, Job, Recruiter, Student, User
from ai_engine.predictor import predict


def _user(name, email, pw, role):
    u = User.query.filter_by(email=email).first()
    if not u:
        u = User(name=name, email=email, role=role)
        u.set_password(pw)
        db.session.add(u)
        db.session.flush()
    return u


def seed():
    db.create_all()
    _user("TPO Admin", os.getenv("ADMIN_EMAIL", "admin@jobtrust.ai"), os.getenv("ADMIN_PASSWORD", "Admin@12345"), "admin")
    stu = _user("Demo Student", "student@demo.com", "Student@123", "student")
    if not stu.student:
        db.session.add(Student(user_id=stu.id, college="Demo Institute of Technology", branch="CSE",
                               cgpa=8.1, graduation_year=2027, skills="python,sql,flask,git"))
    rec = _user("Demo Recruiter", "hr@acmetech.example", "Recruiter@123", "recruiter")
    if not rec.recruiter:
        c = Company(name="Acme Tech Pvt Ltd", website="https://acmetech.example", domain="acmetech.example",
                    industry="Software", description="Demo verified company.", verification_status="verified")
        db.session.add(c)
        db.session.flush()
        db.session.add(Recruiter(user_id=rec.id, company_id=c.id, designation="HR Manager"))
        db.session.flush()
        r = rec.recruiter or Recruiter.query.filter_by(user_id=rec.id).first()
        demo = [("Python Backend Intern", "internship", "python,flask,sql,git", "approved",
                 "Join our backend team for a 6 month paid internship. You will build REST APIs with Flask, write SQL queries, "
                 "and participate in code reviews. Selection includes an online test and a technical interview. Stipend as per company norms."),
                ("Data Entry Work From Home", "job", "", "pending",
                 "URGENT HIRING!!! Earn Rs 5000 per day from home, no interview, no experience. Pay registration fee Rs 1500 "
                 "to confirm your seat. Contact on WhatsApp now, limited seats!")]
        for title, jt, req, st, desc in demo:
            res = predict(title, desc, c.name, "hr@gmail.com" if st == "pending" else "hr@acmetech.example", c.website)
            db.session.add(Job(company_id=c.id, recruiter_id=r.id, title=title, job_type=jt, requirements=req,
                               description=desc, status=st, location="Remote", risk_score=res["risk_score"],
                               risk_level=res["risk_level"]))
    db.session.commit()
