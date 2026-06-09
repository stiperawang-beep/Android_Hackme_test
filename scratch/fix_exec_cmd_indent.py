"""
fix_exec_cmd_indent.py - Fixes indentation inside _exec_cmd() and replaces 'continue' with 'return True'
"""
import os, re

MAIN_PY = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")

with open(MAIN_PY, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Find start and end of _exec_cmd body that needs re-indenting
# Body starts after the alias setup (first 'if choice.lower() in _ALIAS:' + 2 lines)
# We look for line with 'if choice == "help":' at column 0 (broken indent)
# End is at '_ARSENAL_CATEGORIES = ['

start_idx = None
end_idx = None

for i, line in enumerate(lines):
    stripped = line.rstrip('\r\n')
    # Find the broken block: 'if choice == "help":' at indent 0 (not inside func)
    if start_idx is None and stripped == 'if choice == "help":':
        start_idx = i
    # Find _ARSENAL_CATEGORIES which marks end of _exec_cmd territory
    if start_idx is not None and end_idx is None and stripped.startswith('_ARSENAL_CATEGORIES = ['):
        end_idx = i
        break

if start_idx is None or end_idx is None:
    # Check if already fixed (4-space indent)
    for i, line in enumerate(lines):
        if '    if choice == "help":' in line:
            print("[OK] _exec_cmd indentation already correct, no fix needed.")
            exit(0)
    print(f"[ERROR] Could not find block boundaries. start={start_idx}, end={end_idx}")
    exit(1)

print(f"[*] Fixing indentation from line {start_idx+1} to {end_idx} ...")

# Fix each line in the block:
# - Add 4 spaces prefix to each line
# - Replace bare 'continue' with 'return True' (these were loop continues, now should be function returns)
fixed_lines = list(lines)
for i in range(start_idx, end_idx):
    raw = lines[i].rstrip('\r\n')
    # Add 4-space indent
    new_line = '    ' + raw
    # Fix 'continue' that was inside the help if-block (standalone continue → return True)
    # Only replace lines that are exactly '    continue' (i.e. the old loop-continue)
    if new_line.rstrip() == '    continue':
        new_line = '    return True'
    # Also fix '        continue' (8-space = was 4-space originally)
    # Keep line ending
    ending = '\r\n' if '\r\n' in lines[i] else '\n'
    fixed_lines[i] = new_line + ending

# Write back
import shutil
shutil.copy2(MAIN_PY, MAIN_PY + ".bak_indent")
with open(MAIN_PY, "w", encoding="utf-8") as f:
    f.writelines(fixed_lines)

print(f"[+] Fixed {end_idx - start_idx} lines")
print("[*] Verifying syntax ...")
import ast
try:
    src = open(MAIN_PY, encoding="utf-8").read()
    ast.parse(src)
    print("[OK] Syntax valid!")
except SyntaxError as e:
    print(f"[ERROR] Syntax error after fix: {e}")
    print("[*] Restoring backup...")
    shutil.copy2(MAIN_PY + ".bak_indent", MAIN_PY)
    print("[*] Backup restored. Manual fix required.")
