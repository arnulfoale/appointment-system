@echo off
cd /d "%~dp0\.."
echo ===== docker logs appointment_web (last 15 lines) =====
docker logs --tail 15 appointment_web
echo ===== docker inspect appointment_web (ports and env names) =====
docker inspect appointment_web --format "Ports: {{json .NetworkSettings.Ports}}"
docker inspect appointment_db --format "Mounts: {{json .Mounts}}"
echo ===== docker stop appointment_web =====
docker stop appointment_web
echo ===== docker ps -a =====
docker ps -a
echo ===== docker start appointment_web =====
docker start appointment_web
echo ===== docker ps =====
docker ps
echo ===== database check: rows in appointments table =====
docker exec appointment_db psql -U appuser -d appointments -c "SELECT id, patient_name, doctor, date, time, status FROM appointments;"
pause
