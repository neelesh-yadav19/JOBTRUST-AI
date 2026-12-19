"""Fake job risk assessment = rule-based warning signs + ML text model.

IMPORTANT: output is a RISK SCORE (0-100) for human review. It is NOT a
verified fraud probability and does not prove a company is fraudulent.
"""
import os
import re
from functools import lru_cache

import joblib

from .preprocess import clean_text

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODEL_PATH = os.path.join(BASE, "models", "fake_job_model.joblib")
MODEL_VERSION = "tfidf-sklearn-v1"

FREE_EMAIL = {"gmail.com", "yahoo.com", "yahoo.in", "outlook.com", "hotmail.com", "rediffmail.com",
              "protonmail.com", "icloud.com", "live.com", "aol.com", "ymail.com"}

# (regex, weight, message)
RULES = [
    (r"(registration|security|processing|training|joining|refundable|application|kit|interview)\s+(fee|fees|deposit|charges?)|pay\s+(rs\.?|inr|\$|₹)?\s*\d+|deposit\s+(rs\.?|inr|\$|₹)?\s*\d+|send\s+money",
     30, "Asks for a fee/deposit from the candidate (legitimate employers do not charge applicants)."),
    (r"aadhaar|aadhar|pan\s*card|bank\s+account|account\s+number|\botp\b|passport\s+copy|\bssn\b|credit\s+card|cvv",
     25, "Requests sensitive personal/financial information up front."),
    (r"whatsapp|telegram|signal\s+app|text\s+us\s+on",
     15, "Asks to continue the process on a messaging app instead of official channels."),
    (r"guaranteed\s+(job|income|placement|salary)|100%\s+(job|placement)\s+guarantee|earn\s+(up\s+to\s+)?(rs\.?|inr|\$|₹)?\s*[\d,]+\s*(/|per|a)\s*(day|week|daily|weekly)",
     20, "Makes unrealistic income or placement guarantees."),
    (r"no\s+(interview|experience\s+(needed|required)|skills?\s+(needed|required))|without\s+(any\s+)?interview|direct\s+(joining|selection)|offer\s+letter\s+(immediately|instantly)",
     15, "Promises selection with no interview or requirements."),
    (r"urgent(ly)?\s+hiring|limited\s+(seats|vacancies|slots)|apply\s+(immediately|now|today)\s+(only|else)|hurry|last\s+chance",
     8, "Uses pressure / urgency wording."),
    (r"work\s+from\s+home.{0,40}(earn|income|per\s+(day|week))|data\s+entry.{0,40}(earn|per\s+(day|week))|typing\s+job|copy\s*paste\s+job|like\s+and\s+subscribe|task\s+based\s+(job|income)",
     15, "Matches a common 'easy online work' scam pattern."),
    (r"crypto(currency)?\s+(investment|trading)|forex|mlm|network\s+marketing|referral\s+commission|add\s+\d+\s+(people|members)",
     15, "Mentions investment / MLM style earning."),
]


@lru_cache(maxsize=1)
def _load_model():
    try:
        return joblib.load(MODEL_PATH)
    except Exception:
        return None


def reload_model():
    _load_model.cache_clear()


def _domain(s):
    s = (s or "").strip().lower()
    if "@" in s:
        return s.split("@")[-1]
    s = re.sub(r"^https?://", "", s)
    s = s.split("/")[0]
    return s[4:] if s.startswith("www.") else s


def rule_analysis(title="", description="", company="", email="", website=""):
    text = f"{title}\n{description}"
    low = text.lower()
    signals, score = [], 0

    def add(w, msg):
        nonlocal score
        score += w
        sev = "high" if w >= 25 else "medium" if w >= 15 else "low"
        signals.append({"severity": sev, "weight": w, "message": msg})

    for pat, w, msg in RULES:
        if re.search(pat, low):
            add(w, msg)

    ed = _domain(email)
    if ed in FREE_EMAIL:
        add(15, f"Recruiter contact uses a free email provider ({ed}) instead of a company domain.")
    wd = _domain(website)
    if ed and wd and ed not in FREE_EMAIL and not (ed == wd or ed.endswith("." + wd) or wd.endswith("." + ed)):
        add(15, f"Recruiter email domain ({ed}) does not match company website domain ({wd}).")
    if email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        add(10, "Recruiter email address looks malformed.")

    words = len(text.split())
    if words < 40:
        add(10, "Job description is very short / vague.")
    letters = [c for c in text if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.4 and words > 20:
        add(5, "Excessive use of capital letters.")
    if text.count("!") >= 4:
        add(5, "Excessive exclamation marks.")
    if not company.strip():
        add(8, "Company name not provided.")

    return min(score, 100), signals


def level_for(score):
    return "High" if score >= 65 else "Medium" if score >= 35 else "Low"


def predict(title="", description="", company="", email="", website=""):
    rule_score, signals = rule_analysis(title, description, company, email, website)
    ml_score = None
    model = _load_model()
    if model is not None:
        try:
            doc = clean_text(f"{title} {company} {description}")
            ml_score = round(float(model.predict_proba([doc])[0][1]) * 100, 1)
        except Exception:
            ml_score = None
    if ml_score is None:
        final = rule_score
    else:
        final = max(0.5 * ml_score + 0.5 * rule_score, 0.8 * rule_score)
        if ml_score >= 70:
            signals.append({"severity": "medium", "weight": 0,
                            "message": "The text-pattern ML model found wording similar to known fake postings."})
    final = int(round(min(final, 100)))
    level = level_for(final)
    verdict = {"Low": "No strong warning signs found", "Medium": "Some warning signs - verify before applying",
               "High": "Many warning signs - treat with caution and verify independently"}[level]
    return {
        "risk_score": final, "risk_level": level, "verdict": verdict,
        "ml_score": ml_score, "rule_score": rule_score, "signals": signals,
        "model_version": MODEL_VERSION if ml_score is not None else "rules-only",
        "disclaimer": ("This is an automated risk indicator, not proof of fraud. The ML score is an uncalibrated "
                       "model output, not a verified fraud percentage. Verify the company independently and "
                       "wait for admin/TPO review."),
    }
