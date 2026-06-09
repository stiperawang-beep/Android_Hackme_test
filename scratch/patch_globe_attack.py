"""
patch_globe_attack.py - Add attack/defense effects to globe (lightweight)
Pure time.time() based animation, zero extra threads or loops
"""
import shutil, ast, os

MAIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")
shutil.copy2(MAIN, MAIN + ".bak_globe")

with open(MAIN, encoding="utf-8") as f:
    src = f.read()

# ── Replace rendering section of build_globe ────────────────────────────────
OLD_RENDER = '''    txt = Text()
    for row_data in out:
        for ch in row_data:
            if ch == 'X': txt.append('X', style="blink bold bright_red")
            elif ch == 'O': txt.append(ch, style="bold bright_green")
            elif ch == '*': txt.append(ch, style="bold green")
            elif ch == '+': txt.append(ch, style="green")
            elif ch == '.': txt.append(ch, style="dim green")
            elif ch == '·': txt.append(ch, style="dim green")
            else: txt.append(ch, style="dim green")
        txt.append('\\n')

    panel = Panel(txt, title="/// SATELLITE UPLINK: REAL-TIME TRACKING", title_align="left",
                  border_style="dim green", box=box.SIMPLE)
    _globe_cache["panel"] = panel
    _globe_cache["t"]     = t_val'''

NEW_RENDER = '''    # ── ATTACK / DEFENSE OVERLAY (lightweight: no threads, pure t_val) ────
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
        (4,  GW-4, '\\\\'), (4,  GW-3, '>'),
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
        txt.append('\\n')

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
    _globe_cache["t"]     = t_val'''

if OLD_RENDER in src:
    src = src.replace(OLD_RENDER, NEW_RENDER, 1)
    print("[OK] Globe attack overlay patched!")
else:
    print("[ERROR] Could not find globe render section - checking...")
    # Try to find the txt = Text() section
    idx = src.find('    txt = Text()\n    for row_data in out:')
    print(f"  Found at index: {idx}")
    if idx == -1:
        print("[ERROR] Could not locate render section. Aborting.")
        import sys; sys.exit(1)

# Verify syntax
try:
    ast.parse(src)
    print("[OK] Syntax valid!")
except SyntaxError as e:
    print(f"[ERROR] Syntax: {e}")
    import sys; sys.exit(1)

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("[OK] Globe attack effect applied to main.py!")
print("[*] Run: python main.py")
