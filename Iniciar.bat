@echo off
cd /d "%~dp0"
where python >nul 2>&1 || (echo Instala Python y agrega Python a PATH. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || (pause & exit /b 1)
start "" http://127.0.0.1:8000/
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
