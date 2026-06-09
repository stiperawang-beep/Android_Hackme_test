import os

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

part1, rest = content.split("# ── LOG STREAM (Real Android Logs) ──────────────────────────────────────", 1)
_, part3 = rest.split("def main_loop():", 1)

new_code = """# ── LOG STREAM (Real Android Logs) ──────────────────────────────────────
_LOG_POOL = [
    "[FATAL] SELinux bypassed",
    "[OK] Rootkit injected successfully",
    "[WARN] Kernel panic avoided",
    "[EXEC] Mem dump 0x0A9F3C00",
    "[DUMP] Fetching hardware telemetry...",
    "[INFO] Injecting shell payload",
    "[OK] System overrides established",
    "[PULL] Extracting secure enclave data",
    "[SYS] ActivityManager: Terminating processes",
    "[OK] Payload delivery complete",
    "[INFO] Surveillance uplink active",
    "[EXEC] Parsing raw system buffers...",
    "[OK] Session stable, latency < 5ms",
]

def _bar(pct, w=10, col="bright_red"):
    filled = int(pct / 100 * w)
    bar = "█" * filled + "░" * (w - filled)
    return f"[{col}]{bar}[/] [{col}]{pct:3d}%[/]"

def mk_cmd_list(items, title, color="red", width=None, cols=1):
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

    panel = Panel(t, title=f"/// {title}", title_align="left", border_style="dim red", box=box.SIMPLE)
    _panel_cache[cache_key] = panel
    return panel

def build_col1(device_mgmt, app_mgmt, file_mgmt):
    now = datetime.now()
    t_val = time.time()
    
    logo = \"\"\"[bold bright_red]
  ██████╗ ███████╗
 ██╔════╝ ██╔════╝
 ██║  ███╗███████╗
 ██║   ██║╚════██║
 ╚██████╔╝███████║
  ╚═════╝ ╚══════╝[/]
[bold white]   CECANG TERM[/]
[dim red]  HARDWARE OVERRIDE[/]\"\"\"

    user_info = f\"\"\"[dim red]
UID : [bold bright_red]root@0x0A9F[/]
AUTH: [bold bright_red]OVERRIDE KEY[/]
TIME: [bold bright_red]{now.strftime('%H:%M:%S')}[/][/]\"\"\"

    import math
    cpu = int(42 + 16 * math.sin(t_val * 1.7))
    mem = int(65 + 12 * math.sin(t_val * 1.4))
    net = int(20 + 15 * math.sin(t_val * 2.1))

    status_t = Table.grid(padding=(0, 1))
    status_t.add_column(style="dim red", width=4)
    status_t.add_column()
    status_t.add_row("CPU", Text.from_markup(_bar(cpu, w=8, col="bright_red")))
    status_t.add_row("MEM", Text.from_markup(_bar(mem, w=8, col="bright_red")))
    status_t.add_row("NET", Text.from_markup(_bar(net, w=8, col="yellow")))
    status_panel = Panel(status_t, title="/// HARDWARE STATUS", title_align="left", border_style="dim red", box=box.SIMPLE)

    c1 = mk_cmd_list(device_mgmt + app_mgmt + file_mgmt, "KERNEL DIRECTIVES", "bright_red")

    t = Table.grid(padding=(0, 0))
    t.add_column()
    t.add_row(Align.center(Text.from_markup(logo)))
    t.add_row(Align.center(Text.from_markup(user_info)))
    t.add_row(Text(""))
    t.add_row(status_panel)
    t.add_row(Text(""))
    t.add_row(c1)
    
    return Panel(t, border_style="dim red", box=box.SQUARE)

def build_col2(system_mgmt, advanced_mgmt, surveillance_mgmt):
    t_val = time.time()

    stats_t = Table.grid(padding=(0, 2))
    stats_t.add_column(style="dim red")
    stats_t.add_column(style="bold bright_red")
    stats_t.add_row("DAEMON", "RUNNING (ROOT)")
    stats_t.add_row("TARGETS", "1 / 1 ONLINE")
    stats_t.add_row("PORT", "5037")
    stats_t.add_row("LATENCY", f"{5 + int(t_val*4)%4} ms")
    
    p_stats = Panel(stats_t, title="/// ROOT BRIDGE STATUS", title_align="left", border_style="dim red", box=box.SIMPLE)

    offset  = int(t_val * 1.2) % len(_LOG_POOL)
    log_lines = (_LOG_POOL + _LOG_POOL)[offset:offset + 6]
    log_text  = Text(no_wrap=True, overflow="crop")
    for i, line in enumerate(log_lines):
        ts = datetime.now().strftime("%H:%M:%S")
        if "FATAL" in line or "WARN" in line:
            log_text.append(f"{ts} {line}", style="bold yellow")
        elif "EXEC" in line or "PULL" in line:
            log_text.append(f"{ts} {line}", style="bold bright_red")
        else:
            log_text.append(f"{ts} {line}", style="dim red")
        if i < len(log_lines) - 1:
            log_text.append('\\n')
            
    p_logs = Panel(log_text, title="/// REAL-TIME KERNEL LOGS", title_align="left", border_style="dim red", box=box.SIMPLE)

    c2 = mk_cmd_list(system_mgmt + advanced_mgmt + surveillance_mgmt, "TARGET ESPIONAGE", "red")

    t = Table.grid(expand=True)
    t.add_row(p_stats)
    t.add_row(p_logs)
    t.add_row(c2)
    return Panel(t, border_style="dim red", box=box.SQUARE)

# ── WORLD MAP (For 3D Projection) ───────────────────────────────────────
WORLD_MAP = [
"                                                                ",
"                 .  . .    . . . .      ..  .                   ",
"  . .  ..##.    ...##..########..   ..#.... ..                  ",
" .#########.     ..#####################..####.                 ",
" .##########.     .############################.                ",
"  .##########.    .#############################.    .. .       ",
"  ..##########.   .##############################.  .....       ",
"    .##########.   .#############################. .......      ",
"     .#########.   .##############################.........     ",
"      .########.    .############################..........     ",
"       .#######.    .############################........       ",
"        .######.     .###########################.......        ",
"         .#####.     .##########################.......         ",
"          .####.      .#########################......          ",
"           .###.      ..#######################......           ",
"            .##.       .######################.......           ",
"             .#.        .####################........           ",
"              ..        ..###################.......            ",
"                         .##################.......             ",
"                          .################.......              ",
"                           .##############.......               ",
"                            .############.......      ...       ",
"                             .##########.......      .....      ",
"                              .########.......       ......     ",
"                               .######.......         .....     ",
"                                .####.......           ...      ",
"                                 .##.......             .       ",
"                                  ........                      ",
"                                   ......                       ",
"                                    ....                        ",
"                                     ..                         ",
"                                                                "
]

_GLOBE_STEP = 7
_GLOBE_COS_B = _math_fast.cos(0.45)
_GLOBE_SIN_B = _math_fast.sin(0.45)
_GLOBE_NODES = set()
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

    if _globe_cache["panel"] is not None and (t_val - _globe_cache["t"]) < 0.1:
        return _globe_cache["panel"]

    term_h = console.size.height
    GH = max(10, min(16, term_h // 2))
    GW = GH * 3
    A = t_val * 1.5  # Faster rotation
    cos_A = _math_fast.cos(A)
    sin_A = _math_fast.sin(A)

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
        for cos_ph, sin_ph, pi_deg in _PH_VALS:
            y = cos_ti
            x = sin_ti * cos_ph
            z = sin_ti * sin_ph

            lon_rot = (_math_fast.atan2(z * cos_A - x * sin_A,
                                        x * cos_A + z * sin_A) + _GLOBE_TWO_PI) % _GLOBE_TWO_PI
            col = int((lon_rot / _GLOBE_TWO_PI) * 63)
            col_clamped = min(63, max(0, col))
            char_map = map_row[col_clamped]

            y2 = y * _GLOBE_COS_B - z * _GLOBE_SIN_B
            z2 = y * _GLOBE_SIN_B + z * _GLOBE_COS_B

            D = z2 + 5.0
            if D <= 0:
                continue

            px = int(x / D * GH_2_2 + GW_2)
            py = int(-y2 / D * GH + GH_2)

            if 0 <= px < GW and 0 <= py < GH and z2 > zbuf[py][px]:
                zbuf[py][px] = z2
                lum = x * 0.6 + y2 * 0.4 - z2 * 0.4
                is_node = (row, col_clamped) in _GLOBE_NODES and char_map == '#'
                if is_node and lum > 0:
                    out[py][px] = 'O'
                elif char_map == '#':
                    out[py][px] = '*' if lum > 0 else '+'
                elif char_map == '.':
                    out[py][px] = '.'
                else:
                    out[py][px] = '·' if (ti % 21 == 0 or pi_deg % 28 == 0) else ' '

    txt = Text()
    for row_data in out:
        for ch in row_data:
            if ch == 'O': txt.append(ch, style="bold bright_red")
            elif ch == '*': txt.append(ch, style="bold red")
            elif ch == '+': txt.append(ch, style="red")
            elif ch == '.': txt.append(ch, style="dim red")
            elif ch == '·': txt.append(ch, style="dim red")
            else: txt.append(ch, style="dim red")
        txt.append('\\n')

    panel = Panel(txt, title="/// GLOBAL TARGET SATELLITE", title_align="left",
                  border_style="dim red", box=box.SIMPLE)
    _globe_cache["panel"] = panel
    _globe_cache["t"]     = t_val
    return panel

def build_col3(intel_ops_mgmt, forensics_mgmt, security_bypass_mgmt):
    t_val = time.time()
    blink = int(t_val * 6) % 3
    m_col = ["bold bright_red", "red", "bold yellow"][blink]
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
    p_ai = Panel(ai_t, title="/// CECANG OVERLORD AI", title_align="left", border_style="dim red", box=box.SIMPLE)

    c3 = mk_cmd_list(intel_ops_mgmt + forensics_mgmt + security_bypass_mgmt, "EXPLOIT PAYLOADS", "bright_red", cols=2)

    t = Table.grid(expand=True)
    t.add_row(build_globe())
    t.add_row(p_ai)
    t.add_row(c3)
    return Panel(t, border_style="dim red", box=box.SQUARE)

def build_col4(geo_trace_mgmt, system_override_mgmt, black_ops_mgmt, connect_bridge_mgmt,
              god_mode_mgmt, covert_ops_mgmt,
              app_intel_mgmt=None, net_intel_mgmt=None,
              adv_forensics_mgmt=None, device_manip_mgmt=None, sys_intel_mgmt=None):
    status_col = "bold bright_red" if current_device_id else "bold yellow"
    status_txt = "OVERRIDDEN" if current_device_id else "NO TARGET LOCKED"
    t_info = (
        f"[{status_col}]STATUS: {status_txt}[/]\\n"
        f"[dim red]DEVICE : {device_info_str[:30]}\\n"
        f"NETWORK: RAW TCP SOCKET\\n"
        f"SYSTEM : KERNEL MODE[/]"
    )
    p_targ = Panel(Text.from_markup(t_info), title="/// TARGET PROFILE", title_align="left", border_style="dim red", box=box.SIMPLE)

    c4 = mk_cmd_list(geo_trace_mgmt + system_override_mgmt + black_ops_mgmt + connect_bridge_mgmt, "CYBER WARFARE", "bright_red", cols=1)
    c5 = mk_cmd_list(god_mode_mgmt + covert_ops_mgmt, "COVERT OPERATIONS", "red", cols=1)

    new_ops = (app_intel_mgmt or []) + (net_intel_mgmt or []) + (adv_forensics_mgmt or []) + (device_manip_mgmt or []) + (sys_intel_mgmt or [])
    c6 = mk_cmd_list(new_ops, "DEEP INTEL & MANIP", "yellow", cols=2)

    t = Table.grid(expand=True)
    t.add_row(p_targ)
    t.add_row(c4)
    t.add_row(c5)
    t.add_row(c6)
    return Panel(t, border_style="dim red", box=box.SQUARE)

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
    # Phase 12-16: New features [64]-[73]
    app_intel_mgmt = [("64", "Deep App Inspector"), ("65", "App Storage Analyzer")]
    net_intel_mgmt = [("66", "Network Host Scanner"), ("67", "Active Conn. Monitor")]
    adv_forensics_mgmt = [("68", "Call Log Extractor"), ("69", "Calendar & Notes Dump")]
    device_manip_mgmt = [("70", "Alarm Bomber"), ("71", "Notification Sender")]
    sys_intel_mgmt = [("72", "App Version Checker"), ("73", "Cert Dump [CA/User]")]

    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=4)
    )
    
    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2
    blink_col = "bold bright_red" if phase == 0 else "bold red"
    dev_label = f"[bold bright_red]{device_info_str[:28]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"
    header_txt = (
        f"[bold bright_red][ CECANG TERMINAL v3.7 ][/]  "
        f"[dim red]73 PAYLOADS // ROOT PRIVILEGES GRANTED[/]  "
        f"[dim red]TARGET:[/] {dev_label}  "
        f"[{blink_col}][ KERNEL HOOK ACTIVE ][/]  "
        f"[bold bright_red]{now.strftime('%H:%M:%S')}[/]"
    )
    layout["header"].update(Panel(header_txt, border_style="dim red", box=box.SQUARE))

    global choice_buffer
    input_str = choice_buffer
    fkey_bar = "[dim red][ALIASES] shell · devices · map · scan  |  TYPE PAYLOAD NUMBER + ENTER[/]"
    cmd_bar  = f"[bold bright_red]OVERLORD > [white]{input_str}[/][{'bold bright_red' if phase==0 else 'dim red'}]█[/][/]  [dim red]CECANG TERMINAL v3.7 // CYBER WARFARE ARMED[/]"
    layout["footer"].update(Panel(f"{fkey_bar}\\n{cmd_bar}", border_style="dim red", box=box.SQUARE))

    layout["body"].split_row(
        Layout(name="col1", ratio=18),
        Layout(name="col2", ratio=25),
        Layout(name="col3", ratio=34),
        Layout(name="col4", ratio=23)
    )
    
    layout["col1"].update(build_col1(device_mgmt, app_mgmt, file_mgmt))
    layout["col2"].update(build_col2(system_mgmt, advanced_mgmt, surveillance_mgmt))
    layout["col3"].update(build_col3(intel_ops_mgmt, forensics_mgmt, security_bypass_mgmt))
    layout["col4"].update(build_col4(
        geo_trace_mgmt, system_override_mgmt, black_ops_mgmt, connect_bridge_mgmt,
        god_mode_mgmt, covert_ops_mgmt,
        app_intel_mgmt, net_intel_mgmt, adv_forensics_mgmt, device_manip_mgmt, sys_intel_mgmt
    ))

    return layout

def wait_for_enter():
    Prompt.ask("\\n[bold bright_red]  >> EXECUTION COMPLETE -- Press ENTER to return to COMMAND LAYER[/]")

def boot_sequence():
    clear_screen()
    HEX_CHARS = "0123456789ABCDEF"
    boot_lines = [
        "[dim red]◈  CECANG TERMINAL — CYBER INTELLIGENCE FRAMEWORK  ◈[/]",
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
        SpinnerColumn("bouncingBar", style="bold bright_red"),
        TextColumn("[bold red]{task.description}"),
        BarColumn(bar_width=50, complete_style="bright_red", finished_style="bold bright_red"),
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
    \"\"\"Background render thread — 16 FPS, instantly agile.\"\"\"
    while _running:
        try:
            with _render_lock:
                _render_frame()
        except Exception:
            pass
        time.sleep(0.06)

"""

new_content = part1 + new_code + "\\ndef main_loop():" + part3

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Patch applied successfully.")
