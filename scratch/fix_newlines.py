import os

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip_next = False
for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
        
    if "log_text.append('" in line and not "')" in line:
        new_lines.append("            log_text.append('\\n')\n")
        skip_next = True
        
    elif "f\"[{status_col}]STATUS: {status_txt}[/]" in line and not "]" in line:
        new_lines.append("        f\"[{status_col}]STATUS: {status_txt}[/]\\\\n\"\n")
        skip_next = True
        
    elif "f\"[dim green]DEVICE : {device_info_str[:30]}" in line and not "]" in line:
        new_lines.append("        f\"[dim green]DEVICE : {device_info_str[:30]}\\\\n\"\n")
        skip_next = True
        
    elif "f\"NETWORK: RAW TCP SOCKET" in line and not "\"" in line:
        new_lines.append("        f\"NETWORK: RAW TCP SOCKET\\\\n\"\n")
        skip_next = True
        
    elif "layout[\"footer\"].update(Panel(f\"{fkey_bar}" in line and not "cmd_bar" in line:
        new_lines.append("    layout[\"footer\"].update(Panel(f\"{fkey_bar}\\\\n{cmd_bar}\", border_style=\"dim green\", box=box.SQUARE))\n")
        skip_next = True
        
    else:
        new_lines.append(line)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Syntax errors fixed.")
