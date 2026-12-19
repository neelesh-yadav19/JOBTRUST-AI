"""Regenerates database/schema.sql (MySQL DDL) from the SQLAlchemy models:  python -m database.export_schema"""
import os
from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateIndex, CreateTable
from backend import create_app, db

app = create_app()
out = ["-- JobTrust AI MySQL schema (auto-generated from backend/models.py)",
       "CREATE DATABASE IF NOT EXISTS jobtrust_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
       "USE jobtrust_ai;", "SET FOREIGN_KEY_CHECKS=0;", ""]
with app.app_context():
    for t in db.metadata.sorted_tables:
        out.append(str(CreateTable(t).compile(dialect=mysql.dialect())).strip() + " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;")
        for ix in sorted(t.indexes, key=lambda i: i.name):
            out.append(str(CreateIndex(ix).compile(dialect=mysql.dialect())).strip() + ";")
        out.append("")
out.append("SET FOREIGN_KEY_CHECKS=1;")
with open(os.path.join(os.path.dirname(__file__), "schema.sql"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("schema.sql written")
