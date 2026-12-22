import * as THREE from 'three';

export function createWolfCitadelWorld(container, { seed = 18 } = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x070d0a);
  scene.fog = new THREE.FogExp2(0x070d0a, 0.012);

  const camera = new THREE.PerspectiveCamera(
    55,
    container.clientWidth / Math.max(1, container.clientHeight),
    0.1,
    400
  );
  camera.position.set(0, 26, 48);

  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  container.replaceChildren(renderer.domElement);

  scene.add(new THREE.AmbientLight(0x6ee7b7, 0.55));
  const keyLight = new THREE.DirectionalLight(0xfef08a, 1.1);
  keyLight.position.set(30, 60, 25);
  scene.add(keyLight);

  const world = new THREE.Group();
  scene.add(world);

  const roadMat = new THREE.MeshStandardMaterial({ color: 0x161b18, roughness: 0.9 });
  const laneMat = new THREE.MeshBasicMaterial({ color: 0xeab308 });
  for (let i = -2; i <= 2; i++) {
    const offset = i * 24;
    const ns = new THREE.Mesh(new THREE.BoxGeometry(6, 0.1, 140), roadMat);
    ns.position.set(offset, 0, 0);
    const ew = new THREE.Mesh(new THREE.BoxGeometry(140, 0.1, 6), roadMat);
    ew.position.set(0, 0, offset);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.14, 140), laneMat);
    stripe.position.set(offset, 0.02, 0);
    world.add(ns, ew, stripe);
  }

  const bldgMat = new THREE.MeshStandardMaterial({ color: 0x1f3a2e, metalness: 0.2, roughness: 0.7 });
  const rng = (n) => Math.abs(Math.sin(n * 91.7 + seed * 13.3));
  for (let gx = -2; gx <= 2; gx++) {
    for (let gz = -2; gz <= 2; gz++) {
      if (gx === 0 && gz === 0) continue;
      const h = 8 + rng(gx * 17 + gz * 31) * 28;
      const bldg = new THREE.Mesh(new THREE.BoxGeometry(12, h, 12), bldgMat);
      bldg.position.set(gx * 24 + 12, h / 2, gz * 24 + 12);
      world.add(bldg);
    }
  }

  const bikeMat = new THREE.MeshStandardMaterial({ color: 0x10b981, metalness: 0.6, roughness: 0.3 });
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x09090b, roughness: 0.8 });
  const bikes = [];
  for (let i = 0; i < 4; i++) {
    const bike = new THREE.Group();
    const chassis = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.55, 2.2), bikeMat);
    chassis.position.y = 0.75;
    const frontWheel = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.25, 14), wheelMat);
    frontWheel.rotation.z = Math.PI / 2;
    frontWheel.position.set(0, 0.42, 0.85);
    const rearWheel = frontWheel.clone();
    rearWheel.position.z = -0.85;
    bike.add(chassis, frontWheel, rearWheel);
    bike.position.set(-24 + i * 24, 0, -50 + i * 18);
    world.add(bike);
    bikes.push({ mesh: bike, speed: 0.28 + i * 0.05 });
  }

  const gliderMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, emissive: 0x3f3f00, roughness: 0.4 });
  const gliders = [];
  for (let i = 0; i < 3; i++) {
    const wing = new THREE.Mesh(new THREE.ConeGeometry(3.2, 6.5, 3), gliderMat);
    wing.rotation.x = Math.PI / 2;
    wing.position.set(0, 22 + i * 6, 0);
    const pivot = new THREE.Group();
    pivot.add(wing);
    world.add(pivot);
    gliders.push({ pivot, radius: 22 + i * 9, speed: 0.004 + i * 0.0015, phase: i * 2.1 });
  }

  let rafId = 0;
  const tick = (t) => {
    rafId = requestAnimationFrame(tick);
    for (const b of bikes) {
      b.mesh.position.z += b.speed;
      if (b.mesh.position.z > 65) b.mesh.position.z = -65;
    }
    for (const g of gliders) {
      const a = t * g.speed + g.phase;
      g.pivot.position.set(Math.cos(a) * g.radius, g.pivot.position.y, Math.sin(a) * g.radius);
      g.pivot.rotation.y = -a;
    }
    renderer.render(scene, camera);
  };
  rafId = requestAnimationFrame(tick);

  return () => {
    cancelAnimationFrame(rafId);
    renderer.dispose();
  };
}

export function createNymphTelemetryHook(world,{intervalMs=2500}={}){const ring=new Set();let timer=null;const pulse=(label,burst=false)=>{ring.add({label,burst,ts:Date.now()});if(ring.size>32){const first=ring.values().next().value;ring.delete(first);}};const start=(fn)=>{stop();timer=setInterval(()=>fn(pulse),intervalMs);};const stop=()=>{if(timer){clearInterval(timer);timer=null;}};return{pulse,start,stop,recent:()=>Array.from(ring)};}
