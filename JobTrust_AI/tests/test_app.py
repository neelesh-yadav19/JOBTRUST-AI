import io
import pytest
from backend import create_app, db
from backend.models import Company, Job, User
from ai_engine.predictor import predict
from ai_engine.resume_analyzer import analyze_text, skill_gap
from database.seed import seed


@pytest.fixture()
def client():
    app = create_app("config.TestConfig")
    with app.app_context():
        seed()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def login(c, email, pw):
    return c.post("/login", data={"email": email, "password": pw}, follow_redirects=True)


def test_predictor_flags_scam_and_passes_legit():
    bad = predict("Data entry", "URGENT!!! Pay registration fee Rs 1500, no interview, contact WhatsApp, earn Rs 5000 per day", "", "x@gmail.com")
    good = predict("Backend Intern", "We are hiring an intern to build REST APIs using Flask and SQL, work with the team, take part in code reviews, "
                   "and learn testing. Selection includes an online test and a technical interview with the engineering team.", "Acme", "hr@acme.com", "https://acme.com")
    assert bad["risk_level"] == "High" and good["risk_level"] == "Low"
    assert "not proof" in bad["disclaimer"]


def test_resume_analysis():
    a = analyze_text("B.Tech CSE. Skills: Python, SQL, Flask, Git. 2 years experience")
    assert {"python", "sql", "flask"} <= set(a["skills"]) and a["experience_years"] == 2
    assert skill_gap("python,docker", a["skills"])["missing"] == ["docker"]


def test_login_and_role_protection(client):
    assert client.get("/student/dashboard").status_code == 302
    login(client, "student@demo.com", "Student@123")
    assert client.get("/student/dashboard").status_code == 200
    assert client.get("/admin/dashboard").status_code == 403
    assert client.get("/recruiter/dashboard").status_code == 403


def test_bad_login_and_password_hashing(client):
    assert client.post("/login", data={"email": "student@demo.com", "password": "wrong"}).status_code == 401
    assert User.query.filter_by(email="student@demo.com").first().password_hash != "Student@123"


def test_register_validation(client):
    r = client.post("/register", data={"name": "A", "email": "bad", "password": "x", "confirm": "y", "role": "student"})
    assert r.status_code == 400
    r = client.post("/register", data={"name": "New User", "email": "new@x.com", "password": "Passw0rdX", "confirm": "Passw0rdX", "role": "student"})
    assert r.status_code == 302


def test_student_check_job_and_apply_flow(client):
    login(client, "student@demo.com", "Student@123")
    r = client.post("/student/check-job", data={"description": "Pay registration fee and send Aadhaar to join immediately, no interview"})
    assert b"Risk score" in r.data
    jobs = client.get("/student/jobs")
    assert b"Python Backend Intern" in jobs.data and b"Data Entry Work From Home" not in jobs.data  # pending job hidden
    # applying without resume is blocked
    r = client.post("/student/jobs/1/apply", follow_redirects=False)
    assert r.status_code == 302 and "resume" in r.headers["Location"]


def test_upload_rejects_fake_pdf(client):
    login(client, "student@demo.com", "Student@123")
    r = client.post("/student/resume", data={"resume": (io.BytesIO(b"not a pdf"), "cv.pdf")}, content_type="multipart/form-data", follow_redirects=True)
    assert b"genuine PDF" in r.data


def test_admin_flow_and_csv(client):
    login(client, "admin@jobtrust.ai", "Admin@12345")
    assert client.get("/admin/dashboard").status_code == 200
    assert client.get("/admin/api/stats").json["students"] == 1
    assert client.get("/admin/reports/placement.csv").mimetype == "text/csv"
    pend = Job.query.filter_by(status="pending").first()
    client.post(f"/admin/jobs/{pend.id}", data={"action": "reject"})
    assert db.session.get(Job, pend.id).status == "rejected"
    c = Company.query.first()
    r = client.post(f"/admin/companies/{c.id}", data={"action": "run_checks"}, follow_redirects=True)
    assert r.status_code == 200


def test_recruiter_needs_verified_company(client):
    login(client, "hr@acmetech.example", "Recruiter@123")
    assert client.get("/recruiter/dashboard").status_code == 200
    assert client.get("/recruiter/jobs/new").status_code == 200  # demo company is verified
    c = Company.query.first(); c.verification_status = "pending"; db.session.commit()
    assert client.get("/recruiter/jobs/new").status_code == 302


def test_api_predict_requires_login(client):
    assert client.post("/api/predict", json={"description": "x" * 30}).status_code == 302
    login(client, "student@demo.com", "Student@123")
    assert client.post("/api/predict", json={"description": "Pay registration fee now, whatsapp us"}).json["risk_score"] > 0
