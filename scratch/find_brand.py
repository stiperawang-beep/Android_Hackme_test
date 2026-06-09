src = open('main.py', encoding='utf-8').read()

# Find all occurrences of CECANG (case-insensitive)
import re
for m in re.finditer(r'CECANG[^\n]*', src):
    line_num = src[:m.start()].count('\n') + 1
    print(f"Line {line_num}: {m.group()}")
