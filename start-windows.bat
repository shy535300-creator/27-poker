@echo off
cd /d "%~dp0"
if not defined ADMIN_PASSWORD set /p ADMIN_PASSWORD=Enter a strong admin password (at least 12 characters): 
node server.js
pause
