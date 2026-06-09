"""
patch_arsenal.py - Adds feature 0101 (Full Arsenal View + Interactive Runner) to main.py
Run this script from the AndroidManager directory: python scratch/patch_arsenal.py
"""

import re, sys, os

MAIN_PY = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")

# ── New code to INSERT before def main_loop(): ────────────────────────────────
ARSENAL_CODE = '''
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
]

def _build_arsenal_layout():
    """Render the full 73-feature arsenal as a rich renderable."""
    now = datetime.now()
    phase = int(time.time() * 4) % 2
    blink = "bold bright_green" if phase == 0 else "bold green"
    dev_label = f"[bold bright_green]{device_info_str[:35]}[/]" if current_device_id else "[dim yellow]NO TARGET LOCKED[/]"

    header = Panel(
        f"[bold bright_green][ CECANG TERMINAL — FULL ARSENAL 0101 ][/]  "
        f"[dim green]73 PAYLOADS LOADED[/]  "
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
            "\\n[bold bright_green]⬡ ARSENAL OVERLORD[/] [bold white]>[/]"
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

        if cmd.lower() in ("n", "next"):
            CURRENT_PAGE = (CURRENT_PAGE + 1) % 4
            continue
        if cmd.lower() in ("p", "prev"):
            CURRENT_PAGE = (CURRENT_PAGE - 1) % 4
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

'''

# ── Replacement for the main_loop dispatch block ───────────────────────────────
# We wrap the entire existing elif chain into _exec_cmd() function
# and replace it in main_loop with a two-liner call.

OLD_MAIN_DISPATCH_START = '''        # ── Alias commands ──────────────────────────────────────────
        alias_map = {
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
        if choice.lower() in alias_map:
            choice = alias_map[choice.lower()]'''

NEW_MAIN_DISPATCH_START = '''        # ── Arsenal Mode (0101) ──────────────────────────────────────────
        if choice.strip() in ("0101", "arsenal", "fl"):
            run_arsenal_mode()
            _hide_cursor()
            continue

        # ── Alias commands ──────────────────────────────────────────
        alias_map = {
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
            "0101": "0101",
        }
        if choice.lower() in alias_map:
            choice = alias_map[choice.lower()]
        if choice == "0101":
            run_arsenal_mode()
            _hide_cursor()
            continue'''

# We also need to wrap the big dispatch block in _exec_cmd().
# Strategy: find the block from 'if choice == "help":' to the final 'else:' invalid block,
# wrap it in def _exec_cmd(choice):, and replace main_loop's usage with _exec_cmd(choice).

EXEC_CMD_WRAPPER_SEARCH = '        if choice == "help":'
EXEC_CMD_REPLACEMENT_IN_MAIN = '        _exec_cmd_result = _exec_cmd(choice)\n        if _exec_cmd_result is False:\n            break'

EXEC_CMD_END_SEARCH = '''        else:
            console.print("[bold red]Invalid option! Type 'help' to see all commands.[/bold red]")
            wait_for_enter()

if __name__ == "__main__":'''

EXEC_CMD_END_REPLACEMENT = '''

if __name__ == "__main__":'''

EXEC_CMD_FUNC_DEF = '''def _exec_cmd(choice):
    """Dispatch a single command choice. Returns False to exit, True otherwise."""
    global current_device_id, device_info_str, CURRENT_PAGE
'''

