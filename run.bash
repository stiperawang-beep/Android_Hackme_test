#!/bin/bash

function show_menu() {
    clear
    echo -e "\e[1;32m=================================================="
    echo -e "      STI CYBER COMMAND - SYSTEM TUI LAUNCHER"
    echo -e "==================================================\e[0m"
    echo ""
    echo "[1] Start Main System TUI (main.py)"
    echo "[2] Run Captive Portal Injector Manually"
    echo "[3] Run BLE Fast Pair Spoofing Manually (Python)"
    echo "[4] Run BLE Fast Pair Spoofing Manually (Bash)"
    echo "[5] Exit"
    echo ""
}

while True; do
    show_menu
    read -p "Select an option [1-5]: " choice

    case $choice in
        1)
            clear
            sudo python3 main.py
            read -p "Press Enter to continue..."
            ;;
        2)
            clear
            echo "[*] Starting Captive Portal Injector..."
            sudo python3 scripts/captive_portal_injector.py
            read -p "Press Enter to continue..."
            ;;
        3)
            clear
            echo "[*] Starting BLE Spoofing (Python)..."
            sudo python3 scripts/ble_ping.py
            read -p "Press Enter to continue..."
            ;;
        4)
            clear
            echo "[*] Starting BLE Spoofing (Bash)..."
            sudo bash scripts/ble_ping.sh
            read -p "Press Enter to continue..."
            ;;
        5)
            echo "Exiting..."
            exit 0
            ;;
        *)
            echo "Invalid choice."
            read -p "Press Enter to continue..."
            ;;
    esac
done
