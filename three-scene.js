// three-scene.js

document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.getElementById("webgl-canvas");
    if (!canvas) return;

    // --- SCENE SETUP ---
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 0, 14);

    const renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    if (typeof ScrollTrigger !== "undefined") {
        ScrollTrigger.config({ ignoreMobileResize: true });
    }

    // --- MATERIALS ---
    const matDarkMetal = new THREE.MeshStandardMaterial({ 
        color: 0x111625, 
        metalness: 0.8, 
        roughness: 0.4 
    });
    
    const matTealGlow = new THREE.MeshStandardMaterial({ 
        color: 0x54ddb1, 
        emissive: 0x114433, 
        metalness: 0.2, 
        roughness: 0.1 
    });

    const matBlade = new THREE.MeshStandardMaterial({ 
        color: 0x0a1623, 
        metalness: 0.9, 
        roughness: 0.2 
    });

    const matPCB = new THREE.MeshStandardMaterial({
        color: 0x113322,
        emissive: 0x051a11,
        roughness: 0.8
    });

    // --- FAN CONSTRUCTION ---
    const fanAssembly = new THREE.Group();
    fanAssembly.position.x = 2.5; // Offset to the right slightly
    
    // 1. Airflow Grille (Front)
    const grilleGroup = new THREE.Group();
    const grilleRing = new THREE.Mesh(new THREE.TorusGeometry(3.1, 0.1, 16, 64), matDarkMetal);
    grilleGroup.add(grilleRing);
    for(let i=0; i<4; i++) {
        const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 6.2, 8), matDarkMetal);
        strut.rotation.z = (Math.PI / 4) * i;
        grilleGroup.add(strut);
    }
    grilleGroup.position.z = 1.0;

    // 2. High-Torque Impeller (Blades)
    const bladeAssembly = new THREE.Group();
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.4, 32), matTealGlow);
    hub.rotation.x = Math.PI / 2;
    bladeAssembly.add(hub);

    for(let i=0; i<5; i++) {
        const blade = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.2, 2.8, 16), matBlade);
        blade.scale.set(1, 1, 0.1); // Flatten it
        
        // Position blade relative to hub
        const angle = (Math.PI * 2 / 5) * i;
        blade.position.x = Math.cos(angle) * 1.8;
        blade.position.y = Math.sin(angle) * 1.8;
        blade.rotation.z = angle + Math.PI/2;
        blade.rotation.y = 0.4; // Pitch angle

        bladeAssembly.add(blade);
    }
    bladeAssembly.position.z = 0;

    // 3. Brushless Motor (Core)
    const motor = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 1.5, 32), matDarkMetal);
    motor.rotation.x = Math.PI / 2;
    motor.position.z = -1.2;

    // 4. Housing Pipe
    const housing = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.3, 2.5, 64, 1, true), matDarkMetal);
    housing.material.side = THREE.DoubleSide;
    housing.rotation.x = Math.PI / 2;
    housing.position.z = -0.5;

    // 5. ESP32 Board Base
    const esp32 = new THREE.Group();
    const pcb = new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.5, 0.1), matPCB);
    const mcu = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.2), matDarkMetal);
    mcu.position.z = 0.1;
    esp32.add(pcb, mcu);
    esp32.position.set(0, -4.5, -1.0);
    esp32.rotation.x = -Math.PI / 6;

    // Grouping
    fanAssembly.add(grilleGroup);
    fanAssembly.add(bladeAssembly);
    fanAssembly.add(motor);
    fanAssembly.add(housing);
    fanAssembly.add(esp32);

    // Initial slight rotation for aesthetics
    fanAssembly.rotation.x = 0.2;
    fanAssembly.rotation.y = -0.3;

    // Device-adaptive responsive sizing & camera framing
    function adjustSceneForDevice() {
        const width = window.innerWidth;
        const height = window.innerHeight;
        const aspect = width / height;

        camera.aspect = aspect;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        if (width < 768) {
            // Mobile devices (portrait/narrow)
            camera.position.set(0, 0, 22);
            fanAssembly.position.set(0, -0.6, 0);
            fanAssembly.scale.set(0.82, 0.82, 0.82);
        } else if (width < 1024) {
            // Tablet & small laptops
            camera.position.set(0, 0, 17);
            fanAssembly.position.set(1.0, 0, 0);
            fanAssembly.scale.set(0.9, 0.9, 0.9);
        } else {
            // Desktop & widescreen
            camera.position.set(0, 0, 14);
            fanAssembly.position.set(2.5, 0, 0);
            fanAssembly.scale.set(1, 1, 1);
        }
    }

    adjustSceneForDevice();
    window.addEventListener("resize", () => {
        adjustSceneForDevice();
        if (typeof ScrollTrigger !== "undefined") ScrollTrigger.refresh();
    });
    window.addEventListener("orientationchange", () => {
        setTimeout(() => {
            adjustSceneForDevice();
            if (typeof ScrollTrigger !== "undefined") ScrollTrigger.refresh();
        }, 200);
    });

    scene.add(fanAssembly);

    // --- LIGHTING ---
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.3);
    scene.add(ambientLight);

    const cyanLight = new THREE.PointLight(0x5fc7ff, 3.5, 30);
    cyanLight.position.set(5, 5, 5);
    scene.add(cyanLight);

    const tealLight = new THREE.PointLight(0x54ddb1, 2.0, 30);
    tealLight.position.set(-5, -5, 2);
    scene.add(tealLight);

    const rimLight = new THREE.DirectionalLight(0xffffff, 1.5);
    rimLight.position.set(0, 5, -10);
    scene.add(rimLight);

    // --- GSAP SCROLLTRIGGER ---
    gsap.registerPlugin(ScrollTrigger);

    const tl = gsap.timeline({
        scrollTrigger: {
            trigger: "#scrolly-hero",
            start: "top top",
            end: "bottom bottom",
            scrub: 1.5 // Smooth scrubbing
        }
    });

    // Fade out main title
    tl.to("#hero-title-overlay", { opacity: 0, scale: 0.9, duration: 1 }, 0);

    // Rotate entire fan system slowly towards camera
    tl.to(fanAssembly.rotation, { x: 0.1, y: -0.6, duration: 8 }, 0);
    tl.to(fanAssembly.position, { x: 0, duration: 8 }, 0); // Move to true center

    // EXPLODE VIEW ANIMATIONS
    tl.to(grilleGroup.position, { z: 4.5, duration: 6 }, 1);
    tl.to(bladeAssembly.position, { z: 2.0, duration: 6 }, 1);
    tl.to(motor.position, { z: -3.0, duration: 6 }, 1);
    tl.to(housing.position, { z: -5.0, duration: 6 }, 1);
    tl.to(esp32.position, { y: -3.5, z: 2, x: -2.5, duration: 6 }, 1);

    // Fade in HTML Labels (Glass cards)
    tl.to("#label-grille", { opacity: 1, y: 0, duration: 2 }, 3);
    tl.to("#label-blades", { opacity: 1, y: 0, duration: 2 }, 4);
    tl.to("#label-motor", { opacity: 1, y: 0, duration: 2 }, 5);
    tl.to("#label-esp32", { opacity: 1, y: 0, duration: 2 }, 6);
    tl.to("#label-housing", { opacity: 1, y: 0, duration: 2 }, 7);

    // Snap back together cleanly at the very end of scroll (Reintegration)
    tl.to(grilleGroup.position, { z: 1.0, duration: 3, ease: "power2.inOut" }, 8);
    tl.to(bladeAssembly.position, { z: 0, duration: 3, ease: "power2.inOut" }, 8);
    tl.to(motor.position, { z: -1.2, duration: 3, ease: "power2.inOut" }, 8);
    tl.to(housing.position, { z: -0.5, duration: 3, ease: "power2.inOut" }, 8);
    tl.to(esp32.position, { y: -4.5, z: -1.0, x: 0, duration: 3, ease: "power2.inOut" }, 8);
    
    // Fade out labels
    tl.to(".floating-label", { opacity: 0, duration: 1 }, 8);

    // --- RENDER LOOP & DATA BINDING ---
    let currentRotationSpeed = 0; // Starts strictly at 0
    window.aeronodeFanSpeed = 0; // Global export for script.js

    function animate() {
        requestAnimationFrame(animate);

        // Smooth speed interpolation
        currentRotationSpeed += (window.aeronodeFanSpeed - currentRotationSpeed) * 0.05;
        
        // Spin the impeller!
        bladeAssembly.rotation.z -= currentRotationSpeed; 
        
        renderer.render(scene, camera);
    }
    
    animate();
});
