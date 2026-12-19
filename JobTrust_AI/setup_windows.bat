@echo off
REM One-click setup for Windows (run from project folder)
py -3.13 -m venv venv || py -3 -m venv venv
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
python -m ai_engine.make_sample_dataset
python -m ai_engine.train
echo.
echo Edit .env (DB_PASSWORD), create MySQL DB:  mysql -u root -p ^< database\schema.sql
echo Then:  flask --app app seed   and   python app.py
