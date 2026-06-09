"""
gen_from_ref.py - Convert hacker_terminal_skull_interface.png to ASCII art
Crops just the skull area and converts to terminal-size ASCII
"""
from PIL import Image, ImageFilter, ImageEnhance
import os

BASE = os.path.dirname(os.path.dirname(__file__))
IMG_PATH = os.path.join(BASE, "hacker_terminal_skull_interface.png")

img = Image.open(IMG_PATH)
W, H = img.size
print(f"[*] Image size: {W}x{H}")

# ── Crop to skull area (based on image analysis) ─────────────────
# Skull is roughly centered, from about 25% to 65% down the image
# and 15% to 85% across
crop_left   = int(W * 0.15)
crop_right  = int(W * 0.88)
crop_top    = int(H * 0.24)
crop_bottom = int(H * 0.63)

skull_crop = img.crop((crop_left, crop_top, crop_right, crop_bottom))
print(f"[*] Skull crop: {skull_crop.size}")

# ── Convert to grayscale ──────────────────────────────────────────
gray = skull_crop.convert("L")

# Enhance contrast to make skull shape clearer
gray = ImageEnhance.Contrast(gray).enhance(2.5)
gray = ImageEnhance.Brightness(gray).enhance(1.2)

# ── Terminal size conversion (24 wide x 20 tall) ─────────────────
TW, TH = 24, 20
small = gray.resize((TW, TH), Image.LANCZOS)

# Character set from dark to light (sparse → dense)
# Matches the style visible in reference: mixed alphanumeric+symbols
CHARS = " .`,-:;!+i1=tfj|rvu*z?0BbdqXhak#M8W$@"

def to_char(v):
    return CHARS[int(v / 255 * (len(CHARS) - 1))]

term_lines = []
for y in range(TH):
    row = ""
    for x in range(TW):
        v = small.getpixel((x, y))
        row += to_char(v)
    term_lines.append(row)

print("\n=== TERMINAL SKULL (24x20) FROM REFERENCE IMAGE ===")
print("+" + "-"*TW + "+")
for line in term_lines:
    print(f"|{line}|")
print("+" + "-"*TW + "+")

# ── Big HTML size (52 wide x 44 tall) ────────────────────────────
BW, BH = 52, 44
big = gray.resize((BW, BH), Image.LANCZOS)

def char_class(v):
    if v < 20:  return "d0"
    if v < 50:  return "d1"
    if v < 85:  return "d2"
    if v < 115: return "d3"
    if v < 145: return "d4"
    if v < 175: return "d5"
    if v < 210: return "d6"
    if v < 235: return "d7"
    return "d8"

html_big = ""
for y in range(BH):
    row = ""
    for x in range(BW):
        v = big.getpixel((x, y))
        ch = to_char(v)
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        row += f'<span class="{char_class(v)}">{c}</span>'
    html_big += row + "\n"

term_str = "\n".join(term_lines)

# ── Write HTML ────────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Skull — Toolkit.io</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#000;display:flex;flex-direction:column;align-items:center;
  justify-content:center;min-height:100vh;font-family:'Share Tech Mono',monospace;}}
body::after{{content:'';position:fixed;top:0;left:0;width:100%;height:100%;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,0,0,.1) 2px,rgba(0,0,0,.1) 4px);
  pointer-events:none;z-index:99;}}
h2{{color:#00ff41;font-size:11px;letter-spacing:4px;margin-bottom:20px;opacity:.6}}
.row{{display:flex;gap:50px;align-items:flex-start;padding:20px}}
.bigbox{{border:1px solid #00ff41;padding:20px 24px;background:#000;position:relative;
  box-shadow:0 0 30px rgba(0,255,65,.2);}}
.bigbox::before{{content:'/// SKULL — FROM REFERENCE IMAGE';position:absolute;top:-11px;left:14px;
  background:#000;padding:0 8px;color:#00ff41;font-size:10px;letter-spacing:2px;}}
pre{{font-family:'Share Tech Mono',monospace;line-height:1.22;white-space:pre;font-size:13px;}}
.d0{{color:#000}}
.d1{{color:#001500}}
.d2{{color:#003300}}
.d3{{color:#005500}}
.d4{{color:#008822}}
.d5{{color:#00bb33;text-shadow:0 0 4px rgba(0,187,51,.5)}}
.d6{{color:#00dd44;text-shadow:0 0 6px rgba(0,221,68,.6)}}
.d7{{color:#00ff55;text-shadow:0 0 10px rgba(0,255,85,.7)}}
.d8{{color:#aaffaa;text-shadow:0 0 14px #aaffaa}}
.bigbox pre{{animation:glow 4s ease-in-out infinite}}
@keyframes glow{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.2)}}}}
.termbox{{border:1px solid #00993a;padding:14px 16px;background:#000;position:relative;width:260px;}}
.termbox::before{{content:'/// TERMINAL (24x20)';position:absolute;top:-11px;left:12px;
  background:#000;padding:0 8px;color:#00993a;font-size:10px;letter-spacing:2px;}}
.ts{{font-family:'Share Tech Mono',monospace;font-size:12px;line-height:1.22;
  white-space:pre;color:#00ff41;text-shadow:0 0 4px rgba(0,255,65,.5)}}
.br1{{color:#eeffee;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.br2{{color:#00bbff;font-size:12px;display:block;font-family:'Share Tech Mono',monospace;text-shadow:0 0 6px #00bbff}}
.br3{{color:#005522;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
hr{{border:none;border-top:1px solid #003300;margin:10px 0}}
.approve{{margin-top:14px;background:#001a00;color:#00ff41;border:1px solid #00ff41;
  padding:8px 20px;cursor:pointer;font-family:'Share Tech Mono',monospace;
  font-size:11px;letter-spacing:2px;display:block;width:100%;}}
.approve:hover{{background:#003300}}
#status{{margin-top:8px;color:#00ff41;font-size:11px;text-align:center}}
</style>
</head>
<body>
<h2>/// SKULL — CONVERTED FROM REFERENCE — Toolkit.io</h2>
<div class="row">
<div class="bigbox"><pre>{html_big}</pre></div>
<div>
<div class="termbox">
<pre class="ts">{term_str}</pre>
<hr>
<span class="br1"> &gt;&gt; INTELIGENT &lt;&lt;</span>
<span class="br2">  ===[ .io ]===  </span>
<span class="br2"> &gt;&gt; Toolkit.io &lt;&lt;</span>
<span class="br3">    M.r victo.io  </span>
</div>
<button class="approve" onclick="document.getElementById('status').textContent='>> APPROVED!'">
  &#10004; APPROVE — APPLY TO TERMINAL</button>
<div id="status"></div>
</div>
</div>
</body>
</html>"""

out = os.path.join(os.path.dirname(__file__), "skull_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("\n[OK] skull_preview.html updated from reference image!")
