document.addEventListener('DOMContentLoaded', () => {
    // Render features
    for (const [listId, features] of Object.entries(MODULES)) {
        const listEl = document.getElementById(listId);
        if (!listEl) continue;
        
        features.forEach(f => {
            const item = document.createElement('div');
            item.className = `cmd-item ${f.style}`;
            item.innerHTML = `<div class="cmd-num">[${f.id}]</div><div class="cmd-desc">${f.name}</div>`;
            item.onclick = () => handleCommandTrigger(f.id);
            listEl.appendChild(item);
        });
    }

    // Update Clock and Session Time
    const startTime = Date.now();
    setInterval(() => {
        const now = new Date();
        document.getElementById('clock').innerText = now.toISOString().split('T')[1].split('.')[0] + " UTC";
        
        const diff = Math.floor((Date.now() - startTime) / 1000);
        const h = Math.floor(diff / 3600);
        const m = Math.floor((diff % 3600) / 60);
        const s = diff % 60;
        document.getElementById('session-time').innerText = `${h}h ${m}m ${s}s`;
    }, 1000);

    // Fetch Stats & Status
    setInterval(() => {
        fetch('/api/stats').then(r => r.json()).then(data => {
            document.getElementById('bar-cpu').style.width = data.cpu + '%';
            document.getElementById('val-cpu').innerText = data.cpu + '%';
            document.getElementById('bar-mem').style.width = data.mem + '%';
            document.getElementById('val-mem').innerText = data.mem + '%';
            document.getElementById('bar-net').style.width = data.net + '%';
            document.getElementById('val-net').innerText = data.net + '%';
            document.getElementById('adb-latency').innerText = data.latency;
        }).catch(() => {});
    }, 2000);

    setInterval(() => {
        fetch('/api/status').then(r => r.json()).then(data => {
            if (data.connected) {
                document.getElementById('target-status').innerText = 'CONNECTED';
                document.getElementById('target-status').className = 'highlight';
                document.getElementById('target-device').innerText = data.device_info_str;
                document.getElementById('device-count').innerText = '1 / 1 ONLINE';
            } else {
                document.getElementById('target-status').innerText = 'OFFLINE';
                document.getElementById('target-status').className = 'red';
                document.getElementById('target-device').innerText = 'No device selected';
                document.getElementById('device-count').innerText = '0 / 1 ONLINE';
            }
        }).catch(() => {});
    }, 3000);

    // Fetch Logs
    setInterval(() => {
        fetch('/api/logs').then(r => r.json()).then(data => {
            const ls = document.getElementById('log-stream');
            if (data.logs && data.logs.length > 0) {
                ls.innerHTML = '';
                const timestamp = new Date().toISOString().split('T')[1].split('.')[0];
                data.logs.forEach(l => {
                    const div = document.createElement('div');
                    div.innerText = `${timestamp} ${l}`;
                    if (l.includes("Error") || l.includes("Fail")) div.className = 'red';
                    else if (l.includes("Success") || l.includes("OK")) div.className = 'highlight';
                    ls.appendChild(div);
                });
                ls.scrollTop = ls.scrollHeight;
            }
        }).catch(() => {});
    }, 4000);

    // Input handling
    const cmdInput = document.getElementById('cmd-input');
    cmdInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const val = cmdInput.value.trim();
            if (val) {
                // Check if it's an alias
                const aliases = {
                    "shell": "06", "devices": "01", "exit": "99",
                    "mirror": "18", "gps": "52", "wifi": "51"
                };
                const mapped = aliases[val.toLowerCase()] || val.padStart(2, '0');
                if (FEATURE_MAP[mapped]) {
                    handleCommandTrigger(mapped);
                } else {
                    addLog(`[SYSTEM] Command ${val} not recognized.`);
                }
                cmdInput.value = '';
            }
        }
    });

    // Keep focus on cmd input unless modal is open
    document.addEventListener('click', (e) => {
        if (!document.getElementById('inputModal').style.display) {
            cmdInput.focus();
        }
    });
});

let pendingCmdId = null;

function handleCommandTrigger(id) {
    const feature = FEATURE_MAP[id];
    if (!feature) return;

    if (feature.needs_input) {
        pendingCmdId = id;
        document.getElementById('modal-text').innerText = feature.needs_input;
        document.getElementById('modal-input').value = '';
        document.getElementById('inputModal').style.display = 'flex';
        document.getElementById('modal-input').focus();
    } else {
        executeCommand(id);
    }
}

document.getElementById('modal-cancel').onclick = () => {
    document.getElementById('inputModal').style.display = 'none';
    document.getElementById('cmd-input').focus();
    pendingCmdId = null;
};

document.getElementById('modal-submit').onclick = () => {
    const val = document.getElementById('modal-input').value.trim();
    if (val && pendingCmdId) {
        document.getElementById('inputModal').style.display = 'none';
        executeCommand(pendingCmdId, { input: val });
        pendingCmdId = null;
    }
};

function addLog(text) {
    const ls = document.getElementById('log-stream');
    const div = document.createElement('div');
    const timestamp = new Date().toISOString().split('T')[1].split('.')[0];
    div.innerText = `${timestamp} ${text}`;
    div.className = 'cyan';
    ls.appendChild(div);
    ls.scrollTop = ls.scrollHeight;
}

function executeCommand(id, args = {}) {
    addLog(`[EXEC] Triggering Module ${id}: ${FEATURE_MAP[id].name}`);
    
    fetch('/api/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cmd_id: id, args: args })
    })
    .then(r => r.json())
    .then(data => {
        if (data.needs_input && data.input_type === 'select_device') {
            // Specialized handling for device selection
            let devList = data.data.map((d, i) => `[${i+1}] ${d.id}`).join('\\n');
            pendingCmdId = id;
            document.getElementById('modal-text').innerText = `Select device ID from list:\\n${devList}\\n\\nEnter Device ID:`;
            document.getElementById('modal-input').value = '';
            document.getElementById('inputModal').style.display = 'flex';
            document.getElementById('modal-input').focus();
        } else {
            addLog(`[RESPONSE] ${data.message}`);
            if (data.data) {
                if (Array.isArray(data.data)) {
                    data.data.forEach(d => addLog(` -> ${d}`));
                } else {
                    addLog(` -> ${data.data}`);
                }
            }
        }
    })
    .catch(err => {
        addLog(`[ERROR] Execution failed: ${err}`);
    });
}
