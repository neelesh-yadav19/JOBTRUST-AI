-- JobTrust AI MySQL schema (auto-generated from backend/models.py)
CREATE DATABASE IF NOT EXISTS jobtrust_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE jobtrust_ai;
SET FOREIGN_KEY_CHECKS=0;

CREATE TABLE companies (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(160) NOT NULL, 
	website VARCHAR(255), 
	domain VARCHAR(160), 
	industry VARCHAR(100), 
	description TEXT, 
	verification_status VARCHAR(20), 
	created_at DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_companies_domain ON companies (domain);
CREATE INDEX ix_companies_name ON companies (name);
CREATE INDEX ix_companies_verification_status ON companies (verification_status);

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(120) NOT NULL, 
	email VARCHAR(160) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	`role` VARCHAR(20) NOT NULL, 
	is_active BOOL NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE INDEX ix_users_role ON users (`role`);

CREATE TABLE admin_logs (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	admin_id INTEGER, 
	action VARCHAR(80) NOT NULL, 
	details VARCHAR(255), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(admin_id) REFERENCES users (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_admin_logs_admin_id ON admin_logs (admin_id);

CREATE TABLE company_verification (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	company_id INTEGER NOT NULL, 
	check_type VARCHAR(40), 
	result VARCHAR(10), 
	details VARCHAR(255), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_company_verification_company_id ON company_verification (company_id);

CREATE TABLE notifications (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	message VARCHAR(255) NOT NULL, 
	is_read BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_notifications_is_read ON notifications (is_read);
CREATE INDEX ix_notifications_user_id ON notifications (user_id);

CREATE TABLE placement_drives (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	title VARCHAR(160) NOT NULL, 
	company_id INTEGER, 
	drive_date DATE, 
	venue VARCHAR(160), 
	description TEXT, 
	created_by INTEGER, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(created_by) REFERENCES users (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_placement_drives_company_id ON placement_drives (company_id);
CREATE INDEX ix_placement_drives_drive_date ON placement_drives (drive_date);

CREATE TABLE recruiters (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	company_id INTEGER NOT NULL, 
	designation VARCHAR(100), 
	phone VARCHAR(20), 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(company_id) REFERENCES companies (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_recruiters_company_id ON recruiters (company_id);

CREATE TABLE students (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	college VARCHAR(160), 
	branch VARCHAR(80), 
	cgpa FLOAT, 
	graduation_year INTEGER, 
	phone VARCHAR(20), 
	skills TEXT, 
	education TEXT, 
	placed BOOL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_students_placed ON students (placed);

CREATE TABLE jobs (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	company_id INTEGER NOT NULL, 
	recruiter_id INTEGER NOT NULL, 
	drive_id INTEGER, 
	title VARCHAR(160) NOT NULL, 
	description TEXT NOT NULL, 
	requirements TEXT, 
	job_type VARCHAR(20), 
	location VARCHAR(120), 
	salary VARCHAR(80), 
	contact_email VARCHAR(160), 
	status VARCHAR(20), 
	risk_score INTEGER, 
	risk_level VARCHAR(10), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(company_id) REFERENCES companies (id), 
	FOREIGN KEY(recruiter_id) REFERENCES recruiters (id), 
	FOREIGN KEY(drive_id) REFERENCES placement_drives (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_jobs_company_id ON jobs (company_id);
CREATE INDEX ix_jobs_created_at ON jobs (created_at);
CREATE INDEX ix_jobs_drive_id ON jobs (drive_id);
CREATE INDEX ix_jobs_job_type ON jobs (job_type);
CREATE INDEX ix_jobs_recruiter_id ON jobs (recruiter_id);
CREATE INDEX ix_jobs_status ON jobs (status);

CREATE TABLE resumes (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	student_id INTEGER NOT NULL, 
	original_name VARCHAR(200), 
	stored_name VARCHAR(80) NOT NULL, 
	text TEXT, 
	skills TEXT, 
	education TEXT, 
	experience_years FLOAT, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(student_id) REFERENCES students (id) ON DELETE CASCADE, 
	UNIQUE (stored_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_resumes_student_id ON resumes (student_id);

CREATE TABLE applications (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	job_id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	resume_id INTEGER, 
	status VARCHAR(20), 
	match_score FLOAT, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_job_student UNIQUE (job_id, student_id), 
	FOREIGN KEY(job_id) REFERENCES jobs (id) ON DELETE CASCADE, 
	FOREIGN KEY(student_id) REFERENCES students (id) ON DELETE CASCADE, 
	FOREIGN KEY(resume_id) REFERENCES resumes (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_applications_job_id ON applications (job_id);
CREATE INDEX ix_applications_status ON applications (status);
CREATE INDEX ix_applications_student_id ON applications (student_id);

CREATE TABLE fraud_analysis (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	job_id INTEGER, 
	user_id INTEGER, 
	input_text TEXT, 
	risk_score INTEGER, 
	risk_level VARCHAR(10), 
	ml_score FLOAT, 
	rule_score INTEGER, 
	signals TEXT, 
	model_version VARCHAR(40), 
	reviewed BOOL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(job_id) REFERENCES jobs (id) ON DELETE SET NULL, 
	FOREIGN KEY(user_id) REFERENCES users (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_fraud_analysis_created_at ON fraud_analysis (created_at);
CREATE INDEX ix_fraud_analysis_job_id ON fraud_analysis (job_id);
CREATE INDEX ix_fraud_analysis_risk_score ON fraud_analysis (risk_score);
CREATE INDEX ix_fraud_analysis_user_id ON fraud_analysis (user_id);

CREATE TABLE interviews (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	application_id INTEGER NOT NULL, 
	scheduled_at DATETIME NOT NULL, 
	mode VARCHAR(20), 
	location_or_link VARCHAR(255), 
	notes TEXT, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(application_id) REFERENCES applications (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE INDEX ix_interviews_application_id ON interviews (application_id);

SET FOREIGN_KEY_CHECKS=1;