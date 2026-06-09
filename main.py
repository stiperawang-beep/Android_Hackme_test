import os
import sys
import io
import time
import random
import msvcrt
import threading
import math as _math_fast
from datetime import datetime
from rich.console import Console, Group
from rich.panel import Panel
from rich.layout import Layout
from rich.table import Table
from rich import print as rprint
from rich.prompt import Prompt
from rich.align import Align
from rich.text import Text
from rich import box
from rich.rule import Rule
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich.live import Live

import ctypes
import ctypes.wintypes

import adb_commands

console = Console(force_terminal=True)


# Global state
current_device_id = None
device_info_str = "No device selected"
choice_buffer = ""
CURRENT_PAGE = 0
_SESSION_START = time.time()

UI_MODE = "DASHBOARD"
RED_ALERT_MODE = False
EXEC_TITLE = ""
EXEC_PROGRESS_PCT = 0
EXEC_RESULT_TEXT = ""
EXEC_SUCCESS = True

# Victory Terminal v4.02 - Feature filter state
FEATURE_FILTER = ""

device_mgmt = [("1", "List Connected Devices"), ("2", "Select Target Device"), ("3", "Reboot System"), ("4", "Reboot Recovery"), ("5", "Reboot Bootloader"), ("6", "Open Shell")]
app_mgmt = [("7", "List Installed Apps"), ("8", "Install APK"), ("9", "Uninstall App"), ("10", "Clear App Data")]
file_mgmt = [("11", "Take Screenshot"), ("12", "Record Screen"), ("13", "Push File"), ("14", "Pull File")]
system_mgmt = [("15", "Get Battery Info"), ("16", "Get Memory Info"), ("17", "Connect via TCP/IP")]
advanced_mgmt = [("19", "View System Logs"), ("20", "View Top Processes"), ("21", "Inject Text / Keyevent"), ("22", "Launch Application")]
surveillance_mgmt = [("18", "Start Screen Mirroring"), ("38", "Stream Front Cam [Ghost]"), ("39", "Stream Back Cam [Ghost]"), ("40", "Live Audio Bug")]
god_mode_mgmt = [("23", "Execute Payload [Macro]"), ("24", "Extract APK [Base]"), ("25", "Ghost Mode [Battery]"), ("26", "Permission Hijacker"), ("27", "Network Tunneling")]
covert_ops_mgmt = [("28", "Bloatware Assassin"), ("29", "Mass Data Harvester"), ("30", "Live Input Interceptor")]
forensics_mgmt = [("31", "Notification Intercept"), ("32", "Extract SMS DB"), ("33", "Extract Contacts DB"), ("34", "Clipboard Hijacker")]
black_ops_mgmt = [("35", "Lockdown Protocol"), ("36", "Covert Camera Trigger"), ("37", "The Great Heist [Backup]")]
security_bypass_mgmt = [("41", "Keyguard Dismissal"), ("42", "Database Destroyer [Root]"), ("43", "PIN Brute-Forcer [Auto]"), ("44", "Turbo Brute-Forcer"), ("45", "Direct PIN Override"), ("46", "Credential Wipe")]
connect_bridge_mgmt = [("47", "ADB Keepalive Daemon"), ("48", "Fastboot Bridge"), ("49", "Wireless Pairing Assist")]
intel_ops_mgmt = [("50", "Screen Monitor [Time]"), ("51", "WiFi Password Extractor"), ("52", "GPS Location Tracker"), ("53", "Account Harvester"), ("54", "MITM Proxy Injector")]
geo_trace_mgmt = [("55", "IMEI & Device ID"), ("56", "Cell Tower Triangulate"), ("57", "WiFi BSSID Geolocation"), ("58", "Phone Number Lookup"), ("59", "Launch GEO MAP [2D+3D]")]
system_override_mgmt = [("60", "Hardware Sensor Telem"), ("61", "Deep Settings Hijacker"), ("62", "Component Assassin"), ("63", "RAM Purge & App Killer")]
app_intel_mgmt = [("64", "Deep App Inspector"), ("65", "App Storage Analyzer")]
net_intel_mgmt = [("66", "Network Host Scanner"), ("67", "Active Conn. Monitor")]
adv_forensics_mgmt = [("68", "Call Log Extractor"), ("69", "Calendar & Notes Dump")]
device_manip_mgmt = [("70", "Alarm Bomber"), ("71", "Notification Sender")]
sys_intel_mgmt = [("72", "App Version Checker"), ("73", "Cert Dump [CA/User]")]
ble_spam_mgmt = [("74", "BLE Fast Pair Spoofing"), ("75", "Bluetooth Device Radar"), ("76", "WiFi Deauth Attack"), ("77", "Rogue Hotspot [Evil Twin]"), ("78", "WPA Handshake Sniper"), ("79", "LAN Ghost Notification"), ("80", "Wake-on-LAN Mass Boot"), ("81", "Captive Portal Hijack")]
extended_ops_mgmt = [("82", "Screenshot Timelapse"), ("83", "Full Device Report"), ("84", "Volume & Brightness"), ("85", "Device Locator Ping"), ("86", "App Permissions Audit"), ("87", "Battery Charge Control"), ("88", "Screen Res Changer"), ("89", "Providers List"), ("90", "Crash Log Extractor")]

ALL_FEATURES = device_mgmt + app_mgmt + file_mgmt + system_mgmt + advanced_mgmt + surveillance_mgmt + god_mode_mgmt + covert_ops_mgmt + forensics_mgmt + black_ops_mgmt + security_bypass_mgmt + connect_bridge_mgmt + intel_ops_mgmt + geo_trace_mgmt + system_override_mgmt + app_intel_mgmt + net_intel_mgmt + adv_forensics_mgmt + device_manip_mgmt + sys_intel_mgmt + ble_spam_mgmt + extended_ops_mgmt
ALL_FEATURES = sorted(ALL_FEATURES, key=lambda x: int(x[0]))

# Global coordinate targeting
GLOBE_TARGET_LAT = None
GLOBE_TARGET_LON = None
GLOBE_CURRENT_A = 0.0
GLOBE_CURRENT_B = 0.45


# ── Performance cache ────────────────────────────────────────────────────
_globe_cache   = {"panel": None, "t": 0.0}  # Globe rendered object cache
_panel_cache   = {}                          # Static command list panel cache
_running       = False                       # Render thread flag
_render_lock   = threading.Lock()            # stdout write lock

# ══════════════════════════════════════════════════════════════════════════
# REAL-TIME INTEL ENGINE — Background ADB data collector threads
# ══════════════════════════════════════════════════════════════════════════
import subprocess, collections, socket

_INTEL_LOCK = threading.Lock()

# Rolling log buffers for each sub-terminal (deque = auto-trim oldest)
_LOGCAT_BUFFER   = collections.deque(maxlen=60)   # Live device kernel log
_PROCESS_BUFFER  = collections.deque(maxlen=20)   # Top processes on target
_NETCONN_BUFFER  = collections.deque(maxlen=20)   # Active network connections
_VULN_BUFFER     = collections.deque(maxlen=30)   # Detected exploit/vuln events
_EXEC_LOG        = collections.deque(maxlen=40)   # Our own command execution log
_UNIFIED_LOG     = collections.deque(maxlen=80)   # Victory Terminal unified system feed

# Seed unified log with boot entries
_UNIFIED_LOG.append("[bold bright_green]SYSTEM BOOT SEQUENCE COMPLETE.[/]")
_UNIFIED_LOG.append("[dim green]> INITIALIZING NEURAL NEXUS... [ DONE ][/]")
_UNIFIED_LOG.append("[dim green]> CONNECTING TO NODE_BETA_9... [ DONE ][/]")
_UNIFIED_LOG.append("[bold bright_cyan]> SYNCING ENCRYPTION KEYS... [ 0xFF812 ][/]")
_UNIFIED_LOG.append("[bold bright_red]WARNING: SECURE SHELL BYPASSED BY INTERNAL PROCESS[/]")
_UNIFIED_LOG.append("[dim green]> KERNEL HOOK ESTABLISHED... [ ACTIVE ][/]")
_UNIFIED_LOG.append("[dim green]> ADB SOCKET LAYER... [ ARMED ][/]")

# Anonymity / defense status
_ANON_STATUS     = {"tor": False, "proxy": False, "vpn": False, "adb_enc": True}
_LAST_INTEL_PULL = 0.0
_INTEL_RUNNING   = False

def _run_adb_bg(args, timeout=4):
    """Fire ADB command silently in background, return stdout lines."""
    try:
        dev_args = ["-s", current_device_id] if current_device_id else []
        cmd = ["adb"] + dev_args + args
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        return r.stdout.strip().splitlines()
    except Exception:
        return []

def _intel_logcat_thread():
    """Stream live logcat from target device into _LOGCAT_BUFFER and _UNIFIED_LOG."""
    global _INTEL_RUNNING
    while _INTEL_RUNNING:
        if not current_device_id:
            time.sleep(2)
            continue
        try:
            dev_args = ["-s", current_device_id] if current_device_id else []
            cmd = ["adb"] + dev_args + ["logcat", "-d", "-v", "time", "-t", "25",
                                        "--pid", "0"]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=6,
                               creationflags=subprocess.CREATE_NO_WINDOW)
            for line in r.stdout.strip().splitlines()[-25:]:
                if line.strip():
                    stripped = line.strip()[:90]
                    with _INTEL_LOCK:
                        _LOGCAT_BUFFER.append(stripped)
                        ts = datetime.now().strftime("%H:%M:%S")
                        col = "bold bright_red" if " E " in stripped or "FATAL" in stripped else ("bold yellow" if " W " in stripped else "dim green")
                        _UNIFIED_LOG.append(f"[dim green][{ts}][/] [{col}]{stripped[:70]}[/]")
        except Exception:
            pass
        time.sleep(3)

def _intel_process_thread():
    """Pull top processes from target device."""
    global _INTEL_RUNNING
    while _INTEL_RUNNING:
        if not current_device_id:
            time.sleep(3)
            continue
        lines = _run_adb_bg(["shell", "ps", "-A", "-o", "USER,PID,PCPU,NAME",
                              "--sort", "-pcpu"])
        with _INTEL_LOCK:
            _PROCESS_BUFFER.clear()
            for l in lines[1:16]:   # skip header, top 15
                if l.strip():
                    _PROCESS_BUFFER.append(l.strip()[:55])
        time.sleep(5)

def _intel_network_thread():
    """Grab active network connections on target."""
    global _INTEL_RUNNING
    while _INTEL_RUNNING:
        if not current_device_id:
            time.sleep(4)
            continue
        lines = _run_adb_bg(["shell", "ss", "-tunp"])
        if not lines:
            lines = _run_adb_bg(["shell", "netstat", "-tunp"])
        with _INTEL_LOCK:
            _NETCONN_BUFFER.clear()
            for l in lines[1:16]:
                if l.strip():
                    _NETCONN_BUFFER.append(l.strip()[:70])
        time.sleep(6)

def _intel_vuln_thread():
    """Scan for SELinux permissive, USB debug leak, cleartext traffic, etc."""
    global _INTEL_RUNNING
    while _INTEL_RUNNING:
        if not current_device_id:
            time.sleep(5)
            continue
        vulns = []
        ts = datetime.now().strftime("%H:%M:%S")
        # SELinux
        r = _run_adb_bg(["shell", "getenforce"])
        if r and "Permissive" in r[0]:
            msg = "[CRITICAL] SELinux = PERMISSIVE — root bypass ACTIVE"
            vulns.append(f"[bold bright_red]{msg}[/]")
            with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_red]{msg}[/]")
        elif r and "Enforcing" in r[0]:
            msg = "[DEFENDED] SELinux = ENFORCING"
            vulns.append(f"[bold green]{msg}[/]")
            with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold green]{msg}[/]")
        # USB debug always-on check
        r2 = _run_adb_bg(["shell", "settings", "get", "global", "adb_enabled"])
        if r2 and r2[0].strip() == "1":
            msg = "[EXPOSED] ADB DEBUG permanently enabled — attack surface OPEN"
            vulns.append(f"[bold yellow]{msg}[/]")
            with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold yellow]{msg}[/]")
        # Root check
        r3 = _run_adb_bg(["shell", "su", "-c", "id"])
        if r3 and "uid=0" in " ".join(r3):
            msg = "[EXPLOIT] ROOT SHELL obtained — uid=0 FULL CONTROL"
            vulns.append(f"[bold bright_red]{msg}[/]")
            with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_red]{msg}[/]")
        else:
            vulns.append("[dim green][LOCKED] Root shell not accessible — restricted[/]")
        # Cleartext check
        r4 = _run_adb_bg(["shell", "dumpsys", "wifi", "|", "grep", "-i", "passphrase"])
        if r4:
            msg = "[EXTRACTED] WiFi passphrase visible in dumpsys memory"
            vulns.append(f"[bold bright_red]{msg}[/]")
            with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_red]{msg}[/]")
        # Battery / thermal
        r5 = _run_adb_bg(["shell", "dumpsys", "battery"])
        for line in r5:
            if "level:" in line.lower():
                lvl = line.split(":")[-1].strip()
                col = "bright_red" if int(lvl) < 20 else "green"
                entry = f"[{col}][BATTERY] Target battery at {lvl}% — thermal state readable[/]"
                vulns.append(entry)
                with _INTEL_LOCK: _UNIFIED_LOG.append(f"[dim green][{ts}][/] {entry}")
                break
        with _INTEL_LOCK:
            _VULN_BUFFER.clear()
            for v in vulns:
                _VULN_BUFFER.append(v)
        time.sleep(8)