def patch():
    print(f"[*] Reading {MAIN_PY}")
    with open(MAIN_PY, "r", encoding="utf-8") as f:
        src = f.read()

    # ── Step 1: Insert arsenal code before def main_loop(): ────────────────
    TARGET_MAINLOOP = "def main_loop():\n    global current_device_id"
    if "run_arsenal_mode" in src:
        print("[!] Arsenal mode already patched, skipping Step 1")
    else:
        if TARGET_MAINLOOP not in src:
            print("[ERROR] Could not find 'def main_loop()' — aborting.")
            sys.exit(1)
        src = src.replace(TARGET_MAINLOOP, ARSENAL_CODE + "\n" + TARGET_MAINLOOP)
        print("[+] Inserted arsenal mode functions before main_loop()")

    # ── Step 2: Add arsenal intercept in main_loop ─────────────────────────
    if '"0101"' in src and "run_arsenal_mode" in src and "Arsenal Mode" in src:
        print("[!] Arsenal intercept already in main_loop, skipping Step 2")
    else:
        if OLD_MAIN_DISPATCH_START not in src:
            print("[ERROR] Could not find alias_map block in main_loop — aborting.")
            sys.exit(1)
        src = src.replace(OLD_MAIN_DISPATCH_START, NEW_MAIN_DISPATCH_START)
        print("[+] Added 0101 intercept to main_loop")

    # ── Step 3: Wrap elif dispatch into _exec_cmd() ────────────────────────
    # Find the help block inside main_loop and everything up to 'if __name__'
    # We need to:
    #  a) Find where the big dispatch starts (help block, 8 spaces indent)
    #  b) Find where it ends (before 'if __name__')
    #  c) De-indent by 8 and wrap in _exec_cmd

    if "_exec_cmd" in src and "def _exec_cmd" in src:
        print("[!] _exec_cmd already exists, skipping Step 3")
    else:
        # Find dispatch block boundaries
        help_marker = '        if choice == "help":\n'
        end_marker = '\nif __name__ == "__main__":'

        idx_start = src.find(help_marker)
        idx_end   = src.rfind(end_marker)

        if idx_start == -1 or idx_end == -1:
            print("[ERROR] Could not find dispatch block boundaries — skipping Step 3")
        else:
            dispatch_block = src[idx_start:idx_end]

            # De-indent 8 spaces
            lines = dispatch_block.split('\n')
            de_indented = []
            for line in lines:
                if line.startswith('        '):
                    de_indented.append(line[8:])
                else:
                    de_indented.append(line)

            # Fix the 'break' for choice=="99" → return False
            de_indented_str = '\n'.join(de_indented)
            # The break after choice=="99"
            de_indented_str = de_indented_str.replace(
                '    console.print("[bold bright_red]CONNECTION TERMINATED.[/bold bright_red]")\n    break',
                '    console.print("[bold bright_red]CONNECTION TERMINATED.[/bold bright_red]")\n    return False'
            )
            # Add return True at the very end
            de_indented_str = de_indented_str.rstrip() + '\n    return True\n'

            exec_cmd_func = EXEC_CMD_FUNC_DEF + "    # Resolve aliases\n    _ALIAS = {\n        \"shell\": \"6\", \"sh\": \"6\",\n        \"devices\": \"1\", \"ls\": \"1\",\n        \"exit\": \"99\", \"quit\": \"99\", \"q\": \"99\",\n        \"ss\": \"18\", \"mirror\": \"18\",\n        \"gps\": \"52\", \"map\": \"59\",\n        \"wifi\": \"51\", \"sms\": \"32\",\n        \"contacts\": \"33\", \"calls\": \"68\",\n        \"scan\": \"66\", \"net\": \"67\",\n        \"inspect\": \"64\", \"storage\": \"65\",\n        \"alarm\": \"70\", \"notify\": \"71\",\n        \"versions\": \"72\", \"certs\": \"73\",\n        \"help\": \"help\",\n    }\n    if choice.lower() in _ALIAS:\n        choice = _ALIAS[choice.lower()]\n\n" + de_indented_str

            # Replace the dispatch block in main_loop with a call to _exec_cmd
            main_loop_call = '        _r = _exec_cmd(choice)\n        if _r is False:\n            break\n'

            new_src = (
                src[:idx_start]
                + main_loop_call
                + src[idx_end:]
            )

            # Insert _exec_cmd before the arsenal code we added
            insert_marker = "# ══════════════════════════════════════════════════════════════════════════════\n# FEATURE 0101"
            if insert_marker not in new_src:
                # Insert before run_arsenal_mode or before main_loop
                insert_marker2 = "def run_arsenal_mode():"
                new_src = new_src.replace(insert_marker2, exec_cmd_func + "\n\ndef run_arsenal_mode():", 1)
            else:
                new_src = new_src.replace(insert_marker, exec_cmd_func + "\n\n" + insert_marker, 1)

            src = new_src
            print("[+] Extracted dispatch into _exec_cmd() and updated main_loop")

    # ── Step 4: Write output ───────────────────────────────────────────────
    backup = MAIN_PY + ".bak_arsenal"
    import shutil
    shutil.copy2(MAIN_PY, backup)
    print(f"[+] Backup saved: {backup}")

    with open(MAIN_PY, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"[✓] Patched main.py written successfully!")
    print("[*] Run 'python main.py' to start with the new 0101 Arsenal View")
    print("[*] In terminal type '0101', 'arsenal', or 'fl' to open Full Arsenal View")

if __name__ == "__main__":
    patch()
