"""
gen_skull4.py - Proper image-to-ASCII skull matching the reference photo
Uses PIL to draw a detailed skull with proper 3D shading and lighting
"""
from PIL import Image, ImageDraw, ImageFilter
import os, math

# Canvas dimensions
W, H = 300, 380

img = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(img)

# ── 1. CRANIUM (large oval) ────────────────────────────────────────────
d.ellipse([15, 10, 285, 260], fill=200)

# ── 2. Shade cranium sides for 3D roundness ────────────────────────────
for i in range(30):
    alpha = int(60 * (1 - i/30))
    d.ellipse([15+i, 10+i, 285-i, 260-i], outline=200+i)

# ── 3. EYE SOCKETS (two large oval holes) ─────────────────────────────
# Left eye
d.ellipse([45, 85, 125, 160], fill=0)
# Right eye  
d.ellipse([155, 85, 245, 160], fill=0)

# ── 4. Add eye socket shadow (gradient around eyes) ───────────────────
for i in range(8):
    v = int(80 * i / 8)
    d.ellipse([45-i, 85-i, 125+i, 160+i], outline=v)
    d.ellipse([155-i, 85-i, 245+i, 160+i], outline=v)

# ── 5. NASAL CAVITY (triangle/diamond) ────────────────────────────────
nasal = [(130, 170), (170, 170), (165, 220), (135, 220)]
d.polygon(nasal, fill=0)

# ── 6. NASAL SHADOW ────────────────────────────────────────────────────
for i in range(5):
    n = [(130-i, 170-i), (170+i, 170-i), (165+i, 220+i), (135-i, 220+i)]
    d.polygon(n, outline=int(60 * i / 5))

# ── 7. CHEEKBONES (extra mass below eye sockets) ──────────────────────
d.ellipse([20, 155, 130, 250], fill=160)
d.ellipse([165, 155, 275, 250], fill=160)

# ── 8. UPPER JAW (rectangle with rounded bottom) ──────────────────────
d.rectangle([25, 230, 275, 310], fill=180)
d.ellipse([25, 270, 145, 340], fill=160)
d.ellipse([150, 270, 275, 340], fill=160)

# ── 9. CARVE TEETH GAPS ───────────────────────────────────────────────
tooth_gap = 8
tooth_w   = 25
x_start   = 35
for i in range(8):
    gx = x_start + i * (tooth_w + tooth_gap)
    d.rectangle([gx, 285, gx + tooth_gap - 1, 330], fill=0)

# ── 10. Taper jaw sides ───────────────────────────────────────────────
d.polygon([(0, 220), (25, 220), (15, 340), (0, 340)], fill=0)
d.polygon([(275, 220), (W, 220), (W, 340), (285, 340)], fill=0)

# ── 11. TOP SKULL LIGHTING (brighten top) ─────────────────────────────
for y in range(80):
    brightness_add = int(40 * (1 - y/80))
    for x in range(W):
        px = img.getpixel((x, y))
        if px > 0:
            img.putpixel((x, y), min(255, px + brightness_add))

# ── 12. Apply blur for smoother ASCII conversion ──────────────────────
img = img.filter(ImageFilter.GaussianBlur(radius=2))

# ── CHARACTER SET for density (dark → light) ─────────────────────────
# Matching the reference image style: spaces for dark, dense chars for bright
CHARS = " .`,-':;!+i1=tfj|rvu*z?0BbdpqXhak#M8WQ$@"

def px_to_char(v):
    return CHARS[int(v / 255 * (len(CHARS) - 1))]

# ── Convert to terminal size (24 wide × 22 tall) ──────────────────────
TW, TH = 24, 22
small = img.resize((TW, TH), Image.LANCZOS)

term_lines = []
for y in range(TH):
    row = ""
    for x in range(TW):
        v = small.getpixel((x, y))
        row += px_to_char(v)
    term_lines.append(row)

