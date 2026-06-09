import os

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix target profile info
content = content.replace('f"[{status_col}]ST: {status_txt}[/]\n[dim green]ID: {device_info_str[:15]}[/]"', 
                          'f"[{status_col}]ST: {status_txt}[/]\\\\n[dim green]ID: {device_info_str[:15]}[/]"')

# Fix daemon mask
content = content.replace('mask = f"[{m_col}]      .---.\n    /       \\\\\n   (  X   X  )\n    \\\\   --  /\n     `-----\'[/]"',
                          'mask = f"[{m_col}]      .---.\\\\n    /       \\\\\\\\\\\\n   (  X   X  )\\\\n    \\\\\\\\   --  /\\\\n     `-----\'[/]"')

# Fix trace footprint text
content = content.replace('f"\n[{m_col}]> Tracing footprint...[/]"',
                          'f"\\\\n[{m_col}]> Tracing footprint...[/]"')

# Fix log append
content = content.replace('log_text.append("\n")',
                          'log_text.append("\\\\n")')

# Fix payload header
content = content.replace('t_main.add_row(Text("\n\n"))',
                          't_main.add_row(Text("\\\\n\\\\n"))')

# Fix progress txt
content = content.replace('progress_txt = f"[bold bright_green]{spinner} INJECTING DEEP SYSTEM HOOKS...[/]\n\n"',
                          'progress_txt = f"[bold bright_green]{spinner} INJECTING DEEP SYSTEM HOOKS...[/]\\\\n\\\\n"')

# Fix footer
content = content.replace('f"{fkey_bar}\n{cmd_bar}"',
                          'f"{fkey_bar}\\\\n{cmd_bar}"')

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Newline fixes applied.")
