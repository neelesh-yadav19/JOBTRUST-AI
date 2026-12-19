from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)  # student/admin/recruiter
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)
    student = db.relationship("Student", backref="user", uselist=False, cascade="all, delete-orphan")
    recruiter = db.relationship("Recruiter", backref="user", uselist=False, cascade="all, delete-orphan")

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)


class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    college = db.Column(db.String(160))
    branch = db.Column(db.String(80))
    cgpa = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    phone = db.Column(db.String(20))
    skills = db.Column(db.Text, default="")       # comma separated
    education = db.Column(db.Text, default="")
    placed = db.Column(db.Boolean, default=False, index=True)
    resumes = db.relationship("Resume", backref="student", cascade="all, delete-orphan")
    applications = db.relationship("Application", backref="student", cascade="all, delete-orphan")


class Company(db.Model):
    __tablename__ = "companies"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False, index=True)
    website = db.Column(db.String(255))
    domain = db.Column(db.String(160), index=True)
    industry = db.Column(db.String(100))
    description = db.Column(db.Text)
    verification_status = db.Column(db.String(20), default="pending", index=True)  # pending/verified/rejected
    created_at = db.Column(db.DateTime, default=utcnow)
    recruiters = db.relationship("Recruiter", backref="company")
    jobs = db.relationship("Job", backref="company")
    checks = db.relationship("CompanyVerification", backref="company", cascade="all, delete-orphan")


class Recruiter(db.Model):
    __tablename__ = "recruiters"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, index=True)
    designation = db.Column(db.String(100))
    phone = db.Column(db.String(20))


class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), index=True)
    drive_date = db.Column(db.Date, index=True)
    venue = db.Column(db.String(160))
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=utcnow)
    company = db.relationship("Company")


class Job(db.Model):
    __tablename__ = "jobs"
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, index=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey("recruiters.id"), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"), index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text, default="")     # comma separated skills
    job_type = db.Column(db.String(20), default="job", index=True)  # job/internship
    location = db.Column(db.String(120))
    salary = db.Column(db.String(80))
    contact_email = db.Column(db.String(160))
    status = db.Column(db.String(20), default="pending", index=True)  # pending/approved/rejected/closed
    risk_score = db.Column(db.Integer, default=0)
    risk_level = db.Column(db.String(10), default="Low")
    created_at = db.Column(db.DateTime, default=utcnow, index=True)
    recruiter = db.relationship("Recruiter")
    applications = db.relationship("Application", backref="job", cascade="all, delete-orphan")


class Resume(db.Model):
    __tablename__ = "resumes"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    original_name = db.Column(db.String(200))
    stored_name = db.Column(db.String(80), unique=True, nullable=False)
    text = db.Column(db.Text)
    skills = db.Column(db.Text, default="")
    education = db.Column(db.Text, default="")
    experience_years = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=utcnow)


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (db.UniqueConstraint("job_id", "student_id", name="uq_job_student"),)
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id", ondelete="SET NULL"))
    status = db.Column(db.String(20), default="applied", index=True)  # applied/shortlisted/selected/rejected
    match_score = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=utcnow)
    resume = db.relationship("Resume")
    interviews = db.relationship("Interview", backref="application", cascade="all, delete-orphan")


class Interview(db.Model):
    __tablename__ = "interviews"
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduled_at = db.Column(db.DateTime, nullable=False)
    mode = db.Column(db.String(20), default="online")
    location_or_link = db.Column(db.String(255))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow)


class FraudAnalysis(db.Model):
    __tablename__ = "fraud_analysis"
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="SET NULL"), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    input_text = db.Column(db.Text)
    risk_score = db.Column(db.Integer, index=True)
    risk_level = db.Column(db.String(10))
    ml_score = db.Column(db.Float)
    rule_score = db.Column(db.Integer)
    signals = db.Column(db.Text)  # JSON
    model_version = db.Column(db.String(40))
    reviewed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, index=True)
    user = db.relationship("User")
    job = db.relationship("Job")


class CompanyVerification(db.Model):
    __tablename__ = "company_verification"
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    check_type = db.Column(db.String(40))
    result = db.Column(db.String(10))  # pass/warn/fail/info
    details = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=utcnow)


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow)


class AdminLog(db.Model):
    __tablename__ = "admin_logs"
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    action = db.Column(db.String(80), nullable=False)
    details = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=utcnow)
    admin = db.relationship("User")