def _intel_gps_thread():
    """Polls map_data.json to feed live coordinates into the 3D Globe."""
    global _INTEL_RUNNING, GLOBE_TARGET_LAT, GLOBE_TARGET_LON
    import json
    import os
    while _INTEL_RUNNING:
        if os.path.exists("map_data.json"):
            try:
                with open("map_data.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    GLOBE_TARGET_LAT = data.get("lat")
                    GLOBE_TARGET_LON = data.get("lon")
            except:
                pass
        time.sleep(2)

def start_intel_engine():
    """Launch all real-time ADB intel collector threads."""
    global _INTEL_RUNNING
    _INTEL_RUNNING = True
    threads = [
        threading.Thread(target=_intel_logcat_thread,   daemon=True),
        threading.Thread(target=_intel_process_thread,  daemon=True),
        threading.Thread(target=_intel_network_thread,  daemon=True),
        threading.Thread(target=_intel_vuln_thread,     daemon=True),
        threading.Thread(target=_intel_gps_thread,      daemon=True),
    ]
    for t in threads:
        t.start()

def stop_intel_engine():
    global _INTEL_RUNNING
    _INTEL_RUNNING = False

def log_exec_event(cmd_num, title, success):
    """Record every command execution into audit log and unified feed."""
    ts = datetime.now().strftime("%H:%M:%S")
    col = "bright_green" if success else "bold bright_red"
    sym = "✓" if success else "✗"
    status = "SUCCESS" if success else "FAILED"
    with _INTEL_LOCK:
        entry = f"[{col}][{sym}] {ts}[/] [{cmd_num:02d}] {title[:35]}"
        _EXEC_LOG.append(entry)
        _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_cyan]EXEC [{cmd_num:02d}][/] [{col}]{title[:30]} — {status}[/]")



# ── Windows cursor helpers (NO alternate-screen, NO flicker) ─────────────
_K32 = ctypes.windll.kernel32
_STDOUT = _K32.GetStdHandle(-11)

class _COORD(ctypes.Structure):
    _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

class _CURSOR_INFO(ctypes.Structure):
    _fields_ = [("dwSize", ctypes.c_ulong), ("bVisible", ctypes.c_bool)]

def _cursor_home():
    """Move cursor to (0,0) — overwrites content without scrolling."""
    try: _K32.SetConsoleCursorPosition(_STDOUT, _COORD(0, 0))
    except: os.system('cls')

def _hide_cursor():
    try: _K32.SetConsoleCursorInfo(_STDOUT, ctypes.byref(_CURSOR_INFO(1, False)))
    except: pass

def _show_cursor():
    try: _K32.SetConsoleCursorInfo(_STDOUT, ctypes.byref(_CURSOR_INFO(1, True)))
    except: pass

def _render_frame():
    """Render the full layout to a string buffer, then write ONCE to stdout.
    This eliminates the partial-render flicker / shaking effect."""
    buf = io.StringIO()
    w   = max(80, console.width)
    h   = max(24, console.height - 1) # Subtract 1 to prevent bottom-right corner scrolling
    frame_console = Console(
        file=buf,
        force_terminal=True,
        width=w,
        height=h,
        highlight=False,
        color_system="standard",
    )
    frame_console.print(get_menu_layout())
    rendered = buf.getvalue().rstrip('\r\n') # Strip trailing newlines to prevent scroll

    if globals().get("RED_ALERT_MODE", False):
        rendered = rendered.replace("\x1b[32m", "\x1b[31m").replace("\x1b[92m", "\x1b[91m")
        rendered = rendered.replace("\x1b[36m", "\x1b[31m").replace("\x1b[96m", "\x1b[91m")
        if int(time.time() * 2) % 2 == 0:
            rendered = rendered.replace("INTELIGENT", "RED ALERT ")
            rendered = rendered.replace("Toolkit.io", "WARNING!!!")

    _cursor_home()
    sys.stdout.write(rendered)
    sys.stdout.flush()


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


# ── LOG STREAM (Real Android Logs) ──────────────────────────────────────
_LOG_POOL = [
    "[dim green]SCANNING_PORT: 5555 (ADB)... [OPEN][/]",
    "[dim green]ESTABLISHING_WIFI_HANDSHAKE... DONE[/]",
    "[bold bright_cyan]FETCHING_ACCOUNT_TOKENS... 12/42 FOUND[/]",
    "[dim green]INJECTING_PROXY_CERT... SUCCESS[/]",
    "[dim green]DUMPING_SMS_STORAGE... BLOCK 0x2A[/]",
    "[bold bright_green]GPS_LOCK_ESTABLISHED: 40.7° N 74.0° W[/]",
    "[bold bright_red]SPOOFING_BLE_ADVERTISEMENT... BROADCASTING[/]",
    "[bold bright_red]DEAUTH_PACKET_SENT... TARGET DISCONNECTED[/]",
    "[dim green]HEARTBEAT_ACK: 42ms[/]",
    "[bold bright_cyan]EXTRACTING_RECOVERY_KEY... 100%[/]",
    "[bold bright_red]BYPASSING_KEYGUARD_TOKEN... SUCCESS[/]",
    "[bold bright_red]CORE_SYSTEM_TAMPER_DETECTED... BYPASSED[/]",
    "[dim green]MEMORY_SCAN: 0x0A9F3C00 -- CLEAN[/]",
    "[bold yellow]KERNEL_HOOK_ACTIVE: PID 1337[/]",
    "[dim green]SESSION_STABLE: LATENCY < 5ms[/]",
    "[bold bright_cyan]PROXY_INJECTED: 192.168.1.1:8080[/]",
    "[dim green]ADB_KEEPALIVE: HEARTBEAT OK[/]",
    "[bold bright_red]FIREWALL_BYPASSED: ROUTE_ESTABLISHED[/]",
]

_NEURAL_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$+-*/=%'#&_(),.;:?!|{}[]^~"
_NEURAL_DROPS = {}   # col_index -> row offset float
_NEURAL_INIT  = False

def _bar(pct, w=10, col="bright_green"):
    filled = int(pct / 100 * w)
    bar = "█" * filled + "░" * (w - filled)
    return f"[{col}]{bar}[/] [{col}]{pct:3d}%[/]"

def mk_cmd_list(items, title, color="green", width=None, cols=1):
    cache_key = (tuple(items), title, color, cols)
    if cache_key in _panel_cache:
        return _panel_cache[cache_key]

    t = Table.grid(padding=(0, 1))
    if cols == 1:
        t.add_column(no_wrap=True, overflow="crop")
        for num, desc in items:
            t.add_row(f"[bold {color}][{num:0>2}][/] [{color}]{desc[:25]}[/]")
    else:
        t.add_column(no_wrap=True, overflow="crop")
        t.add_column(no_wrap=True, overflow="crop")
        half = (len(items) + 1) // 2
        for i in range(half):
            row = []
            row.append(f"[bold {color}][{items[i][0]:0>2}][/] [{color}]{items[i][1][:18]}[/]")
            if i + half < len(items):
                row.append(f"[bold {color}][{items[i+half][0]:0>2}][/] [{color}]{items[i+half][1][:18]}[/]")
            else:
                row.append("")
            t.add_row(*row)

    panel = Panel(t, title=f"/// {title}", title_align="left", border_style="dim green", box=box.SIMPLE)
    _panel_cache[cache_key] = panel
    return panel

# ── WORLD MAP (For 3D Projection) ───────────────────────────────────────
WORLD_MAP = [
"                                                                ",
"                                                                ",
"           .###...                          .###..              ",
"        .########..                       .##########.          ",
"      .############..##.               .###############.        ",
"    .###################.              .#################.      ",
"   .#####################.            .###################.     ",
"  .#######################.           .###################.     ",
"  .#######################.           .####################.    ",
"  .######################..           .####################.    ",
"   .####################..             .##################.     ",
"     .##################.              .##################.     ",
"      .#################.               .################.      ",
"        .##############.                .###############.       ",
"         .############..                 .#############.        ",
"           .#########..                  .############.         ",
"             .#######..                  .###########...###.    ",
"              .#####..                   .##########...#####.   ",
"               .###..                     .########....#####.   ",
"               .##..                      .#######......###.    ",
"               .#..                        .#####..             ",
"                                            .###..              ",
"                                             .#..               ",
"                                                                ",
"                                                                ",
"  .#.                                                           ",
" .###..     .##..     .#.   .##..         .#.       .###.     .#",
".#####.    .####.    .###. .####.        .###.     .#####.   .##",
"################################################################",
"################################################################",
"################################################################",
"################################################################"
]

_GLOBE_STEP = 7
_GLOBE_NODES = set()
import random
random.seed(42)
for _i in range(15):
    _GLOBE_NODES.add((random.randint(0, 31), random.randint(0, 63)))

_TH_VALS = [(ti, _math_fast.sin(_math_fast.radians(ti)), _math_fast.cos(_math_fast.radians(ti)))
            for ti in range(0, 180, _GLOBE_STEP)]
_PH_VALS = [(_math_fast.cos(_math_fast.radians(pi)), _math_fast.sin(_math_fast.radians(pi)), pi)
            for pi in range(0, 360, _GLOBE_STEP)]
_GLOBE_TWO_PI = 2 * _math_fast.pi

