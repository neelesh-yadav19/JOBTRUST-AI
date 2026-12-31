# JOBTRUST AI
## AI-Powered College Placement Management System with Fake Job Detection


# JOBTRUST AI
## AI-Powered College Placement Management System with Fake Job Detection

### FINAL YEAR PROJECT REPORT

Submitted in partial fulfillment of the requirements for the award of the degree of

**Bachelor of Technology (B.Tech)**

**Department of Computer Science and Engineering**

**Seth Vishambhar Nath Institute of Engineering & Technology**

**Submitted By:**

Name: Neelesh Yadav

Course: B.Tech – Computer Science and Engineering

Academic Session: 2026–2027

Project Guide: [Guide Name]

---

# CERTIFICATE

This is to certify that the project entitled **"JOBTRUST AI – AI-Powered College Placement Management System with Fake Job Detection"** has been developed and submitted by **Neelesh Yadav**, a student of Bachelor of Technology in Computer Science and Engineering at Seth Vishambhar Nath Institute of Engineering & Technology.

The project has been carried out under the guidance of [Guide Name] during the academic session 2026–2027.

To the best of our knowledge, this work is submitted for academic evaluation.

**Project Guide:** __________________

**Head of Department:** __________________

**Date:** __________________

**Place:** __________________

---

# DECLARATION

I, **Neelesh Yadav**, student of Bachelor of Technology in Computer Science and Engineering at Seth Vishambhar Nath Institute of Engineering & Technology, hereby declare that the project entitled **"JOBTRUST AI – AI-Powered College Placement Management System with Fake Job Detection"** is my academic project work.

The project has been developed for educational purposes using Python, Flask, MySQL, frontend technologies, and machine learning techniques.

I declare that the information presented in this report is true to the best of my knowledge.

**Student Name:** Neelesh Yadav

**Signature:** __________________

**Date:** __________________

---

# ACKNOWLEDGEMENT

I would like to express my sincere gratitude to my project guide, faculty members, and the Department of Computer Science and Engineering at Seth Vishambhar Nath Institute of Engineering & Technology for their guidance and support throughout the development of this project.

I am thankful to my college for providing the opportunity and resources to work on this project.

I would also like to thank my friends and family for their encouragement and support.

Finally, I express my gratitude to everyone who directly or indirectly contributed to the successful development of JOBTRUST AI.

**Neelesh Yadav**

---

# ABSTRACT

JOBTRUST AI is an AI-powered College Placement Management System designed to simplify placement activities and help identify potentially fraudulent job postings.

The system provides separate interfaces for students, recruiters, and administrators. Students can view job opportunities, apply for jobs, upload resumes, and track application status. Recruiters can manage company information, post job opportunities, and handle applications. Administrators can manage users, verify companies, monitor placement activities, and view reports.

The system integrates rule-based analysis and machine learning techniques using TF-IDF and Scikit-learn to analyze job descriptions and generate fraud risk scores.

The application is developed using Python Flask, MySQL, HTML, CSS, JavaScript, and Bootstrap.

The main objective is to provide a centralized placement platform and an AI-assisted mechanism for identifying potentially suspicious job opportunities.

**Keywords:** Artificial Intelligence, Machine Learning, Flask, MySQL, Placement Management, Fake Job Detection, TF-IDF.

---

# TABLE OF CONTENTS

1. Certificate
2. Declaration
3. Acknowledgement
4. Abstract
5. Chapter 1 – Introduction
6. Chapter 2 – Existing System and Proposed System
7. Chapter 3 – System Requirements
8. Chapter 4 – System Design
9. Chapter 5 – Implementation
10. Chapter 6 – Testing and Results
11. Chapter 7 – Conclusion and Future Scope
12. References
13. Appendix

# Chapter 1: Introduction

## 1.1 Introduction

JOBTRUST AI is a web-based College Placement Management System integrated with Artificial Intelligence to identify potentially fraudulent job postings. The system provides a common platform for students, recruiters, and college placement administrators to manage placement activities efficiently.

The application is developed using Python Flask, MySQL, HTML, CSS, JavaScript, and Machine Learning techniques.

