"""
apply_skull.py - Apply the generated skull to main.py logo
"""
import os, shutil, ast

BASE = os.path.dirname(os.path.dirname(__file__))
MAIN = os.path.join(BASE, "main.py")

# The skull lines from gen_skull4.py output
SKULL_LINES = [
    "1+t;:,.,!+!+!;-` ;!-,!`",
    "t+1, .,!=ttjft+:.       ",
    "=i:..:i==tj|fjt1:.. .+`",
    "=:.,,iffj||r|vjj=,` .,  ",
    "i``,:=ff|v*urr|fj;.`    ",
    ";.,::=frvuu**zur=:--.   ",
    "-`:;!;jvzzzzz0zu=:+-`   ",
    "--;:+1?*zzzuu*v*|!;,` . ",
    "--i;rj;;1j?*z1,!t|1-:   ",
    ":,!f+    `j01    `fi-..",
    "! -f      t0,     !t .,.",
    "+`.t;    +r;f,    t+    ",
    "1-.ir+;:+f, !t:;:iv-    ",
    "t!`;*zj!rr  .vj=fzr;    ",
    "1+-.;,,;vv.!-zf: :-     ",
    "i!;; ,--t*r|**1,,,      ",
    "+;-!,-:;uv?u*vj`!!      ",
    "     ,=-+1tr|1!:t!      ",
    "     .fi!11fji!i=.      ",
    "      +j1?u*0ui;        ",
]

skull_body = "\n".join(SKULL_LINES)

# The new logo string (using raw-like content)
NEW_LOGO = (
    '    logo = """[bold bright_green]\n'
    + skull_body + "\n"
    + '[/]\n'
    + '[bold bright_white] >> INTELIGENT <<[/]\n'
    + '[bold bright_cyan]  ===[ .io ]===  [/]\n'
    + '[bold bright_cyan] >> Toolkit.io <<[/]\n'
    + '[dim green]    M.r victo.io[/]"""\n'
)

# Read main.py
with open(MAIN, encoding="utf-8") as f:
    src = f.read()

# Find the logo block — from 'logo = """' to closing '"""'
import re
pattern = r'    logo = """.*?"""'
m = re.search(pattern, src, re.DOTALL)
if not m:
    print("[ERROR] Could not find logo block in main.py")
    exit(1)

print(f"[*] Found logo block at chars {m.start()}-{m.end()}")
print(f"[*] Current logo ({m.end()-m.start()} chars) -> new logo ({len(NEW_LOGO)} chars)")

# Backup
shutil.copy2(MAIN, MAIN + ".bak_skull")
print(f"[*] Backup: {MAIN}.bak_skull")

# Replace
new_src = src[:m.start()] + NEW_LOGO.rstrip("\n") + src[m.end():]

# Verify syntax
try:
    ast.parse(new_src)
    print("[OK] Syntax valid!")
except SyntaxError as e:
    print(f"[ERROR] Syntax error: {e}")
    exit(1)

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(new_src)

print("[OK] main.py updated with new skull logo!")
print("[*] Run 'python main.py' to see the result")
