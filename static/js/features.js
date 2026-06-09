const MODULES = {
    "core-ops-list": [
        { id: "01", name: "List Connected Devices", style: "mod-core" },
        { id: "02", name: "Select Target Device", style: "mod-core" },
        { id: "03", name: "Reboot System", style: "mod-core" },
        { id: "04", name: "Reboot Recovery", style: "mod-core" },
        { id: "05", name: "Reboot Bootloader", style: "mod-core" },
        { id: "06", name: "Open Shell", style: "mod-core" },
        { id: "07", name: "List Installed Apps", style: "mod-core" },
        { id: "08", name: "Install APK", style: "mod-core", needs_input: "Enter full path to APK file" },
        { id: "09", name: "Uninstall App", style: "mod-core", needs_input: "Enter package name (e.g. com.example.app)" },
        { id: "10", name: "Clear App Data", style: "mod-core", needs_input: "Enter package name to clear" },
        { id: "11", name: "Take Screenshot", style: "mod-core" },
        { id: "12", name: "Record Screen", style: "mod-core" },
        { id: "13", name: "Push File", style: "mod-core" },
        { id: "14", name: "Pull File", style: "mod-core" }
    ],
    "surveillance-list": [
        { id: "15", name: "Get Battery Info", style: "mod-surv" },
        { id: "16", name: "Get Memory Info", style: "mod-surv" },
        { id: "17", name: "Connect via TCP/IP", style: "mod-surv" },
        { id: "18", name: "Start Screen Mirroring", style: "mod-surv" },
        { id: "19", name: "View System Logs", style: "mod-surv" },
        { id: "20", name: "View Top Processes", style: "mod-surv" },
        { id: "38", name: "Stream Front Camera", style: "mod-surv" },
        { id: "39", name: "Stream Back Camera", style: "mod-surv" },
        { id: "40", name: "Live Audio Capture", style: "mod-surv" },
        { id: "50", name: "Screen Monitor", style: "mod-surv" }
    ],
    "intel-bypass-list": [
        { id: "31", name: "Notification Intercept", style: "mod-intel" },
        { id: "32", name: "Extract SMS Database", style: "mod-intel" },
        { id: "33", name: "Extract Contacts Database", style: "mod-intel" },
        { id: "34", name: "Clipboard Access", style: "mod-intel" },
        { id: "51", name: "WiFi Password Extractor", style: "mod-intel" },
        { id: "53", name: "Account Harvester", style: "mod-intel" },
        { id: "68", name: "Call Log Extractor", style: "mod-intel" },
        { id: "69", name: "Calendar & Notes Dump", style: "mod-intel" },
        { id: "73", name: "Certificate Dump", style: "mod-intel" },
        { id: "41", name: "Keyguard Dismissal", style: "mod-intel" },
        { id: "42", name: "Database Reset (Root)", style: "mod-intel" },
        { id: "43", name: "PIN Brute Force (Auto)", style: "mod-intel" },
        { id: "44", name: "Turbo Brute Force", style: "mod-intel" },
        { id: "45", name: "Direct PIN Override", style: "mod-intel" },
        { id: "46", name: "Credential Reset", style: "mod-intel" }
    ],
    "override-list": [
        { id: "52", name: "GPS Location Tracker", style: "mod-over" },
        { id: "55", name: "IMEI & Device ID", style: "mod-over" },
        { id: "56", name: "Cell Tower Data", style: "mod-over" },
        { id: "57", name: "WiFi BSSID Geolocation", style: "mod-over" },
        { id: "58", name: "Phone Number Lookup", style: "mod-over" },
        { id: "59", name: "Launch Geo Map", style: "mod-over" },
        { id: "47", name: "ADB Keepalive Daemon", style: "mod-over" },
        { id: "48", name: "Fastboot Bridge", style: "mod-over" },
        { id: "49", name: "Wireless Pairing Assistant", style: "mod-over" }
    ],
    "covert-list": [
        { id: "21", name: "Inject Input", style: "mod-cov" },
        { id: "22", name: "Launch Application", style: "mod-cov" },
        { id: "23", name: "Execute Script / Macro", style: "mod-cov" },
        { id: "24", name: "Extract APK File", style: "mod-cov" },
        { id: "25", name: "System Indicator Manip.", style: "mod-cov" },
        { id: "26", name: "Permission Manager", style: "mod-cov" },
        { id: "27", name: "Network Tunneling", style: "mod-cov" },
        { id: "28", name: "System App Removal", style: "mod-cov" },
        { id: "29", name: "Mass Data Extraction", style: "mod-cov" },
        { id: "30", name: "Live Input Monitoring", style: "mod-cov" },
        { id: "35", name: "Device Lockdown", style: "mod-cov" },
        { id: "36", name: "Camera Trigger", style: "mod-cov" },
        { id: "37", name: "Full Device Backup", style: "mod-cov" },
        { id: "54", name: "Proxy Injection (MITM)", style: "mod-cov" }
    ],
    "new-intel-list": [
        { id: "60", name: "Hardware Sensor Data", style: "mod-new" },
        { id: "61", name: "System Settings Control", style: "mod-new" },
        { id: "62", name: "Component Control", style: "mod-new" },
        { id: "63", name: "Memory Cleanup & App Kill", style: "mod-new" },
        { id: "70", name: "Alarm Trigger", style: "mod-new" },
        { id: "71", name: "Notification Injection", style: "mod-new" },
        { id: "64", name: "App Metadata Inspector", style: "mod-new" },
        { id: "65", name: "Storage Analyzer", style: "mod-new" },
        { id: "66", name: "Network Scanner", style: "mod-new" },
        { id: "67", name: "Connection Monitor", style: "mod-new" },
        { id: "72", name: "App Version Checker", style: "mod-new" }
    ]
};

// Flatten to lookup map
const FEATURE_MAP = {};
for (const [listId, features] of Object.entries(MODULES)) {
    for (const f of features) {
        FEATURE_MAP[f.id] = f;
    }
}
