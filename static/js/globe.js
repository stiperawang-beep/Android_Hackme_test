// Simple Three.js wireframe globe matching the aesthetic
document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('globeCanvas');
    if (!canvas) return;

    const renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
    
    // Get parent dimensions
    const container = canvas.parentElement;
    renderer.setSize(container.clientWidth, container.clientHeight);
    
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
    camera.position.z = 3;

    // Create a wireframe sphere
    const geometry = new THREE.SphereGeometry(1, 32, 16);
    const material = new THREE.MeshBasicMaterial({ 
        color: 0x00ff41, 
        wireframe: true,
        transparent: true,
        opacity: 0.3
    });
    const sphere = new THREE.Mesh(geometry, material);
    scene.add(sphere);

    // Add some random "nodes" on the surface
    const nodeGeometry = new THREE.SphereGeometry(0.03, 8, 8);
    const nodeMaterial = new THREE.MeshBasicMaterial({ color: 0x00ffff }); // cyan nodes
    const nodeMaterialRed = new THREE.MeshBasicMaterial({ color: 0xff003c }); // red nodes
    
    const nodes = new THREE.Group();
    for (let i = 0; i < 20; i++) {
        const phi = Math.acos(-1 + (2 * i) / 20);
        const theta = Math.sqrt(20 * Math.PI) * phi;
        
        const mesh = new THREE.Mesh(nodeGeometry, i % 5 === 0 ? nodeMaterialRed : nodeMaterial);
        mesh.position.setFromSphericalCoords(1.02, phi, theta); // Slightly above surface
        nodes.add(mesh);
    }
    sphere.add(nodes); // Attach nodes to sphere so they rotate together

    // Add connecting lines between some nodes to simulate network links
    const lineMaterial = new THREE.LineBasicMaterial({ color: 0x00ff41, transparent: true, opacity: 0.5 });
    for (let i = 0; i < nodes.children.length - 1; i++) {
        if (Math.random() > 0.4) {
            const points = [];
            points.push(nodes.children[i].position);
            points.push(nodes.children[Math.floor(Math.random() * nodes.children.length)].position);
            const lineGeometry = new THREE.BufferGeometry().setFromPoints(points);
            const line = new THREE.Line(lineGeometry, lineMaterial);
            sphere.add(line);
        }
    }

    // Tilt the globe slightly
    sphere.rotation.x = 0.45;

    // Animation loop
    const animate = function () {
        requestAnimationFrame(animate);
        sphere.rotation.y += 0.005; // Slow rotation
        renderer.render(scene, camera);
    };

    animate();

    // Handle resize
    window.addEventListener('resize', () => {
        if (!container) return;
        renderer.setSize(container.clientWidth, container.clientHeight);
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
    });
});
