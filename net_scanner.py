
import subprocess
import sys
import time

subnet = "10.168.36"
results = []

print("=" * 50)
print(f"  [ NETWORK SCANNER — 10.168.36.x ]")
print("=" * 50)
print(f"Scanning 10.168.36.1 to 10.168.36.254...")
print("This may take 2-3 minutes. Press Ctrl+C to stop.\n")

cmd_base = ["adb"]
device_id = "10.168.36.52:5555"
if device_id:
    cmd_base += ["-s", device_id]

found = []
for i in range(1, 255):
    ip = f"{subnet}.{i}"
    cmd = cmd_base + ["shell", "ping", "-c", "1", "-W", "1", ip]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if "1 received" in r.stdout or "1 packets received" in r.stdout:
        found.append(ip)
        print(f"  [ALIVE] {ip}", flush=True)
    else:
        print(f"  [    ] {ip}   \r", end="", flush=True)

print(f"\n\n=== SCAN COMPLETE ===")
print(f"Found {len(found)} active hosts:")
for h in found:
    print(f"  ► {h}")
input("\nPress Enter to exit...")
