@echo off
cd /d "%~dp0\.."
if not exist .env copy .env.example .env
echo ===== docker --version =====
docker --version
echo ===== docker compose version =====
docker compose version
echo ===== docker compose up --build -d =====
docker compose up --build -d
echo ===== docker images =====
docker images
echo ===== docker compose ps =====
docker compose ps
echo ===== docker ps =====
docker ps
echo ===== docker volume ls =====
docker volume ls
echo.
echo App: http://localhost:8000
pause
