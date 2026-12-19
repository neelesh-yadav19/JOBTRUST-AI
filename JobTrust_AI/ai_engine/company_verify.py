"""Company verification helpers. These produce evidence for a HUMAN admin decision."""
import re
import socket

from .predictor import FREE_EMAIL

_DOM = re.compile(r"^(?=.{4,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$")


def extract_domain(url_or_email):
    s = (url_or_email or "").strip().lower()
    if "@" in s:
        return s.split("@")[-1]
    s = re.sub(r"^https?://", "", s).split("/")[0].split(":")[0]
    return s[4:] if s.startswith("www.") else s


def verify_company(name, website, recruiter_email, phone="", check_dns=True):
    checks = []

    def add(t, r, d):
        checks.append({"check_type": t, "result": r, "details": d})

    n = (name or "").strip()
    if len(n) < 3 or not re.search(r"[A-Za-z]", n):
        add("company_name", "fail", "Company name is too short or invalid.")
    elif re.search(r"(?i)\b(hiring|jobs?|vacancy|earn|income)\b", n):
        add("company_name", "warn", "Name looks like an advertisement rather than a registered business name.")
    else:
        add("company_name", "pass", "Company name format looks valid. (Registration must be confirmed manually, e.g. MCA21.)")

    domain = extract_domain(website)
    if not website:
        add("website", "fail", "No website provided.")
    elif not _DOM.match(domain):
        add("website", "fail", f"'{domain}' is not a valid domain.")
    else:
        add("website", "pass" if website.lower().startswith("https://") else "warn",
            "Website uses HTTPS." if website.lower().startswith("https://") else "Website does not use HTTPS.")
        if check_dns:
            try:
                socket.setdefaulttimeout(3)
                socket.gethostbyname(domain)
                add("dns", "pass", f"Domain {domain} resolves in DNS.")
            except Exception:
                add("dns", "warn", f"Domain {domain} did not resolve (offline or does not exist). Check manually.")

    edom = extract_domain(recruiter_email)
    if not recruiter_email or "@" not in recruiter_email:
        add("recruiter_email", "fail", "Recruiter email missing or invalid.")
    elif edom in FREE_EMAIL:
        add("recruiter_email", "warn", f"Recruiter uses a free email provider ({edom}).")
    elif domain and (edom == domain or edom.endswith("." + domain) or domain.endswith("." + edom)):
        add("recruiter_email", "pass", "Recruiter email domain matches company website domain.")
    else:
        add("recruiter_email", "warn", f"Recruiter email domain ({edom}) differs from website domain ({domain}).")

    if phone:
        digits = re.sub(r"\D", "", phone)
        add("contact", "pass" if 10 <= len(digits) <= 13 else "warn",
            "Phone number format looks valid." if 10 <= len(digits) <= 13 else "Phone number format looks unusual.")
    else:
        add("contact", "info", "No phone number provided.")

    add("manual", "info", "Domain age, GST/CIN registration and LinkedIn presence require manual admin review.")
    pts = {"pass": 1, "warn": 0.4, "fail": 0}
    scored = [c for c in checks if c["result"] in pts]
    score = int(round(100 * sum(pts[c["result"]] for c in scored) / max(len(scored), 1)))
    return {"checks": checks, "score": score}
