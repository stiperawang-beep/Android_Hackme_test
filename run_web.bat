@echo off
title Cecang Terminal OS - Web Dashboard

echo [!] Launching Cecang Web Backend Server...
start "Cecang Web Backend" cmd /k "python app.py"

echo [!] Opening Web Interface...
timeout /t 2 /nobreak >nul
start http://127.0.0.1:5000/