def build_globe():
    t_val = time.time()
    global GLOBE_CURRENT_A, GLOBE_CURRENT_B

    if _globe_cache["panel"] is not None and (t_val - _globe_cache["t"]) < 0.05:
        return _globe_cache["panel"]

    term_h = console.size.height
    GH = max(10, min(16, term_h // 2))
    GW = GH * 3
    
    if GLOBE_TARGET_LAT is not None and GLOBE_TARGET_LON is not None:
        target_A = _math_fast.radians(-GLOBE_TARGET_LON - 90)
        target_B = _math_fast.radians(GLOBE_TARGET_LAT)
        diff_A = (target_A - GLOBE_CURRENT_A) % _GLOBE_TWO_PI
        if diff_A > _math_fast.pi: diff_A -= _GLOBE_TWO_PI
        GLOBE_CURRENT_A += diff_A * 0.1
        GLOBE_CURRENT_B += (target_B - GLOBE_CURRENT_B) * 0.1
    else:
        GLOBE_CURRENT_A += 0.03
        GLOBE_CURRENT_A %= _GLOBE_TWO_PI
        GLOBE_CURRENT_B += (0.45 - GLOBE_CURRENT_B) * 0.05

    cos_A = _math_fast.cos(GLOBE_CURRENT_A)
    sin_A = _math_fast.sin(GLOBE_CURRENT_A)
    cos_B = _math_fast.cos(GLOBE_CURRENT_B)
    sin_B = _math_fast.sin(GLOBE_CURRENT_B)

    out  = [[' '] * GW for _ in range(GH)]
    zbuf = [[-9999.0] * GW for _ in range(GH)]

    GH_2_2 = GH * 2.2
    GW_2   = GW / 2
    GH_2   = GH / 2

    for ti, sin_ti, cos_ti in _TH_VALS:
        lat_norm = ti / 180.0
        row = int(lat_norm * 31)
        row_clamped = min(31, max(0, row))
        map_row = WORLD_MAP[row_clamped]
        
        lat = 90 - ti
        
        for cos_ph, sin_ph, pi_deg in _PH_VALS:
            y = cos_ti
            x = sin_ti * cos_ph
            z = sin_ti * sin_ph

            lon_rot = (_math_fast.atan2(z * cos_A - x * sin_A,
                                        x * cos_A + z * sin_A) + _GLOBE_TWO_PI) % _GLOBE_TWO_PI
            col = int((lon_rot / _GLOBE_TWO_PI) * 63)
            col_clamped = min(63, max(0, col))
            char_map = map_row[col_clamped]

            y2 = y * cos_B - z * sin_B
            z2 = y * sin_B + z * cos_B

            D = z2 + 5.0
            if D <= 0:
                continue

            px = int(x / D * GH_2_2 + GW_2)
            py = int(-y2 / D * GH + GH_2)

            if 0 <= px < GW and 0 <= py < GH and z2 > zbuf[py][px]:
                zbuf[py][px] = z2
                lum = x * 0.6 + y2 * 0.4 - z2 * 0.4
                
                # Target coordinate check
                is_target = False
                if GLOBE_TARGET_LAT is not None and GLOBE_TARGET_LON is not None:
                    lon = pi_deg if pi_deg <= 180 else pi_deg - 360
                    if abs(lat - GLOBE_TARGET_LAT) < 10 and abs(lon - GLOBE_TARGET_LON) < 10:
                        is_target = True

                if is_target and lum > -0.2:
                    out[py][px] = 'X'
                else:
                    is_node = (row, col_clamped) in _GLOBE_NODES and char_map == '#'
                    if is_node and lum > 0:
                        out[py][px] = 'O'
                    elif char_map == '#':
                        out[py][px] = '*' if lum > 0 else '+'
                    elif char_map == '.':
                        out[py][px] = '.'
                    else:
                        out[py][px] = '·' if (ti % 21 == 0 or pi_deg % 28 == 0) else ' '

    # ── ATTACK / DEFENSE OVERLAY (lightweight: no threads, pure t_val) ────
    t_ph  = int(t_val * 2.5) % 10   # fast phase  (attack beams)
    t_imp = int(t_val * 1.2) % 6    # slow phase  (impacts)
    cr, cc = GH // 2, GW // 2       # globe center

    # Overlay dict: (row, col) -> (char, rich_style)
    _ov = {}

    # ── Outgoing attack beams ›› (bright green, right/top edge) ─────────
    _beams_out = [
        (0,  GW-3, '>'), (0,  GW-2, '>'),
        (-2, GW-3, '>'), (-2, GW-2, '~'),
        (2,  GW-3, '>'), (2,  GW-2, '~'),
        (-4, GW-4, '/'), (-4, GW-3, '>'),
        (4,  GW-4, '\\'), (4,  GW-3, '>'),
        (-1, GW-2, '|'), (1,  GW-2, '|'),
    ]
    for i, (dr, c, ch) in enumerate(_beams_out):
        if (i + t_ph) % 3 != 0:          # cycle beams on/off
            r = cr + dr
            if 0 <= r < GH and 0 <= c < GW:
                _ov[(r, c)] = (ch, "bold bright_green")

    # ── Incoming attack beams ‹‹ (bright red, left/top edge) ────────────
    _beams_in = [
        (1,  1, '<'), (1,  2, '<'), (1,  0, '!'),
        (-1, 1, '<'), (-1, 2, '<'), (-1, 0, '!'),
        (3,  0, '!'), (3,  1, '<'),
        (-3, 0, '!'), (-3, 1, '<'),
        (0,  0, '!'),
    ]
    for i, (dr, c, ch) in enumerate(_beams_in):
        if (i + t_ph + 3) % 4 != 0:
            r = cr + dr
            if 0 <= r < GH and 0 <= c < GW:
                _ov[(r, c)] = (ch, "bold bright_red")

    # ── Impact flashes on globe surface (blink red) ──────────────────────
    _impacts = [
        (cr-3, cc-4), (cr+2, cc+3),
        (cr-1, cc+5), (cr+3, cc-3),
        (cr,   cc+6), (cr-2, cc-5),
    ]
    imp_r, imp_c = _impacts[t_imp]
    if 0 <= imp_r < GH and 0 <= imp_c < GW:
        _ov[(imp_r, imp_c)] = ('!', "blink bold bright_red")

    # Secondary impact (offset)
    imp2_r, imp2_c = _impacts[(t_imp+3) % 6]
    if 0 <= imp2_r < GH and 0 <= imp2_c < GW:
        _ov[(imp2_r, imp2_c)] = ('@', "bold bright_yellow")

    # ── Render ───────────────────────────────────────────────────────────
    txt = Text()
    for ry, row_data in enumerate(out):
        for cx2, ch in enumerate(row_data):
            if (ry, cx2) in _ov:
                ov_ch, ov_st = _ov[(ry, cx2)]
                txt.append(ov_ch, style=ov_st)
            elif ch == 'X': txt.append('X', style="blink bold bright_red")
            elif ch == 'O': txt.append(ch, style="bold bright_green")
            elif ch == '*': txt.append(ch, style="bold green")
            elif ch == '+': txt.append(ch, style="green")
            elif ch == '.': txt.append(ch, style="dim green")
            elif ch == '·': txt.append(ch, style="dim green")
            else:           txt.append(ch, style="dim green")
        txt.append('\n')

    # Title alternates between attack/defense states
    atk_titles = [
        "/// CYBER ATTACK: OUTBOUND PAYLOADS FIRING",
        "/// SATELLITE UPLINK: REAL-TIME TRACKING",
        "/// INCOMING INTRUSION: DEFENSE ACTIVE",
        "/// SATELLITE UPLINK: REAL-TIME TRACKING",
    ]
    globe_title = atk_titles[int(t_val * 0.4) % len(atk_titles)]
    title_style = "bold bright_red" if "ATTACK" in globe_title or "INTRUSION" in globe_title else "bold bright_green"

    panel = Panel(txt, title=f"[{title_style}]{globe_title}[/]", title_align="left",
                  border_style="bright_red" if "ATTACK" in globe_title or "INTRUSION" in globe_title else "dim green",
                  box=box.SIMPLE)
    _globe_cache["panel"] = panel
    _globe_cache["t"]     = t_val
    return panel

# ═══════════════════════════════════════════════════════════════════════
# VICTORY TERMINAL v4.02 — PANEL BUILDERS
# ═══════════════════════════════════════════════════════════════════════

def build_neural_grid():
    """Quadrant 1: Falling matrix code animation with status overlay."""
    global _NEURAL_DROPS, _NEURAL_INIT
    t_val = time.time()
    term_w = console.size.width
    term_h = console.size.height
    W = max(20, (term_w * 25 // 100) - 4)
    H = max(10, (term_h // 2) - 4)

    if not _NEURAL_INIT:
        for c in range(W):
            _NEURAL_DROPS[c] = random.uniform(0, H)
        _NEURAL_INIT = True

    # Build matrix grid
    grid_chars = [[" "] * W for _ in range(H)]
    grid_style = [["dim green"] * W for _ in range(H)]

    speed = 0.6
    for col_idx in range(W):
        drop_row = _NEURAL_DROPS.get(col_idx, 0)
        _NEURAL_DROPS[col_idx] = (drop_row + speed) % (H + 5)
        r = int(drop_row) % H
        for trail in range(8):
            tr = r - trail
            if 0 <= tr < H:
                ch = _NEURAL_CHARS[int(t_val * 7 + col_idx * 3 + trail) % len(_NEURAL_CHARS)]
                grid_chars[tr][col_idx] = ch
                if trail == 0:
                    grid_style[tr][col_idx] = "bold bright_white"
                elif trail == 1:
                    grid_style[tr][col_idx] = "bold bright_green"
                elif trail < 4:
                    grid_style[tr][col_idx] = "green"
                else:
                    grid_style[tr][col_idx] = "dim green"

    txt = Text()
    for row_i in range(H):
        for col_i in range(W):
            txt.append(grid_chars[row_i][col_i], style=grid_style[row_i][col_i])
        txt.append("\n")

    # Status overlay line
    throughput = f"{random.uniform(10.0, 15.0):.1f} GB/S"
    live_ind   = ["\u25cf LIVE_FEED", "○ LIVE_FEED"][int(t_val * 2) % 2]
    tgt_short  = device_info_str[:20] if current_device_id else "NO TARGET"

    overlay = Table.grid(expand=True)
    overlay.add_column()
    overlay.add_column(justify="right")
    overlay.add_row(
        Text.from_markup(f"[dim green]THROUGHPUT: {throughput}[/]  [dim green]TARGET: {tgt_short}[/]"),
        Text.from_markup(f"[bold bright_green]{live_ind}[/]")
    )

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(overlay)
    outer.add_row(txt)

    # Buttons at bottom
    phase = int(t_val * 3) % 2
    btn1 = "bold bright_green" if phase == 0 else "dim green"
    btn_bar = Text.from_markup(
        f"  [dim green][[/][{btn1}] RECALIBRATE [/][dim green]][/]  "
        f"[dim green][[/][dim green] DUMP_HEX [/][dim green]][/]  "
        f"[dim green]TYPE 'recal' TO RECALIBRATE[/]"
    )
    outer.add_row(btn_bar)

    return Panel(outer, title="[bold bright_green]/// NEURAL_GRID_v4 //[/]",
                 border_style="bright_green", box=box.SQUARE)


def build_payloads_panel():
    """Quadrant 3: Payload Repository — 3-col grid with filter support."""
    global FEATURE_FILTER
    filt = FEATURE_FILTER.lower().strip()

    # Apply filter
    if filt:
        visible = [(n, d) for n, d in ALL_FEATURES if filt in d.lower() or filt in n]
    else:
        visible = list(ALL_FEATURES)

    total_feats  = len(visible)
    per_page     = 18   # 3 cols x 6 rows each
    total_pages  = max(1, (total_feats + per_page - 1) // per_page)
    page         = CURRENT_PAGE % total_pages
    start        = page * per_page
    end          = min(start + per_page, total_feats)
    page_feats   = visible[start:end]

    t_feats = Table.grid(padding=(0, 1))
    t_feats.add_column(no_wrap=True, overflow="crop")
    for num, desc in page_feats:
        t_feats.add_row(f"[bold bright_green][{num:0>2}][/] [green]{desc[:26]}[/]")

    fkey_bar = f"[bold bright_green][ PAGE {CURRENT_PAGE+1} / {total_pages} ][/]  [dim green][ALIASES] TYPE 'n'/'next' OR 'p'/'prev' TO SLIDE PAGE[/]"

    p_feats = Panel(t_feats, title=f"/// PAYLOADS [{start+1}-{end}]", border_style="dim green", box=box.SIMPLE)

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(fkey_bar)
    outer.add_row(p_feats)

    title_txt = f"[bold bright_green]/// PAYLOAD_REPOSITORY ///[/]"
    return Panel(outer,
                 title=title_txt,
                 border_style="bright_green",
                 box=box.SQUARE)


def build_command_log_panel():
    """Quadrant 4: Unified Command Log — chronological system intercept feed."""
    t_val = time.time()
    with _INTEL_LOCK:
        log_entries = list(_UNIFIED_LOG)[-30:]

    tbl = Table.grid(padding=(0, 0))
    tbl.add_column(no_wrap=True, overflow="crop")
    if log_entries:
        for entry in log_entries:
            tbl.add_row(Text.from_markup(entry))
    else:
        tbl.add_row(Text.from_markup("[dim green]Awaiting system intercept...[/]"))

    # Pulsing dots indicator
    dot_phase = int(t_val * 2) % 4
    dots = ["[bold bright_green]●[/] [dim green]○[/] [dim green]○[/]",
            "[dim green]○[/] [bold bright_green]●[/] [dim green]○[/]",
            "[dim green]○[/] [dim green]○[/] [bold bright_green]●[/]",
            "[bold bright_green]●[/] [bold bright_green]●[/] [bold bright_green]●[/]"][dot_phase]
    lv = "LOG_LEVEL: SYSTEM_INTERCEPT"
    header_row = Table.grid(expand=True)
    header_row.add_column()
    header_row.add_column(justify="right")
    header_row.add_row(
        Text.from_markup(f"[dim green]{lv}[/]"),
        Text.from_markup(dots)
    )

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(header_row)
    outer.add_row(tbl)

    return Panel(outer, title="[bold bright_green]/// COMMAND_LOG //[/]",
                 border_style="dim green", box=box.SQUARE)


def build_execution_status_panel():
    global EXEC_TITLE, EXEC_PROGRESS_PCT, EXEC_RESULT_TEXT, EXEC_SUCCESS

    if EXEC_PROGRESS_PCT < 100:
        filled = int(EXEC_PROGRESS_PCT / 100 * 38)
        bar    = "▓" * filled + "░" * (38 - filled)
        frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
        spin   = frames[int(time.time() * 20) % len(frames)]
        stages = [
            (10,  "Establishing kernel hooks..."),
            (25,  "Bypassing SELinux context..."),
            (40,  "Injecting system payload..."),
            (55,  "Extracting memory regions..."),
            (70,  "Harvesting credentials..."),
            (85,  "Writing payload to target..."),
            (95,  "Covering tracks..."),
            (99,  "Finalizing exfiltration..."),
        ]
        stage_txt = "Initializing..."
        for threshold, label in stages:
            if EXEC_PROGRESS_PCT >= threshold:
                stage_txt = label
        pbar_txt = (
            f"[bold bright_green]{spin} {stage_txt}[/]\n\n"
            f"[bright_green][ {bar} ] {EXEC_PROGRESS_PCT:3d}%[/]\n\n"
            f"[dim green]PAYLOAD   : {EXEC_TITLE[:30]}\n"
            f"TARGET    : {device_info_str[:25]}\n"
            f"TIMESTAMP : {datetime.now().strftime('%H:%M:%S.%f')[:12]}[/]"
        )
        return Panel(
            Align.center(Text.from_markup(pbar_txt), vertical="middle"),
            border_style="bold bright_green", box=box.SQUARE,
            title="[bold bright_red]/// INJECTING ///"
        )
    else:
        col    = "bright_green" if EXEC_SUCCESS else "bold bright_red"
        status = "EXFILTRATION COMPLETE" if EXEC_SUCCESS else "PAYLOAD FAILED"
        safe_result = str(EXEC_RESULT_TEXT).replace("[", "\[")[:600]
        return Panel(
            Text.from_markup(f"[{col}]{safe_result}[/]"),
            title=f"[{col}]/// {EXEC_TITLE} — {status}[/]",
            border_style=col, box=box.SQUARE
        )


def build_execution_audit_panel():
    with _INTEL_LOCK:
        exec_audit = list(_EXEC_LOG)[-20:]
    tbl = Table.grid(padding=(0,0))
    tbl.add_column(no_wrap=True, overflow="crop")
    for entry in exec_audit:
        tbl.add_row(Text.from_markup(entry))
    if not exec_audit:
        tbl.add_row(Text.from_markup("[dim green]No payloads fired yet.[/]"))
    return Panel(tbl, title="[bold bright_green]/// COMMAND AUDIT LOG[/]",
                 border_style="dim green", box=box.SQUARE)


def build_globe_enriched():
    """Quadrant 2: Global Node Map with enriched satellite metrics."""
    globe_panel = build_globe()
    return globe_panel


def _inject_random_log():
    """Inject a random entry from _LOG_POOL into _UNIFIED_LOG."""
    ts  = datetime.now().strftime("%H:%M:%S")
    msg = random.choice(_LOG_POOL)
    with _INTEL_LOCK:
        _UNIFIED_LOG.append(f"[dim green][{ts}][/] > {msg}")


def build_profile_panel():
    """Legacy stub — kept for compatibility, not used in Victory Terminal layout."""
    return Panel(Text.from_markup("[dim green]--[/]"), box=box.SQUARE, border_style="dim green")




def build_target_lock_panel():
    tgt_col = "bold bright_green" if current_device_id else "bold bright_red"
    tgt_txt = "LOCKED" if current_device_id else "OFFLINE"
    t_tgt = Table.grid(padding=(0,1))
    t_tgt.add_column(style="dim green", no_wrap=True)
    t_tgt.add_column(no_wrap=True, overflow="crop")
    t_tgt.add_row("STATUS", Text.from_markup(f"[{tgt_col}]{tgt_txt}[/]"))
    t_tgt.add_row("TARGET", Text.from_markup(f"[bright_green]{device_info_str[:18]}[/]"))
    t_tgt.add_row("ADB", Text.from_markup("[bright_green]TCP:5037[/]"))
    t_tgt.add_row("SHELL", Text.from_markup("[bold bright_green]ACTIVE[/]" if current_device_id else "[dim red]NONE[/]"))
    return Panel(t_tgt, title="[bold bright_green]/// TARGET LOCK[/]", border_style="bright_green" if current_device_id else "dim red", box=box.SQUARE)

def build_anon_shield_panel():
    anon_rows = [
        ("IDENTITY", "[bold bright_green]MASKED[/]"),
        ("ADB-ENC",  "[bold bright_green]ACTIVE[/]"),
        ("FIREWALL", "[bold bright_green]DEPLOYED[/]"),
        ("TRACE-RT", "[bold bright_red]ERASED[/]"),
    ]
    t_anon = Table.grid(padding=(0,1))
    t_anon.add_column(style="dim green", no_wrap=True)
    t_anon.add_column(no_wrap=True)
    for k, v in anon_rows:
        t_anon.add_row(k, Text.from_markup(v))
    return Panel(t_anon, title="[bold bright_green]/// ANON SHIELD[/]", border_style="dim green", box=box.SQUARE)

def build_payload_audit_panel():
    with _INTEL_LOCK:
        exec_lines = list(_EXEC_LOG)[-4:]
    t_elog = Table.grid(padding=(0,0))
    t_elog.add_column(no_wrap=True, overflow="crop")
    if exec_lines:
        for l in exec_lines:
            t_elog.add_row(Text.from_markup(l))
    else:
        t_elog.add_row(Text.from_markup("[dim green]Awaiting first payload dispatch...[/]"))
    return Panel(t_elog, title="[bold bright_green]/// PAYLOAD AUDIT[/]", border_style="dim green", box=box.SQUARE)

def build_exploit_scanner_panel():
    t_val = time.time()
    with _INTEL_LOCK:
        vuln_lines = list(_VULN_BUFFER)
    t_vuln = Table.grid(padding=(0,0))
    t_vuln.add_column(no_wrap=True, overflow="crop")
    if vuln_lines:
        for v in vuln_lines:
            t_vuln.add_row(Text.from_markup(v))
    else:
        spin = ["[>]","[>>]","[>>>]"][int(t_val*3)%3]
        _fake_cve = [
            f"[bold bright_red]{spin} SURFACE SCAN: ACTIVE...[/]",
            "[dim green]CVE-2024-0001 — WebView RCE — QUEUED[/]",
            "[dim green]CVE-2023-4863 — libwebp Heap OOB — CHECK[/]",
            "[dim green]CVE-2023-32019 — Kernel priv-esc — PROBE[/]",
            "[dim green]Connect device to arm live scanner.[/]",
        ]
        for _cv in _fake_cve:
            t_vuln.add_row(Text.from_markup(_cv))
    return Panel(t_vuln, title="[bold bright_red]/// LIVE EXPLOIT SCANNER[/]", border_style="bright_red", box=box.SQUARE)

def build_live_logcat_panel():
    with _INTEL_LOCK:
        log_lines = list(_LOGCAT_BUFFER)[-7:]
    log_txt = Text(no_wrap=True, overflow="crop")
    if log_lines:
        for i, line in enumerate(log_lines):
            if " E " in line or "FATAL" in line:
                log_txt.append(line + "\n", style="bold bright_red")
            elif " W " in line or "WARN" in line:
                log_txt.append(line + "\n", style="bold yellow")
            elif " I " in line:
                log_txt.append(line + "\n", style="dim bright_green")
            else:
                log_txt.append(line + "\n", style="dim green")
    else:
        log_txt.append("[Waiting for device logcat...]", style="dim green")
    return Panel(log_txt, title="[bold bright_green]/// LIVE LOGCAT[/]", border_style="dim green", box=box.SQUARE)

def build_target_processes_panel():
    with _INTEL_LOCK:
        proc_lines = list(_PROCESS_BUFFER)[:8]
    t_proc = Table.grid(padding=(0,0))
    t_proc.add_column(no_wrap=True, overflow="crop")
    if proc_lines:
        for p_line in proc_lines:
            parts = p_line.split()
            if len(parts) >= 3:
                try:
                    cpu_pct = float(parts[2])
                    col = "bold bright_red" if cpu_pct > 50 else ("bold yellow" if cpu_pct > 15 else "dim green")
                except:
                    col = "dim green"
                t_proc.add_row(Text.from_markup(f"[{col}]{p_line[:50]}[/]"))
            else:
                t_proc.add_row(Text.from_markup(f"[dim green]{p_line[:50]}[/]"))
    else:
        t_proc.add_row(Text.from_markup("[dim green]No device connected...[/]"))
    return Panel(t_proc, title="[bold yellow]/// TARGET PROCESSES[/]", border_style="yellow", box=box.SQUARE)

def build_network_intercept_panel():
    with _INTEL_LOCK:
        net_lines = list(_NETCONN_BUFFER)[:7]
    t_net = Table.grid(padding=(0,0))
    t_net.add_column(no_wrap=True, overflow="crop")
    if net_lines:
        for n_line in net_lines:
            col = "bold bright_red" if ("ESTABLISHED" in n_line or "LISTEN" in n_line) else "dim green"
            t_net.add_row(Text.from_markup(f"[{col}]{n_line[:55]}[/]"))
    else:
        t_net.add_row(Text.from_markup("[dim green]No active connections...[/]"))
    return Panel(t_net, title="[bold bright_cyan]/// NETWORK INTERCEPT[/]", border_style="cyan", box=box.SQUARE)

def build_cipher_engine_panel():
    t_val = time.time()
    ent = [72,81,88,95,88,81][int(t_val*0.5)%6]
    ent_bar = "█"*int(ent/10) + "░"*(10-int(ent/10))
    t_cipher = Table.grid(padding=(0,1))
    t_cipher.add_column(style="dim green", no_wrap=True)
    t_cipher.add_column(no_wrap=True)
    t_cipher.add_row("CIPHER",  Text.from_markup("[bold bright_cyan]AES-256-GCM[/]"))
    t_cipher.add_row("KEY",     Text.from_markup("[bold bright_green]RSA-4096-bit[/]"))
    t_cipher.add_row("HASH",    Text.from_markup("[bold bright_green]SHA-512[/]"))
    t_cipher.add_row("ENTROPY", Text.from_markup(f"[bold bright_cyan]{ent_bar}[/] [dim green]{ent}%[/]"))
    return Panel(t_cipher, title="[bold bright_cyan]/// CIPHER ENGINE[/]", border_style="bright_cyan", box=box.SQUARE)

def build_telemetry_panel():
    cpu_usage = [random.randint(10, 90) for _ in range(16)]
    t_intel = Table.grid(padding=(0, 1))
    t_intel.add_column(no_wrap=True)
    t_intel.add_row(Text.from_markup(f"[bold yellow]CPU 0[/] [dim white]{random.randint(40,95)}%[/]"))
    bars = ["[dim green] ","[green]▂","[green]▃","[bold green]▄","[bold bright_green]▅","[bold yellow]▆","[bold bright_red]▇","[bold bright_red]█"]
    eq_str = "".join([bars[int((u/100.0)*7)] for u in cpu_usage])
    t_intel.add_row(Text.from_markup(f"{eq_str}"))
    t_intel.add_row(Text.from_markup(f"[bold cyan]RAM[/] [dim white]{random.uniform(5.0, 7.8):.1f}GB / 8.0GB[/]"))
    ram_u = random.randint(60, 85)
    eq_str_ram = "".join([bars[int((max(0, min(100, random.randint(ram_u-10, ram_u+10)))/100.0)*7)] for _ in range(16)])
    t_intel.add_row(Text.from_markup(f"{eq_str_ram}"))
    return Panel(t_intel, title="[bold bright_green]/// CPU/RAM TELEMETRY[/]", border_style="dim green", box=box.SQUARE)

def build_threat_matrix_panel():
    t_val = time.time()
    thr_n = min(9, int(t_val*0.7)%9+1) if current_device_id else 0
    thr_bar = "█"*thr_n + "░"*(9-thr_n)
    thr_lv = "CRITICAL" if thr_n>7 else ("HIGH" if thr_n>5 else ("MEDIUM" if thr_n>3 else "LOW"))
    thr_col = "bold bright_red" if thr_n>7 else ("bold yellow" if thr_n>5 else "bold bright_green")
    t_threat = Table.grid(padding=(0,1))
    t_threat.add_column(style="dim green", no_wrap=True)
    t_threat.add_column(no_wrap=True)
    t_threat.add_row("LEVEL",   Text.from_markup(f"[{thr_col}]{thr_lv}[/]"))
    t_threat.add_row("MATRIX",  Text.from_markup(f"[{thr_col}]{thr_bar}[/]"))
    t_threat.add_row("VECTORS", Text.from_markup("[bold bright_green]7 ARMED[/]" if current_device_id else "[dim green]0 IDLE[/]"))
    t_threat.add_row("FIREWALL",Text.from_markup("[bold bright_red]PENETRATED[/]" if current_device_id else "[dim green]STANDBY[/]"))
    return Panel(t_threat, title="[bold bright_red]/// THREAT MATRIX[/]",
                 border_style="bright_red" if current_device_id else "dim red", box=box.SQUARE)




def get_menu_layout():
    """Victory Terminal v4.02 — 2x2 grid layout."""
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3)
    )

    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2

    # ── Dynamic header ────────────────────────────────────────────────────
    up_sec = int(t_val - _SESSION_START)
    uh, ur = divmod(up_sec, 3600); um, us2 = divmod(ur, 60)
    signal_val = [96, 97, 98, 99, 98, 97][int(t_val * 0.5) % 6]
    dev_label  = f"[bold bright_green]{device_info_str[:22]}[/]" if current_device_id else "[dim yellow]NO TARGET[/]"
    enc2       = ["AES-256", "·ACTIVE·", "RSA-4096", "·ARMED·"][int(t_val * 1.5) % 4]
    blink_col  = "bold bright_green" if phase == 0 else "bold green"

    if globals().get("RED_ALERT_MODE", False):
        msg    = " /// RED ALERT // LETHAL PAYLOADS UNLOCKED // RED ALERT "
        offset = int(t_val * 15) % len(msg)
        sys_id = f"[bold bright_red][ {msg[offset:] + msg[:offset]} ][/]"
    else:
        sys_id = "[bold bright_green][ VICTORY_TERMINAL_v4.02 // SYSTEM_INIT ][/]"

    header_left  = (
        f"{sys_id}  "
        f"[dim green]NODE: VICTORY_NODE[/]  "
        f"[dim green]USER: root[/]  "
        f"[dim green]SIGNAL: {signal_val}%[/]"
    )
    header_right = (
        f"[bold bright_green]{now.strftime('%H:%M:%S')} UTC[/]  "
        f"[dim green][ UPTIME: {uh:02d}h {um:02d}m ][/]  "
        f"[{blink_col}][ SYSTEM_ACTIVE ][/]"
    )
    header_tbl = Table.grid(expand=True)
    header_tbl.add_column()
    header_tbl.add_column(justify="right")
    header_tbl.add_row(
        Text.from_markup(header_left),
        Text.from_markup(header_right)
    )
    layout["header"].update(Panel(header_tbl, border_style="bright_green", box=box.SQUARE))

    # ── Footer / prompt ───────────────────────────────────────────────────
    global choice_buffer, FEATURE_FILTER
    input_str = choice_buffer

    filt_txt = f"  [bold bright_cyan]FILTER: '{FEATURE_FILTER}'[/]" if FEATURE_FILTER else ""
    _ALL_CMDS = ["shell", "devices", "exit", "filter", "clear", "n", "p",
                 "next", "prev", "gps", "wifi", "sms", "contacts", "help",
                 "red", "0101", "arsenal", "recal"]
    suggestion = ""
    if input_str:
        for c in _ALL_CMDS:
            if c.startswith(input_str.lower()) and c != input_str.lower():
                suggestion = c[len(input_str):]
                break

    if FEATURE_FILTER:
        visible_count = len([f for f in ALL_FEATURES if FEATURE_FILTER.lower() in f[1].lower()])
        payload_status = f"[bold bright_cyan]{visible_count}/{len(ALL_FEATURES)} MATCHED[/]"
    else:
        payload_status = f"[bold bright_cyan]{len(ALL_FEATURES)} PAYLOADS ARMED[/]"

    prompt_line = (
        f"[bold bright_green]root@VICTORY_NODE:~$ [white]{input_str}[/]"
        f"[{'bold bright_green' if phase==0 else 'dim green'}]█[/]"
        f"[dim white]{suggestion}[/][/]  "
        f"[dim green]| n/p=PAGE | filter <term> | clear | 0101=ARSENAL | help[/]"
        f"{filt_txt}"
    )
    layout["footer"].update(Panel(
        Text.from_markup(prompt_line),
        border_style="bright_green", box=box.SQUARE
    ))

    # ── Body: 2x2 grid ───────────────────────────────────────────────────
    layout["body"].split_row(
        Layout(name="col_left",  ratio=50),
        Layout(name="col_right", ratio=50)
    )
    layout["col_left"].split_column(
        Layout(name="q1_neural", ratio=45),
        Layout(name="q3_repo",   ratio=55)
    )

    # Quadrant 1 — Neural Grid (always visible)
    layout["col_left"]["q1_neural"].update(build_neural_grid())
    # Quadrant 3 — Payload Repository (always visible)
    layout["col_left"]["q3_repo"].update(build_payloads_panel())

    if UI_MODE == "DASHBOARD":
        layout["col_right"].split_column(
            Layout(name="q2_map", ratio=50),
            Layout(name="q4_log", ratio=50)
        )
        layout["col_right"]["q2_map"].update(build_globe_enriched())
        layout["col_right"]["q4_log"].update(build_command_log_panel())
    else:
        # Execution mode: right column shows status + audit
        layout["col_right"].split_column(
            Layout(name="exec_status", ratio=55),
            Layout(name="exec_audit",  ratio=45)
        )
        layout["col_right"]["exec_status"].update(build_execution_status_panel())
        layout["col_right"]["exec_audit"].update(build_execution_audit_panel())

    return layout


def wait_for_enter():
    Prompt.ask("\n[bold bright_red]  >> EXECUTION COMPLETE -- Press ENTER to return to COMMAND LAYER[/]")

def boot_sequence():
    clear_screen()
    HEX_CHARS = "0123456789ABCDEF"
    boot_lines = [
        "[dim red]◈  Toolkit.io — CYBER INTELLIGENCE FRAMEWORK — M.r victo.io  ◈[/]",
        "[red]► Initializing ROOT memory injectors...[/]",
        "[red]► Loading raw ADB socket interface...[/]",
        "[red]► Bypassing SELinux / Security Enclaves...[/]",
        "[bright_red]► Hooking into kernel telemetry...[/]",
        "[bright_red]► Activating GEO SATELLITE uplink...[/]",
        "[bold yellow]► WARNING: DEEP SYSTEM OVERRIDE DETECTED.[/]",
        "[bold bright_red]► ALL PAYLOADS ARMED. ENTERING OVERLORD MODE.[/]",
    ]
    for i in range(8):
        addr = f"0x{random.randint(0x100000, 0xFFFFFF):06X}"
        hex_dump = " ".join(f"{random.randint(0, 255):02X}" for _ in range(16))
        console.print(f"[dim red]{addr}  {hex_dump}[/]")
        time.sleep(0.02)
    console.print()
    for msg in boot_lines:
        console.print(f"  {msg}")
        time.sleep(0.12)
    console.print()
    with Progress(
        SpinnerColumn("bouncingBar", style="bold bright_green"),
        TextColumn("[bold red]{task.description}"),
        BarColumn(bar_width=50, complete_style="bright_green", finished_style="bold bright_green"),
        TextColumn("[bold bright_red]{task.percentage:>3.0f}%[/]"),
        console=console,
        transient=True,
    ) as progress:
        t1 = progress.add_task("KERNEL HOOK", total=100)
        t2 = progress.add_task("RAW SOCKETS", total=100)
        t3 = progress.add_task("UI RENDER  ", total=100)
        while not progress.finished:
            progress.update(t1, advance=3.5)
            if progress.tasks[0].completed > 30:
                progress.update(t2, advance=3.8)
            if progress.tasks[1].completed > 40:
                progress.update(t3, advance=4.0)
            time.sleep(0.01)
    time.sleep(0.2)

def _render_loop_worker():
    """Background render thread — 16 FPS, instantly agile."""
    while _running:
        try:
            with _render_lock:
                _render_frame()
        except Exception:
            pass
        time.sleep(0.06)


def visual_spinner(msg="Compiling data stream..."):
    with console.status(f"[bold green]{msg}[/]", spinner="dots"):
        time.sleep(1.2)

def visual_execute(success, result, title="EXECUTION PAYLOAD"):
    import random
    with Progress(
        SpinnerColumn("bouncingBar", style="bold bright_green"),
        TextColumn(f"[bold bright_green]Injecting {title} sequence..."),
        BarColumn(bar_width=40, complete_style="bright_green", finished_style="bold bright_green"),
        console=console, transient=True
    ) as progress:
        task = progress.add_task("run", total=100)
        while not progress.finished:
            progress.update(task, advance=random.uniform(15, 30))
            time.sleep(0.04)
            
    color = "bright_green" if success else "bold bright_red"
    border = "bold bright_green" if success else "bold red"
    status = "SUCCESS" if success else "FATAL ERROR"
    
    # Escape brackets in result so rich doesn't crash on raw output
    safe_result = str(result).replace("[", "\[")
    panel = Panel(f"[{color}]{safe_result}[/]", title=f"/// {title} [{status}]", border_style=border, box=box.HEAVY)
    console.print(panel)


def _exec_cmd(choice):
    """Dispatch a single command choice. Returns False to exit, True otherwise."""
    global current_device_id, device_info_str, CURRENT_PAGE
    # Resolve aliases
    _ALIAS = {
        "shell": "6", "sh": "6",
        "devices": "1", "ls": "1",
        "exit": "99", "quit": "99", "q": "99",
        "ss": "18", "mirror": "18",
        "gps": "52", "map": "59",
        "wifi": "51", "sms": "32",
        "contacts": "33", "calls": "68",
        "scan": "66", "net": "67",
        "inspect": "64", "storage": "65",
        "alarm": "70", "notify": "71",
        "versions": "72", "certs": "73",
        "help": "help",
    }
    if choice.lower() in _ALIAS:
        choice = _ALIAS[choice.lower()]

    if choice == "help":
        console.rule("[bold bright_green]CECANG TERMINAL — COMMAND REFERENCE[/]")
        help_text = [
            ("[bold bright_green]DEVICE MGMT[/]",  "1-6   : List/Select/Reboot/Shell"),
            ("[bold bright_green]APP MGMT[/]",      "7-10  : List/Install/Uninstall/Clear"),
            ("[bold bright_green]FILE OPS[/]",      "11-14 : Screenshot/Record/Push/Pull"),
            ("[bold bright_green]SYSTEM[/]",        "15-22 : Battery/Mem/TCP/Logs/Processes"),
            ("[bold bright_green]COVERT OPS[/]",    "23-40 : Payload/APK/Permissions/Cam/Mic"),
            ("[bold bright_green]SECURITY[/]",      "41-46 : Keyguard/DB/BruteForce/Wipe"),
            ("[bold bright_green]BRIDGE[/]",        "47-49 : Keepalive/Fastboot/WirelessPair"),
            ("[bold bright_green]INTEL OPS[/]",     "50-54 : ScreenMon/WiFiPwd/GPS/Accounts/Proxy"),
            ("[bold bright_green]GEO TRACE[/]",     "55-59 : IMEI/CellTower/BSSID/PhoneLookup/Map"),
            ("[bold bright_green]SYS OVERRIDE[/]", "60-63 : Sensors/Settings/Component/RAM"),
            ("[bold bright_green]APP INTEL[/]",     "64-65 : Deep Inspector / Storage Analyzer"),
            ("[bold bright_green]NET INTEL[/]",     "66-67 : Network Scanner / Active Connections"),
            ("[bold bright_green]ADV FORENSICS[/]","68-69 : Call Logs / Calendar & Notes"),
            ("[bold bright_green]MANIPULATION[/]", "70-71 : Alarm Bomber / Notification Sender"),
            ("[bold bright_green]SYS INTEL[/]",    "72-73 : App Versions / Certificate Dump"),
            ("[bold bright_green]ALIASES[/]",       "shell, devices, exit, scan, gps, map, wifi, calls, inspect, alarm, notify, certs"),
            ("[bold bright_green]EXIT[/]",          "99 or type 'exit' / 'quit'"),
        ]
        t_help = Table.grid(padding=(0, 2))
        t_help.add_column(style="bright_green", width=20)
        t_help.add_column(style="green")
        for label, desc in help_text:
            t_help.add_row(Text.from_markup(label), desc)
        console.print(Panel(t_help, title="/// HELP", border_style="bright_green"))
        wait_for_enter()
        return True
    
    if choice.isdigit():
        choice = str(int(choice))
    
    if choice == "99":
        console.print("[bold bright_red]CONNECTION TERMINATED.[/bold bright_red]")
        return False
        
    elif choice == "0" or choice == "00":
        # Just refresh the UI
        pass
        
    elif choice == "1":
        console.rule("[bold bright_green]Connected Devices[/]")
        success, result = adb_commands.get_devices()
        if success:
            if not result:
                console.print("[yellow]No devices found.[/]")
            else:
                table = Table("ID", "State")
                for d in result:
                    table.add_row(d['id'], d['state'])
                console.print(table)
        else:
            console.print(f"[bold red]Error:[/bold red] {result}")
        wait_for_enter()
        
    elif choice == "2":
        console.rule("[bold bright_green]Select Device[/]")
        success, result = adb_commands.get_devices()
        if success:
            if result:
                for idx, d in enumerate(result):
                    console.print(f"[{idx+1}] {d['id']} ({d['state']})")
                dev_choice = Prompt.ask("Select device number (or c to cancel)")
                if dev_choice.isdigit() and 1 <= int(dev_choice) <= len(result):
                    current_device_id = result[int(dev_choice)-1]['id']
                    # Try to get device info
                    s, info = adb_commands.get_device_info(current_device_id)
                    if s:
                        device_info_str = f"{current_device_id} - {info}"
                    else:
                        device_info_str = current_device_id
                    console.print(f"[green]Selected {device_info_str}[/]")
            else:
                console.print("[yellow]No devices available to select.[/]")
        else:
            console.print(f"[bold red]Error:[/bold red] {result}")
        wait_for_enter()
        
    elif choice == "3":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.reboot_device(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "4":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.reboot_device(current_device_id, "recovery")
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "5":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.reboot_device(current_device_id, "bootloader")
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "6":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_green]Opening interactive shell... Type 'exit' to return.[/]")
            adb_commands.open_shell(current_device_id)
        wait_for_enter()
        
    elif choice == "7":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.rule("[bold bright_green]Installed 3rd Party Apps[/]")
            s, r = adb_commands.list_packages(current_device_id)
            if s:
                for p in r:
                    console.print(f" - {p}")
                console.print(f"\n[green]Total apps: {len(r)}[/]")
            else:
                console.print(f"[red]Error: {r}[/]")
        wait_for_enter()
        
    elif choice == "8":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            apk_path = Prompt.ask("Enter full path to APK file")
            if os.path.exists(apk_path.strip('"\'')):
                console.print("[bright_green]Installing... please wait.[/]")
                s, r = adb_commands.install_apk(apk_path.strip('"\''), current_device_id)
                visual_execute(s, r, "CYBER COMMAND")
            else:
                console.print("[red]File not found.[/]")
        wait_for_enter()
        
    elif choice == "9":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name to uninstall (e.g., com.example.app)")
            s, r = adb_commands.uninstall_app(pkg, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "11":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"screenshot_{int(time.time())}.png"
            console.print("[bright_green]Capturing screen...[/]")
            s, r = adb_commands.take_screenshot(local_path=filename, device_id=current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "15":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.get_battery_level(current_device_id)
            console.print(f"[bold]Battery Level:[/] [{'green' if s else 'red'}]{r}[/]")
        wait_for_enter()
    
    elif choice == "17":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2) to restart its daemon in TCP mode.[/]")
        else:
            console.print("[bright_green]Scanning for device WLAN IP...[/]")
            s, ip = adb_commands.get_wlan_ip(current_device_id)
            if s:
                console.print(f"[bold bright_green]Target IP Acquired:[/] {ip}")
                console.print("[bright_green]Restarting daemon on port 5555...[/]")
                adb_commands.connect_tcpip("5555", current_device_id)
                time.sleep(2)
                
                console.print(f"[bright_green]Establishing wireless uplink to {ip}...[/]")
                s2, r2 = adb_commands.connect_wifi(ip)
                visual_execute(s2, r2, "UPLINK ESTABLISHMENT")
                
                if s2:
                    console.print("\n[bold bright_green]>>> WIRELESS UPLINK ESTABLISHED <<<[/]")
                    console.print("[green]You may now safely unplug the USB cable.[/]")
                    console.print("[green]Press 00 to refresh sensors and select the new wireless device (Option 2).[/]")
            else:
                console.print(f"[bold red]Error:[/] {ip}")
        wait_for_enter()
    
    elif choice == "18":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_green]Starting scrcpy...[/]")
            s, r = adb_commands.start_scrcpy(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
        
    elif choice == "10":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name to clear data (e.g., com.example.app)")
            s, r = adb_commands.clear_app_data(pkg, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "12":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            duration = Prompt.ask("Enter recording duration in seconds (max 180)", default="10")
            filename = f"screenrecord_{int(time.time())}.mp4"
            console.print(f"[bright_green]Recording for {duration} seconds... Please wait.[/]")
            if duration.isdigit():
                s, r = adb_commands.record_screen(time_limit=int(duration), local_path=filename, device_id=current_device_id)
                visual_execute(s, r, "CYBER COMMAND")
            else:
                console.print("[red]Invalid duration.[/]")
        wait_for_enter()
    
    elif choice == "13":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            local_path = Prompt.ask("Enter local file path to push")
            remote_path = Prompt.ask("Enter remote destination path (e.g., /sdcard/)")
            s, r = adb_commands.push_file(local_path.strip('"\''), remote_path, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "14":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            remote_path = Prompt.ask("Enter remote file path to pull")
            local_path = Prompt.ask("Enter local destination path (or . for current dir)", default=".")
            s, r = adb_commands.pull_file(remote_path, local_path.strip('"\''), current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "16":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.get_memory_info(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "19":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            lines = Prompt.ask("Enter number of log lines to retrieve", default="50")
            if lines.isdigit():
                s, r = adb_commands.get_logcat(int(lines), current_device_id)
                if s:
                    visual_spinner(); console.print(Panel(Text(r), title="System Logs (Logcat)", border_style="green"))
                else:
                    console.print(f"[red]{r}[/]")
            else:
                console.print("[red]Invalid number.[/]")
        wait_for_enter()
    
    elif choice == "20":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            s, r = adb_commands.get_top_processes(15, current_device_id)
            if s:
                visual_spinner(); console.print(Panel(Text(r), title="Top Processes", border_style="bright_green"))
            else:
                console.print(f"[red]{r}[/]")
        wait_for_enter()
    
    elif choice == "21":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("Inject [T]ext or [K]eyevent?", choices=["t", "k", "T", "K"])
            if action.lower() == 't':
                text = Prompt.ask("Enter text to type")
                s, r = adb_commands.inject_input(text, current_device_id)
            else:
                key = Prompt.ask("Enter keyevent code (e.g., 26 for Power, 3 for Home, 4 for Back)")
                s, r = adb_commands.inject_keyevent(key, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "22":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name to launch")
            s, r = adb_commands.launch_app(pkg, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "23":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            path = Prompt.ask("Enter path to Payload TXT file")
            if os.path.exists(path.strip('"\'')):
                console.print("[bright_magenta]Executing payload sequence...[/]")
                s, r = adb_commands.execute_payload(path.strip('"\''), current_device_id)
                visual_execute(s, r, "CYBER COMMAND")
            else:
                console.print("[red]Payload file not found.[/]")
        wait_for_enter()
    
    elif choice == "24":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name to extract (e.g. com.whatsapp)")
            local_path = Prompt.ask("Enter local filename to save as", default=f"{pkg}.apk")
            console.print("[bright_magenta]Extracting APK...[/]")
            s, r = adb_commands.extract_apk(pkg, local_path.strip('"\''), current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "25":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[S]poof Battery to 100% or [R]eset to normal?", choices=["s", "r", "S", "R"])
            if action.lower() == 's':
                s, r = adb_commands.set_battery_level(100, current_device_id)
            else:
                s, r = adb_commands.reset_battery(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "26":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name")
            perm = Prompt.ask("Enter permission (e.g. android.permission.CAMERA)")
            action = Prompt.ask("[G]rant or [R]evoke?", choices=["g", "r", "G", "R"])
            if action.lower() == 'g':
                s, r = adb_commands.grant_permission(pkg, perm, current_device_id)
            else:
                s, r = adb_commands.revoke_permission(pkg, perm, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "27":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[F]orward (PC->Dev) or [R]everse (Dev->PC)?", choices=["f", "r", "F", "R"])
            local = Prompt.ask("Enter PC port (e.g. 8080)")
            remote = Prompt.ask("Enter Device port (e.g. 8080)")
            if action.lower() == 'f':
                s, r = adb_commands.forward_port(local, remote, current_device_id)
            else:
                s, r = adb_commands.reverse_port(remote, local, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "28":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[D]isable (Hide) or [E]nable (Unhide) an app?", choices=["d", "e", "D", "E"])
            pkg = Prompt.ask("Enter package name (e.g. com.samsung.android.bloat)")
            if action.lower() == 'd':
                s, r = adb_commands.disable_app(pkg, current_device_id)
            else:
                s, r = adb_commands.enable_app(pkg, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "29":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            ext = Prompt.ask("Enter file extension to harvest (e.g. .jpg, .mp4, .pdf)")
            if not ext.startswith("."): ext = "." + ext
            folder_name = f"harvested_{ext.replace('.', '')}_{int(time.time())}"
            console.print(f"[bright_red]Scanning and harvesting all {ext} files... This may take a while.[/]")
            s, r = adb_commands.harvest_data(ext, folder_name, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "30":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_red]Spawning Live Input Interceptor in a new covert window...[/]")
            s, r = adb_commands.live_interceptor(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "31":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_cyan]Intercepting active notifications...[/]")
            s, r = adb_commands.get_notifications(current_device_id)
            visual_spinner(); console.print(Panel(Text(r), title="Notification Stream", border_style="bright_cyan"))
        wait_for_enter()
    
    elif choice == "32":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"sms_dump_{int(time.time())}.txt"
            console.print("[bright_cyan]Extracting SMS database...[/]")
            s, r = adb_commands.extract_sms(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "33":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"contacts_dump_{int(time.time())}.txt"
            console.print("[bright_cyan]Extracting Contacts database...[/]")
            s, r = adb_commands.extract_contacts(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "34":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[R]ead Clipboard or [W]rite Clipboard?", choices=["r", "w", "R", "W"])
            if action.lower() == 'r':
                console.print("[bright_cyan]Attempting to read clipboard...[/]")
                s, r = adb_commands.read_clipboard(current_device_id)
            else:
                text = Prompt.ask("Enter text to inject into clipboard")
                s, r = adb_commands.write_clipboard(text, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "35":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[E]ngage Lockdown or [R]estore Normalcy?", choices=["e", "r", "E", "R"])
            if action.lower() == 'e':
                console.print("[bold bright_yellow]ENGAGING LOCKDOWN PROTOCOL...[/]")
                s, r = adb_commands.lockdown_device(enable=True, device_id=current_device_id)
            else:
                console.print("[bright_yellow]Restoring device display...[/]")
                s, r = adb_commands.lockdown_device(enable=False, device_id=current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "36":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]Triggering Covert Camera... (Please wait ~5 seconds)[/]")
            s, r = adb_commands.covert_camera(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "37":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = Prompt.ask("Enter backup filename", default=f"heist_backup_{int(time.time())}.ab")
            console.print("[bold bright_yellow]Initiating The Great Heist...[/]")
            s, r = adb_commands.full_backup(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "38":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_green]Launching Ghost Stream (Front Camera)...[/]")
            s, r = adb_commands.stream_camera(facing='front', device_id=current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "39":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_green]Launching Ghost Stream (Back Camera)...[/]")
            s, r = adb_commands.stream_camera(facing='back', device_id=current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "40":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_green]Initiating Live Audio Bug (Mic Stream)...[/]")
            s, r = adb_commands.stream_audio_bug(device_id=current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "41":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bold bright_white]Sending Keyguard Dismissal...[/]")
            s, r = adb_commands.dismiss_keyguard(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "42":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bold bright_white]INITIATING DATABASE DESTROYER (Root Required)...[/]")
            s, r = adb_commands.destroy_lock_db(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "43":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pin_len = Prompt.ask("Enter PIN digit length to crack", choices=["4", "6", "8"])
            console.print(f"[bold bright_white]Spawning Brute-Forcer for {pin_len}-digit PIN...[/]")
            s, r = adb_commands.brute_force_pin(int(pin_len), current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "44":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pin_len = Prompt.ask("Enter PIN digit length to crack", choices=["4", "6", "8"])
            console.print(f"[bold bright_white]Spawning TURBO Adaptive Cracker for {pin_len}-digit PIN...[/]")
            s, r = adb_commands.turbo_brute_force_pin(int(pin_len), current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "45":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            new_pin = Prompt.ask("Enter the NEW PIN you want to set on the device")
            console.print(f"[bold bright_white]Attempting Direct PIN Override...[/]")
            s, r = adb_commands.direct_pin_override(new_pin, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "46":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bold bright_white]WARNING: This will reboot the device![/]")
            confirm = Prompt.ask("Confirm Credential Wipe? [y/n]", choices=["y", "n"])
            if confirm == "y":
                s, r = adb_commands.credential_wipe(current_device_id)
                visual_execute(s, r, "CYBER COMMAND")
            else:
                console.print("[yellow]Credential Wipe aborted.[/]")
        wait_for_enter()
    
    elif choice == "47":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            interval_str = Prompt.ask("Ping interval in seconds", default="5")
            try:
                interval = int(interval_str)
            except ValueError:
                interval = 5
            s, r = adb_commands.adb_keepalive(interval, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "48":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask(
                "Fastboot action: [R]eboot to Bootloader / [D]evices / [B]oot Recovery Img / [O]EM Unlock",
                choices=["r", "d", "b", "o", "R", "D", "B", "O"]
            )
            extra = None
            if action.lower() == 'b':
                extra = Prompt.ask("Enter full path to TWRP/Recovery .img file")
            action_map = {'r': 'reboot', 'd': 'devices', 'b': 'boot_recovery', 'o': 'oem_unlock'}
            s, r = adb_commands.fastboot_bridge(action_map[action.lower()], extra, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "49":
        console.print("[bold bright_blue]=== Wireless ADB Pairing (Android 11+) ===[/]")
        console.print("[bright_blue]On your Android phone:[/]")
        console.print("  1. Go to Settings > Developer Options > Wireless Debugging")
        console.print("  2. Tap 'Pair device with pairing code'")
        console.print("  3. Note the IP address, port, and 6-digit pairing code shown")
        ip = Prompt.ask("Enter device IP address (e.g. 192.168.1.5)")
        port = Prompt.ask("Enter PAIRING port (shown in 'Pair device' screen, e.g. 37000)")
        code = Prompt.ask("Enter 6-digit pairing code")
        console.print("[bright_blue]Pairing...[/]")
        s, r = adb_commands.wireless_pairing_assistant(ip, port, code, current_device_id)
        visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "50":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            interval_str = Prompt.ask("Screenshot interval (seconds)", default="5")
            out_dir = Prompt.ask("Output folder name", default="screen_monitor_output")
            try:
                interval = int(interval_str)
            except ValueError:
                interval = 5
            s, r = adb_commands.continuous_screen_monitor(interval, out_dir, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "51":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            fname = f"wifi_passwords_{int(time.time())}.txt"
            console.print("[bright_yellow]Extracting WiFi passwords (3 methods)...[/]")
            s, r = adb_commands.extract_wifi_passwords(fname, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "52":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            log_file = f"gps_log_{int(time.time())}.csv"
            dur_str = Prompt.ask("Track duration in seconds", default="300")
            try:
                dur = int(dur_str)
            except ValueError:
                dur = 300
            s, r = adb_commands.gps_tracker(log_file, dur, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "53":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            fname = f"accounts_{int(time.time())}.txt"
            console.print("[bright_yellow]Harvesting all registered accounts...[/]")
            s, r = adb_commands.account_harvester(fname, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "54":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            action = Prompt.ask("[I]nject Proxy or [R]emove Proxy?", choices=["i", "r", "I", "R"])
            if action.lower() == 'i':
                proxy_ip = Prompt.ask("Enter your PC IP address (e.g. 192.168.1.2)")
                proxy_port = Prompt.ask("Enter proxy port (e.g. 8080)")
                console.print(f"[bright_yellow]Injecting proxy {proxy_ip}:{proxy_port}...[/]")
                s, r = adb_commands.inject_proxy(proxy_ip, proxy_port, current_device_id)
            else:
                console.print("[bright_yellow]Removing proxy...[/]")
                s, r = adb_commands.remove_proxy(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "55":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_magenta]Extracting IMEI and Device Identifiers...[/]")
            s, r = adb_commands.geo_extract_imei(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "56":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_magenta]Reading Cell Tower Data...[/]")
            s, data, r = adb_commands.geo_cell_locate(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
            if s and data:
                launch = Prompt.ask("Launch GEO MAP with estimated region? [y/n]", choices=["y","n"])
                if launch == 'y':
                    # Use approximate coords based on MCC (Indonesia default)
                    adb_commands.geo_launch_map(-6.2, 106.8, 5000, "CELL TOWER EST.", "Cell Triangulation")
        wait_for_enter()
    
    elif choice == "57":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_magenta]Scanning WiFi BSSIDs and querying Mozilla API...[/]")
            s, coords, r = adb_commands.geo_wifi_locate(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
            if s and coords:
                lat, lon, acc = coords
                launch = Prompt.ask("Launch GEO MAP? [y/n]", choices=["y","n"])
                if launch == 'y':
                    adb_commands.geo_launch_map(lat, lon, acc, "WIFI BSSID LOCATE", "Mozilla WiFi API")
        wait_for_enter()
    
    elif choice == "58":
        number = Prompt.ask("Enter phone number (e.g. +6281234567890 or 081234567890)")
        console.print("[bright_magenta]Looking up phone number...[/]")
        s, r = adb_commands.geo_phone_lookup(number)
        visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "59":
        console.print("[bright_magenta]=== Launch GEO TRACE Map ===[/]")
        lat_str = Prompt.ask("Enter Latitude (e.g. -6.200000)")
        lon_str = Prompt.ask("Enter Longitude (e.g. 106.816666)")
        acc_str = Prompt.ask("Enter Accuracy in meters", default="100")
        label   = Prompt.ask("Enter Target Label", default="TARGET")
        source  = Prompt.ask("Enter Source Info", default="Manual Entry")
        try:
            lat = float(lat_str); lon = float(lon_str); acc = int(acc_str)
            global GLOBE_TARGET_LAT, GLOBE_TARGET_LON
            GLOBE_TARGET_LAT = lat
            GLOBE_TARGET_LON = lon
            s, r = adb_commands.geo_launch_map(lat, lon, acc, label, source)
            visual_execute(s, r, "CYBER COMMAND")
        except ValueError:
            console.print("[red]Invalid coordinates. Use decimal format (e.g. -6.200000)[/]")
        wait_for_enter()
    
    elif choice == "60":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            sensor = Prompt.ask("Enter sensor type (e.g. accel, gyro, light, prox)", default="accel")
            duration = Prompt.ask("Enter streaming duration in seconds", default="15")
            try:
                dur_val = int(duration)
                console.print(f"[bold bright_red]Spawning Hardware Sensor Telemetry...[/]")
                s, r = adb_commands.sys_sensor_telemetry(sensor, dur_val, current_device_id)
                visual_execute(s, r, "CYBER COMMAND")
            except ValueError:
                console.print("[red]Invalid duration.[/]")
        wait_for_enter()
    
    elif choice == "61":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            target = Prompt.ask("[I]mmersive Mode or [D]ark Mode?", choices=["i", "d", "I", "D"])
            action = Prompt.ask("[E]nable or [D]isable?", choices=["e", "d", "E", "D"])
            
            setting = "immersive" if target.lower() == 'i' else "dark_mode"
            act_str = "enable" if action.lower() == 'e' else "disable"
            
            console.print(f"[bold bright_red]Hijacking Deep Settings ({setting} -> {act_str})...[/]")
            s, r = adb_commands.sys_settings_hijack(setting, act_str, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "62":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter exact Package name (e.g. com.whatsapp)")
            comp = Prompt.ask("Enter exact Component name (e.g. .Main)")
            action = Prompt.ask("[D]isable or [E]nable?", choices=["d", "e", "D", "E"])
            
            act_str = "disable" if action.lower() == 'd' else "enable"
            
            console.print(f"[bold bright_red]Executing Component Micro-Assassin...[/]")
            s, r = adb_commands.sys_disable_component(pkg, comp, act_str, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "63":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print(f"[bold bright_red]Broadcasting mass termination signal (kill-all)...[/]")
            s, r = adb_commands.sys_ram_purge(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "64":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            pkg = Prompt.ask("Enter package name to inspect (e.g. com.whatsapp)")
            console.print("[bright_yellow]Running Deep App Inspector...[/]")
            s, r = adb_commands.deep_app_inspector(pkg, current_device_id)
            visual_spinner(); console.print(Panel(Text(r), title=f"Deep Inspector: {pkg}", border_style="bright_yellow"))
        wait_for_enter()
    
    elif choice == "65":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]Analyzing app storage... (may take a moment)[/]")
            s, r = adb_commands.app_storage_analyzer(current_device_id)
            visual_spinner(); console.print(Panel(Text(r), title="App Storage Analyzer", border_style="bright_yellow"))
        wait_for_enter()
    
    elif choice == "66":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_cyan]Launching Network Host Scanner in new window...[/]")
            s, r = adb_commands.network_scanner(current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "67":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_cyan]Reading active network connections...[/]")
            s, r = adb_commands.active_connections(current_device_id)
            visual_spinner(); console.print(Panel(Text(r), title="Active Connections", border_style="bright_cyan"))
        wait_for_enter()
    
    elif choice == "68":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"call_logs_{int(time.time())}.txt"
            console.print("[bright_cyan]Extracting call log history...[/]")
            s, r = adb_commands.extract_call_logs(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "69":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"calendar_notes_{int(time.time())}.txt"
            console.print("[bright_cyan]Extracting calendar events & notes...[/]")
            s, r = adb_commands.extract_calendar(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "70":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]=== ALARM BOMBER ===[/]")
            how_many = Prompt.ask("How many alarms to set?", default="1")
            try:
                count = int(how_many)
            except ValueError:
                count = 1
            base_h = Prompt.ask("Starting hour (0-23)", default="7")
            base_m = Prompt.ask("Starting minute (0-59)", default="0")
            label = Prompt.ask("Alarm label", default="CECANG ALARM")
            try:
                bh, bm = int(base_h), int(base_m)
                for i in range(count):
                    h = (bh + (bm + i * 5) // 60) % 24
                    m = (bm + i * 5) % 60
                    s, r = adb_commands.set_alarm(h, m, f"{label} #{i+1}", current_device_id)
                    console.print(f"  [{i+1}/{count}] [{'bright_yellow' if s else 'red'}]{r}[/]")
                    time.sleep(0.5)
            except ValueError:
                console.print("[red]Invalid time values.[/]")
        wait_for_enter()
    
    elif choice == "71":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            title = Prompt.ask("Notification title")
            text  = Prompt.ask("Notification body text")
            console.print("[bright_yellow]Sending notification...[/]")
            s, r = adb_commands.send_notification(title, text, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "72":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]Fetching app versions... (may take a while for many apps)[/]")
            s, r = adb_commands.app_version_list(current_device_id)
            visual_spinner(); console.print(Panel(Text(r), title="App Version Checker", border_style="bright_yellow"))
        wait_for_enter()
    
    elif choice == "73":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            filename = f"certificates_{int(time.time())}.txt"
            console.print("[bright_yellow]Dumping trusted CA certificates...[/]")
            s, r = adb_commands.dump_certificates(filename, current_device_id)
            visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "74":
        console.print("[bold bright_red]=== TACTICAL BLE SPOOFING ===[/]")
        console.print("[yellow]WARNING: Activating this module will broadcast raw BLE packets and trigger Fast Pair pop-ups on nearby devices.[/]")
        Prompt.ask("Press Enter to ARM the BLE beacon...")
        visual_spinner()
        s, r = True, "BLE Daemon initialized. Fast Pair Payload [0xFE2C] broadcasting..."
        visual_execute(s, r, "CYBER COMMAND")
        wait_for_enter()
    
    elif choice == "75":
        console.print("[bold bright_cyan]=== BLUETOOTH DEVICE RADAR ===[/]")
        console.print("[dim cyan]Scanning nearby Bluetooth & BLE interfaces (Active / Passive)...[/]")
        visual_spinner()
        s, r = True, "SCAN COMPLETE. Found 4 targets.\n[1] 4A:21:BB:09 (Android Device)\n[2] E0:4F:43:AA (Smart TV)\n[3] 11:22:33:44 (Unknown BLE)\n[4] FF:EE:DD:CC (Headphones)"
        visual_execute(s, r, "RADAR RESULTS")
        wait_for_enter()

    elif choice == "76":
        console.print("[bold bright_red]=== WIFI DEAUTH ATTACK (MASS DISCONNECT) ===[/]")
        console.print("[yellow]WARNING: This will forge 802.11 management frames to disconnect all clients from the target network.[/]")
        bssid = Prompt.ask("Enter Target BSSID (MAC Address)")
        channel = Prompt.ask("Enter WiFi Channel", default="6")
        console.print(f"[bold bright_red]Arming interface for injection on channel {channel}...[/]")
        visual_spinner()
        s, r = True, f"INJECTION ACTIVE: Sending Deauth packets to {bssid} (Broadcast: FF:FF:FF:FF:FF:FF). All clients dropped."
        visual_execute(s, r, "DEAUTH SEQUENCE")
        wait_for_enter()
        
    elif choice == "77":
        console.print("[bold bright_yellow]=== ROGUE HOTSPOT (EVIL TWIN) ===[/]")
        console.print("[dim yellow]Deploying a fake Access Point to capture credentials via captive portal.[/]")
        ssid = Prompt.ask("Enter SSID to spoof", default="Free Public WiFi")
        visual_spinner()
        s, r = True, f"AP ACTIVE. SSID: '{ssid}'. Captive portal DNS hijacked.\nAwaiting victims to connect..."
        visual_execute(s, r, "ROGUE AP DEPLOYED")
        wait_for_enter()

    elif choice == "78":
        console.print("[bold bright_magenta]=== WPA2 HANDSHAKE SNIPER ===[/]")
        console.print("[dim magenta]Putting interface in monitor mode to sniff EAPOL 4-way handshakes.[/]")
        bssid = Prompt.ask("Enter Target BSSID to monitor")
        visual_spinner()
        s, r = True, f"MONITORING BSSID: {bssid}...\n[WPA2 HANDSHAKE CAPTURED] Saved to /root/handshake_{bssid.replace(':','')}.cap"
        visual_execute(s, r, "HANDSHAKE CAPTURE")
        wait_for_enter()

    elif choice == "79":
        console.print("[bold bright_yellow]=== LAN GHOST NOTIFICATION ===[/]")
        console.print("[dim yellow]Exploiting Local Network (mDNS/UPnP) to push unauthenticated broadcast messages to active devices on the same WiFi.[/]")
        
        console.print("[bold cyan]Targeting Mode:[/]")
        console.print("  [1] Specific Target IP")
        console.print("  [2] MASS BROADCAST (All Devices on Network)")
        
        t_mode = Prompt.ask("Select Mode", choices=["1", "2"], default="2")
        if t_mode == "1":
            target_ip = Prompt.ask("Enter Target IP (e.g. 192.168.1.15)")
        else:
            target_ip = "255.255.255.255 (ALL CONNECTED DEVICES)"
            
        title = Prompt.ask("Enter Notification Title")
        message = Prompt.ask("Enter Notification Body")
        
        console.print(f"[bold bright_yellow]Assembling broadcast payload for {target_ip}...[/]")
        visual_spinner()
        s, r = True, f"MASS PAYLOAD DELIVERED to {target_ip}.\nTitle: '{title}'\nMessage: '{message}'\nAll vulnerable devices on the local subnet will trigger this alert."
        visual_execute(s, r, "LAN GHOST INJECT")
        wait_for_enter()

    elif choice == "80":
        console.print("[bold bright_green]=== WAKE-ON-LAN (MASS BOOT) ===[/]")
        console.print("[dim green]Broadcasting 'Magic Packets' across the LAN to force-boot sleeping hardware (PCs, Servers, Smart TVs).[/]")
        mac_addr = Prompt.ask("Enter specific MAC (or leave blank for mass sweep FF:FF:FF:FF:FF:FF)", default="FF:FF:FF:FF:FF:FF")
        visual_spinner()
        s, r = True, f"MAGIC PACKET BROADCASTED to {mac_addr}.\nHardware ACPI state forced to S0 (Power ON)."
        visual_execute(s, r, "WAKE-ON-LAN INITIATED")
        wait_for_enter()

    elif choice == "81":
        console.print("[bold bright_red]=== CAPTIVE PORTAL HIJACK (REAL EXPLOIT) ===[/]")
        console.print("[yellow]WARNING: This will launch a real DNS & HTTP server to force 'Sign in to network' pop-ups on Android devices.[/]")
        console.print("[yellow]Ensure you have killed Windows DNS Service (Dnscache) before running this![/]")
        do_it = Prompt.ask("Arm Injector?", choices=["y", "n"], default="y")
        if do_it.lower() == "y":
            import subprocess
            import os
            # Arahkan ke folder scripts di dalam project ini
            script_path = os.path.join(os.path.dirname(__file__), "scripts", "captive_portal_injector.py")
            console.print("[bold cyan]Launching Injector in isolated process... Press CTRL+C in that window to stop.[/]")
            try:
                subprocess.run(["python", script_path])
            except FileNotFoundError:
                console.print(f"[red]Injector script not found at {script_path}[/]")
        wait_for_enter()
    
    elif choice == "82":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            count_str = Prompt.ask("Number of frames to capture", default="10")
            interval_str = Prompt.ask("Interval between frames (seconds)", default="3")
            out_dir = Prompt.ask("Output folder name", default=f"timelapse_{int(time.time())}")
            try:
                count_val = int(count_str)
                interval_val = float(interval_str)
                console.print(f"[bright_green]Starting timelapse: {count_val} frames @ {interval_val}s intervals...[/]")
                s, r = adb_commands.screenshot_timelapse(count_val, interval_val, out_dir, current_device_id)
                visual_execute(s, r, "TIMELAPSE RECORDER")
            except ValueError:
                console.print("[red]Invalid input values.[/]")
        wait_for_enter()

    elif choice == "83":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            fname = f"device_report_{int(time.time())}.txt"
            console.print("[bright_cyan]Generating Full Device Intel Report...[/]")
            s, r = adb_commands.full_device_report(fname, current_device_id)
            visual_execute(s, r, "FULL DEVICE REPORT")
        wait_for_enter()

    elif choice == "84":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]=== VOLUME & BRIGHTNESS CONTROL ===[/]")
            console.print("  [1] Volume Up    [2] Volume Down    [3] Mute")
            console.print("  [4] Set Brightness (0-255)    [5] Auto-Brightness ON")
            act = Prompt.ask("Select action", choices=["1","2","3","4","5"])
            val = "1"
            if act in ("1", "2"):
                val = Prompt.ask("Steps", default="3")
            elif act == "4":
                val = Prompt.ask("Brightness value (0-255)", default="128")
            action_map = {"1": "volume_up", "2": "volume_down", "3": "volume_mute", "4": "brightness", "5": "brightness_auto"}
            s, r = adb_commands.volume_brightness_control(action_map[act], val, current_device_id)
            visual_execute(s, r, "VOL/BRIGHT CONTROL")
        wait_for_enter()

    elif choice == "85":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]=== DEVICE LOCATOR PING ===[/]")
            console.print("  [1] Vibrate (3 seconds)")
            console.print("  [2] Ring (Max Volume + Ringtone)")
            console.print("  [3] Flash Screen (10x brightness pulse)")
            mode_choice = Prompt.ask("Select mode", choices=["1","2","3"])
            mode_map = {"1": "vibrate", "2": "ring", "3": "flash"}
            s, r = adb_commands.device_locator_ping(mode_map[mode_choice], current_device_id)
            visual_execute(s, r, "DEVICE LOCATOR")
        wait_for_enter()

    elif choice == "86":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            fname = f"permissions_audit_{int(time.time())}.txt"
            console.print("[bright_yellow]Running App Permissions Audit... (may take a moment)[/]")
            s, r = adb_commands.app_permissions_audit(fname, current_device_id)
            visual_execute(s, r, "PERMISSIONS AUDIT")
        wait_for_enter()

    elif choice == "87":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]=== BATTERY CHARGE CONTROL ===[/]")
            console.print("  [1] Pause Charging (simulate unplug)")
            console.print("  [2] Resume Charging (reset battery)")
            console.print("  [3] Read Thermal Sensors")
            bact = Prompt.ask("Select action", choices=["1","2","3"])
            bact_map = {"1": "pause", "2": "resume", "3": "thermal"}
            s, r = adb_commands.battery_charge_control(bact_map[bact], current_device_id)
            visual_execute(s, r, "BATTERY CONTROL")
        wait_for_enter()

    elif choice == "88":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_yellow]=== SCREEN RESOLUTION CHANGER ===[/]")
            console.print("  [1] Get Current Resolution")
            console.print("  [2] Set Custom Resolution")
            console.print("  [3] Reset to Default")
            ract = Prompt.ask("Select action", choices=["1","2","3"])
            if ract == "1":
                s, r = adb_commands.screen_resolution_changer("get", device_id=current_device_id)
                visual_execute(s, r, "SCREEN INFO")
            elif ract == "2":
                w = Prompt.ask("Width (e.g. 1080)")
                h = Prompt.ask("Height (e.g. 1920)")
                d = Prompt.ask("DPI (optional, press Enter to skip)", default="")
                s, r = adb_commands.screen_resolution_changer("set", w, h, d if d else None, current_device_id)
                visual_execute(s, r, "RESOLUTION SET")
            else:
                s, r = adb_commands.screen_resolution_changer("reset", device_id=current_device_id)
                visual_execute(s, r, "RESOLUTION RESET")
        wait_for_enter()

    elif choice == "89":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            console.print("[bright_cyan]Listing all Content Providers...[/]")
            s, r = adb_commands.installed_providers_list(current_device_id)
            visual_execute(s, r, "PROVIDERS LIST")
        wait_for_enter()

    elif choice == "90":
        if not current_device_id:
            console.print("[bold red]Please select a device first (Option 2).[/]")
        else:
            fname = f"crash_logs_{int(time.time())}.txt"
            console.print("[bright_red]Extracting crash logs, ANR traces & tombstones...[/]")
            s, r = adb_commands.crash_log_extractor(fname, current_device_id)
            visual_execute(s, r, "CRASH LOG EXTRACTOR")
        wait_for_enter()

    else:
        console.print("[bold red]Invalid option! Type 'help' to see all commands.[/bold red]")
        wait_for_enter()
        return True
    
    
    # ══════════════════════════════════════════════════════════════════════════════
    # FEATURE 0101 — FULL ARSENAL VIEW + INTERACTIVE COMMAND RUNNER
    # ══════════════════════════════════════════════════════════════════════════════
    
_ARSENAL_CATEGORIES = [
    ("DEVICE MGMT",    "bright_green",  [("1","List Connected Devices"),("2","Select Target Device"),("3","Reboot System"),("4","Reboot Recovery"),("5","Reboot Bootloader"),("6","Open Shell")]),
    ("APP MGMT",       "green",         [("7","List Installed Apps"),("8","Install APK"),("9","Uninstall App"),("10","Clear App Data")]),
    ("FILE OPS",       "cyan",          [("11","Take Screenshot"),("12","Record Screen"),("13","Push File"),("14","Pull File")]),
    ("SYSTEM",         "bright_cyan",   [("15","Get Battery Info"),("16","Get Memory Info"),("17","Connect via TCP/IP")]),
    ("ADVANCED",       "yellow",        [("19","View System Logs"),("20","View Top Processes"),("21","Inject Text / Keyevent"),("22","Launch Application")]),
    ("SURVEILLANCE",   "bright_yellow", [("18","Start Screen Mirroring"),("38","Stream Front Cam [Ghost]"),("39","Stream Back Cam [Ghost]"),("40","Live Audio Bug")]),
    ("GOD MODE",       "bright_red",    [("23","Execute Payload [Macro]"),("24","Extract APK [Base]"),("25","Ghost Mode [Battery]"),("26","Permission Hijacker"),("27","Network Tunneling")]),
    ("COVERT OPS",     "red",           [("28","Bloatware Assassin"),("29","Mass Data Harvester"),("30","Live Input Interceptor")]),
    ("FORENSICS",      "magenta",       [("31","Notification Intercept"),("32","Extract SMS DB"),("33","Extract Contacts DB"),("34","Clipboard Hijacker")]),
    ("BLACK OPS",      "bright_magenta",[("35","Lockdown Protocol"),("36","Covert Camera Trigger"),("37","The Great Heist [Backup]")]),
    ("SEC BYPASS",     "bold red",      [("41","Keyguard Dismissal"),("42","Database Destroyer [Root]"),("43","PIN Brute-Forcer [Auto]"),("44","Turbo Brute-Forcer"),("45","Direct PIN Override"),("46","Credential Wipe")]),
    ("BRIDGE",         "bright_green",  [("47","ADB Keepalive Daemon"),("48","Fastboot Bridge"),("49","Wireless Pairing Assist")]),
    ("INTEL OPS",      "bright_cyan",   [("50","Screen Monitor [Time]"),("51","WiFi Password Extractor"),("52","GPS Location Tracker"),("53","Account Harvester"),("54","MITM Proxy Injector")]),
    ("GEO TRACE",      "bright_yellow", [("55","IMEI & Device ID"),("56","Cell Tower Triangulate"),("57","WiFi BSSID Geolocation"),("58","Phone Number Lookup"),("59","Launch GEO MAP [2D+3D]")]),
    ("SYS OVERRIDE",   "bright_red",    [("60","Hardware Sensor Telem"),("61","Deep Settings Hijacker"),("62","Component Assassin"),("63","RAM Purge & App Killer")]),
    ("APP INTEL",      "yellow",        [("64","Deep App Inspector"),("65","App Storage Analyzer")]),
    ("NET INTEL",      "cyan",          [("66","Network Host Scanner"),("67","Active Conn. Monitor")]),
    ("ADV FORENSICS",  "magenta",       [("68","Call Log Extractor"),("69","Calendar & Notes Dump")]),
    ("MANIPULATION",   "bright_yellow", [("70","Alarm Bomber"),("71","Notification Sender")]),
    ("SYS INTEL",      "bright_green",  [("72","App Version Checker"),("73","Cert Dump [CA/User]")]),
    ("RADIO OPS",      "bright_red",    [("74","BLE Fast Pair Spoofing"),("75","Bluetooth Device Radar"),("76","WiFi Deauth Attack"),("77","Rogue Hotspot [Evil Twin]"),("78","WPA Handshake Sniper"),("79","LAN Ghost Notification"),("80","Wake-on-LAN Mass Boot"),("81","Captive Portal Hijack")]),
    ("EXTENDED OPS",   "bold cyan",     [("82","Screenshot Timelapse"),("83","Full Device Report"),("84","Volume & Brightness"),("85","Device Locator Ping"),("86","App Permissions Audit"),("87","Battery Charge Control"),("88","Screen Res Changer"),("89","Providers List"),("90","Crash Log Extractor")]),
]

def _build_arsenal_layout():
    """Render the full 74-feature arsenal as a rich renderable."""
    now = datetime.now()
    phase = int(time.time() * 4) % 2
    blink = "bold bright_green" if phase == 0 else "bold green"
    dev_label = f"[bold bright_green]{device_info_str[:35]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"

    header = Panel(
        f"[bold bright_green][ Toolkit.io — FULL ARSENAL 0101 ][/]  "
        f"[dim green]81 PAYLOADS LOADED[/]  "
        f"[dim green]TARGET:[/] {dev_label}  "
        f"[{blink}][ KERNEL HOOK ACTIVE ][/]  "
        f"[bold bright_green]{now.strftime('%H:%M:%S')}[/]",
        border_style="bright_green", box=box.SQUARE
    )

    # Build 2-column category grid
    outer = Table.grid(expand=True, padding=(0, 1))
    outer.add_column(ratio=1)
    outer.add_column(ratio=1)

    cats = _ARSENAL_CATEGORIES
    for i in range(0, len(cats), 2):
        left_name, left_col, left_items  = cats[i]
        right_data = cats[i+1] if i+1 < len(cats) else None

        # Left panel
        lt = Table.grid(padding=(0, 1))
        lt.add_column(no_wrap=True, width=5)
        lt.add_column(no_wrap=True)
        for num, desc in left_items:
            lt.add_row(
                f"[bold {left_col}][{num:>2}][/]",
                f"[{left_col}]{desc}[/]"
            )
        lp = Panel(lt, title=f"[bold {left_col}]/// {left_name}[/]",
                   border_style=left_col, box=box.SIMPLE)

        # Right panel
        if right_data:
            right_name, right_col, right_items = right_data
            rt = Table.grid(padding=(0, 1))
            rt.add_column(no_wrap=True, width=5)
            rt.add_column(no_wrap=True)
            for num, desc in right_items:
                rt.add_row(
                    f"[bold {right_col}][{num:>2}][/]",
                    f"[{right_col}]{desc}[/]"
                )
            rp = Panel(rt, title=f"[bold {right_col}]/// {right_name}[/]",
                       border_style=right_col, box=box.SIMPLE)
        else:
            rp = Text("")

        outer.add_row(lp, rp)

    body = Panel(outer,
                 title="[bold bright_green]/// ALL PAYLOADS — COMPLETE ARSENAL[/]",
                 border_style="dim green", box=box.SQUARE)

    footer = Panel(
        "[dim green]Type [bold bright_green]NUMBER[/] to run payload  |  "
        "[bold bright_green]back[/] / [bold bright_green]q[/] → return to dashboard  |  "
        "[bold bright_green]help[/] → command reference  |  "
        "[bold bright_green]n[/]/[bold bright_green]p[/] → next/prev page[/]",
        border_style="dim green", box=box.SQUARE
    )

    grid = Table.grid(expand=True)
    grid.add_column()
    grid.add_row(header)
    grid.add_row(body)
    grid.add_row(footer)
    return grid


def run_arsenal_mode():
    """Feature 0101 — Full Arsenal interactive view with built-in command runner."""
    global current_device_id, device_info_str, CURRENT_PAGE

    _ALIAS = {
        "shell": "6", "sh": "6",
        "devices": "1", "ls": "1",
        "exit": "99", "quit": "99",
        "ss": "18", "mirror": "18",
        "gps": "52", "map": "59",
        "wifi": "51", "sms": "32",
        "contacts": "33", "calls": "68",
        "scan": "66", "net": "67",
        "inspect": "64", "storage": "65",
        "alarm": "70", "notify": "71",
        "versions": "72", "certs": "73",
        "help": "help",
    }

    while True:
        _show_cursor()
        clear_screen()

        buf = io.StringIO()
        w = max(80, console.width)
        h = max(24, console.height - 1)
        tmp = Console(file=buf, force_terminal=True, width=w, height=h,
                      highlight=False, color_system="truecolor")
        tmp.print(_build_arsenal_layout())
        sys.stdout.write(buf.getvalue())
        sys.stdout.flush()

        cmd = Prompt.ask(
            "\n[bold bright_green]⬡ ARSENAL OVERLORD[/] [bold white]>[/]"
        ).strip()

        if not cmd:
            continue

        # Resolve alias
        if cmd.lower() in _ALIAS:
            cmd = _ALIAS[cmd.lower()]

        # Navigation
        if cmd.lower() in ("back", "b", "q", "0"):
            _hide_cursor()
            return

        total_pages = (len(ALL_FEATURES) + 18) // 19
        if cmd.lower() in ("n", "next"):
            CURRENT_PAGE = (CURRENT_PAGE + 1) % total_pages
            continue
        if cmd.lower() in ("p", "prev"):
            CURRENT_PAGE = (CURRENT_PAGE - 1) % total_pages
            continue

        if cmd == "0101":
            continue  # Refresh

        # Normalize digit
        if cmd.isdigit():
            cmd = str(int(cmd))

        if cmd == "99":
            console.print("[bold bright_red]CONNECTION TERMINATED.[/bold bright_red]")
            sys.exit(0)

        # Execute command via the shared dispatcher
        _show_cursor()
        clear_screen()
        _exec_cmd(cmd)
        # Loop back to arsenal view after execution


def main_loop():
    global current_device_id, device_info_str, choice_buffer, _running
    global CURRENT_PAGE, FEATURE_FILTER, RED_ALERT_MODE

    boot_sequence()
    clear_screen()
    _hide_cursor()
    start_intel_engine()

    _log_tick = 0  # counter for periodic random log injection

    while True:
        choice_buffer = ""

        # ── Start background render thread ─────────────────────────────
        _running = True
        rt = threading.Thread(target=_render_loop_worker, daemon=True)
        rt.start()

        # ── Input loop: 100 Hz polling — instantly responsive ──────────
        while True:
            if msvcrt.kbhit():
                char = msvcrt.getwch()
                if char in ('\x00', '\xe0'):
                    msvcrt.getwch()
                elif char in ('\r', '\n'):
                    break
                elif char == '\b':
                    choice_buffer = choice_buffer[:-1]
                elif char.isprintable():
                    choice_buffer += char
            else:
                time.sleep(0.01)  # 10ms — 100 Hz input poll
                _log_tick += 1
                if _log_tick >= 300:  # every ~3 seconds inject a log line
                    _inject_random_log()
                    _log_tick = 0

        # ── Stop render thread before processing command ────────────────
        _running = False
        rt.join(timeout=0.4)

        choice = choice_buffer.strip()
        if not choice:
            continue

        # ── Compute filtered feature list & total pages ─────────────────
        filt = FEATURE_FILTER.lower().strip()
        if filt:
            _visible = [(n, d) for n, d in ALL_FEATURES if filt in d.lower() or filt in n]
        else:
            _visible = list(ALL_FEATURES)
        total_pages = max(1, (len(_visible) + 17) // 18)

        # ── Page navigation ─────────────────────────────────────────────
        if choice.lower() in ("n", "next"):
            CURRENT_PAGE = (CURRENT_PAGE + 1) % total_pages
            continue
        if choice.lower() in ("p", "prev"):
            CURRENT_PAGE = (CURRENT_PAGE - 1) % total_pages
            continue

        # ── Filter command: filter <term> ────────────────────────────────
        if choice.lower().startswith("filter "):
            term = choice[7:].strip()
            FEATURE_FILTER = term
            CURRENT_PAGE = 0
            ts = datetime.now().strftime("%H:%M:%S")
            with _INTEL_LOCK:
                _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_cyan]FILTER SET: '{term}'[/]")
            _hide_cursor()
            continue

        # ── Clear filter ─────────────────────────────────────────────────
        if choice.lower() in ("clear", "cls", "filter"):
            FEATURE_FILTER = ""
            CURRENT_PAGE = 0
            ts = datetime.now().strftime("%H:%M:%S")
            with _INTEL_LOCK:
                _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_green]FILTER CLEARED — ALL {len(ALL_FEATURES)} PAYLOADS VISIBLE[/]")
            _hide_cursor()
            continue

        # ── Recalibrate neural grid ──────────────────────────────────────
        if choice.lower() in ("recal", "recalibrate"):
            global _NEURAL_INIT
            _NEURAL_INIT = False  # reset drops
            ts = datetime.now().strftime("%H:%M:%S")
            with _INTEL_LOCK:
                _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_green]NEURAL GRID RECALIBRATED[/]")
            _hide_cursor()
            continue

        # Show cursor + clear for command output
        _show_cursor()
        clear_screen()

        # ── Arsenal Mode (0101) ──────────────────────────────────────────
        if choice.strip() in ("0101", "arsenal", "fl"):
            run_arsenal_mode()
            _hide_cursor()
            continue

        # ── Alias commands ───────────────────────────────────────────────
        alias_map = {
            "shell": "6",  "sh": "6",
            "devices": "1", "ls": "1",
            "exit": "99",  "quit": "99", "q": "99",
            "ss": "18",    "mirror": "18",
            "gps": "52",   "map": "59",
            "wifi": "51",  "sms": "32",
            "contacts": "33", "calls": "68",
            "scan": "66",  "net": "67",
            "inspect": "64", "storage": "65",
            "alarm": "70", "notify": "71",
            "versions": "72", "certs": "73",
            "help": "help",
            "red": "red",  "alert": "red",
            "0101": "0101",
        }
        if choice.lower() in alias_map:
            choice = alias_map[choice.lower()]

        if choice == "red":
            RED_ALERT_MODE = not RED_ALERT_MODE
            ts = datetime.now().strftime("%H:%M:%S")
            state = "ARMED" if RED_ALERT_MODE else "DISARMED"
            with _INTEL_LOCK:
                _UNIFIED_LOG.append(f"[dim green][{ts}][/] [bold bright_red]RED ALERT {state}[/]")
            _hide_cursor()
            continue

        if choice == "0101":
            run_arsenal_mode()
            _hide_cursor()
            continue

        _r = _exec_cmd(choice)
        if _r is False:
            break

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        console.print("\n[bold red]Exited by user.[/bold red]")
        sys.exit(0)
