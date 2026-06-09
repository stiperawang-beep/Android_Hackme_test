import os

filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\main.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

broken_spinner = """    with Progress(SpinnerColumn("matrix", style="bold bright_green"), TextColumn("[bold green]Compiling data stream..."), console=console, transient=True) as p:
                        t = p.add_task("run", total=100)
                        while not p.finished: p.update(t, advance=20); time.sleep(0.04)
                    console.print"""

content = content.replace(broken_spinner, "visual_spinner(); console.print")

visual_spinner_func = """def visual_spinner():
    import random
    with Progress(SpinnerColumn("matrix", style="bold bright_green"), TextColumn("[bold green]Compiling data stream..."), console=console, transient=True) as p:
        t = p.add_task("run", total=100)
        while not p.finished:
            p.update(t, advance=random.uniform(15, 30))
            time.sleep(0.04)

def visual_execute("""

content = content.replace("def visual_execute(", visual_spinner_func)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Indentation fixed!")
