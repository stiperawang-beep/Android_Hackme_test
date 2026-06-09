import os
import re

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add Execution Globals
exec_globals = """
UI_MODE = "DASHBOARD"
EXEC_TITLE = ""
EXEC_PROGRESS_PCT = 0
EXEC_RESULT_TEXT = ""
EXEC_SUCCESS = True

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
"""
if "UI_MODE = " not in content:
    content = content.replace("CURRENT_PAGE = 0\n", "CURRENT_PAGE = 0\n" + exec_globals)


# 2. Replace the layout engine
# Delete build_col1 to end of get_menu_layout
pattern = re.compile(r'def build_col1.*?return layout', re.DOTALL)

new_layout = """def build_left_pane():
    now = datetime.now()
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
AUTH: [bold bright_green]OVERRIDE KEY[/][/]\"\"\"

    start = CURRENT_PAGE * 19
    end = start + 19
    page_feats = ALL_FEATURES[start:end]
    
    t_feats = Table.grid(padding=(0, 1))
    t_feats.add_column(no_wrap=True, overflow="crop")
    for num, desc in page_feats:
        t_feats.add_row(f"[bold bright_green][{num:0>2}][/] [green]{desc[:26]}[/]")
    
    p_feats = Panel(t_feats, title=f"/// PAYLOADS [{start+1}-{min(end, 73)}]", border_style="dim green", box=box.SIMPLE)

    t = Table.grid(expand=True)
    t.add_column()
    t.add_row(Align.center(Text.from_markup(logo)))
    t.add_row(Align.center(Text.from_markup(user_info)))
    t.add_row(Text(""))
    t.add_row(p_feats)
    
    return Panel(t, border_style="dim green", box=box.SQUARE)

def build_right_pane_dashboard():
    t_val = time.time()
    
    import math
    cpu = int(42 + 16 * math.sin(t_val * 1.7))
    mem = int(65 + 12 * math.sin(t_val * 1.4))
    net = int(20 + 15 * math.sin(t_val * 2.1))
    
    t_top = Table.grid(expand=True)
    t_top.add_column(ratio=1)
    t_top.add_column(ratio=1)
    t_top.add_column(ratio=1)
    
    h_t = Table.grid(padding=(0,1))
    h_t.add_column(style="dim green")
    h_t.add_column()
    h_t.add_row("CPU", Text.from_markup(_bar(cpu, w=8)))
    h_t.add_row("MEM", Text.from_markup(_bar(mem, w=8)))
    h_t.add_row("NET", Text.from_markup(_bar(net, w=8, col="yellow")))
    p_hw = Panel(h_t, title="/// HARDWARE", border_style="dim green", box=box.SIMPLE)
    
    b_t = Table.grid(padding=(0,1))
    b_t.add_column(style="dim green")
    b_t.add_column(style="bold bright_green")
    b_t.add_row("DAEMON", "RUNNING")
    b_t.add_row("LATENCY", f"{5 + int(t_val*4)%4} ms")
    p_bridge = Panel(b_t, title="/// ROOT BRIDGE", border_style="dim green", box=box.SIMPLE)
    
    status_col = "bright_green" if current_device_id else "bold green"
    status_txt = "OVERRIDDEN" if current_device_id else "NO TARGET"
    t_info = f"[{status_col}]ST: {status_txt}[/]\\n[dim green]ID: {device_info_str[:15]}[/]"
    p_targ = Panel(Text.from_markup(t_info), title="/// TARGET", border_style="dim green", box=box.SIMPLE)
    
    t_top.add_row(p_hw, p_bridge, p_targ)
    
    t_mid = Table.grid(expand=True)
    t_mid.add_column(ratio=2)
    t_mid.add_column(ratio=1)
    
    blink = int(t_val * 6) % 3
    m_col = ["bold bright_green", "green", "bold bright_cyan"][blink]
    mask = f"[{m_col}]      .---.\\n    /       \\\\\\n   (  X   X  )\\n    \\\\   --  /\\n     `-----'[/]"
    ai_t = Table.grid()
    ai_t.add_row(Text.from_markup(mask))
    ai_t.add_row(Text.from_markup(f"\\n[{m_col}]> Tracing footprint...[/]"))
    p_ai = Panel(Align.center(ai_t, vertical="middle"), title="/// OVERLORD DAEMON", border_style="dim green", box=box.SIMPLE)
    
    t_mid.add_row(build_globe(), p_ai)
    
    offset  = int(t_val * 1.2) % len(_LOG_POOL)
    log_lines = (_LOG_POOL + _LOG_POOL)[offset:offset + 8]
    log_text  = Text(no_wrap=True, overflow="crop")
    for i, line in enumerate(log_lines):
        ts = datetime.now().strftime("%H:%M:%S")
        col = "bold yellow" if "FATAL" in line or "WARN" in line else ("bold bright_green" if "EXEC" in line else "dim green")
        log_text.append(f"{ts} {line}", style=col)
        if i < len(log_lines) - 1:
            log_text.append("\\n")
    p_logs = Panel(log_text, title="/// REAL-TIME KERNEL LOGS", border_style="dim green", box=box.SIMPLE)
    
    t_main = Table.grid(expand=True)
    t_main.add_row(t_top)
    t_main.add_row(t_mid)
    t_main.add_row(p_logs)
    
    return Panel(t_main, border_style="dim green", box=box.SQUARE)

def build_right_pane_execution():
    global EXEC_TITLE, EXEC_PROGRESS_PCT, EXEC_RESULT_TEXT, EXEC_SUCCESS
    
    t_main = Table.grid(expand=True)
    t_main.add_column()
    
    head = f"[bold bright_green]/// ACTIVE CYBER WARFARE PAYLOAD: {EXEC_TITLE} ///[/]"
    t_main.add_row(Align.center(Text.from_markup(head)))
    t_main.add_row(Text("\\n\\n"))
    
    if EXEC_PROGRESS_PCT < 100:
        filled = int(EXEC_PROGRESS_PCT / 100 * 40)
        bar = "█" * filled + "░" * (40 - filled)
        
        anim_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        spinner = anim_frames[int(time.time() * 15) % len(anim_frames)]
        
        progress_txt = f"[bold bright_green]{spinner} INJECTING DEEP SYSTEM HOOKS...[/]\\n\\n"
        progress_txt += f"[bold bright_green][[/][bright_green]{bar}[/][bold bright_green]][/] [bold bright_green]{EXEC_PROGRESS_PCT}%[/]"
        
        p = Panel(Align.center(Text.from_markup(progress_txt), vertical="middle"), border_style="bold bright_green", box=box.DOUBLE)
        t_main.add_row(p)
    else:
        col = "bright_green" if EXEC_SUCCESS else "bold bright_red"
        status = "SUCCESS" if EXEC_SUCCESS else "FATAL ERROR"
        safe_result = str(EXEC_RESULT_TEXT).replace("[", "\\[")
        p = Panel(Text.from_markup(f"[{col}]{safe_result}[/]"), title=f"/// {EXEC_TITLE} [{status}]", border_style=col, box=box.HEAVY)
        t_main.add_row(p)
        
    return Panel(t_main, border_style="bold bright_green", box=box.SQUARE)

def get_menu_layout():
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
    
    total_pages = 4
    fkey_bar = f"[bold bright_green][ PAGE {CURRENT_PAGE+1} / {total_pages} ][/]  [dim green][ALIASES] TYPE 'n'/'next' OR 'p'/'prev' TO SLIDE PAGE[/]"
    cmd_bar  = f"[bold bright_green]OVERLORD > [white]{input_str}[/][{'bold bright_green' if phase==0 else 'dim green'}]█[/][/]  [dim green]CECANG TERMINAL v3.7 // CYBER WARFARE ARMED[/]"
    layout["footer"].update(Panel(f"{fkey_bar}\\n{cmd_bar}", border_style="dim green", box=box.SQUARE))

    layout["body"].split_row(
        Layout(name="left", ratio=30),
        Layout(name="right", ratio=70)
    )
    
    layout["left"].update(build_left_pane())
    
    if UI_MODE == "DASHBOARD":
        layout["right"].update(build_right_pane_dashboard())
    else:
        layout["right"].update(build_right_pane_execution())

    return layout
"""
content = pattern.sub(new_layout, content)