## 1.2 Problem Statement

Traditional college placement processes often involve manual management of student records, job opportunities, applications, and recruitment activities.

Students may also encounter fake job postings that demand registration fees, contain misleading information, or provide suspicious employment offers.

There is a need for a centralized platform that simplifies placement management and provides an automated mechanism to identify potentially risky job postings.

## 1.3 Objectives

- Develop a centralized placement management platform.
- Provide separate dashboards for students, recruiters, and administrators.
- Allow recruiters to post job opportunities.
- Enable students to view and apply for jobs.
- Implement AI-based fake job risk detection.
- Provide company verification and approval facilities.
- Manage applications, placement drives, and interviews.
- Generate placement-related reports and notifications.

## 1.4 Scope of the Project

The system covers student registration, recruiter management, job posting, application tracking, resume analysis, company verification, fraud risk analysis, placement drives, interviews, and administrative reporting.

It is designed primarily for college placement departments and can be extended for larger recruitment environments.

## 1.5 Proposed Solution

JOBTRUST AI combines placement management functionality with an AI-based job risk detection module. Job descriptions are analyzed using machine learning and rule-based techniques to generate a risk score and risk level.

The administrator can manage users, review company verification requests, and monitor suspicious job postings.

The generated risk score is an indicator for review and does not independently prove that a job is fraudulent.

## 1.6 Advantages

- Centralized placement management.
- Improved communication between students and recruiters.
- Faster application tracking.
- Automated job risk analysis.
- Better administrative monitoring.
- Reduced manual record management.
- Improved transparency in placement activities.


# Chapter 2: Existing System and Proposed System

## 2.1 Existing System

In many colleges, placement activities are managed through manual processes, spreadsheets, emails, and different communication platforms.

Students receive job information through notices, messages, and placement groups. Recruiters share job details with placement departments, while administrators maintain student and placement records separately.

### Limitations of Existing System

- Manual management of placement records.
- Lack of a centralized platform.
- Difficulty tracking student applications.
- Time-consuming communication.
- Limited company verification facilities.
- No integrated AI-based job risk detection.
- Difficulty generating placement reports.

## 2.2 Proposed System

JOBTRUST AI provides an integrated web-based platform for managing college placement activities.

It includes three main user roles: Student, Recruiter, and Admin/TPO.

The system also integrates a machine learning-based fraud detection module that analyzes job descriptions and identifies potentially suspicious job postings.

### Main Features

1. Student registration and login.
2. Recruiter registration and login.
3. Admin dashboard and user management.
4. Job posting and job browsing.
5. Online job application management.
6. Resume upload and analysis.
7. AI-based fake job risk detection.
8. Company verification workflow.
9. Placement drive management.
10. Interview scheduling.
11. Notifications and reports.

## 2.3 Comparison Between Existing and Proposed System

| Existing System | JOBTRUST AI |
|---|---|
| Manual record management | Centralized digital management |
| Separate communication channels | Integrated platform |
| Manual application tracking | Online application tracking |
| Limited job risk checking | AI-based risk analysis |
| Manual company verification | Admin-managed verification workflow |
| Manual report preparation | Digital reports and analytics |

## 2.4 Benefits of Proposed System

- Saves time and administrative effort.
- Provides a centralized placement environment.
- Improves application tracking.
- Helps identify potentially suspicious job postings.
- Supports better placement coordination.
- Provides role-based access to users.
- Makes placement information easier to manage.

## 2.5 Conclusion

The proposed JOBTRUST AI system addresses several limitations of traditional placement management by combining digital placement services with AI-assisted job risk analysis. It provides a more organized and transparent environment for students, recruiters, and placement administrators.




# Chapter 3: System Requirements

## 3.1 Hardware Requirements

The following hardware configuration is recommended for development and execution of JOBTRUST AI.

- Processor: Intel Core i3 or above
- RAM: Minimum 4 GB (8 GB recommended)
- Storage: Minimum 10 GB free space
- Operating System: Windows 10/11 or Linux
- Internet Connection: Required for installation and online access

## 3.2 Software Requirements

