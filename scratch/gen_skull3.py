"""
gen_skull3.py - Skull using same .###. # style as WORLD_MAP in main.py
"""
import os

# Skull using EXACT same character style as WORLD_MAP
# '#' = bone/solid, '.' = edge, ' ' = empty (eye socket/nose/teeth gap)
# Each line padded to 22 chars

SKULL_LINES = [
    "      .######.        ",  # 0  cranium peak
    "    .##########.      ",  # 1  cranium
    "  .##############..   ",  # 2  cranium wide
    " .################..  ",  # 3  cranium full
    ".#################..  ",  # 4  cranium widest
    ".################..   ",  # 5  still wide
    " .##.      ..     ##. ",  # 6  EYE SOCKETS OPEN
    " .##.      ..     ##. ",  # 7  eyes open
    " .##.      ..     ##. ",  # 8  eyes open
    ".#################..  ",  # 9  below eyes
    " .######.    .####..  ",  # 10 nose top
    " .######.    .####..  ",  # 11 nose open
    ".#################..  ",  # 12 below nose
    ".#################..  ",  # 13 jaw
    " .###############..   ",  # 14 jaw narrowing
    "  .#############..    ",  # 15 chin
    "  .#.  .##.  .##.  .. ",  # 16 teeth top
    " .###..####..####..### ",  # 17 teeth
    "######################",   # 18 teeth solid
    "######################",   # 19 base
]

# Verify widths and pad/trim
SKULL_LINES = [line.ljust(22)[:22] for line in SKULL_LINES]

# Print terminal preview
print("=== TERMINAL SKULL PREVIEW ===")
print("+----------------------+")
for line in SKULL_LINES:
    print(f"|{line}|")
print("+----------------------+")
print(f"Width: {len(SKULL_LINES[0])} chars, Height: {len(SKULL_LINES)} lines")

# ── Build HTML ────────────────────────────────────────────────────
def char_class(ch, y, total_y):
    """Give each character a brightness class based on char + position"""
    if ch == ' ': return "d0"
    if ch == '.':
        # dots at top = dimmer (cranium edge), bottom = brighter (teeth edge)
        ratio = y / total_y
        return "d3" if ratio < 0.4 else "d4"
    if ch == '#':
        # hashes - brighter in middle of skull, dimmer at edges
        return "d6"
    return "d5"

html_rows = []
for y, line in enumerate(SKULL_LINES):
    row_html = ""
    for ch in line:
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        cls = char_class(ch, y, len(SKULL_LINES))
        row_html += f'<span class="{cls}">{c}</span>'
    html_rows.append(row_html)

skull_html_big = ""
BIG = 18  # px for big preview
for y, line in enumerate(SKULL_LINES):
    row = ""
    for ch in line:
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        cls = char_class(ch, y, len(SKULL_LINES))
        row += f'<span class="{cls}">{c}</span>'
    skull_html_big += row + "\n"

term_str = "\n".join(SKULL_LINES)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Skull Design — Toolkit.io</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#000;display:flex;flex-direction:column;align-items:center;
  justify-content:center;min-height:100vh;
  font-family:'Share Tech Mono','Courier New',monospace;}}
body::after{{content:'';position:fixed;top:0;left:0;width:100%;height:100%;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,
  rgba(0,0,0,0.08) 2px,rgba(0,0,0,0.08) 4px);pointer-events:none;z-index:99;}}
h2{{color:#00ff41;font-size:11px;letter-spacing:4px;margin-bottom:20px;opacity:.6}}
.row{{display:flex;gap:50px;align-items:flex-start;padding:20px}}
.bigbox{{border:1px solid #00ff41;padding:24px 28px;background:#000;position:relative;
  box-shadow:0 0 30px rgba(0,255,65,.2);}}
.bigbox::before{{content:'/// HACKER SKULL v5 — WORLD MAP STYLE';position:absolute;
  top:-11px;left:14px;background:#000;padding:0 8px;color:#00ff41;font-size:10px;letter-spacing:2px;}}
pre{{font-family:'Share Tech Mono',monospace;line-height:1.3;white-space:pre;}}
.d0{{color:#000}}
.d1{{color:#001a00}}
.d2{{color:#003300}}
.d3{{color:#007700;text-shadow:0 0 2px #007700}}
.d4{{color:#00bb33;text-shadow:0 0 5px #00bb33}}
.d5{{color:#00dd44;text-shadow:0 0 8px #00dd44}}
.d6{{color:#00ff55;text-shadow:0 0 10px #00ff55,0 0 20px rgba(0,255,65,.4)}}
.termbox{{border:1px solid #00993a;padding:14px 16px;background:#000;
  position:relative;width:240px;}}
.termbox::before{{content:'/// TERMINAL SIZE (22x20)';position:absolute;top:-11px;left:12px;
  background:#000;padding:0 8px;color:#00993a;font-size:10px;letter-spacing:2px;}}
.ts{{font-family:'Share Tech Mono',monospace;font-size:12px;line-height:1.3;
  white-space:pre;color:#00ff41;text-shadow:0 0 4px rgba(0,255,65,.5)}}
.br1{{color:#eeffee;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.br2{{color:#00bbff;font-size:12px;display:block;font-family:'Share Tech Mono',monospace;text-shadow:0 0 6px #00bbff}}
.br3{{color:#005522;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.bigbox pre{{font-size:{BIG}px;animation:glow 4s ease-in-out infinite}}
@keyframes glow{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.25)}}}}
hr{{border:none;border-top:1px solid #003300;margin:10px 0}}
.approve{{margin-top:14px;background:#001a00;color:#00ff41;border:1px solid #00ff41;
  padding:8px 20px;cursor:pointer;font-family:'Share Tech Mono',monospace;
  font-size:11px;letter-spacing:2px;display:block;width:100%;}}
.approve:hover{{background:#003300}}
#status{{margin-top:8px;color:#00ff41;font-size:11px;text-align:center}}
</style>
</head>
<body>
<h2>/// SKULL DESIGN v5 — WORLD MAP STYLE — Toolkit.io</h2>
<div class="row">
<div class="bigbox"><pre>{skull_html_big}</pre></div>
<div>
<div class="termbox">
<pre class="ts">{term_str}</pre>
<hr>
<span class="br1"> &gt;&gt; INTELIGENT &lt;&lt;</span>
<span class="br2">  ===[ .io ]===  </span>
<span class="br2"> &gt;&gt; Toolkit.io &lt;&lt;</span>
<span class="br3">    M.r victo.io  </span>
</div>
<button class="approve" onclick="document.getElementById('status').textContent='>> APPROVED! Bilang: apply skull'">&#10004; APPROVE — APPLY TO TERMINAL</button>
<div id="status"></div>
</div>
</div>
</body>
</html>"""

out = os.path.join(os.path.dirname(__file__), "skull_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("\n[OK] skull_preview.html updated!")
