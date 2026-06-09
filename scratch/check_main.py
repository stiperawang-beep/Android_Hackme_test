src = open('main.py', encoding='utf-8').read()
print('Total lines:', src.count('\n'))
print('Has _exec_cmd:', 'def _exec_cmd' in src)
print('Has run_arsenal_mode:', 'def run_arsenal_mode' in src)
print('Has _build_arsenal_layout:', 'def _build_arsenal_layout' in src)
print('Has 0101 intercept:', 'Arsenal Mode' in src)
print('Has _ARSENAL_CATEGORIES:', '_ARSENAL_CATEGORIES' in src)
import ast
try:
    ast.parse(src)
    print('Syntax: OK')
except SyntaxError as e:
    print('Syntax ERROR:', e)