- Programming Language: Python
- Backend Framework: Flask
- Frontend: HTML5, CSS3, JavaScript
- UI Framework: Bootstrap 5
- Database: MySQL 8.0
- Machine Learning: Scikit-learn
- Data Processing: Pandas and NumPy
- Authentication: Flask-Login
- ORM: Flask-SQLAlchemy
- Testing: Pytest
- Code Editor: Visual Studio Code
- Browser: Google Chrome or Microsoft Edge

## 3.3 Functional Requirements

1. The system shall allow users to register and log in.
2. The system shall provide role-based dashboards.
3. Students shall be able to view available jobs.
4. Students shall be able to apply for jobs.
5. Recruiters shall be able to post and manage jobs.
6. Administrators shall be able to manage users.
7. Administrators shall be able to review company verification requests.
8. The system shall analyze job descriptions for potential fraud indicators.
9. Students shall be able to upload resumes.
10. Recruiters shall be able to manage applications.
11. Administrators shall be able to manage placement drives.
12. The system shall provide notifications and reports.

## 3.4 Non-Functional Requirements

### Security
The system uses password hashing, role-based access control, and CSRF protection to improve application security.

### Performance
The application should respond efficiently to normal user operations.

### Reliability
The system should maintain data consistency and handle invalid user inputs safely.

### Usability
The interface should be simple and understandable for students, recruiters, and administrators.

### Maintainability
The modular Flask architecture makes the application easier to maintain and extend.

### Scalability
The system should support future enhancements and additional placement-related modules.

## 3.5 Database Requirements

JOBTRUST AI uses MySQL to store application data.

The database contains the following major tables:

- users
- students
- recruiters
- companies
- jobs
- applications
- resumes
- fraud_analysis
- interviews
- placement_drives
- notifications
- company_verification
- admin_logs

## 3.6 Conclusion

The system requirements define the hardware, software, functional, and non-functional specifications needed to develop and operate JOBTRUST AI.



# Chapter 4: System Design

## 4.1 Introduction

System design describes the overall structure, components, modules, and data flow of JOBTRUST AI. The system follows a modular architecture using Flask, MySQL, and machine learning components.

## 4.2 System Architecture

The application consists of the following layers:

1. **Presentation Layer:** HTML, CSS, JavaScript, and Bootstrap provide the user interface.
2. **Application Layer:** Flask handles routing, business logic, authentication, and application workflows.
3. **Database Layer:** MySQL stores user, job, company, application, and other records.
4. **AI Layer:** Scikit-learn and TF-IDF support job description risk analysis.

Refer to the System Architecture Diagram in the docs folder.

### System Architecture Diagram

![System Architecture](System-Architecture.md)

## 4.3 Main System Modules

### 1. Student Module
- Student registration and login.
- View available job opportunities.
- Apply for jobs.
- Upload resumes.
- Track application status.
- Receive notifications.

### 2. Recruiter Module
- Recruiter registration and login.
- Manage company and job information.
- Post job opportunities.
- View applications.
- Manage recruitment activities.

### 3. Admin / TPO Module
- Manage students and recruiters.
- Review company verification requests.
- Monitor job postings.
- Manage placement drives.
- View reports and analytics.
- Review suspicious job alerts.

### 4. AI Fraud Detection Module
- Accept job description text.
- Analyze suspicious words and patterns.
- Apply rule-based and machine learning analysis.
- Generate a risk score between 0 and 100.
- Classify the job into a risk level.
- Store analysis results for review.

### 5. Resume Analysis Module
- Accept uploaded resumes.
- Extract resume text.
- Identify skills and education information.
- Support resume-based analysis.

## 4.4 Database Design

The MySQL database contains 13 major tables:

- Users
- Students
- Recruiters
- Companies
- Jobs
- Applications
- Resumes
- Fraud Analysis
- Interviews
- Placement Drives
- Notifications
- Company Verification
- Admin Logs

The tables are connected through primary keys and foreign keys to maintain relationships and data consistency.

Refer to the ER Diagram in the docs folder.

## 4.5 Data Flow Design

The system follows this general data flow:

