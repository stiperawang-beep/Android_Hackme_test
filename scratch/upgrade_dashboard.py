"""
upgrade_dashboard.py - Massive dashboard upgrade patch
"""
import re, shutil, ast, os

MAIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")
shutil.copy2(MAIN, MAIN + ".bak_upgrade")

with open(MAIN, encoding="utf-8") as f:
    src = f.read()

# ─────────────────────────────────────────────────────────────
# PATCH 1: Add _SESSION_START global
# ─────────────────────────────────────────────────────────────
src = src.replace(
    "CURRENT_PAGE = 0\n",
    "CURRENT_PAGE = 0\n_SESSION_START = time.time()\n",
    1
)

# ─────────────────────────────────────────────────────────────
# PATCH 2: Replace user_info + bottom of build_left_pane
# ─────────────────────────────────────────────────────────────
OLD_LEFT = '''    user_info = f"""[dim green]
UID : [bold bright_green]root@0x0A9F[/]
AUTH: [bold bright_green]OVERRIDE KEY[/][/]"""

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
    
    return Panel(t, border_style="dim green", box=box.SQUARE)'''

NEW_LEFT = '''    t_val = time.time()
    uptime_sec = int(t_val - _SESSION_START)
    h2, r2 = divmod(uptime_sec, 3600)
    m2, s2 = divmod(r2, 60)
    sig_lvl = [3,4,5,4,5,5,4,3][int(t_val*1.5)%8]
    sig_bars = "[bold bright_green]" + "█"*sig_lvl + "[/][dim green]" + "░"*(5-sig_lvl) + "[/]"
    enc_spin = ["AES·", "·256·", "·GCM·", "AES·"][int(t_val*2)%4]

    user_info = f"""[dim green]
UID : [bold bright_green]root@0x0A9F[/]
AUTH: [bold bright_green]OVERRIDE KEY[/]
SIG : {sig_bars} [dim green]ADB[/]
ENC : [bold bright_cyan]{enc_spin}[/][dim green]RSA-4096[/]
UP  : [bold bright_green]{h2:02d}:{m2:02d}:{s2:02d}[/][/]"""

    start = CURRENT_PAGE * 19
    end = start + 19
    page_feats = ALL_FEATURES[start:end]

    CAT_COLOR = {
        range(1,7):   "bold bright_green",
        range(7,15):  "bold bright_cyan",
        range(15,23): "bold yellow",
        range(23,41): "bold bright_red",
        range(41,60): "bold magenta",
        range(60,74): "bold bright_white",
    }
    def _cat_col(n):
        for r, c in CAT_COLOR.items():
            if n in r: return c
        return "bright_green"

    t_feats = Table.grid(padding=(0, 1))
    t_feats.add_column(no_wrap=True, overflow="crop")
    for num, desc in page_feats:
        nc = _cat_col(int(num))
        t_feats.add_row(f"[{nc}][{num:0>2}][/] [green]{desc[:26]}[/]")

    p_feats = Panel(t_feats, title=f"/// PAYLOADS [{start+1}-{min(end, 73)}]", border_style="dim green", box=box.SIMPLE)

    t = Table.grid(expand=True)
    t.add_column()
    t.add_row(Align.center(Text.from_markup(logo)))
    t.add_row(Align.center(Text.from_markup(user_info)))
    t.add_row(Text(""))
    t.add_row(p_feats)

    return Panel(t, border_style="bright_green", box=box.SQUARE)'''

src = src.replace(OLD_LEFT, NEW_LEFT, 1)

# ─────────────────────────────────────────────────────────────
# PATCH 3: Add ROW4 + assemble in build_right_pane_dashboard
# ─────────────────────────────────────────────────────────────
OLD_ASSEMBLE = '''    # ── Assemble full right pane ──────────────────────────────────────────
    t_main = Table.grid(expand=True)
    t_main.add_column()
    t_main.add_row(t_row1)
    t_main.add_row(t_row2)
    t_main.add_row(t_row3)

    return Panel(t_main, border_style="dim green", box=box.SQUARE)'''

