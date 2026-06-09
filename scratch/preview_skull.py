"""
preview_skull.py - Preview skull design before applying to main.py
Run: python scratch/preview_skull.py
"""
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich import box

console = Console()

# ── SKULL DESIGN (22 chars wide, Windows CMD safe) ─────────────────────────
# Using only: . , ' " / \ | _ - ( ) [ ] ^ ~ * = o 0 : ; # @ < >
SKULL = """\
     ,_______,    
   .'  .---.  '.  
  /  .(  ^  ).  \\ 
 /  / (o) (o) \\ \\
|  |  .---.  |  | |
|  |_( /_\\ )_|  |
|  |  '---'  |  |
 \\ |         | /
  '-.         .-'
   | '-,---,-' |
   |   |   |   |
  _|___|___|___|_
 |___|_|_|_|___|_|
 |_______________|"""

# ── BRANDING TEXT ───────────────────────────────────────────────────────────
BRAND = """\
 >> INTELIGENT <<
  ===[ .io ]===
 >> Toolkit.io <<
    M.r victo.io"""

# ── Render preview ──────────────────────────────────────────────────────────
skull_text = Text()
for line in SKULL.split('\n'):
    skull_text.append(line + '\n', style="bold bright_green")

brand_text = Text()
lines = BRAND.split('\n')
styles = ["bold bright_white", "bold bright_cyan", "bold bright_cyan", "dim green"]
for line, style in zip(lines, styles):
    brand_text.append(line + '\n', style=style)

full = Text()
full.append_text(skull_text)
full.append('\n')
full.append_text(brand_text)

console.print()
console.print(Panel(
    Align.center(full),
    title="[bold bright_green]/// SKULL PREVIEW[/]",
    border_style="bright_green",
    box=box.SQUARE,
    width=30
))
console.print()
console.print("[dim]If it looks good, run: python scratch/apply_skull.py[/]")