1. User accesses the web application.
2. User logs in with valid credentials.
3. Flask verifies authentication and user role.
4. The user accesses the relevant dashboard.
5. Placement information is retrieved from or stored in MySQL.
6. Job descriptions can be submitted to the AI fraud detection module.
7. The AI module returns a risk score and risk level.
8. Relevant results and notifications are displayed to users and administrators.

## 4.6 Security Design

- Passwords are stored using secure password hashing.
- Role-based access controls restrict unauthorized operations.
- CSRF protection is used for forms.
- Input validation helps prevent invalid data.
- Database operations use SQLAlchemy ORM.
- Resume uploads are subject to file validation and size restrictions.

## 4.7 Conclusion

The system design provides a modular structure for managing placement activities and AI-assisted job risk analysis. It supports maintainability, security, and future enhancements.



# Chapter 5: Implementation

## 5.1 Introduction

The implementation phase converts the system design into a working web application. JOBTRUST AI is implemented using Python Flask, MySQL, frontend technologies, and machine learning libraries.

## 5.2 Frontend Implementation

The frontend is developed using:

- HTML5 for page structure.
- CSS3 for styling.
- JavaScript for interactive functionality.
- Bootstrap 5 for responsive layouts.

Separate dashboards are provided for students, recruiters, and administrators.

## 5.3 Backend Implementation

Python Flask is used to develop the backend application.

The backend manages:
- User authentication.
- Role-based access control.
- Job management.
- Student applications.
- Company verification.
- Resume processing.
- Interview and placement drive management.
- Notifications and reports.

## 5.4 Database Implementation

MySQL is used for persistent data storage.

Flask-SQLAlchemy manages database models and relationships. The database stores user profiles, companies, job postings, applications, resumes, fraud analysis results, and other placement information.

## 5.5 AI Fraud Detection Implementation

The AI module combines rule-based analysis and machine learning techniques.

The main processing steps are:

1. Receive the job description.
2. Preprocess the text.
3. Identify suspicious patterns using predefined rules.
4. Convert text into numerical features using TF-IDF.
5. Apply the trained machine learning model.
6. Generate a combined risk score.
7. Assign a risk level.
8. Store the analysis result.

The risk score is intended to support human review and should not be treated as a confirmed fraud decision.

## 5.6 Authentication and Authorization

The application uses Flask-Login for session-based authentication and role-based access control.

Different permissions are provided to students, recruiters, and administrators.

## 5.7 Resume Processing

The resume module accepts PDF uploads and extracts relevant text for analysis. It identifies information such as skills, education, and experience where available.

## 5.8 Conclusion

The implementation combines web technologies, database management, authentication, and AI-based analysis to provide an integrated placement management solution.




# Chapter 6: Testing and Results

## 6.1 Introduction

Software testing is performed to verify that JOBTRUST AI works as expected and that its major features operate correctly.

The project was tested using automated test cases and manual functional and security checks.

## 6.2 Testing Methodology

The following testing methods were used:

- Unit Testing
- Functional Testing
- Authentication Testing
- Role-Based Access Testing
- AI Module Testing
- Database Testing

## 6.3 Automated Testing Results

The project automated test suite was executed using Pytest.

**Test Summary:**
- Total Tests Passed: 10
- Total Warnings: 4
- Test Failures: 0

The warnings included a Scikit-learn model version compatibility warning. All 10 tests passed in the recorded test run.

## 6.4 Manual Testing Results

The following manual security checks were performed:

| Test Case | Expected Result | Status |
|---|---|---|
| Student accesses Admin dashboard | Access denied | Passed |
| Recruiter accesses Admin dashboard | Access denied | Passed |
| Logged-out user opens protected page | Redirect to login | Passed |
| Login with incorrect password | Login rejected | Passed |
| Logged-out user opens Admin Users page | Access denied | Passed |

## 6.5 AI Fraud Detection Testing

The AI fraud detection module was tested using sample job descriptions.

| Sample Job | Observed Risk Score | Risk Level |
|---|---:|---|
| Python Backend Internship | 4 | Low |
| Suspicious Work From Home Job | 97 | High |

These are observed demonstration results, not independently validated accuracy measurements.

## 6.6 System Results