NEW_ASSEMBLE = '''    # ── ROW 4: Cipher Engine + Intel Stream + Threat Matrix ──────────────
    t_row4 = Table.grid(expand=True)
    t_row4.add_column(ratio=33)
    t_row4.add_column(ratio=34)
    t_row4.add_column(ratio=33)

    # Cipher Engine
    ent = [72,81,88,95,88,81][int(t_val*0.5)%6]
    ent_bar = "█"*int(ent/10) + "░"*(10-int(ent/10))
    t_cipher = Table.grid(padding=(0,1))
    t_cipher.add_column(style="dim green", no_wrap=True)
    t_cipher.add_column(no_wrap=True)
    t_cipher.add_row("CIPHER",  Text.from_markup("[bold bright_cyan]AES-256-GCM[/]"))
    t_cipher.add_row("KEY",     Text.from_markup("[bold bright_green]RSA-4096-bit[/]"))
    t_cipher.add_row("HASH",    Text.from_markup("[bold bright_green]SHA-512[/]"))
    t_cipher.add_row("ENTROPY", Text.from_markup(f"[bold bright_cyan]{ent_bar}[/] [dim green]{ent}%[/]"))
    p_cipher = Panel(t_cipher, title="[bold bright_cyan]/// CIPHER ENGINE[/]", border_style="bright_cyan", box=box.SQUARE)

    # Intel Stream
    _INTEL_POOL = [
        "[bold bright_green]>> Root escalation: COMPLETE[/]",
        "[dim green]>> SELinux: BYPASSED[/]",
        "[dim green]>> ADB bridge: AUTHENTICATED[/]",
        "[bold bright_green]>> Trace routing: ERASED[/]",
        "[dim green]>> Packet cipher: ACTIVE[/]",
        "[dim green]>> Session token: REFRESHED[/]",
        "[dim green]>> Proxy chain: DEPTH-5[/]",
        "[bold bright_green]>> Socket injection: READY[/]",
        "[dim green]>> IMSI intercept: ARMED[/]",
        "[dim green]>> Kernel hook: STABLE[/]",
    ]
    seed = int(t_val/4) % len(_INTEL_POOL)
    t_intel = Table.grid(padding=(0,0))
    t_intel.add_column(no_wrap=True, overflow="crop")
    for i in range(5):
        t_intel.add_row(Text.from_markup(_INTEL_POOL[(seed+i)%len(_INTEL_POOL)]))
    p_intel = Panel(t_intel, title="[bold bright_green]/// INTEL STREAM[/]", border_style="dim green", box=box.SQUARE)

    # Threat Matrix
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
    p_threat = Panel(t_threat, title="[bold bright_red]/// THREAT MATRIX[/]",
                     border_style="bright_red" if current_device_id else "dim red", box=box.SQUARE)

    t_row4.add_row(p_cipher, p_intel, p_threat)

    # ── Assemble full right pane ──────────────────────────────────────────
    t_main = Table.grid(expand=True)
    t_main.add_column()
    t_main.add_row(t_row1)
    t_main.add_row(t_row2)
    t_main.add_row(t_row3)
    t_main.add_row(t_row4)

    return Panel(t_main, border_style="bright_green", box=box.SQUARE)'''

src = src.replace(OLD_ASSEMBLE, NEW_ASSEMBLE, 1)

# ─────────────────────────────────────────────────────────────
# PATCH 4: Enhanced header + footer in get_menu_layout
# ─────────────────────────────────────────────────────────────
OLD_HEADER = '''    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2
    blink_col = "bold bright_green" if phase == 0 else "bold green"
    dev_label = f"[bold bright_green]{device_info_str[:28]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"
    header_txt = (
        f"[bold bright_green][ Toolkit.io ][/]  "
        f"[dim green]73 PAYLOADS // ROOT PRIVILEGES GRANTED[/]  "
        f"[dim green]TARGET:[/] {dev_label}  "
        f"[{blink_col}][ KERNEL HOOK ACTIVE ][/]  "
        f"[bold bright_green]{now.strftime('%H:%M:%S')}[/]"
    )
    layout["header"].update(Panel(header_txt, border_style="dim green", box=box.SQUARE))'''

