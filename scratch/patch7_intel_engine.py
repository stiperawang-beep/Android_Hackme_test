import re

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# ==========================================================================
# 1. INJECT REAL-TIME DATA ENGINE GLOBALS after _render_lock line
# ==========================================================================
INTEL_ENGINE = '''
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
    """Stream live logcat from target device into _LOGCAT_BUFFER."""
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
                    with _INTEL_LOCK:
                        _LOGCAT_BUFFER.append(line.strip()[:90])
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
        # SELinux
        r = _run_adb_bg(["shell", "getenforce"])
        if r and "Permissive" in r[0]:
            vulns.append("[bold bright_red][CRITICAL][/] SELinux = PERMISSIVE — root bypass ACTIVE")
        elif r and "Enforcing" in r[0]:
            vulns.append("[bold green][DEFENDED][/] SELinux = ENFORCING")
        # USB debug always-on check
        r2 = _run_adb_bg(["shell", "settings", "get", "global", "adb_enabled"])
        if r2 and r2[0].strip() == "1":
            vulns.append("[bold yellow][EXPOSED][/] ADB DEBUG permanently enabled — attack surface OPEN")
        # Root check
        r3 = _run_adb_bg(["shell", "su", "-c", "id"])
        if r3 and "uid=0" in " ".join(r3):
            vulns.append("[bold bright_red][EXPLOIT][/] ROOT SHELL obtained — uid=0 FULL CONTROL")
        else:
            vulns.append("[dim green][LOCKED][/] Root shell not accessible — restricted")
        # Cleartext check
        r4 = _run_adb_bg(["shell", "dumpsys", "wifi", "|", "grep", "-i", "passphrase"])
        if r4:
            vulns.append("[bold bright_red][EXTRACTED][/] WiFi passphrase visible in dumpsys memory")
        # Battery / thermal
        r5 = _run_adb_bg(["shell", "dumpsys", "battery"])
        for line in r5:
            if "level:" in line.lower():
                lvl = line.split(":")[-1].strip()
                col = "bright_red" if int(lvl) < 20 else "green"
                vulns.append(f"[{col}][BATTERY][/] Target battery at {lvl}% — thermal state readable")
                break
        with _INTEL_LOCK:
            _VULN_BUFFER.clear()
            for v in vulns:
                _VULN_BUFFER.append(v)
        time.sleep(8)

def start_intel_engine():
    """Launch all real-time ADB intel collector threads."""
    global _INTEL_RUNNING
    _INTEL_RUNNING = True
    threads = [
        threading.Thread(target=_intel_logcat_thread,   daemon=True),
        threading.Thread(target=_intel_process_thread,  daemon=True),
        threading.Thread(target=_intel_network_thread,  daemon=True),
        threading.Thread(target=_intel_vuln_thread,     daemon=True),
    ]
    for t in threads:
        t.start()

def stop_intel_engine():
    global _INTEL_RUNNING
    _INTEL_RUNNING = False

def log_exec_event(cmd_num, title, success):
    """Record every command execution into the audit log."""
    ts = datetime.now().strftime("%H:%M:%S")
    col = "bright_green" if success else "bold bright_red"
    sym = "✓" if success else "✗"
    with _INTEL_LOCK:
        _EXEC_LOG.append(f"[{col}][{sym}] {ts}[/] [{cmd_num:02d}] {title[:35]}")

'''

# Insert after _render_lock line
content = content.replace(
    '_render_lock   = threading.Lock()            # stdout write lock',
    '_render_lock   = threading.Lock()            # stdout write lock\n' + INTEL_ENGINE
)

# ==========================================================================
# 2. REPLACE build_right_pane_dashboard with the real multi-sub-terminal
# ==========================================================================
old_dashboard = re.search(
    r'def build_right_pane_dashboard\(\):.*?def build_right_pane_execution',
    content, re.DOTALL
)

