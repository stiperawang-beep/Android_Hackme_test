import os
import re

def update_geo_launch():
    filepath = r"c:\Users\wendr\Downloads\Antigravity\Device_Connect\AndroidManager\adb_commands.py"
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    new_func = '''def geo_launch_map(lat, lon, accuracy=100, label="TARGET", source="PhantomDroid GEO TRACE"):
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
  #statusbar span::before{{content:"\\u25B6";margin-right:6px;color:#ff0033;font-size:10px;}}
  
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
        return True, f"GEO TRACE Map opened in browser via local HTTP server!\\nURL: http://localhost:8000/geo_trace_map.html"
    except Exception as e:
        return False, f"Failed to generate map: {str(e)}"
'''

    pattern = re.compile(r'def geo_launch_map.*?return False, f"Failed to generate map: \{str\(e\)\}"', re.DOTALL)
    
    match = pattern.search(content)
    if match:
        new_content = content[:match.start()] + new_func + content[match.end():]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        print("Patched successfully!")
    else:
        print("Pattern not found!")

if __name__ == "__main__":
    update_geo_launch()