NEW_HEADER = '''    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2
    blink_col = "bold bright_green" if phase == 0 else "bold green"
    dev_label = f"[bold bright_green]{device_info_str[:28]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"
    up_sec = int(t_val - _SESSION_START)
    uh, ur = divmod(up_sec, 3600); um, us2 = divmod(ur, 60)
    thr2 = min(8, int(t_val*0.5)%8+1) if current_device_id else 0
    thr2_bar = "█"*thr2 + "░"*(8-thr2)
    thr2_col = "bright_red" if thr2>6 else ("yellow" if thr2>4 else "bright_green")
    enc2 = ["AES-256", "·ACTIVE·", "RSA-4096", "·ARMED·"][int(t_val*1.5)%4]
    header_txt = (
        f"[bold bright_green][ Toolkit.io // SUPERINTELLIGENT HACKER FRAMEWORK v3.7 ][/]  "
        f"[dim green]73 PAYLOADS[/]  "
        f"[dim green]TARGET:[/] {dev_label}  "
        f"[{blink_col}][ KERNEL HOOK ACTIVE ][/]  "
        f"[dim green]THREAT:[/][{thr2_col}]{thr2_bar}[/]  "
        f"[bold bright_cyan]{enc2}[/]  "
        f"[dim green]UP {uh:02d}:{um:02d}:{us2:02d}[/]  "
        f"[bold bright_green]{now.strftime('%H:%M:%S')}[/]"
    )
    layout["header"].update(Panel(header_txt, border_style="bright_green", box=box.SQUARE))'''

src = src.replace(OLD_HEADER, NEW_HEADER, 1)

# PATCH 5: Enhanced footer
OLD_FOOTER = '''    fkey_bar = f"[bold bright_green][ PAGE {CURRENT_PAGE+1} / {total_pages} ][/]  [dim green][ALIASES] TYPE 'n'/'next' OR 'p'/'prev' TO SLIDE PAGE[/]"
    cmd_bar  = f"[bold bright_green]OVERLORD > [white]{input_str}[/][{'bold bright_green' if phase==0 else 'dim green'}]█[/][/]  [dim green]Toolkit.io // M.r victo.io[/]"
    layout["footer"].update(Panel(f"{fkey_bar}\\\\n{cmd_bar}", border_style="dim green", box=box.SQUARE))'''

NEW_FOOTER = '''    fkey_bar = (
        f"[bold bright_green][ PAGE {CURRENT_PAGE+1} / {total_pages} ][/]  "
        f"[dim green][ALIASES] TYPE 'n'/'next' OR 'p'/'prev' TO SLIDE PAGE[/]  "
        f"[dim green]|[/]  [dim green]TYPE '0101' FOR ARSENAL MODE[/]  "
        f"[dim green]|[/]  [bold bright_cyan]73 PAYLOADS ARMED[/]"
    )
    cmd_bar  = (
        f"[bold bright_green]OVERLORD > [white]{input_str}[/]"
        f"[{'bold bright_green' if phase==0 else 'dim green'}]█[/][/]  "
        f"[dim green]Toolkit.io // M.r victo.io[/]"
    )
    layout["footer"].update(Panel(f"{fkey_bar}\\n{cmd_bar}", border_style="bright_green", box=box.SQUARE))'''

src = src.replace(OLD_FOOTER, NEW_FOOTER, 1)

# ─────────────────────────────────────────────────────────────
# PATCH 6: Enhance vuln scanner with CVE simulation
# ─────────────────────────────────────────────────────────────
OLD_VULN = '''        phase = int(t_val * 4) % 2
        spin = ["◈", "◉"][phase]
        t_vuln.add_row(Text.from_markup(f"[dim green]{spin} Scanning target surface...[/]"))
        t_vuln.add_row(Text.from_markup("[dim green]  Connect device to activate[/]"))
        t_vuln.add_row(Text.from_markup("[dim green]  real-time vuln scanner.[/]"))'''

NEW_VULN = '''        spin = ["[>]","[>>]","[>>>]"][int(t_val*3)%3]
        _fake_cve = [
            f"[bold bright_red]{spin} SURFACE SCAN: ACTIVE...[/]",
            "[dim green]CVE-2024-0001 — WebView RCE — QUEUED[/]",
            "[dim green]CVE-2023-4863 — libwebp Heap OOB — CHECK[/]",
            "[dim green]CVE-2023-32019 — Kernel priv-esc — PROBE[/]",
            "[dim green]Connect device to arm live scanner.[/]",
        ]
        for _cv in _fake_cve:
            t_vuln.add_row(Text.from_markup(_cv))'''

src = src.replace(OLD_VULN, NEW_VULN, 1)

# ─────────────────────────────────────────────────────────────
# Verify & write
# ─────────────────────────────────────────────────────────────
try:
    ast.parse(src)
    print("[OK] Syntax valid!")
except SyntaxError as e:
    print(f"[ERROR] Syntax: {e}")
    import sys; sys.exit(1)

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("[OK] Dashboard upgraded successfully!")
print("[*] Run: python main.py")