print("=== TERMINAL SKULL (24x22) ===")
print("+" + "-"*TW + "+")
for line in term_lines:
    print(f"|{line}|")
print("+" + "-"*TW + "+")

# ── Convert to HTML big size (52 wide × 48 tall) ─────────────────────
BW, BH = 52, 48
big = img.resize((BW, BH), Image.LANCZOS)

def char_color(v):
    if v < 15:   return ("#000000", "0")
    if v < 40:   return ("#001800", "1")
    if v < 70:   return ("#002800", "2")
    if v < 100:  return ("#004400", "3")
    if v < 130:  return ("#006600", "4")
    if v < 160:  return ("#009922", "5")
    if v < 190:  return ("#00cc33", "6")
    if v < 220:  return ("#00ee44", "7")
    return ("#aaffaa", "8")

html_big = ""
for y in range(BH):
    row = ""
    for x in range(BW):
        v = big.getpixel((x, y))
        ch = px_to_char(v)
        _, cls = char_color(v)
        c = ch.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        row += f'<span class="d{cls}">{c}</span>'
    html_big += row + "\n"

term_str = "\n".join(term_lines)

# ── Write HTML ────────────────────────────────────────────────────────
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
.bigbox{{border:1px solid #00ff41;padding:20px 24px;background:#000;position:relative;
  box-shadow:0 0 30px rgba(0,255,65,.2);}}
.bigbox::before{{content:'/// HACKER SKULL — IMAGE CONVERTED';position:absolute;
  top:-11px;left:14px;background:#000;padding:0 8px;color:#00ff41;font-size:10px;letter-spacing:2px;}}
pre{{font-family:'Share Tech Mono',monospace;line-height:1.22;white-space:pre;font-size:13px;}}
.d0{{color:#000000}}
.d1{{color:#001800}}
.d2{{color:#003300}}
.d3{{color:#005500}}
.d4{{color:#008822}}
.d5{{color:#00bb33;text-shadow:0 0 4px rgba(0,187,51,.5)}}
.d6{{color:#00dd44;text-shadow:0 0 6px rgba(0,221,68,.6)}}
.d7{{color:#00ff55;text-shadow:0 0 10px rgba(0,255,85,.7)}}
.d8{{color:#aaffaa;text-shadow:0 0 14px #aaffaa,0 0 28px rgba(0,255,65,.4)}}
.termbox{{border:1px solid #00993a;padding:14px 16px;background:#000;
  position:relative;width:260px;}}
.termbox::before{{content:'/// TERMINAL (24x22)';position:absolute;top:-11px;left:12px;
  background:#000;padding:0 8px;color:#00993a;font-size:10px;letter-spacing:2px;}}
.ts{{font-family:'Share Tech Mono',monospace;font-size:12px;line-height:1.22;
  white-space:pre;color:#00ff41;text-shadow:0 0 4px rgba(0,255,65,.5)}}
.br1{{color:#eeffee;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
.br2{{color:#00bbff;font-size:12px;display:block;font-family:'Share Tech Mono',monospace;text-shadow:0 0 6px #00bbff}}
.br3{{color:#005522;font-size:12px;display:block;font-family:'Share Tech Mono',monospace}}
@keyframes glow{{0%,100%{{filter:brightness(1)}}50%{{filter:brightness(1.2)}}}}
.bigbox pre{{animation:glow 4s ease-in-out infinite}}
hr{{border:none;border-top:1px solid #003300;margin:10px 0}}
.approve{{margin-top:14px;background:#001a00;color:#00ff41;border:1px solid #00ff41;
  padding:8px 20px;cursor:pointer;font-family:'Share Tech Mono',monospace;
  font-size:11px;letter-spacing:2px;display:block;width:100%;}}
.approve:hover{{background:#003300}}
#status{{margin-top:8px;color:#00ff41;font-size:11px;text-align:center}}
</style>
</head>
<body>
<h2>/// SKULL v6 — REFERENCE MATCH — Toolkit.io</h2>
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