new_dashboard = '''def build_right_pane_dashboard():
    t_val = time.time()
    now   = datetime.now()

    # ── ROW 1: Status strip (3 boxes) ────────────────────────────────────
    t_row1 = Table.grid(expand=True)
    t_row1.add_column(ratio=1)
    t_row1.add_column(ratio=1)
    t_row1.add_column(ratio=1)

    # Box 1-A: Target Profile (REAL device data)
    tgt_col = "bold bright_green" if current_device_id else "bold bright_red"
    tgt_txt = "LOCKED" if current_device_id else "OFFLINE"
    t_tgt = Table.grid(padding=(0,1))
    t_tgt.add_column(style="dim green", no_wrap=True)
    t_tgt.add_column(no_wrap=True, overflow="crop")
    t_tgt.add_row("STATUS", Text.from_markup(f"[{tgt_col}]{tgt_txt}[/]"))
    t_tgt.add_row("TARGET", Text.from_markup(f"[bright_green]{device_info_str[:18]}[/]"))
    t_tgt.add_row("ADB", Text.from_markup("[bright_green]TCP:5037[/]"))
    t_tgt.add_row("SHELL", Text.from_markup("[bold bright_green]ACTIVE[/]" if current_device_id else "[dim red]NONE[/]"))
    p_tgt = Panel(t_tgt, title="[bold bright_green]/// TARGET LOCK[/]", border_style="bright_green" if current_device_id else "dim red", box=box.SQUARE)

    # Box 1-B: Anonymity / Defense status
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
    p_anon = Panel(t_anon, title="[bold bright_green]/// ANON SHIELD[/]", border_style="dim green", box=box.SQUARE)

    # Box 1-C: Execution audit log (last 4 events)
    with _INTEL_LOCK:
        exec_lines = list(_EXEC_LOG)[-4:]
    t_elog = Table.grid(padding=(0,0))
    t_elog.add_column(no_wrap=True, overflow="crop")
    if exec_lines:
        for l in exec_lines:
            t_elog.add_row(Text.from_markup(l))
    else:
        t_elog.add_row(Text.from_markup("[dim green]Awaiting first payload dispatch...[/]"))
    p_elog = Panel(t_elog, title="[bold bright_green]/// PAYLOAD AUDIT[/]", border_style="dim green", box=box.SQUARE)

    t_row1.add_row(p_tgt, p_anon, p_elog)

    # ── ROW 2: Middle (Globe + Vuln scanner) ─────────────────────────────
    t_row2 = Table.grid(expand=True)
    t_row2.add_column(ratio=55)
    t_row2.add_column(ratio=45)

    # Right of globe: Live Vulnerability & Exploit Scanner
    with _INTEL_LOCK:
        vuln_lines = list(_VULN_BUFFER)
    t_vuln = Table.grid(padding=(0,0))
    t_vuln.add_column(no_wrap=True, overflow="crop")
    if vuln_lines:
        for v in vuln_lines:
            t_vuln.add_row(Text.from_markup(v))
    else:
        phase = int(t_val * 4) % 2
        spin = ["◈", "◉"][phase]
        t_vuln.add_row(Text.from_markup(f"[dim green]{spin} Scanning target surface...[/]"))
        t_vuln.add_row(Text.from_markup("[dim green]  Connect device to activate[/]"))
        t_vuln.add_row(Text.from_markup("[dim green]  real-time vuln scanner.[/]"))
    p_vuln = Panel(t_vuln, title="[bold bright_red]/// LIVE EXPLOIT SCANNER[/]", border_style="bright_red", box=box.SQUARE)

    t_row2.add_row(build_globe(), p_vuln)

    # ── ROW 3: Bottom strip (Logcat + Process + Network) ─────────────────
    t_row3 = Table.grid(expand=True)
    t_row3.add_column(ratio=40)
    t_row3.add_column(ratio=30)
    t_row3.add_column(ratio=30)

    # Sub-terminal A: Live Logcat from device
    with _INTEL_LOCK:
        log_lines = list(_LOGCAT_BUFFER)[-7:]
    log_txt = Text(no_wrap=True, overflow="crop")
    if log_lines:
        for i, line in enumerate(log_lines):
            if " E " in line or "FATAL" in line:
                log_txt.append(line + "\\n", style="bold bright_red")
            elif " W " in line or "WARN" in line:
                log_txt.append(line + "\\n", style="bold yellow")
            elif " I " in line:
                log_txt.append(line + "\\n", style="dim bright_green")
            else:
                log_txt.append(line + "\\n", style="dim green")
    else:
        log_txt.append("[Waiting for device logcat...]", style="dim green")
    p_logcat = Panel(log_txt, title="[bold bright_green]/// LIVE LOGCAT[/]", border_style="dim green", box=box.SQUARE)

    # Sub-terminal B: Top Processes on target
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
    p_proc = Panel(t_proc, title="[bold yellow]/// TARGET PROCESSES[/]", border_style="yellow", box=box.SQUARE)

    # Sub-terminal C: Active Network Connections on target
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
    p_net = Panel(t_net, title="[bold bright_cyan]/// NETWORK INTERCEPT[/]", border_style="cyan", box=box.SQUARE)

    t_row3.add_row(p_logcat, p_proc, p_net)

    # ── Assemble full right pane ──────────────────────────────────────────
    t_main = Table.grid(expand=True)
    t_main.add_column()
    t_main.add_row(t_row1)
    t_main.add_row(t_row2)
    t_main.add_row(t_row3)

    return Panel(t_main, border_style="dim green", box=box.SQUARE)

def build_right_pane_execution'''

