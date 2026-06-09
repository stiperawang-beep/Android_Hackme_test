import os

path = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace colors
content = content.replace("[bold cyan]", "[bold bright_green]")
content = content.replace("[cyan]", "[bright_green]")

content = content.replace("[bold magenta]        > D R O I D", "[bold green]        > D R O I D")
content = content.replace("[bold bright_yellow]>>[/]", "[bold green]>>[/]")
content = content.replace("[bold bright_yellow]<<[/]", "[bold green]<<[/]")
content = content.replace('border_style="cyan"', 'border_style="bright_green"')

content = content.replace('style="bold bright_yellow"', 'style="bold bright_green"')
content = content.replace('style="bright_white"', 'style="green"')

content = content.replace('[bold bright_cyan]', '[bold bright_green]')
content = content.replace('border_style="bright_blue"', 'border_style="green"')
content = content.replace('[bold white]|[/]', '[bold green]|[/]')
content = content.replace('border_style="bold bright_magenta"', 'border_style="bold green"')

content = content.replace('style="bright_cyan"', 'style="bright_green"')
content = content.replace('[bright_cyan]', '[bright_green]')
content = content.replace('[bright_blue]', '[green]')
content = content.replace('[bright_magenta]', '[green]')
content = content.replace('[bold bright_magenta]', '[bold green]')

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done")
