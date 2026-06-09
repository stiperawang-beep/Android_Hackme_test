import os
import time
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import adb_commands

app = Flask(__name__)
CORS(app)

# Global state
current_device_id = None
device_info_str = "No device selected"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    global current_device_id, device_info_str
    
    # Try to verify the device is still connected if we have one
    if current_device_id:
        success, result = adb_commands.get_devices()
        is_connected = False
        if success and result:
            for d in result:
                if d['id'] == current_device_id and d['state'] == 'device':
                    is_connected = True
                    break
        if not is_connected:
            current_device_id = None
            device_info_str = "No device selected"

    return jsonify({
        "current_device_id": current_device_id,
        "device_info_str": device_info_str,
        "connected": current_device_id is not None
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    # Simulated system stats for the dashboard feel, or real ADB telemetry
    t_val = time.time()
    import math
    cpu = int(22 + 6 * math.sin(t_val * 0.7))
    mem = int(45 + 8 * math.sin(t_val * 0.4))
    net = int(10 + 5 * math.sin(t_val * 1.1))
    
    battery = "N/A"
    if current_device_id:
        s, r = adb_commands.get_battery_level(current_device_id)
        if s: battery = r

    return jsonify({
        "cpu": cpu,
        "mem": mem,
        "net": net,
        "battery": battery,
        "latency": f"{12 + int(t_val*2)%5} ms"
    })

@app.route('/api/logs', methods=['GET'])
def get_logs():
    # Fetch real logcat logs if device is connected
    if current_device_id:
        s, r = adb_commands.get_logcat(lines=15, device_id=current_device_id)
        if s:
            return jsonify({"logs": r.split('\n')})
    return jsonify({"logs": ["[WAITING] Awaiting device connection..."]})

@app.route('/api/execute', methods=['POST'])
def execute_command():
    global current_device_id, device_info_str
    data = request.json
    cmd_id = data.get('cmd_id')
    args = data.get('args', {})
    
    if not cmd_id:
        return jsonify({"success": False, "message": "No command ID provided"})
        
    cmd_id = str(cmd_id)
    
    # 1. List Connected Devices
    if cmd_id == "1":
        success, result = adb_commands.get_devices()
        return jsonify({"success": success, "message": "Devices listed", "data": result if success else str(result)})
        
    # 2. Select Target Device
    elif cmd_id == "2":
        dev_id = args.get('device_id')
        if not dev_id:
            # If no device_id provided, just return the list so the UI can prompt
            success, result = adb_commands.get_devices()
            return jsonify({"success": success, "message": "Select device from list", "data": result, "needs_input": True, "input_type": "select_device"})
        else:
            current_device_id = dev_id
            s, info = adb_commands.get_device_info(current_device_id)
            if s:
                device_info_str = f"{current_device_id} - {info}"
            else:
                device_info_str = current_device_id
            return jsonify({"success": True, "message": f"Selected {device_info_str}"})

    # Device must be connected for below commands
    if not current_device_id and cmd_id not in ["1", "2"]:
        return jsonify({"success": False, "message": "No device selected. Please run command [02] first."})

    try:
        # Example command routing (implementing a subset for the demo, expanding later)
        if cmd_id == "3":
            s, r = adb_commands.reboot_device(current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "7":
            s, r = adb_commands.list_packages(current_device_id)
            return jsonify({"success": s, "message": f"Found {len(r) if s else 0} apps", "data": r})
        elif cmd_id == "11":
            filename = f"screenshot_{int(time.time())}.png"
            s, r = adb_commands.take_screenshot(local_path=filename, device_id=current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "15":
            s, r = adb_commands.get_battery_level(current_device_id)
            return jsonify({"success": s, "message": f"Battery Level: {r}"})
        elif cmd_id == "16":
            s, r = adb_commands.get_memory_info(current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "18":
            s, r = adb_commands.start_scrcpy(current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "19":
            s, r = adb_commands.get_logcat(lines=50, device_id=current_device_id)
            return jsonify({"success": s, "message": "System logs retrieved", "data": r})
        elif cmd_id == "20":
            s, r = adb_commands.get_top_processes(lines=15, device_id=current_device_id)
            return jsonify({"success": s, "message": "Top processes retrieved", "data": r})
        elif cmd_id == "38":
            s, r = adb_commands.stream_camera('front', current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "39":
            s, r = adb_commands.stream_camera('back', current_device_id)
            return jsonify({"success": s, "message": r})
        elif cmd_id == "40":
            s, r = adb_commands.stream_audio_bug(current_device_id)
            return jsonify({"success": s, "message": r})
            
        # Catch-all for unimplemented features in this snippet
        else:
            return jsonify({"success": False, "message": f"Command [{cmd_id}] execution triggered. Full ADB routing can be added here."})
            
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {str(e)}"})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
