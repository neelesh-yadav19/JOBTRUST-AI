from sqlalchemy import func
from . import db
from .models import Application, Company, FraudAnalysis, Job, Student, User


def get_stats():
    total_students = Student.query.count()
    placed = Student.query.filter_by(placed=True).count()
    by_status = dict(db.session.query(Application.status, func.count(Application.id)).group_by(Application.status).all())
    by_risk = dict(db.session.query(Job.risk_level, func.count(Job.id)).group_by(Job.risk_level).all())
    return {
        "students": total_students,
        "companies": Company.query.count(),
        "verified_companies": Company.query.filter_by(verification_status="verified").count(),
        "jobs": Job.query.count(),
        "pending_jobs": Job.query.filter_by(status="pending").count(),
        "applications": Application.query.count(),
        "selected": by_status.get("selected", 0),
        "rejected": by_status.get("rejected", 0),
        "placed_students": placed,
        "placement_pct": round(100 * placed / total_students, 1) if total_students else 0,
        "suspicious_jobs": Job.query.filter(Job.risk_level.in_(["Medium", "High"])).count(),
        "high_risk_jobs": Job.query.filter_by(risk_level="High").count(),
        "analyses": FraudAnalysis.query.count(),
        "app_status": by_status,
        "risk_levels": {k: by_risk.get(k, 0) for k in ("Low", "Medium", "High")},
    }
