import os
import re

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add global variables at the top
global_vars = """
# Global state
current_device_id = None
device_info_str = "No device selected"
choice_buffer = ""

# Global coordinate targeting
GLOBE_TARGET_LAT = None
GLOBE_TARGET_LON = None
GLOBE_CURRENT_A = 0.0
GLOBE_CURRENT_B = 0.45
"""
content = content.replace("# Global state\ncurrent_device_id = None\ndevice_info_str = \"No device selected\"\nchoice_buffer = \"\"", global_vars)


# 2. Replace WORLD_MAP and build_globe
new_globe_system = """# ── WORLD MAP (For 3D Projection) ───────────────────────────────────────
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

    txt = Text()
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
    _globe_cache["t"]     = t_val
    return panel

def build_col3"""

# Using regex to replace everything from WORLD MAP up to build_col3
pattern = re.compile(r'# ── WORLD MAP \(For 3D Projection\).*?def build_col3', re.DOTALL)
content = pattern.sub(new_globe_system, content)

# 3. Intercept target lat/lon setting in main_loop() for Option 59
option_59_target = """
            try:
                lat = float(lat_str); lon = float(lon_str); acc = int(acc_str)
                global GLOBE_TARGET_LAT, GLOBE_TARGET_LON
                GLOBE_TARGET_LAT = lat
                GLOBE_TARGET_LON = lon
                s, r = adb_commands.geo_launch_map"""

content = content.replace("""
            try:
                lat = float(lat_str); lon = float(lon_str); acc = int(acc_str)
                s, r = adb_commands.geo_launch_map""", option_59_target)

# We can also add a command 'reset map' or just typing 'map reset'
# But for now setting lat/lon is enough.

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied: Real globe, coordinate tracking, blinking red target enabled.")
