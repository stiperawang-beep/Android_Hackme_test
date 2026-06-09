"""
gen_skull2.py - Clean hand-crafted ASCII skull generator
"""
import os

# Hand-crafted skull - 22 chars wide, 18 lines
# Space = empty (eye socket / nose / teeth gap)
# Chars = skull bone material
SKULL_RAW = [
    "      .-------.      ",   # 0  crown
    "    /           \\   ",   # 1  cranium
    "   /  .       .  \\  ",   # 2  brow
    "  / .(  o   o  ). \\ ",   # 3  eyes
    " |  |  (   )   |  | ",   # 4  eyes inner
    " |  |   ---    |  | ",   # 5  eyes lower
    " |   \\.-----./   | ",   # 6  cheeks
    " |    |     |    | ",    # 7  nose bridge
    " |    | [^] |    | ",    # 8  nose
    " |    |_____|    | ",    # 9  nose bottom
    " |               | ",    # 10 upper jaw
    "  \\             /  ",   # 11 jaw
    "   \\___________/   ",   # 12 chin
    "   /| | | | | |\\   ",   # 13 teeth top
    "  / | | | | | | \\  ",   # 14 teeth mid
    " /__|_|_|_|_|_|__\\ ",   # 15 teeth bottom
]

# Output HTML
def brightness(line):
    """Return list of (char, level) tuples - level 0-6 based on position/char"""
    result = []
    for ch in line:
        if ch == ' ':
            result.append((ch, 0))
        elif ch in '.,-':
            result.append((ch, 2))
        elif ch in ';:':
            result.append((ch, 3))
        elif ch in '()[]':
            result.append((ch, 4))
        elif ch in '/\\|_':
            result.append((ch, 5))
        else:
            result.append((ch, 6))
    return result

html_rows = []
for line in SKULL_RAW:
    row_html = ""
    for ch, lvl in brightness(line):
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        row_html += f'<span class="d{lvl}">{c}</span>'
    html_rows.append(row_html)

skull_html = "\n".join(html_rows)

# Terminal version - just the raw lines
term_str = "\n".join(SKULL_RAW)
print("=== TERMINAL PREVIEW ===")
for l in SKULL_RAW:
    print(l)

# Write HTML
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
  rgba(0,0,0,0.1) 2px,rgba(0,0,0,0.1) 4px);pointer-events:none;z-index:99;}}
h2{{color:#00ff41;font-size:11px;letter-spacing:4px;margin-bottom:20px;opacity:.6}}
.row{{display:flex;gap:50px;align-items:flex-start;padding:20px}}
.bigbox{{border:1px solid #00ff41;padding:24px 28px;background:#000;position:relative;
  box-shadow:0 0 30px rgba(0,255,65,.2);}}
.bigbox::before{{content:'/// HACKER SKULL v4';position:absolute;top:-11px;left:14px;
  background:#000;padding:0 8px;color:#00ff41;font-size:10px;letter-spacing:2px;}}
pre{{font-family:'Share Tech Mono',monospace;line-height:1.3;white-space:pre;}}
.d0{{color:#000000}}
.d1{{color:#001500}}
.d2{{color:#004400}}
.d3{{color:#007700}}
.d4{{color:#00bb33;text-shadow:0 0 4px #00bb33}}
.d5{{color:#00ee44;text-shadow:0 0 8px #00ee44}}
.d6{{color:#aaffaa;text-shadow:0 0 14px #aaffaa}}
.termbox{{border:1px solid #00993a;padding:14px 16px;background:#000;
  position:relative;width:230px;}}
.termbox::before{{content:'/// TERMINAL SIZE';position:absolute;top:-11px;left:12px;
  background:#000;padding:0 8px;color:#00993a;font-size:10px;letter-spacing:2px;}}
.ts{{font-family:'Share Tech Mono',monospace;font-size:12px;line-height:1.3;
  white-space:pre;color:#00ff41;text-shadow:0 0 4px rgba(0,255,65,.5)}}
.br1{{color:#eeffee;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.br2{{color:#00bbff;font-size:12px;display:block;font-family:'Share Tech Mono',monospace;text-shadow:0 0 6px #00bbff}}
.br3{{color:#005522;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.bigbox pre{{font-size:16px;animation:glow 4s ease-in-out infinite}}
@keyframes glow{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.3)}}}}
hr{{border:none;border-top:1px solid #003300;margin:10px 0}}
.approve{{margin-top:14px;background:#001a00;color:#00ff41;border:1px solid #00ff41;
  padding:8px 20px;cursor:pointer;font-family:'Share Tech Mono',monospace;
  font-size:11px;letter-spacing:2px;display:block;width:100%;}}
#status{{margin-top:8px;color:#00ff41;font-size:11px;text-align:center}}
</style>
</head>
<body>
<h2>/// SKULL DESIGN v4 — Toolkit.io</h2>
<div class="row">
<div class="bigbox"><pre>{skull_html}</pre></div>
<div>
<div class="termbox">
<pre class="ts">{term_str}</pre>
<hr>
<span class="br1"> &gt;&gt; INTELIGENT &lt;&lt;</span>
<span class="br2">  ===[ .io ]===  </span>
<span class="br2"> &gt;&gt; Toolkit.io &lt;&lt;</span>
<span class="br3">    M.r victo.io  </span>
</div>
<button class="approve" onclick="document.getElementById('status').textContent='>> APPROVED!'">&#10004; APPROVE</button>
<div id="status"></div>
</div>
</div>
</body>
</html>"""

out = os.path.join(os.path.dirname(__file__), "skull_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("\n[OK] skull_preview.html updated!")
