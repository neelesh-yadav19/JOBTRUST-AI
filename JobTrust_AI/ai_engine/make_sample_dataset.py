"""Generates a SYNTHETIC demo dataset so the pipeline runs out of the box.
For the real project use EMSCAD (fake_job_postings.csv) - see README."""
import os
import random

import pandas as pd

random.seed(42)
OUT = os.path.join(os.path.dirname(__file__), "..", "dataset", "sample_fake_job_postings.csv")

ROLES = ["Python Developer", "Data Analyst", "Software Engineer", "QA Tester", "Web Developer", "ML Engineer",
         "Support Engineer", "Business Analyst", "Java Developer", "DevOps Engineer"]
LEGIT = ["We are looking for a {r} to join our engineering team. You will design, build and test features, "
         "participate in code reviews and work with product managers. Requirements: bachelor's degree in computer "
         "science, knowledge of {s}, good communication skills. The process includes a technical interview and an HR round. "
         "We offer competitive salary, health insurance and learning budget.",
         "{c} is hiring a {r}. Responsibilities include analysing requirements, writing clean maintainable code, "
         "documenting work and collaborating across teams. Skills: {s}, teamwork, problem solving. "
         "Selection through online assessment, two technical interviews and managerial discussion.",
         "Internship opportunity for {r}: 6 month paid internship working on real projects with mentorship. "
         "Eligibility: pursuing B.Tech or MCA, basic knowledge of {s}. Stipend as per company norms. "
         "Apply through our careers page with your resume."]
FRAUD = ["URGENT HIRING!!! Work from home {r} job, earn Rs 5000 per day, no interview, no experience required. "
         "Pay registration fee of Rs 1500 to confirm your seat. Contact us on WhatsApp now. Limited seats, apply immediately!",
         "Guaranteed job for freshers. Direct joining without interview. Send your Aadhaar card, bank account number and "
         "pay refundable security deposit Rs 2000 to get offer letter instantly. Telegram us for details. {r} data entry typing job.",
         "Earn up to $500 per week from home! Simple copy paste task based job, no skills needed. "
         "Processing fee required for training kit. Send money via UPI, contact on whatsapp. 100% placement guarantee!",
         "Hiring {r} immediately, easy online income. Add 10 members and earn referral commission. "
         "Pay joining fee, share OTP and bank details to receive your salary account. Hurry, last chance!"]
SK = ["Python, SQL", "Java, Spring", "JavaScript, React", "Excel, Power BI", "Flask, MySQL", "Git, Docker"]
CO = ["Nimbus Soft", "Orbit Labs", "Veritas Systems", "BlueLeaf Tech", "Quantum Works", "Pixel Forge"]


def main(n_legit=450, n_fraud=150):
    rows = []
    for _ in range(n_legit):
        rows.append({"title": random.choice(ROLES), "company_profile": random.choice(CO),
                     "description": random.choice(LEGIT).format(r=random.choice(ROLES), s=random.choice(SK), c=random.choice(CO)),
                     "requirements": random.choice(SK), "fraudulent": 0})
    for _ in range(n_fraud):
        rows.append({"title": random.choice(ROLES), "company_profile": "",
                     "description": random.choice(FRAUD).format(r=random.choice(ROLES)),
                     "requirements": "", "fraudulent": 1})
    random.shuffle(rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("Wrote", os.path.abspath(OUT), len(rows), "rows")


if __name__ == "__main__":
    main()
