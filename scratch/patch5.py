import os
import re

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add CURRENT_PAGE to global vars
if "CURRENT_PAGE = 0" not in content:
    content = content.replace("choice_buffer = \"\"", "choice_buffer = \"\"\nCURRENT_PAGE = 0")

# 2. Modify input handling in main_loop to support next/prev
input_handler_code = """
        if choice.lower() in ("n", "next"):
            CURRENT_PAGE = (CURRENT_PAGE + 1) % 2
            continue
        if choice.lower() in ("p", "prev"):
            CURRENT_PAGE = (CURRENT_PAGE - 1) % 2
            continue
"""
if "if choice.lower() in (\"n\", \"next\"):" not in content:
    content = content.replace("        if choice == \"q\":", input_handler_code + "        if choice == \"q\":")

# 3. Replace the layout functions
# Match from def build_col1 to the end of get_menu_layout()
pattern = re.compile(r'def build_col1.*?return layout', re.DOTALL)

new_layout_code = """def build_col1(features, title):
    now = datetime.now()
    t_val = time.time()
    
    logo = \"\"\"[bold bright_green]
  ██████╗ ███████╗
 ██╔════╝ ██╔════╝
 ██║  ███╗███████╗
 ██║   ██║╚════██║
 ╚██████╔╝███████║
  ╚═════╝ ╚══════╝[/]
[bold white]   CECANG TERM[/]
[dim green]  HARDWARE OVERRIDE[/]\"\"\"

    user_info = f\"\"\"[dim green]
UID : [bold bright_green]root@0x0A9F[/]
AUTH: [bold bright_green]OVERRIDE KEY[/]
TIME: [bold bright_green]{now.strftime('%H:%M:%S')}[/][/]\"\"\"

    import math
    cpu = int(42 + 16 * math.sin(t_val * 1.7))
    mem = int(65 + 12 * math.sin(t_val * 1.4))
    net = int(20 + 15 * math.sin(t_val * 2.1))

    status_t = Table.grid(padding=(0, 1))
    status_t.add_column(style="dim green", width=4)
    status_t.add_column()
    status_t.add_row("CPU", Text.from_markup(_bar(cpu, w=8, col="bright_green")))
    status_t.add_row("MEM", Text.from_markup(_bar(mem, w=8, col="bright_green")))
    status_t.add_row("NET", Text.from_markup(_bar(net, w=8, col="yellow")))
    status_panel = Panel(status_t, title="/// HARDWARE STATUS", title_align="left", border_style="dim green", box=box.SIMPLE)

    c1 = mk_cmd_list(features, title, "bright_green")

    t = Table.grid(padding=(0, 0))
    t.add_column()
    t.add_row(Align.center(Text.from_markup(logo)))
    t.add_row(Align.center(Text.from_markup(user_info)))
    t.add_row(Text(""))
    t.add_row(status_panel)
    t.add_row(Text(""))
    t.add_row(c1)
    
    return Panel(t, border_style="dim green", box=box.SQUARE)

def build_col2(features, title):
    t_val = time.time()

    stats_t = Table.grid(padding=(0, 2))
    stats_t.add_column(style="dim green")
    stats_t.add_column(style="bold bright_green")
    stats_t.add_row("DAEMON", "RUNNING (ROOT)")
    stats_t.add_row("TARGETS", "1 / 1 ONLINE")
    stats_t.add_row("PORT", "5037")
    stats_t.add_row("LATENCY", f"{5 + int(t_val*4)%4} ms")
    
    p_stats = Panel(stats_t, title="/// ROOT BRIDGE STATUS", title_align="left", border_style="dim green", box=box.SIMPLE)

    offset  = int(t_val * 1.2) % len(_LOG_POOL)
    log_lines = (_LOG_POOL + _LOG_POOL)[offset:offset + 6]
    log_text  = Text(no_wrap=True, overflow="crop")
    for i, line in enumerate(log_lines):
        ts = datetime.now().strftime("%H:%M:%S")
        if "FATAL" in line or "WARN" in line:
            log_text.append(f"{ts} {line}", style="bold yellow")
        elif "EXEC" in line or "PULL" in line:
            log_text.append(f"{ts} {line}", style="bold bright_green")
        else:
            log_text.append(f"{ts} {line}", style="dim green")
        if i < len(log_lines) - 1:
            log_text.append('\\n')
            
    p_logs = Panel(log_text, title="/// REAL-TIME KERNEL LOGS", title_align="left", border_style="dim green", box=box.SIMPLE)

    c2 = mk_cmd_list(features, title, "green")

    t = Table.grid(expand=True)
    t.add_row(p_stats)
    t.add_row(p_logs)
    t.add_row(c2)
    return Panel(t, border_style="dim green", box=box.SQUARE)

def build_col3(features, title):
    t_val = time.time()
    blink = int(t_val * 6) % 3
    m_col = ["bold bright_green", "green", "bold bright_cyan"][blink]
    mask = f\"\"\"[{m_col}]
     .---.
   /      \\
  (  X  X  )
   \\  --  /
    `----'[/]\"\"\"

    ai_msgs = [
        "> ROOT OVERRIDE GRANTED.",
        "> Memory injection successful.",
        "> OVERLORD DAEMON STANDING BY.",
        "> Tracing target footprint...",
    ]
    ai_idx = int(t_val * 0.6) % len(ai_msgs)
    
    ai_t = Table.grid(padding=(0, 1))
    ai_t.add_column(width=12)
    ai_t.add_column()
    ai_t.add_row(
        Text.from_markup(mask),
        Text.from_markup(f"[{m_col}]{ai_msgs[ai_idx]}[/]")
    )
    p_ai = Panel(ai_t, title="/// OVERLORD DAEMON", border_style="dim green", box=box.SIMPLE)

    c3 = mk_cmd_list(features, title, "bright_cyan", cols=2)

    t = Table.grid(expand=True)
    t.add_row(build_globe())
    t.add_row(p_ai)
    t.add_row(c3)
    return Panel(t, border_style="dim green", box=box.SQUARE)

def build_col4(features, title):
    status_col = "bright_green" if current_device_id else "bold green"
    status_txt = "OVERRIDDEN" if current_device_id else "NO TARGET LOCKED"
    t_info = (
        f"[{status_col}]STATUS: {status_txt}[/]\\n"
        f"[dim green]DEVICE : {device_info_str[:30]}\\n"
        f"NETWORK: RAW TCP SOCKET\\n"
        f"SYSTEM : KERNEL MODE[/]"
    )
    p_targ = Panel(Text.from_markup(t_info), title="/// TARGET PROFILE", title_align="left", border_style="dim green", box=box.SIMPLE)

    c4 = mk_cmd_list(features, title, "yellow", cols=1)

    t = Table.grid(expand=True)
    t.add_row(p_targ)
    t.add_row(c4)
    return Panel(t, border_style="dim green", box=box.SQUARE)

def get_menu_layout():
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

    ALL_FEATURES = device_mgmt + app_mgmt + file_mgmt + system_mgmt + advanced_mgmt + surveillance_mgmt + god_mode_mgmt + covert_ops_mgmt + forensics_mgmt + black_ops_mgmt + security_bypass_mgmt + connect_bridge_mgmt + intel_ops_mgmt + geo_trace_mgmt + system_override_mgmt + app_intel_mgmt + net_intel_mgmt + adv_forensics_mgmt + device_manip_mgmt + sys_intel_mgmt
    ALL_FEATURES = sorted(ALL_FEATURES, key=lambda x: int(x[0]))

    if CURRENT_PAGE == 0:
        c1_feats = ALL_FEATURES[0:10]    # 1-10
        c2_feats = ALL_FEATURES[10:20]   # 11-20
        c3_feats = ALL_FEATURES[20:30]   # 21-30 (cols=2)
        c4_feats = ALL_FEATURES[30:38]   # 31-38
    else:
        c1_feats = ALL_FEATURES[38:48]   # 39-48
        c2_feats = ALL_FEATURES[48:58]   # 49-58
        c3_feats = ALL_FEATURES[58:68]   # 59-68 (cols=2)
        c4_feats = ALL_FEATURES[68:73]   # 69-73

    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=4)
    )
    
    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2
    blink_col = "bold bright_green" if phase == 0 else "bold green"
    dev_label = f"[bold bright_green]{device_info_str[:28]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"
    header_txt = (
        f"[bold bright_green][ CECANG TERMINAL v3.7 ][/]  "
        f"[dim green]73 PAYLOADS // ROOT PRIVILEGES GRANTED[/]  "
        f"[dim green]TARGET:[/] {dev_label}  "
        f"[{blink_col}][ KERNEL HOOK ACTIVE ][/]  "
        f"[bold bright_green]{now.strftime('%H:%M:%S')}[/]"
    )
    layout["header"].update(Panel(header_txt, border_style="dim green", box=box.SQUARE))

    global choice_buffer
    input_str = choice_buffer
    fkey_bar = f"[bold bright_green][ PAGE {CURRENT_PAGE+1} / 2 ][/]  [dim green][ALIASES] TYPE 'n'/'next' OR 'p'/'prev' TO SLIDE PAGE[/]"
    cmd_bar  = f"[bold bright_green]OVERLORD > [white]{input_str}[/][{'bold bright_green' if phase==0 else 'dim green'}]█[/][/]  [dim green]CECANG TERMINAL v3.7 // CYBER WARFARE ARMED[/]"
    layout["footer"].update(Panel(f"{fkey_bar}\\n{cmd_bar}", border_style="dim green", box=box.SQUARE))

    layout["body"].split_row(
        Layout(name="col1", ratio=18),
        Layout(name="col2", ratio=25),
        Layout(name="col3", ratio=34),
        Layout(name="col4", ratio=23)
    )
    
    if CURRENT_PAGE == 0:
        layout["col1"].update(build_col1(c1_feats, "CORE OPERATIONS [01-10]"))
        layout["col2"].update(build_col2(c2_feats, "SYSTEM ESPIONAGE [11-20]"))
        layout["col3"].update(build_col3(c3_feats, "CYBER PROTOCOLS [21-30]"))
        layout["col4"].update(build_col4(c4_feats, "DEEP MANIPULATION [31-38]"))
    else:
        layout["col1"].update(build_col1(c1_feats, "SECURITY BYPASS [39-48]"))
        layout["col2"].update(build_col2(c2_feats, "GEO TRACKING [49-58]"))
        layout["col3"].update(build_col3(c3_feats, "CYBER WARFARE [59-68]"))
        layout["col4"].update(build_col4(c4_feats, "SYSTEM PURGE [69-73]"))

    return layout"""

content = pattern.sub(new_layout_code, content)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Pagination and sequential ordering applied!")
