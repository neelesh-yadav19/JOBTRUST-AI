# JOBTRUST AI

### AI-Based College Placement Management & Fake Job Detection System

JOBTRUST AI is a Flask and MySQL based web application that combines a College Placement Management System with an AI-powered fake job risk detection system.

It provides three main user roles:

1. Student
2. Admin / TPO
3. Recruiter

The system helps students find job opportunities and allows administrators to identify potentially suspicious job postings using AI.

**Disclaimer:** AI fraud scores are risk indicators for human review, not proof of fraud.

## Main Features

### Student Module
- Student registration and login
- View available jobs and internships
- Apply for jobs
- Track application status
- Upload resume
- Resume analysis and skill-gap analysis

### Admin / TPO Module
- Admin dashboard
- Manage students and recruiters
- Verify companies
- Approve or reject job postings
- Monitor suspicious jobs
- Manage placement drives
- View reports and analytics

### Recruiter Module
- Recruiter registration and login
- Manage company profile
- Post jobs and internships
- Manage job applications

### AI Fraud Detection
- Detect potentially fake job postings
- Generate risk scores from 0 to 100
- Identify suspicious job descriptions
- Provide risk indicators for admin review


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Backend framework |
| HTML | Web page structure |
| CSS | Web page styling |
| JavaScript | Frontend functionality |
| Bootstrap 5 | Responsive UI |
| MySQL | Database |
| Scikit-learn | Machine Learning |
| Pandas | Data processing |
| Flask-SQLAlchemy | Database connectivity |
| Flask-Login | User authentication |
| Pytest | Software testing |


## Project Structure

- backend/ - Flask backend
- frontend/ - HTML, CSS and JavaScript
- ai_engine/ - AI fraud detection
- database/ - MySQL database files
- dataset/ - Training dataset
- models/ - Trained ML models
- reports/ - Project reports
- tests/ - Testing files
- uploads/ - Uploaded resumes

## Installation

1. Clone the repository:
   git clone https://github.com/neelesh-yadav19/JOBTRUST-AI.git

2. Open project folder:
   cd JOBTRUST-AI/JobTrust_AI

3. Create virtual environment:
   py -3.13 -m venv venv

4. Activate environment:
   venv\Scripts\activate

5. Install dependencies:
   pip install -r requirements.txt

6. Copy environment file:
   copy .env.example .env

7. Configure database settings in .env.

8. Start application:
   python app.py

9. Open browser:
   http://127.0.0.1:5000

## Testing Results

- 10 automated pytest tests passed.
- Student and Recruiter role access verified.
- Admin access protection tested.
- Invalid password rejection tested.
- MySQL database connectivity verified.
- Database tables and records verified.

## Developer

**Neelesh Yadav**
B.Tech - Computer Science & Engineering

Final Year Academic Project.

## Disclaimer

AI-generated risk scores are indicators for human review. They do not prove that a company or job posting is fraudulent.
