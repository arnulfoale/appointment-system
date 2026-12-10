@echo off
cd /d "%~dp0\.."
echo ===== docker compose down (containers removed, volume kept) =====
docker compose down
echo ===== docker ps -a =====
docker ps -a
echo ===== docker volume ls (pgdata is still here) =====
docker volume ls
echo ===== docker compose up -d (data should come back) =====
docker compose up -d
docker compose ps
pause
