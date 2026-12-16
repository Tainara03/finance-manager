@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" goto missing
if not exist "frontend\node_modules" goto missing
pushd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
if errorlevel 1 (popd & pause & exit /b 1)
start "Finance Manager Backend" cmd /k ".\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
popd
pushd frontend
start "Finance Manager Frontend" cmd /k "npm.cmd start"
popd
echo Open http://localhost:4200 when the frontend is ready.
pause
exit /b 0
:missing
echo Install backend and frontend dependencies first. See README.md.
pause
exit /b 1
