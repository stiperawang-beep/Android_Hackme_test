import os
import re

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Inject visual_execute function before main_loop
visual_func = """
def visual_execute(success, result, title="EXECUTION PAYLOAD"):
    import random
    with Progress(
        SpinnerColumn("bouncingBar", style="bold bright_green"),
        TextColumn(f"[bold bright_green]Injecting {title} sequence..."),
        BarColumn(bar_width=40, complete_style="bright_green", finished_style="bold bright_green"),
        console=console, transient=True
    ) as progress:
        task = progress.add_task("run", total=100)
        while not progress.finished:
            progress.update(task, advance=random.uniform(15, 30))
            time.sleep(0.04)
            
    color = "bright_green" if success else "bold bright_red"
    border = "bold bright_green" if success else "bold red"
    status = "SUCCESS" if success else "FATAL ERROR"
    
    # Escape brackets in result so rich doesn't crash on raw output
    safe_result = str(result).replace("[", "\\[")
    panel = Panel(f"[{color}]{safe_result}[/]", title=f"/// {title} [{status}]", border_style=border, box=box.HEAVY)
    console.print(panel)

def main_loop():"""

content = content.replace("def main_loop():", visual_func)

# 2. Revert the Red theme to Green in the layout section
# We only want to replace colors in the layout definitions, not the whole file to avoid breaking logic.
# Let's extract the block from _LOG_POOL to visual_execute
part1, rest = content.split("_LOG_POOL = [", 1)
layout_block, part3 = rest.split("def visual_execute(", 1)

layout_block = layout_block.replace('"bright_red"', '"bright_green"')
layout_block = layout_block.replace('"red"', '"green"')
layout_block = layout_block.replace('"dim red"', '"dim green"')
layout_block = layout_block.replace('"bold bright_red"', '"bold bright_green"')
layout_block = layout_block.replace('"bold red"', '"bold green"')
# Change Overlord Daemon ASCII color
layout_block = layout_block.replace('m_col = ["bold bright_green", "green", "bold yellow"][blink]', 'm_col = ["bold bright_green", "green", "bold bright_cyan"][blink]')

content = part1 + "_LOG_POOL = [" + layout_block + "def visual_execute(" + part3

# 3. Patch the execution blocks inside main_loop to use visual_execute
# Most execution prints look like: console.print(f"[{'... ' if s else 'red'}]{r}[/]")
# Let's use regex to find them all and replace with visual_execute(s, r, "CYBER COMMAND")

# Pattern: console.print(f"[{'...' if s else 'red'}]{r}[/]")
# Note: the text inside the f-string can vary depending on previous patches.
pattern1 = r'console\.print\(f"\[\{\'.*?\' if s else \'(?:red|bright_red)\'\}\]\{r\}\[/\]"\)'
content = re.sub(pattern1, 'visual_execute(s, r, "CYBER COMMAND")', content)

# Pattern: console.print(f"[{'...' if s2 else 'red'}]{r2}[/]")
pattern2 = r'console\.print\(f"\[\{\'.*?\' if s2 else \'(?:red|bright_red)\'\}\]\{r2\}\[/\]"\)'
content = re.sub(pattern2, 'visual_execute(s2, r2, "UPLINK ESTABLISHMENT")', content)

# For Panels like: console.print(Panel(Text(r), title="System Logs (Logcat)", border_style="green"))
# Let's add a matrix spinner right BEFORE them!
# We can do this by regexing the Panel prints and prepending a mini spinner.
mini_spinner = """    with Progress(SpinnerColumn("matrix", style="bold bright_green"), TextColumn("[bold green]Compiling data stream..."), console=console, transient=True) as p:
                        t = p.add_task("run", total=100)
                        while not p.finished: p.update(t, advance=20); time.sleep(0.04)
                    console.print"""
content = content.replace("console.print(Panel(Text(r),", mini_spinner + "(Panel(Text(r),")


with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied successfully. Green hacker theme restored and Super Visual executions injected!")
