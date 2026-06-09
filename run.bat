@echo off
title STI Cyber Command - TUI Launcher
color 0a
cls

echo ==================================================
echo       STI CYBER COMMAND - SYSTEM TUI LAUNCHER
echo ==================================================
echo.
echo [1] Start Main System TUI (main.py)
echo [2] Run Captive Portal Injector Manually
echo [3] Run BLE Fast Pair Spoofing Manually (Requires Linux/WSL)
echo [4] Exit
echo.

set /p choice="Select an option [1-4]: "

if "%choice%"=="1" (
    cls
    python main.py
    pause
    goto :eof
)
if "%choice%"=="2" (
    cls
    echo [*] Starting Captive Portal Injector...
    python scripts\captive_portal_injector.py
    pause
    goto :eof
)
if "%choice%"=="3" (
    cls
    echo [!] WARNING: BLE Spoofing is best run natively on Linux or WSL with USB Passthrough.
    echo [*] Starting BLE Spoofing Python Script...
    python scripts\ble_ping.py
    pause
    goto :eof
)
if "%choice%"=="4" (
    exit
)

echo Invalid choice.
pause
