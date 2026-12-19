from flask import Blueprint, jsonify, request
from flask_login import login_required

from . import csrf
from ai_engine.predictor import predict

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/health")
def health():
    return jsonify(status="ok")


@bp.route("/predict", methods=["POST"])
@csrf.exempt          # JSON API, protected by login session + SameSite cookie
@login_required
def api_predict():
    d = request.get_json(silent=True) or {}
    if len((d.get("description") or "").strip()) < 20:
        return jsonify(error="description must be at least 20 characters"), 400
    return jsonify(predict(d.get("title", ""), d["description"][:10000], d.get("company", ""),
                           d.get("email", ""), d.get("website", "")))