The application successfully demonstrated:

- Student, recruiter, and admin login.
- Separate role-based dashboards.
- Job posting and job browsing.
- AI-based job risk analysis.
- Company verification workflow.
- Application management functionality.
- Database connectivity.

## 6.7 Limitations

- AI performance requires evaluation on a properly labelled, independent dataset.
- Risk scores are indicators and do not guarantee that a job is fraudulent.
- The current application requires further real-world testing before production deployment.

## 6.8 Conclusion

Testing demonstrated that the major application features and recorded security checks worked as expected. The automated test suite passed all 10 tests, while the AI module produced different risk scores for the tested sample job descriptions.



# Chapter 7: Conclusion and Future Scope

## 7.1 Conclusion

JOBTRUST AI is an AI-powered College Placement Management System developed to simplify and improve the placement process.

The system provides a centralized platform for students, recruiters, and college placement administrators. It includes user authentication, job management, application tracking, resume analysis, company verification, placement drives, interviews, and notifications.

The integration of rule-based analysis and machine learning techniques helps identify potentially suspicious job postings by generating risk scores and risk levels.

The project demonstrates how web development, database management, and artificial intelligence can be combined to solve practical problems in college placement management.

## 7.2 Future Scope

The project can be enhanced in several ways:

1. **Advanced AI Models:** Integrate transformer-based models such as BERT for improved job description analysis.
2. **Real-Time Notifications:** Add email and SMS notifications.
3. **Advanced Resume Matching:** Improve matching between student skills and job requirements.
4. **Company Verification:** Integrate additional trusted company verification sources.
5. **Cloud Deployment:** Deploy the application on a secure cloud platform.
6. **Mobile Application:** Develop Android and iOS applications.
7. **Advanced Analytics:** Add placement statistics, charts, and predictive analytics.
8. **Multilingual Support:** Provide interfaces in Hindi and other languages.

## 7.3 Final Conclusion

JOBTRUST AI provides a foundation for a smarter and more organized college placement environment. With further improvements, independent AI evaluation, and production security enhancements, it can be extended into a more comprehensive placement management solution.


# REFERENCES

The following technologies and documentation were referred to during the development of JOBTRUST AI:

1. Python Official Documentation – https://docs.python.org/3/
2. Flask Documentation – https://flask.palletsprojects.com/
3. MySQL Documentation – https://dev.mysql.com/doc/
4. Scikit-learn Documentation – https://scikit-learn.org/stable/
5. Bootstrap Documentation – https://getbootstrap.com/docs/
6. SQLAlchemy Documentation – https://docs.sqlalchemy.org/
7. Pandas Documentation – https://pandas.pydata.org/docs/
8. NumPy Documentation – https://numpy.org/doc/

# APPENDIX A: PROJECT SCREENSHOTS

The following screenshots demonstrate the main interfaces of JOBTRUST AI.

### Admin Dashboard
![Admin Dashboard](../screenshots/admin-dashboard.png)

### Student Dashboard
![Student Dashboard](../screenshots/student-dashboard.png)

### Recruiter Dashboard
![Recruiter Dashboard](../screenshots/recruiter-dashboard.png)

## A.1 Admin Dashboard

The admin dashboard provides an overview of students, companies, jobs, applications, and suspicious job alerts.

**Screenshot:** `screenshots/admin-dashboard.png`

## A.2 Student Dashboard

The student dashboard allows students to access job opportunities and placement-related features.

**Screenshot:** `screenshots/student-dashboard.png`

## A.3 Recruiter Dashboard

The recruiter dashboard allows recruiters to manage company information and job postings.

**Screenshot:** `screenshots/recruiter-dashboard.png`

# APPENDIX B: PROJECT TECHNOLOGY SUMMARY

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap 5 |
| Database | MySQL |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Data Processing | Pandas, NumPy |
| Testing | Pytest |
| Code Editor | Visual Studio Code |

# APPENDIX C: PROJECT REPOSITORY

**GitHub Repository:**

https://github.com/neelesh-yadav19/JOBTRUST-AI

The repository contains the project source code, database schema, documentation, screenshots, and supporting files.