import json
import os
import uuid
from functools import wraps

from flask import abort, current_app
from flask_login import current_user, login_required

from . import db
from .models import AdminLog, FraudAnalysis, Notification


def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        @login_required
        def wrapper(*a, **kw):
            if current_user.role not in roles:
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco


def notify(user_id, message):
    db.session.add(Notification(user_id=user_id, message=message[:255]))


def log_admin(action, details=""):
    db.session.add(AdminLog(admin_id=current_user.id, action=action, details=details[:255]))


def save_pdf(file_storage):
    """Validate (extension + magic bytes) and store under a random name. Returns stored name or None."""
    name = (file_storage.filename or "")
    if not name.lower().endswith(".pdf"):
        return None
    head = file_storage.stream.read(5)
    file_storage.stream.seek(0)
    if head != b"%PDF-":
        return None
    stored = uuid.uuid4().hex + ".pdf"
    file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], stored))
    return stored


def store_analysis(result, user_id, text, job_id=None):
    fa = FraudAnalysis(job_id=job_id, user_id=user_id, input_text=text[:5000], risk_score=result["risk_score"],
                       risk_level=result["risk_level"], ml_score=result["ml_score"], rule_score=result["rule_score"],
                       signals=json.dumps(result["signals"]), model_version=result["model_version"])
    db.session.add(fa)
    return fa
