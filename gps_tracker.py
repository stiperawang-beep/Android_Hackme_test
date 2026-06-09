
import subprocess
import time
import re
import os
import json
from datetime import datetime

device_id = "D6M7YTY5R8TG8HMZ"
log_path = r"gps_log_1778042808.csv"
duration = 300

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
    """Method 1: Full dumpsys location — try multiple patterns."""
    out = run_adb(["shell", "dumpsys", "location"])
    patterns = [
        r"(?:Location|last known location)[^\n]*lat(?:itude)?[=: ]+(-?[\d.]+).*?lon(?:gitude)?[=: ]+(-?[\d.]+)",
        r"(-?\d{1,3}\.\d{4,})\s*,\s*(-?\d{1,3}\.\d{4,})",
        r"lat[=: ]+(-?[\d.]+)\D+lon(?:g)?[=: ]+(-?[\d.]+)",
        r"Latitude:\s*(-?[\d.]+).*?Longitude:\s*(-?[\d.]+)",
        r"latitude=(-?[\d.]+).*?longitude=(-?[\d.]+)",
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
            m = re.search(r"lat(?:itude)?[=: ]+(-?[\d.]+)", line, re.IGNORECASE)
            if m:
                try: lat = float(m.group(1))
                except: pass
        if lon is None:
            m = re.search(r"lon(?:g(?:itude)?)?[=: ]+(-?[\d.]+)", line, re.IGNORECASE)
            if m:
                try: lon = float(m.group(1))
                except: pass
        if lat and lon:
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon, "GPS (dumpsys scan)"
    return None, None, None

def method_gps_direct():
    """Method 2: Direct GPS status from location providers."""
    out = run_adb(["shell", "dumpsys", "location", "gps"])
    m = re.search(r"(-?\d{1,3}\.\d{5,}).*?(-?\d{1,3}\.\d{5,})", out, re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180:
                return la, lo, "GPS (direct provider)"
        except:
            pass
    return None, None, None

def method_telephony_cell():
    """Method 3: Cell tower location via telephony (works without GPS)."""
    out = run_adb(["shell", "dumpsys", "telephony.registry"])
    m = re.search(r"mCellLocation.*?lat(?:itude)?[=: ]+(-?[\d.]+).*?lon(?:gitude)?[=: ]+(-?[\d.]+)", out, re.IGNORECASE | re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180:
                return la, lo, "Cell Tower (telephony)"
        except:
            pass
    return None, None, None

def method_netstats():
    """Method 4: Network-based location from connectivity."""
    out = run_adb(["shell", "dumpsys", "connectivity"])
    m = re.search(r"(-?\d{1,3}\.\d{5,}).*?(-?\d{1,3}\.\d{5,})", out, re.DOTALL)
    if m:
        try:
            la, lo = float(m.group(1)), float(m.group(2))
            if -90 <= la <= 90 and -180 <= lo <= 180 and (abs(la) + abs(lo)) > 0.01:
                return la, lo, "Network (connectivity)"
        except:
            pass
    return None, None, None

def method_lastknown_all():
    """Method 5: Query every provider's last known location via adb shell."""
    for provider in ["gps", "network", "fused", "passive"]:
        out = run_adb(["shell", "content", "query",
                       "--uri", "content://com.google.android.gsf.gservices/prefix",
                       "--projection", "value"])
        # simpler: try reading last known from LocationManager
        out2 = run_adb(["shell", "dumpsys", "location", "|", "grep", "-A2", provider])
        m = re.search(r"(-?\d{1,3}\.\d{4,})[, ]+(-?\d{1,3}\.\d{4,})", out2)
        if m:
            try:
                la, lo = float(m.group(1)), float(m.group(2))
                if -90 <= la <= 90 and -180 <= lo <= 180:
                    return la, lo, f"LastKnown ({provider})"
            except:
                pass
    return None, None, None

def method_google_api():
    """Method 6: Pull lat/lon from Google Maps cached data in databases."""
    # Try Maps history sqlite (needs root or unlocked)
    for db_path in [
        "/data/data/com.google.android.apps.maps/databases/gmm_storage.db",
        "/data/data/com.google.android.gms/databases/locations.db",
    ]:
        out = run_adb(["shell", "su", "-c",
                       f"sqlite3 {db_path} 'select value from google_settings where name=\"last_known_location\"'"])
        m = re.search(r"(-?[\d.]+)[, ]+(-?[\d.]+)", out)
        if m:
            try:
                la, lo = float(m.group(1)), float(m.group(2))
                if -90 <= la <= 90 and -180 <= lo <= 180:
                    return la, lo, "Google Maps DB (root)"
            except:
                pass
    return None, None, None

def get_best_location():
    """Try all methods in priority order, return best result."""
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
    """Get extra context: network type, WiFi BSSID, cell ID."""
    ctx = {}
    wifi = run_adb(["shell", "dumpsys", "wifi", "|", "grep", "-E", "SSID|BSSID|freq|rssi"])
    m_ssid = re.search(r'SSID:\s*(.+)', wifi)
    m_bssid = re.search(r'BSSID:\s*(([0-9a-f]{2}:?){6})', wifi, re.IGNORECASE)
    m_rssi = re.search(r'rssi:\s*(-?\d+)', wifi)
    if m_ssid: ctx["WIFI_SSID"] = m_ssid.group(1).strip()[:30]
    if m_bssid: ctx["WIFI_BSSID"] = m_bssid.group(1).strip()
    if m_rssi: ctx["WIFI_RSSI"] = m_rssi.group(1) + " dBm"
    cell = run_adb(["shell", "dumpsys", "telephony.registry"])
    m_mcc = re.search(r"mMcc[=: ]+([\d]+)", cell)
    m_mnc = re.search(r"mMnc[=: ]+([\d]+)", cell)
    if m_mcc: ctx["CELL_MCC"] = m_mcc.group(1)
    if m_mnc: ctx["CELL_MNC"] = m_mnc.group(1)
    return ctx

print("=" * 60)
print("     [ GPS LOCATION TRACKER — MULTI-METHOD ENGINE ]     ")
print("=" * 60)
print(f"Log file : {log_path}")
print(f"Duration : {duration}s  |  6-Method Fallback Active")
print(f"Device   : {device_id or 'default'}")
print("=" * 60)
print()
print("[*] Methods: dumpsys → gps_direct → cell_tower →")
print("             net_stats → lastknown → google_db")
print()

start = time.time()
fix_count = 0

with open(log_path, 'w', encoding='utf-8') as f:
    f.write("TIMESTAMP,LATITUDE,LONGITUDE,SOURCE,WIFI_SSID,CELL_MCC,MAPS_LINK\n")
    
    while time.time() - start < duration:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lat, lon, src = get_best_location()
        
        if lat and lon:
            fix_count += 1
            ctx = get_location_context()
            maps = f"https://maps.google.com/?q={lat},{lon}"
            wifi_ssid = ctx.get("WIFI_SSID", "N/A")
            cell_mcc  = ctx.get("CELL_MCC", "N/A")
            rssi      = ctx.get("WIFI_RSSI", "")
            
            line = f"{now},{lat},{lon},{src},{wifi_ssid},{cell_mcc},{maps}"
            f.write(line + "\n")
            f.flush()
            
            # Auto-update Web Dashboard 2D Map & TUI 3D Globe
            map_data = {
                "lat": lat, "lon": lon, "acc": 50,
                "label": "LIVE TARGET TRACKING",
                "source": f"{src} | WiFi: {wifi_ssid}",
                "timestamp": now
            }
            try:
                with open("map_data.json", "w", encoding="utf-8") as f_map:
                    json.dump(map_data, f_map)
                
                # Auto-launch the beautiful web dashboard on the first fix!
                if fix_count == 1:
                    print(f"\n[!] 2D & 3D GEO ENGINE TRIGGERED! Auto-launching Web Dashboard...")
                    if os.name == 'nt':
                        os.system("start geo_trace_map.html")
                    else:
                        os.system("xdg-open geo_trace_map.html")
            except:
                pass
            
            print(f"[{now}] FIX #{fix_count}")
            print(f"  LAT = {lat:.6f}   LON = {lon:.6f}")
            print(f"  SRC : {src}")
            if wifi_ssid != "N/A": print(f"  WiFi: {wifi_ssid} ({rssi})")
            print(f"  MAP : {maps}")
            print()
        else:
            elapsed = int(time.time() - start)
            remain  = duration - elapsed
            print(f"[{now}] No fix yet — trying all 6 methods... ({remain}s remaining)")
            print(f"  [!] Tip: Enable Location in device Settings for faster fix.")
        
        time.sleep(5)

print()
print("=" * 60)
print(f"[+] Session complete. {fix_count} location fixes recorded.")
print(f"[+] Log saved: {log_path}")
print("=" * 60)
input("\nPress Enter to exit...")