# 3. Replace visual_execute to use the new execution pane!
# We find def visual_execute to def get_menu_layout()
pattern_exec = re.compile(r'def visual_execute.*?def build_left_pane', re.DOTALL)
new_exec = """def visual_execute(success, result, title="EXECUTION PAYLOAD"):
    global UI_MODE, EXEC_TITLE, EXEC_PROGRESS_PCT, EXEC_RESULT_TEXT, EXEC_SUCCESS
    
    UI_MODE = "EXECUTION"
    EXEC_TITLE = title
    EXEC_PROGRESS_PCT = 0
    EXEC_SUCCESS = True
    EXEC_RESULT_TEXT = ""
    
    total_frames = 20
    for i in range(total_frames):
        EXEC_PROGRESS_PCT = int((i / total_frames) * 100)
        clear_screen()
        console.print(get_menu_layout())
        time.sleep(0.04)
        
    EXEC_PROGRESS_PCT = 100
    EXEC_SUCCESS = success
    EXEC_RESULT_TEXT = str(result)
    
    clear_screen()
    console.print(get_menu_layout())
    
    wait_for_enter()
    UI_MODE = "DASHBOARD"

def build_left_pane"""
content = pattern_exec.sub(new_exec, content)

# 4. Update the input handler for next/prev to wrap around 4 pages
content = content.replace("CURRENT_PAGE = (CURRENT_PAGE + 1) % 2", "CURRENT_PAGE = (CURRENT_PAGE + 1) % 4")
content = content.replace("CURRENT_PAGE = (CURRENT_PAGE - 1) % 2", "CURRENT_PAGE = (CURRENT_PAGE - 1) % 4")


with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Massive 2-pane UI Overhaul successfully applied!")
