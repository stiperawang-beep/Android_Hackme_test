# -*- coding: utf-8 -*-
"""Patch main.py with GOD-TIER 3-column TUI layout."""
import re

NEW_SECTION = r'''# =======================================================================
# VICTORY TERMINAL v4.02 -- GOD-TIER PANEL BUILDERS
# =======================================================================

_NEURAL_CHARS2 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()[]{}|<>?/\\~+-=_:;,."
_NEURAL_SPEED  = {}   # per-column speed cache


def build_neural_grid():
    """LEFT-TOP: Hyper-dense matrix rain, multi-speed, glitch effects."""
    global _NEURAL_DROPS, _NEURAL_INIT, _NEURAL_SPEED
    t_val  = time.time()
    term_w = console.size.width
    term_h = console.size.height
    W      = max(22, (term_w * 28 // 100) - 4)
    H      = max(10, int(term_h * 0.40) - 3)

    if not _NEURAL_INIT:
        for c in range(W + 10):
            _NEURAL_DROPS[c] = random.uniform(0, H)
            _NEURAL_SPEED[c] = random.choice([0.4, 0.55, 0.65, 0.8, 1.0, 1.2])
        _NEURAL_INIT = True

    grid_ch = [[" "] * W for _ in range(H)]
    grid_st = [["dim green"] * W for _ in range(H)]

    for ci in range(W):
        spd  = _NEURAL_SPEED.get(ci, 0.7)
        drop = _NEURAL_DROPS.get(ci, 0.0)
        _NEURAL_DROPS[ci] = (drop + spd) % (H + 10)
        r    = int(drop) % H
        tlen = 5 + (ci % 5)

        for tr in range(tlen):
            row = r - tr
            if 0 <= row < H:
                ch_idx = int(t_val * (4 + ci % 4) + ci * 11 + tr * 7) % len(_NEURAL_CHARS2)
                grid_ch[row][ci] = _NEURAL_CHARS2[ch_idx]
                if tr == 0:
                    grid_st[row][ci] = "bold bright_white"
                elif tr == 1:
                    grid_st[row][ci] = "bold bright_green"
                elif tr == 2:
                    grid_st[row][ci] = "bright_green"
                elif tr < 5:
                    grid_st[row][ci] = "green"
                else:
                    grid_st[row][ci] = "dim green"

    # Glitch row
    if int(t_val * 4) % 23 == 0:
        gr = int(t_val * 13) % H
        for ci in range(W):
            if random.random() > 0.4:
                grid_ch[gr][ci] = _NEURAL_CHARS2[int(t_val * 200 + ci) % len(_NEURAL_CHARS2)]
                grid_st[gr][ci] = "bold yellow" if random.random() > 0.5 else "bold bright_red"

    txt = Text(no_wrap=True, overflow="crop")
    for ri in range(H):
        for ci in range(W):
            txt.append(grid_ch[ri][ci], style=grid_st[ri][ci])
        txt.append("\n")

    tput  = f"{random.uniform(9.8, 15.4):.1f} GB/S"
    ping  = f"{random.randint(2, 9)}ms"
    live  = ["\u25cf LIVE", "\u25cb LIVE"][int(t_val * 2) % 2]
    live_col = "bold bright_green" if int(t_val * 2) % 2 == 0 else "dim green"
    tgt   = (device_info_str[:16] + "..") if len(device_info_str) > 18 else device_info_str
    tgt_c = "bold bright_green" if current_device_id else "dim yellow"

    ov = Table.grid(expand=True)
    ov.add_column(); ov.add_column(justify="right")
    ov.add_row(
        Text.from_markup(f"[dim green]UP:{tput}  PING:{ping}  [{tgt_c}]{tgt}[/][/]"),
        Text.from_markup(f"[{live_col}]{live}[/]")
    )

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(ov)
    outer.add_row(txt)

    bp   = int(t_val * 2) % 3
    cols = [["bold bright_green","dim green","dim green"],
            ["dim green","bold bright_green","dim green"],
            ["dim green","dim green","bold bright_green"]][bp]
    btn  = Text.from_markup(
        f"  [{cols[0]}][ RECAL ][/]"
        f"  [{cols[1]}][ HEX_DUMP ][/]"
        f"  [{cols[2]}][ SYS_SCAN ][/]"
    )
    outer.add_row(btn)

    phase    = int(t_val * 0.7) % 3
    titles   = ["/// NEURAL_GRID_v4 ///", "/// MATRIX_RAIN // ACTIVE", "/// DATA_CASCADE // LIVE"]
    return Panel(outer, title=f"[bold bright_green]{titles[phase]}[/]",
                 border_style="bright_green", box=box.DOUBLE)


def build_system_gauge_panel():
    """LEFT-BOTTOM: Animated system metrics."""
    t_val = time.time()
    seed  = int(t_val * 2)
    BW    = 16

    cpu_pct  = [45,52,61,78,82,71,58,66,74,79,68,55][seed % 12]
    cpu_f    = int(cpu_pct / 100 * BW)
    cpu_col  = "bold bright_red" if cpu_pct > 75 else ("bold yellow" if cpu_pct > 50 else "bright_green")
    cpu_bar  = f"[{cpu_col}]" + "\u2593"*cpu_f + "[/][dim green]" + "\u2591"*(BW-cpu_f) + "[/]"
    temp     = 52 + (cpu_pct // 5)

    ram_used = 3.8 + (seed % 7) * 0.3
    ram_pct  = int(ram_used / 8.0 * 100)
    ram_f    = int(ram_pct / 100 * BW)
    ram_col  = "bold bright_red" if ram_pct > 80 else ("bold yellow" if ram_pct > 60 else "bright_green")
    ram_bar  = f"[{ram_col}]" + "\u2593"*ram_f + "[/][dim green]" + "\u2591"*(BW-ram_f) + "[/]"

    ul  = [1.2,2.3,3.1,4.7,2.8,5.2,1.9][seed % 7]
    dl  = [8.4,12.7,18.3,9.1,14.5,22.1,7.8][seed % 7]

    thr_n  = min(10, int(t_val*0.5)%10+1) if current_device_id else 0
    thr_f  = int(thr_n/10*BW)
    thr_col= "bold bright_red" if thr_n>7 else ("bold yellow" if thr_n>4 else "bright_green")
    thr_lv = "CRITICAL" if thr_n>7 else ("HIGH" if thr_n>4 else ("MED" if thr_n>1 else "IDLE"))
    thr_bar= f"[{thr_col}]" + "\u2588"*thr_f + "[/][dim green]" + "\u2591"*(BW-thr_f) + "[/]"

    enc    = ["AES-256-GCM","\u00b7AES-256\u00b7","RSA-4096\u00b7\u00b7","\u00b7\u00b7ARMED\u00b7"][int(t_val*1.5)%4]
    adb_c  = "bold bright_green" if current_device_id else "dim red"
    adb_t  = "TCP:5037 ARMED" if current_device_id else "NO SESSION"

    bar_ch = [" ","\u2581","\u2582","\u2583","\u2584","\u2585","\u2586","\u2587","\u2588"]
    eq_vals= [(45+int(t_val*3+i*2.7))%55 for i in range(BW)]
    eq_str = ""
    for v in eq_vals:
        idx  = int(v/55*8)
        ec   = "bold bright_red" if v>45 else ("bold yellow" if v>30 else "bright_green")
        eq_str += f"[{ec}]{bar_ch[idx]}[/]"

    tbl = Table.grid(padding=(0,1), expand=True)
    tbl.add_column(style="dim green", no_wrap=True, width=5)
    tbl.add_column(no_wrap=True, overflow="crop")
    tbl.add_column(style="dim green", no_wrap=True, justify="right", width=9)

    tbl.add_row("CPU", Text.from_markup(cpu_bar),
                Text.from_markup(f"[{cpu_col}]{cpu_pct}%[/][dim green] {temp}\u00b0C[/]"))
    tbl.add_row("",    Text.from_markup(eq_str), Text.from_markup(""))
    tbl.add_row("RAM", Text.from_markup(ram_bar),
                Text.from_markup(f"[{ram_col}]{ram_used:.1f}[/][dim green]/8GB[/]"))
    tbl.add_row("NET",
                Text.from_markup(f"[bright_green]\u2191{ul:.1f}MB/s[/]  [bold bright_cyan]\u2193{dl:.1f}MB/s[/]"),
                Text.from_markup(""))
    tbl.add_row("THR", Text.from_markup(thr_bar),
                Text.from_markup(f"[{thr_col}]{thr_lv}[/]"))
    tbl.add_row("ENC", Text.from_markup(f"[bold bright_cyan]{enc}[/]"), Text.from_markup(""))
    tbl.add_row("ADB", Text.from_markup(f"[{adb_c}]{adb_t}[/]"),       Text.from_markup(""))

    return Panel(tbl, title="[bold bright_green]/// SYS_METRICS ///[/]",
                 border_style="bright_green", box=box.DOUBLE)


def build_payloads_panel():
    """RIGHT-TOP: GOD-TIER payload repo - 3-col with category headers."""
    global FEATURE_FILTER
    filt = FEATURE_FILTER.lower().strip()

    if filt:
        visible = [(n, d) for n, d in ALL_FEATURES if filt in d.lower() or filt in n]
    else:
        visible = list(ALL_FEATURES)

    total_feats = len(visible)
    per_page    = 18
    total_pages = max(1, (total_feats + per_page - 1) // per_page)
    page        = CURRENT_PAGE % total_pages
    start       = page * per_page
    end         = min(start + per_page, total_feats)
    page_feats  = visible[start:end]

    def _cat_col(n):
        n = int(n)
        if n <= 6:   return "bold bright_green"
        if n <= 14:  return "bold bright_cyan"
        if n <= 22:  return "bold yellow"
        if n <= 40:  return "bold bright_red"
        if n <= 59:  return "bold magenta"
        return "bold bright_white"

    t = Table.grid(expand=True, padding=(0, 0))
    t.add_column(ratio=1, no_wrap=True, overflow="crop")
    t.add_column(ratio=1, no_wrap=True, overflow="crop")
    t.add_column(ratio=1, no_wrap=True, overflow="crop")

    rows = []
    for num, desc in page_feats:
        nc = _cat_col(num)
        rows.append(Text.from_markup(
            f"[dim green][[/][{nc}]{int(num):02d}[/][dim green]][/]"
            f"[dim green] {desc[:16]}[/]"
        ))
    while len(rows) % 3 != 0:
        rows.append(Text(""))
    for i in range(0, len(rows), 3):
        t.add_row(rows[i], rows[i+1], rows[i+2])

    # Page dots
    dot_str = ""
    for dp in range(min(total_pages, 8)):
        if dp == page:
            dot_str += "[bold bright_green]\u25cf[/]"
        else:
            dot_str += "[dim green]\u25cb[/]"

    if filt:
        status_txt = Text.from_markup(
            f"[bold bright_cyan]FILTER:'{FEATURE_FILTER}' {total_feats}match[/]  {dot_str}")
        border_col = "bold bright_cyan"
    else:
        status_txt = Text.from_markup(
            f"[bold bright_green]DEV[/][dim green]/[/][bold bright_cyan]APP[/][dim green]/[/]"
            f"[bold yellow]FILE[/][dim green]/[/][bold bright_red]HACK[/][dim green]/[/]"
            f"[bold magenta]INTEL[/][dim green]/[/][bold white]ADV[/]  {dot_str}")
        border_col = "bright_green"

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(status_txt)
    outer.add_row(t)

    title_txt = (
        f"[bold bright_green]/// PAYLOAD_REPO [/]"
        f"[dim green]PG {page+1}/{total_pages}  {total_feats} ARMED[/]"
    )
    return Panel(outer, title=title_txt, border_style=border_col, box=box.DOUBLE)


def build_command_log_panel():
    """RIGHT-BOTTOM: GOD-TIER unified command & intercept feed."""
    t_val = time.time()
    with _INTEL_LOCK:
        log_entries = list(_UNIFIED_LOG)[-22:]

    tbl = Table.grid(padding=(0, 0), expand=True)
    tbl.add_column(no_wrap=True, overflow="crop")
    for entry in log_entries:
        tbl.add_row(Text.from_markup(entry))
    if not log_entries:
        tbl.add_row(Text.from_markup("[dim green]Awaiting system intercept...[/]"))

    dot_p = int(t_val * 3) % 4
    dots  = [
        "[bold bright_green]\u25cf[/][dim green]\u25cb\u25cb[/]",
        "[dim green]\u25cb[/][bold bright_green]\u25cf[/][dim green]\u25cb[/]",
        "[dim green]\u25cb\u25cb[/][bold bright_green]\u25cf[/]",
        "[bold bright_green]\u25cf\u25cf\u25cf[/]",
    ][dot_p]

    rec = ["[bold bright_red]\u2022 REC[/]","[dim red]\u2022 REC[/]"][int(t_val*2)%2]

    hdr = Table.grid(expand=True)
    hdr.add_column(); hdr.add_column(justify="right")
    hdr.add_row(
        Text.from_markup(f"[dim green]SYSTEM_INTERCEPT_FEED  {rec}[/]"),
        Text.from_markup(dots)
    )

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(hdr)
    outer.add_row(tbl)

    return Panel(outer, title="[bold bright_green]/// COMMAND_LOG // LIVE[/]",
                 border_style="dim green", box=box.DOUBLE)


def build_exploit_cve_panel():
    """CENTER-BOTTOM: Live CVE exploit scanner with severity bars."""
    t_val = time.time()
    spin  = [">",">>",">>>",">>",">","  "][int(t_val*4)%6]

    with _INTEL_LOCK:
        vuln_real = list(_VULN_BUFFER)

    _CVE_DB = [
        ("CVE-2024-0001","WebView RCE",       "CRIT", 97),
        ("CVE-2023-4863","libwebp Heap OOB",  "CRIT", 93),
        ("CVE-2023-32019","Kernel priv-esc",  "HIGH", 81),
        ("CVE-2022-20452","Perm bypass",      "HIGH", 76),
        ("CVE-2024-0002","BLE RCE",           "HIGH", 71),
        ("CVE-2021-0870","SDP Info Leak",     "MED",  58),
        ("CVE-2023-21273","NFC stack OOB",    "MED",  52),
    ]
    _SEV_COL = {"CRIT":"bold bright_red","HIGH":"bold yellow","MED":"dim yellow","LOW":"dim green"}
    BW2  = 9
    scan_pct  = int((t_val * 7) % 100)
    completed = int(scan_pct / 100 * len(_CVE_DB))

    tbl = Table(show_header=False, box=None, padding=(0,0), expand=True)
    tbl.add_column(no_wrap=True, width=13, style="dim green")
    tbl.add_column(no_wrap=True, width=11, overflow="crop")
    tbl.add_column(no_wrap=True, width=BW2+2)
    tbl.add_column(no_wrap=True, width=5)

    for idx, (cve_id, name, sev, score) in enumerate(_CVE_DB):
        sc = _SEV_COL.get(sev, "dim green")
        if idx < completed:
            bf  = int(score/100*BW2)
            bar = f"[{sc}]" + "\u2588"*bf + "[/][dim green]" + "\u2591"*(BW2-bf) + "[/]"
            sv  = Text.from_markup(f"[{sc}]{sev}[/]")
        else:
            bar = "[dim green]" + "\u2591"*BW2 + "[/]"
            sc2 = ["SCAN","SCN.","S...","...."][int(t_val*4+idx)%4]
            sv  = Text.from_markup(f"[dim green]{sc2}[/]")
        tbl.add_row(
            Text.from_markup(f"[dim green]{cve_id}[/]"),
            Text.from_markup(f"[dim green]{name[:10]}[/]"),
            Text.from_markup(bar), sv
        )

    armed = max(0, completed - 1)
    spb   = int(scan_pct/100*20)
    sbar  = "[bold bright_green]" + "\u25a0"*spb + "[/][dim green]" + "\u25a1"*(20-spb) + "[/]"
    pct_c = "bold bright_red" if scan_pct>80 else "bold bright_cyan"

    sum_tbl = Table.grid(expand=True)
    sum_tbl.add_column(); sum_tbl.add_column(justify="right")
    sum_tbl.add_row(
        Text.from_markup(f"[dim green]{spin} SCANNING  VECTORS:{armed} ARMED[/]"),
        Text.from_markup(f"[{pct_c}]{scan_pct}%[/]")
    )

    real_tbl = Table.grid(padding=(0,0), expand=True)
    real_tbl.add_column(no_wrap=True, overflow="crop")
    if vuln_real:
        for v in vuln_real[:3]:
            real_tbl.add_row(Text.from_markup(v))
    else:
        real_tbl.add_row(Text.from_markup("[dim green]Connect device for live surface scan.[/]"))

    outer = Table.grid(expand=True)
    outer.add_column()
    outer.add_row(sum_tbl)
    outer.add_row(tbl)
    outer.add_row(Text.from_markup("[dim green]" + "\u2500"*28 + "[/]"))
    outer.add_row(real_tbl)

    return Panel(outer, title="[bold bright_red]/// LIVE_CVE_SCANNER ///[/]",
                 border_style="bright_red", box=box.DOUBLE)


def build_globe_enriched():
    """CENTER-TOP: Enhanced globe panel."""
    return build_globe()


def _inject_random_log():
    """Inject a random log entry into the unified feed."""
    ts  = datetime.now().strftime("%H:%M:%S")
    msg = random.choice(_LOG_POOL)
    with _INTEL_LOCK:
        _UNIFIED_LOG.append(f"[dim green][{ts}][/] > {msg}")


def build_profile_panel():
    """Legacy stub."""
    return Panel(Text.from_markup("[dim green]--[/]"), box=box.SQUARE, border_style="dim green")


def build_target_lock_panel():
    tgt_col = "bold bright_green" if current_device_id else "bold bright_red"
    tgt_txt = "LOCKED" if current_device_id else "OFFLINE"
    t_tgt = Table.grid(padding=(0,1))
    t_tgt.add_column(style="dim green", no_wrap=True)
    t_tgt.add_column(no_wrap=True, overflow="crop")
    t_tgt.add_row("STATUS", Text.from_markup(f"[{tgt_col}]{tgt_txt}[/]"))
    t_tgt.add_row("TARGET", Text.from_markup(f"[bright_green]{device_info_str[:18]}[/]"))
    t_tgt.add_row("ADB",    Text.from_markup("[bright_green]TCP:5037[/]"))
    t_tgt.add_row("SHELL",  Text.from_markup("[bold bright_green]ACTIVE[/]" if current_device_id else "[dim red]NONE[/]"))
    return Panel(t_tgt, title="[bold bright_green]/// TARGET LOCK[/]",
                 border_style="bright_green" if current_device_id else "dim red", box=box.SQUARE)


def build_anon_shield_panel():
    rows = [("IDENTITY","[bold bright_green]MASKED[/]"),("ADB-ENC","[bold bright_green]ACTIVE[/]"),
            ("FIREWALL","[bold bright_green]DEPLOYED[/]"),("TRACE-RT","[bold bright_red]ERASED[/]")]
    t = Table.grid(padding=(0,1))
    t.add_column(style="dim green", no_wrap=True); t.add_column(no_wrap=True)
    for k, v in rows: t.add_row(k, Text.from_markup(v))
    return Panel(t, title="[bold bright_green]/// ANON SHIELD[/]", border_style="dim green", box=box.SQUARE)


def build_payload_audit_panel():
    with _INTEL_LOCK: el = list(_EXEC_LOG)[-4:]
    t = Table.grid(padding=(0,0)); t.add_column(no_wrap=True, overflow="crop")
    for l in el: t.add_row(Text.from_markup(l))
    if not el: t.add_row(Text.from_markup("[dim green]Awaiting payload dispatch...[/]"))
    return Panel(t, title="[bold bright_green]/// PAYLOAD AUDIT[/]", border_style="dim green", box=box.SQUARE)


def build_live_logcat_panel():
    with _INTEL_LOCK: ll = list(_LOGCAT_BUFFER)[-7:]
    log_txt = Text(no_wrap=True, overflow="crop")
    if ll:
        for line in ll:
            if " E " in line or "FATAL" in line: log_txt.append(line+"\n", style="bold bright_red")
            elif " W " in line or "WARN" in line: log_txt.append(line+"\n", style="bold yellow")
            elif " I " in line: log_txt.append(line+"\n", style="dim bright_green")
            else: log_txt.append(line+"\n", style="dim green")
    else:
        log_txt.append("[Waiting for device logcat...]", style="dim green")
    return Panel(log_txt, title="[bold bright_green]/// LIVE LOGCAT[/]", border_style="dim green", box=box.SQUARE)


def build_target_processes_panel():
    with _INTEL_LOCK: pl = list(_PROCESS_BUFFER)[:8]
    t = Table.grid(padding=(0,0)); t.add_column(no_wrap=True, overflow="crop")
    if pl:
        for p in pl:
            parts = p.split()
            if len(parts) >= 3:
                try: c2 = "bold bright_red" if float(parts[2])>50 else ("bold yellow" if float(parts[2])>15 else "dim green")
                except: c2 = "dim green"
                t.add_row(Text.from_markup(f"[{c2}]{p[:50]}[/]"))
            else: t.add_row(Text.from_markup(f"[dim green]{p[:50]}[/]"))
    else: t.add_row(Text.from_markup("[dim green]No device connected...[/]"))
    return Panel(t, title="[bold yellow]/// TARGET PROCESSES[/]", border_style="yellow", box=box.SQUARE)


def build_network_intercept_panel():
    with _INTEL_LOCK: nl = list(_NETCONN_BUFFER)[:7]
    t = Table.grid(padding=(0,0)); t.add_column(no_wrap=True, overflow="crop")
    for n in nl:
        c = "bold bright_red" if ("ESTABLISHED" in n or "LISTEN" in n) else "dim green"
        t.add_row(Text.from_markup(f"[{c}]{n[:55]}[/]"))
    if not nl: t.add_row(Text.from_markup("[dim green]No active connections...[/]"))
    return Panel(t, title="[bold bright_cyan]/// NETWORK INTERCEPT[/]", border_style="cyan", box=box.SQUARE)


def build_cipher_engine_panel():
    t_val = time.time()
    ent = [72,81,88,95,88,81][int(t_val*0.5)%6]
    eb  = "\u2588"*int(ent/10) + "\u2591"*(10-int(ent/10))
    t = Table.grid(padding=(0,1)); t.add_column(style="dim green", no_wrap=True); t.add_column(no_wrap=True)
    t.add_row("CIPHER", Text.from_markup("[bold bright_cyan]AES-256-GCM[/]"))
    t.add_row("KEY",    Text.from_markup("[bold bright_green]RSA-4096-bit[/]"))
    t.add_row("HASH",   Text.from_markup("[bold bright_green]SHA-512[/]"))
    t.add_row("ENTROPY",Text.from_markup(f"[bold bright_cyan]{eb}[/] [dim green]{ent}%[/]"))
    return Panel(t, title="[bold bright_cyan]/// CIPHER ENGINE[/]", border_style="bright_cyan", box=box.SQUARE)


def build_telemetry_panel():
    cu = [random.randint(10,90) for _ in range(16)]
    t  = Table.grid(padding=(0,1)); t.add_column(no_wrap=True)
    t.add_row(Text.from_markup(f"[bold yellow]CPU[/] [dim white]{random.randint(40,95)}%[/]"))
    b  = ["[dim green] ","[green]\u2582","[green]\u2583","[bold green]\u2584","[bold bright_green]\u2585","[bold yellow]\u2586","[bold bright_red]\u2587","[bold bright_red]\u2588"]
    t.add_row(Text.from_markup("".join([b[int((v/100)*7)] for v in cu])))
    t.add_row(Text.from_markup(f"[bold cyan]RAM[/] [dim white]{random.uniform(5,7.8):.1f}GB/8.0GB[/]"))
    ru = random.randint(60,85)
    t.add_row(Text.from_markup("".join([b[int((max(0,min(100,random.randint(ru-10,ru+10)))/100)*7)] for _ in range(16)])))
    return Panel(t, title="[bold bright_green]/// CPU/RAM TELEMETRY[/]", border_style="dim green", box=box.SQUARE)


def build_threat_matrix_panel():
    t_val = time.time()
    tn  = min(9, int(t_val*0.7)%9+1) if current_device_id else 0
    tb  = "\u2588"*tn + "\u2591"*(9-tn)
    tl  = "CRITICAL" if tn>7 else ("HIGH" if tn>5 else ("MEDIUM" if tn>3 else "LOW"))
    tc  = "bold bright_red" if tn>7 else ("bold yellow" if tn>5 else "bold bright_green")
    t   = Table.grid(padding=(0,1)); t.add_column(style="dim green", no_wrap=True); t.add_column(no_wrap=True)
    t.add_row("LEVEL",   Text.from_markup(f"[{tc}]{tl}[/]"))
    t.add_row("MATRIX",  Text.from_markup(f"[{tc}]{tb}[/]"))
    t.add_row("VECTORS", Text.from_markup("[bold bright_green]7 ARMED[/]" if current_device_id else "[dim green]0 IDLE[/]"))
    t.add_row("FIREWALL",Text.from_markup("[bold bright_red]PENETRATED[/]" if current_device_id else "[dim green]STANDBY[/]"))
    return Panel(t, title="[bold bright_red]/// THREAT MATRIX[/]",
                 border_style="bright_red" if current_device_id else "dim red", box=box.SQUARE)


# =======================================================================
# GOD-TIER 3-COLUMN LAYOUT
# =======================================================================

def get_menu_layout():
    """VICTORY TERMINAL v4.02 -- GOD-TIER 3-column TUI layout."""
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=4),
        Layout(name="body"),
        Layout(name="footer", size=3)
    )

    now   = datetime.now()
    t_val = time.time()
    phase = int(t_val * 4) % 2
    blink = "bold bright_green" if phase == 0 else "green"

    # Scrolling ticker
    _TICKER = (
        "  >SCANNING_NETWORK_TOPOLOGY<  "
        ">BYPASSING_KERNEL_RESTRICTIONS<  "
        ">AES-256_ENCRYPTION_ACTIVE<  "
        ">EXFILTRATING_TARGET_DATA<  "
        ">NEURAL_GRID_SYNCHRONIZED<  "
        ">SATELLITE_UPLINK_CONFIRMED<  "
        ">PROXY_CHAIN_ESTABLISHED<  "
        ">CVE-2024-0001_ARMED<  "
        ">ROOT_SHELL_AWAITING_COMMAND<  "
    )
    toff     = int(t_val * 20) % len(_TICKER)
    ticker   = _TICKER[toff:] + _TICKER[:toff]

    up_sec   = int(t_val - _SESSION_START)
    uh, ur   = divmod(up_sec, 3600); um, us2 = divmod(ur, 60)
    sig      = [96,97,98,99,98,97][int(t_val*0.5)%6]
    enc_spin = ["AES-256-GCM","\u00b7AES\u00b7256\u00b7","RSA-4096\u00b7\u00b7","\u00b7\u00b7ARMED\u00b7"][int(t_val*1.5)%4]
    tgt_lbl  = f"[bold bright_green]{device_info_str[:20]}[/]" if current_device_id else "[dim yellow]NO_TARGET[/]"

    hdr_bord = "bright_green"
    if RED_ALERT_MODE:
        _RA = " /// RED ALERT // LETHAL PAYLOADS UNLOCKED // RED ALERT /// "
        roff = int(t_val*18) % len(_RA)
        sys_id = f"[bold bright_red]{_RA[roff:]+_RA[:roff]}[/]"
        hdr_bord = "bright_red"
    else:
        sys_id = "[bold bright_green][ VICTORY_TERMINAL_v4.02 // SYSTEM_INIT ][/]"

    # Header row 1: ticker
    # Header row 2: system identity + clock
    h2l = (f"{sys_id}  "
           f"[dim green]NODE: VICTORY_NODE  USER: root  SIGNAL: {sig}%[/]")
    h2r = (f"[bold bright_green]{now.strftime('%H:%M:%S')} UTC[/]  "
           f"[dim green]UPTIME: {uh:02d}h {um:02d}m {us2:02d}s[/]")
    h2 = Table.grid(expand=True)
    h2.add_column(); h2.add_column(justify="right")
    h2.add_row(Text.from_markup(h2l), Text.from_markup(h2r))

    # Header row 3: metadata bar
    h3l = (f"[dim green]ENC: [/][bold bright_cyan]{enc_spin}[/]  "
           f"[dim green]TARGET: [/]{tgt_lbl}  "
           f"[dim green]PAYLOADS: [/][bold bright_cyan]{len(ALL_FEATURES)}[/]")
    h3r = (f"[{blink}][ KERNEL_HOOK: ACTIVE ][/]  "
           f"[dim green]SESSION: [/][bold bright_green]ARMED[/]")
    h3 = Table.grid(expand=True)
    h3.add_column(); h3.add_column(justify="right")
    h3.add_row(Text.from_markup(h3l), Text.from_markup(h3r))

    hdr_outer = Table.grid(expand=True)
    hdr_outer.add_column()
    hdr_outer.add_row(Text.from_markup(f"[dim green]{ticker[:130]}[/]"))
    hdr_outer.add_row(h2)
    hdr_outer.add_row(h3)
    layout["header"].update(Panel(hdr_outer, border_style=hdr_bord, box=box.DOUBLE))

    # Footer
    global choice_buffer, FEATURE_FILTER
    input_str = choice_buffer
    _CMDS = ["shell","devices","exit","filter","clear","n","p","next","prev",
             "gps","wifi","sms","contacts","help","red","0101","arsenal","recal"]
    sug = ""
    if input_str:
        for c in _CMDS:
            if c.startswith(input_str.lower()) and c != input_str.lower():
                sug = c[len(input_str):]; break

    filt_st = (f"  [bold bright_cyan]FILTER:'{FEATURE_FILTER}'[/]" if FEATURE_FILTER
               else f"  [dim green]{len(ALL_FEATURES)} PAYLOADS ARMED[/]")
    hint = ("[dim green]n/p=PAGE  |  filter <term>  |  clear  |  "
            "0101=ARSENAL  |  recal  |  red=ALERT  |  help[/]")
    prompt = (f"[bold bright_green]root@VICTORY_NODE:~$ [white]{input_str}[/]"
              f"[{blink}]\u2588[/][dim white]{sug}[/][/]{filt_st}")
    ftr = Table.grid(expand=True)
    ftr.add_column()
    ftr.add_row(Text.from_markup(hint))
    ftr.add_row(Text.from_markup(prompt))
    layout["footer"].update(Panel(ftr, border_style=hdr_bord, box=box.DOUBLE))

    # Body: 3 columns
    layout["body"].split_row(
        Layout(name="col_left",   ratio=28),
        Layout(name="col_center", ratio=40),
        Layout(name="col_right",  ratio=32),
    )

    # LEFT: Neural Grid (top) + System Gauge (bottom)
    layout["col_left"].split_column(
        Layout(name="neural", ratio=55),
        Layout(name="gauges", ratio=45),
    )
    layout["col_left"]["neural"].update(build_neural_grid())
    layout["col_left"]["gauges"].update(build_system_gauge_panel())

    # CENTER: Globe (top) + CVE Scanner (bottom)
    layout["col_center"].split_column(
        Layout(name="globe",   ratio=50),
        Layout(name="scanner", ratio=50),
    )
    layout["col_center"]["globe"].update(build_globe_enriched())
    layout["col_center"]["scanner"].update(build_exploit_cve_panel())

    # RIGHT: Payload Repo (top) + Command Log (bottom)
    if UI_MODE == "DASHBOARD":
        layout["col_right"].split_column(
            Layout(name="payloads", ratio=55),
            Layout(name="cmdlog",   ratio=45),
        )
        layout["col_right"]["payloads"].update(build_payloads_panel())
        layout["col_right"]["cmdlog"].update(build_command_log_panel())
    else:
        layout["col_right"].split_column(
            Layout(name="exec_stat",  ratio=55),
            Layout(name="exec_audit", ratio=45),
        )
        layout["col_right"]["exec_stat"].update(build_execution_status_panel())
        layout["col_right"]["exec_audit"].update(build_execution_audit_panel())

    return layout
'''

with open('main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find boundaries (0-indexed)
# Replace from line 622 (idx 621) which has the comment block
# to line 1154 (idx 1153) which has 'return layout'
start_idx = None
end_idx   = None

for i, l in enumerate(lines):
    if i >= 620 and '# VICTORY TERMINAL v4.02' in l and '# =' in l and start_idx is None:
        start_idx = i
    if i >= 1040 and '    return layout' in l and end_idx is None:
        end_idx = i

assert start_idx is not None, "start not found"
assert end_idx   is not None, "end not found"

new_lines = lines[:start_idx] + [NEW_SECTION + '\n'] + lines[end_idx+1:]

with open('main.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"Patched: replaced lines {start_idx+1}-{end_idx+1}. New total: {len(new_lines)}")
