// Shared by both 3D views: the sky, the moving sun, the solar panels, and a
// few tricks that keep the picture smooth.
import * as THREE from "three";

const LATITUDE = 12.97 * Math.PI / 180;   // Bengaluru

// Where the sun is. The same formula as sun_direction in roof.py.
// tilt: the sun's height through the year, in degrees. hour: 6 to 18, sun time.
export function sunDirection(tilt, hour) {
  const t = tilt * Math.PI / 180, turn = (hour - 12) * 15 * Math.PI / 180;
  return new THREE.Vector3(
    -Math.cos(t) * Math.sin(turn),
    Math.sin(LATITUDE) * Math.sin(t) + Math.cos(LATITUDE) * Math.cos(t) * Math.cos(turn),
    -(Math.cos(LATITUDE) * Math.sin(t) - Math.sin(LATITUDE) * Math.cos(t) * Math.cos(turn)));
}

// Sky, sunlight and the controls that move the sun.
export function addSun(scene, { reach = 85, tilt = 23.45, hour = 9, panelTilt = 0.14, moved = () => {} }) {
  const light = new THREE.DirectionalLight(0xffffff, 3);
  light.castShadow = true;
  light.shadow.mapSize.setScalar(innerWidth < 700 ? 2048 : 4096);   // lighter on phones
  Object.assign(light.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 520 });
  light.shadow.bias = -0.0004;
  light.shadow.normalBias = 0.05;
  const fill = new THREE.HemisphereLight(0xcfe6ff, 0x8a7f6a, 0.9);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(600, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sun: { value: new THREE.Vector3() }, high: { value: new THREE.Color() }, low: { value: new THREE.Color() } },
    vertexShader: "varying vec3 d; void main() { d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `varying vec3 d; uniform vec3 sun, high, low;
      void main() {
        vec3 colour = mix(low, high, pow(clamp(d.y * 1.6, 0.0, 1.0), 0.6));
        float near = max(dot(normalize(d), sun), 0.0);
        colour += vec3(1.0, 0.82, 0.5) * (pow(near, 900.0) * 3.0 + pow(near, 12.0) * 0.22);
        gl_FragColor = vec4(colour, 1.0);
        #include <colorspace_fragment>
      }`,
  }));
  scene.add(light, light.target, fill, sky);

  const state = { tilt, hour };
  const noon = { high: new THREE.Color(0x4f95d1), low: new THREE.Color(0xdcecf5), light: new THREE.Color(0xfff6e6) };
  const dusk = { high: new THREE.Color(0x4a6c98), low: new THREE.Color(0xf3c08d), light: new THREE.Color(0xffb36b) };
  function place() {
    const to = sunDirection(state.tilt, state.hour), day = Math.min(Math.max(to.y, 0) * 2.2, 1);
    light.position.copy(to).setY(Math.max(to.y, 0.03)).normalize().multiplyScalar(260);
    light.color.lerpColors(dusk.light, noon.light, day);
    light.intensity = 0.4 + 2.8 * day;
    fill.intensity = 0.45 + 0.6 * day;
    const { sun, high, low } = sky.material.uniforms;
    sun.value.copy(to).normalize();
    high.value.lerpColors(dusk.high, noon.high, day);
    low.value.lerpColors(dusk.low, noon.low, day);
    if (scene.fog) scene.fog.color.copy(low.value);
    // How squarely the sun meets a panel that leans south: 1 is straight on.
    const facing = new THREE.Vector3(0, Math.cos(panelTilt), Math.sin(panelTilt));
    moved({ ...state, height: Math.asin(Math.max(to.y, 0)) * 180 / Math.PI, square: Math.max(facing.dot(to), 0) });
  }
  const set = change => { Object.assign(state, change); place(); };
  return { set, state, place };
}

// Connects the buttons and slider under the picture to the sun.
export function sunControls(sun, still) {
  const $ = id => document.getElementById(id);
  const clock = hour => `${((Math.floor(hour) + 11) % 12) + 1}:${hour % 1 ? "30" : "00"} ${hour < 12 ? "AM" : "PM"}`;
  let playing = false;
  const stop = () => { playing = false; $("play").textContent = "Play the day"; $("play").setAttribute("aria-pressed", false); };
  $("hour").oninput = () => { stop(); sun.set({ hour: Number($("hour").value) }); };
  $("season").onchange = () => sun.set({ tilt: Number($("season").value) });
  $("play").onclick = () => {
    if (playing) return stop();
    playing = true;
    $("play").textContent = "Pause";
    $("play").setAttribute("aria-pressed", true);
    if (sun.state.hour >= 18) sun.set({ hour: 6 });
  };
  return {
    show({ hour, height, square }) {
      $("hour").value = hour;
      const half = Math.round(hour * 2) / 2;
      $("hour").setAttribute("aria-valuetext", clock(half));
      $("sunnote").textContent = height < 1 ? `${clock(half)}: the sun is on the horizon`
        : `${clock(half)}: sun ${Math.round(height)}° up, panels catch ${Math.round(square * 100)}% of its direct light`;
    },
    tick(seconds) {
      if (!playing) return;
      const hour = sun.state.hour + seconds * (still ? 4 : 1.1);
      if (hour >= 18) stop();
      sun.set({ hour: Math.min(hour, 18) });
    },
  };
}

// The face of a modern black solar panel: half-cut cells with fine wires.
export function panelMaterials() {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 512;
  const pen = c.getContext("2d");
  pen.fillStyle = "#c3cbd1"; pen.fillRect(0, 0, 256, 512);
  pen.fillStyle = "#0b1626"; pen.fillRect(6, 6, 244, 500);
  for (let i = 0; i < 6; i++) for (let j = 0; j < 12; j++) {
    const x = 10 + i * 39.5, y = 10 + j * 41 + (j > 5 ? 4 : 0);
    const blue = pen.createLinearGradient(x, y, x + 37, y + 38);
    blue.addColorStop(0, "#16304f"); blue.addColorStop(1, "#0d2139");
    pen.fillStyle = blue; pen.fillRect(x, y, 37, 38);
    pen.fillStyle = "rgba(190, 205, 220, .28)";
    for (let k = 1; k < 5; k++) pen.fillRect(x + k * 7.4, y, 0.8, 38);
  }
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 8;
  const face = new THREE.MeshPhysicalMaterial({ map, roughness: 0.22, metalness: 0.15, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 0.9 });
  const frame = new THREE.MeshStandardMaterial({ color: 0x8d969c, roughness: 0.4, metalness: 0.8 });
  return [frame, frame, face, frame, frame, frame];
}

// Many panels drawn as one object. Each panel: { x, y, z, w, d, lean, turn }.
// show(true) sets them down one after another; show(false) lifts them away.
export function panelField(scene, panels, still) {
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.05, 1), panelMaterials(), panels.length);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  mesh.visible = false;
  scene.add(mesh);
  const at = new THREE.Object3D();
  at.rotation.order = "YXZ";
  const gap = Math.min(1.6 / panels.length, 0.03);   // seconds between two panels
  let goal = 0, time = 0, moving = false;
  function draw() {
    panels.forEach((p, i) => {
      const t = Math.min(Math.max((time - i * gap) / 0.55, 0), 1), eased = 1 - (1 - t) ** 3;
      at.position.set(p.x, p.y + (1 - eased) * 9, p.z);
      at.rotation.set(p.lean, p.turn || 0, 0);
      at.scale.set(p.w, 1, p.d).multiplyScalar(t ? Math.max(eased, 0.001) : 0.0001);
      at.updateMatrix();
      mesh.setMatrixAt(i, at.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  }
  const end = panels.length * gap + 0.55;
  return {
    show(on) {
      goal = on ? end : 0;
      if (still) time = goal;
      mesh.visible = true;
      moving = true;
    },
    tick(seconds) {
      if (!moving) return;
      time = goal > time ? Math.min(time + seconds, goal) : Math.max(time - seconds * 2.5, goal);
      draw();
      if (time === goal) { moving = false; mesh.visible = goal > 0; }
    },
  };
}

// Draw things that never move in big groups instead of one by one.
// `skip` holds the objects that do move.
export function batch(scene, skip) {
  scene.updateMatrixWorld(true);
  const groups = new Map(), cube = new THREE.BoxGeometry(1, 1, 1), size = new THREE.Matrix4();
  const visit = thing => {
    if (skip.has(thing)) return;
    [...thing.children].forEach(visit);
    if (!thing.isMesh || thing.isInstancedMesh || Array.isArray(thing.material)) return;
    const isBox = thing.geometry.type === "BoxGeometry", p = thing.geometry.parameters;
    if (!isBox && !["IcosahedronGeometry", "CylinderGeometry", "SphereGeometry"].includes(thing.geometry.type)) return;
    const key = thing.material.uuid + (isBox ? "box" : thing.geometry.type + JSON.stringify(p)) + thing.castShadow;
    if (!groups.has(key)) groups.set(key, { geometry: isBox ? cube : thing.geometry, material: thing.material, cast: thing.castShadow, places: [] });
    const place = thing.matrixWorld.clone();
    if (isBox) place.multiply(size.makeScale(p.width, p.height, p.depth));
    groups.get(key).places.push(place);
    thing.removeFromParent();
  };
  visit(scene);
  for (const { geometry, material, cast, places } of groups.values()) {
    const mesh = new THREE.InstancedMesh(geometry, material, places.length);
    places.forEach((place, i) => mesh.setMatrixAt(i, place));
    mesh.castShadow = cast;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    scene.add(mesh);
  }
}

// Draws only while the picture is on screen, and frees the graphics card's
// memory when the page goes away.
export function run(renderer, scene, camera, controls, step) {
  const clock = new THREE.Clock();
  let frame = 0;
  renderer.shadowMap.autoUpdate = false;
  const loop = () => {
    const seconds = Math.min(clock.getDelta(), 0.1);
    step(seconds);
    controls.update();
    renderer.shadowMap.needsUpdate = frame++ % 2 === 0;   // shadows every other frame is plenty
    renderer.render(scene, camera);
  };
  new IntersectionObserver(([seen]) => {
    clock.getDelta();
    renderer.setAnimationLoop(seen.isIntersecting ? loop : null);
  }).observe(renderer.domElement);
  // Arrow keys turn the model, for people who don't use a mouse.
  renderer.domElement.tabIndex = 0;
  renderer.domElement.addEventListener("keydown", event => {
    const turn = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, -0.08], ArrowDown: [0, 0.08] }[event.key];
    if (!turn) return;
    event.preventDefault();
    controls.autoRotate = false;
    const away = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    away.theta += turn[0];
    away.phi = Math.min(Math.max(away.phi + turn[1], 0.15), controls.maxPolarAngle);
    camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(away));
  });
  addEventListener("pagehide", () => {
    renderer.setAnimationLoop(null);
    scene.traverse(thing => {
      thing.geometry?.dispose();
      [thing.material].flat().forEach(m => { m?.map?.dispose(); m?.dispose(); });
    });
    renderer.dispose();
    renderer.forceContextLoss();
  });
  addEventListener("resize", () => {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });
  document.addEventListener("click", event => { if (event.target.closest("button")) parent.postMessage({ solar: "click" }, "*"); });
}