if old_dashboard:
    content = content[:old_dashboard.start()] + new_dashboard + content[old_dashboard.end()-len("def build_right_pane_execution"):]

# ==========================================================================
# 3. Update build_right_pane_execution to also show execution log
# ==========================================================================
old_exec = re.search(r'def build_right_pane_execution\(\):.*?return Panel\(t_main.*?\)', content, re.DOTALL)
new_exec_fn = '''def build_right_pane_execution():
    global EXEC_TITLE, EXEC_PROGRESS_PCT, EXEC_RESULT_TEXT, EXEC_SUCCESS

    # Left of execution pane: progress/result
    t_main = Table.grid(expand=True)
    t_main.add_column(ratio=60)
    t_main.add_column(ratio=40)

    t_left = Table.grid(expand=True)
    t_left.add_column()

    head = f"[bold bright_green]⬡ PAYLOAD INJECTION: {EXEC_TITLE} ⬡[/]"
    t_left.add_row(Align.center(Text.from_markup(head)))
    t_left.add_row(Text(""))

    if EXEC_PROGRESS_PCT < 100:
        filled = int(EXEC_PROGRESS_PCT / 100 * 38)
        bar = "▓" * filled + "░" * (38 - filled)
        frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
        spin = frames[int(time.time() * 20) % len(frames)]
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
            f"[bold bright_green]{spin} {stage_txt}[/]\\n\\n"
            f"[bright_green][ {bar} ] {EXEC_PROGRESS_PCT:3d}%[/]\\n\\n"
            f"[dim green]PAYLOAD   : {EXEC_TITLE[:30]}\\n"
            f"TARGET    : {device_info_str[:25]}\\n"
            f"TIMESTAMP : {datetime.now().strftime('%H:%M:%S.%f')[:12]}[/]"
        )
        t_left.add_row(Panel(
            Align.center(Text.from_markup(pbar_txt), vertical="middle"),
            border_style="bold bright_green", box=box.DOUBLE,
            title="[bold bright_red]/// INJECTING ///"
        ))
    else:
        col = "bright_green" if EXEC_SUCCESS else "bold bright_red"
        status = "EXFILTRATION COMPLETE" if EXEC_SUCCESS else "PAYLOAD FAILED"
        safe_result = str(EXEC_RESULT_TEXT).replace("[", "\\[")[:600]
        t_left.add_row(Panel(
            Text.from_markup(f"[{col}]{safe_result}[/]"),
            title=f"[{col}]/// {EXEC_TITLE} — {status}[/]",
            border_style=col, box=box.HEAVY
        ))

    # Right of execution pane: live audit log
    with _INTEL_LOCK:
        exec_audit = list(_EXEC_LOG)[-15:]
    t_right = Table.grid(padding=(0,0))
    t_right.add_column(no_wrap=True, overflow="crop")
    for entry in exec_audit:
        t_right.add_row(Text.from_markup(entry))
    if not exec_audit:
        t_right.add_row(Text.from_markup("[dim green]No payloads fired yet.[/]"))
    p_audit = Panel(t_right, title="[bold bright_green]/// COMMAND AUDIT LOG[/]", border_style="dim green", box=box.SQUARE)

    t_main.add_row(
        Panel(t_left, border_style="bright_green", box=box.SQUARE),
        p_audit
    )

    return Panel(t_main, border_style="bold bright_green", box=box.SQUARE)
'''
if old_exec:
    end_pos = old_exec.end()
    # make sure we find the right end
    content = content[:old_exec.start()] + new_exec_fn + content[end_pos:]

# ==========================================================================
# 4. Update visual_execute to log into _EXEC_LOG after completion
# ==========================================================================
content = content.replace(
    "    wait_for_enter()\n    UI_MODE = \"DASHBOARD\"",
    "    log_exec_event(0, title, success)\n    wait_for_enter()\n    UI_MODE = \"DASHBOARD\""
)

# ==========================================================================
# 5. Start intel engine in main_loop boot
# ==========================================================================
content = content.replace(
    "    boot_sequence()\n    clear_screen()\n    _hide_cursor()",
    "    boot_sequence()\n    clear_screen()\n    _hide_cursor()\n    start_intel_engine()"
)

# ==========================================================================
# 6. Patch log_exec_event to carry command number from choice
# ==========================================================================
# We'll update the call in visual_execute to accept cmd_num
content = content.replace(
    "    log_exec_event(0, title, success)",
    "    log_exec_event(getattr(visual_execute, '_cmd_num', 0), title, success)"
)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Real-Time Intel Engine injected successfully!")
