"""PDF resume text extraction + skill / education / experience analysis."""
import re

SKILLS = sorted({
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "html", "css", "bootstrap", "react", "angular",
    "vue", "node.js", "express", "flask", "django", "fastapi", "spring", "sql", "mysql", "postgresql", "mongodb",
    "sqlite", "redis", "git", "github", "docker", "kubernetes", "aws", "azure", "gcp", "linux", "rest api",
    "machine learning", "deep learning", "nlp", "data analysis", "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "keras", "opencv", "power bi", "tableau", "excel", "data structures", "algorithms", "oop",
    "android", "kotlin", "flutter", "php", "ruby", "go", "rust", "selenium", "testing", "ci/cd", "jenkins",
    "figma", "ui/ux", "communication", "teamwork", "problem solving", "leadership", "cyber security",
    "networking", "iot", "embedded", "matlab", "r", "spark", "hadoop", "agile", "scrum", "jira",
})
EDU = [("ph.d", "PhD"), ("m.tech", "M.Tech"), ("mtech", "M.Tech"), ("mba", "MBA"), ("mca", "MCA"),
       ("b.tech", "B.Tech"), ("btech", "B.Tech"), ("b.e.", "B.E."), ("bca", "BCA"), ("b.sc", "B.Sc"),
       ("bsc", "B.Sc"), ("diploma", "Diploma"), ("12th", "12th"), ("hsc", "12th"), ("10th", "10th"), ("ssc", "10th")]


def extract_text(path):
    import pdfplumber
    parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages[:15]:
            parts.append(page.extract_text() or "")
    return "\n".join(parts).strip()


def _has(text, skill):
    return re.search(r"(?<![a-z0-9+#.])" + re.escape(skill) + r"(?![a-z0-9+#])", text) is not None


def analyze_text(text):
    low = (text or "").lower()
    skills = [s for s in SKILLS if _has(low, s)]
    edu = []
    for key, label in EDU:
        if key in low and label not in edu:
            edu.append(label)
    years = 0.0
    for m in re.finditer(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", low):
        years = max(years, min(float(m.group(1)), 40))
    if years == 0 and re.search(r"intern(ship)?", low):
        years = 0.5
    return {"skills": skills, "education": edu, "experience_years": years}


def skill_gap(required_csv, student_skills):
    req = [s.strip().lower() for s in (required_csv or "").split(",") if s.strip()]
    have = {s.strip().lower() for s in (student_skills if isinstance(student_skills, (list, set))
                                        else (student_skills or "").split(",")) if s.strip()}
    if not req:
        return {"match": 0.0, "matched": [], "missing": [], "suggestions": []}
    matched = [s for s in req if s in have]
    missing = [s for s in req if s not in have]
    return {"match": round(100 * len(matched) / len(req), 1), "matched": matched, "missing": missing,
            "suggestions": [f"Learn / add a project using '{s}' and mention it in your resume." for s in missing]}
