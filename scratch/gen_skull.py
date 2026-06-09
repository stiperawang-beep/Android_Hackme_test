"""
gen_skull.py — Draws a skull using PIL, converts to ASCII art, outputs HTML + terminal version
"""
from PIL import Image, ImageDraw, ImageFilter
import math, os

W, H = 220, 260  # canvas size

img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(img)

# ── Cranium (big ellipse) ─────────────────────────────────────────
d.ellipse([20, 5, 200, 195], fill=255)

# ── Carve eye sockets ────────────────────────────────────────────
d.ellipse([35, 75, 90, 130], fill=0)   # left eye
d.ellipse([128, 75, 183, 130], fill=0) # right eye

# ── Carve nasal cavity (inverted triangle) ───────────────────────
nose = [(95, 130), (125, 130), (110, 160)]
d.polygon(nose, fill=0)

# ── Upper jaw ─────────────────────────────────────────────────────
d.rectangle([28, 180, 192, 220], fill=255)

# ── Carve teeth gaps ──────────────────────────────────────────────
tooth_w = 19
gap_w   = 6
x = 38
for i in range(8):
    # gap between teeth
    d.rectangle([x, 195, x + gap_w - 1, 220], fill=0)
    x += tooth_w

# ── Slight jaw taper ──────────────────────────────────────────────
d.polygon([(0, 185), (27, 185), (20, 230), (0, 230)], fill=0)
d.polygon([(193, 185), (W, 185), (W, 230), (200, 230)], fill=0)

# Soften
img = img.filter(ImageFilter.GaussianBlur(radius=1.5))

# ── ASCII density map (dark→light) ───────────────────────────────
CHARS = " .,:;+i!lI?/\\|()1{}[]rcvunxzjftLCJUYXZO0Qoahkbdpqwm*WMB8&%$#@"

def px_to_char(v):
    idx = int(v / 255 * (len(CHARS) - 1))
    return CHARS[idx]

# ── Resize to terminal dimensions (22 wide × 19 tall) ────────────
TW, TH = 22, 19
small = img.resize((TW, TH), Image.LANCZOS)

terminal_lines = []
for y in range(TH):
    row = ""
    for x in range(TW):
        v = small.getpixel((x, y))
        row += px_to_char(v)
    terminal_lines.append(row)

# ── Resize to HTML preview (44 wide × 38 tall) ───────────────────
HW, HH = 44, 38
big = img.resize((HW, HH), Image.LANCZOS)

html_lines = []
for y in range(HH):
    row_chars = []
    for x in range(HW):
        v = big.getpixel((x, y))
        row_chars.append((px_to_char(v), v))
    html_lines.append(row_chars)

# ── Build HTML ────────────────────────────────────────────────────
def brightness_class(v):
    if v < 30:   return "d0"
    if v < 70:   return "d1"
    if v < 110:  return "d2"
    if v < 150:  return "d3"
    if v < 190:  return "d4"
    if v < 220:  return "d5"
    return "d6"

spans = []
for row in html_lines:
    line_html = ""
    for ch, v in row:
        cls = brightness_class(v)
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        line_html += f'<span class="{cls}">{c}</span>'
    spans.append(line_html + "\n")

skull_html = "".join(spans)

# ── Terminal version string ───────────────────────────────────────
term_str = "\n".join(terminal_lines)
print("=== TERMINAL VERSION (22x19) ===")
for l in terminal_lines:
    print(repr(l))

# ── Write HTML file ───────────────────────────────────────────────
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
  font-family:'Share Tech Mono','Courier New',monospace;overflow-x:hidden;}}
body::after{{content:'';position:fixed;top:0;left:0;width:100%;height:100%;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,
  rgba(0,0,0,0.1) 2px,rgba(0,0,0,0.1) 4px);pointer-events:none;z-index:99;}}
h2{{color:#00ff41;font-size:11px;letter-spacing:4px;margin-bottom:20px;opacity:.6}}
.row{{display:flex;gap:60px;align-items:flex-start;padding:20px}}
.bigbox{{border:1px solid #00ff41;padding:24px 28px;background:#000;position:relative;
  box-shadow:0 0 30px rgba(0,255,65,.2),inset 0 0 40px rgba(0,255,65,.03);}}
.bigbox::before{{content:'/// HACKER SKULL — GENERATED FROM IMAGE';position:absolute;
  top:-11px;left:14px;background:#000;padding:0 8px;color:#00ff41;font-size:10px;letter-spacing:2px;}}
pre{{font-family:'Share Tech Mono',monospace;font-size:14px;line-height:1.25;white-space:pre;}}
.d0{{color:#000000}}
.d1{{color:#002200}}
.d2{{color:#004400}}
.d3{{color:#007700}}
.d4{{color:#00bb33;text-shadow:0 0 4px #00bb33}}
.d5{{color:#00ee44;text-shadow:0 0 8px #00ee44}}
.d6{{color:#aaffaa;text-shadow:0 0 12px #aaffaa}}
.termbox{{border:1px solid #00993a;padding:14px 16px;background:#000;
  position:relative;width:210px;box-shadow:0 0 15px rgba(0,153,58,.15);}}
.termbox::before{{content:'/// TERMINAL (22x19)';position:absolute;top:-11px;left:12px;
  background:#000;padding:0 8px;color:#00993a;font-size:10px;letter-spacing:2px;}}
.ts{{font-family:'Share Tech Mono',monospace;font-size:11.5px;line-height:1.25;
  white-space:pre;color:#00ff41;text-shadow:0 0 4px rgba(0,255,65,.5)}}
.br1{{color:#eeffee;font-size:11.5px;display:block;font-family:'Share Tech Mono',monospace}}
.br2{{color:#00bbff;font-size:11.5px;display:block;font-family:'Share Tech Mono',monospace;text-shadow:0 0 6px #00bbff}}
.br3{{color:#005522;font-size:11.5px;display:block;font-family:'Share Tech Mono',monospace}}
@keyframes glow{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.2)}}}}
.bigbox pre{{animation:glow 4s ease-in-out infinite}}
.approve{{margin-top:16px;background:#001a00;color:#00ff41;border:1px solid #00ff41;
  padding:8px 20px;cursor:pointer;font-family:'Share Tech Mono',monospace;
  font-size:11px;letter-spacing:2px;display:block;width:100%;}}
.approve:hover{{background:#003300}}
#status{{margin-top:8px;color:#00ff41;font-size:11px;text-align:center}}
hr{{border:none;border-top:1px solid #003300;margin:10px 0}}
</style>
</head>
<body>
<h2>/// SKULL DESIGN — AUTO-GENERATED FROM IMAGE — Toolkit.io</h2>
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
<button class="approve" onclick="document.getElementById('status').textContent='>> APPROVED! Bilang: apply skull to terminal'">&#10004; APPROVE — APPLY TO TERMINAL</button>
<div id="status"></div>
</div>
</div>
</body>
</html>"""

out = os.path.join(os.path.dirname(__file__), "skull_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n[OK] skull_preview.html written!")
print("[*] Open in browser to review")
