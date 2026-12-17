// Used by the 3D view: the sky by day and night, the solar panels, and a few
// tricks that keep the picture smooth.
import * as THREE from "three";

const LATITUDE = 12.97 * Math.PI / 180;   // Bengaluru

// Where the sun is. The same formula as sun_direction in roof.py.
// tilt: the sun's height through the year, in degrees. hour: 0 to 24, sun time.
export function sunDirection(tilt, hour) {
  const t = tilt * Math.PI / 180, turn = (hour - 12) * 15 * Math.PI / 180;
  return new THREE.Vector3(
    -Math.cos(t) * Math.sin(turn),
    Math.sin(LATITUDE) * Math.sin(t) + Math.cos(LATITUDE) * Math.cos(t) * Math.cos(turn),
    -(Math.cos(LATITUDE) * Math.sin(t) - Math.sin(LATITUDE) * Math.cos(t) * Math.cos(turn)));
}

// Sky, sun, moon and stars. `changed` hears about every move: how high the sun is,
// how squarely it meets the panels, and how dark it is (night goes from 0 to 1).
export function addSky(scene, { reach = 150, tilt = 0, hour = 10, panelTilt = 0.17, changed = () => {} }) {
  const light = new THREE.DirectionalLight(0xffffff, 3);
  light.castShadow = true;
  light.shadow.mapSize.setScalar(innerWidth < 700 ? 2048 : 4096);   // lighter on phones
  Object.assign(light.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 620 });
  light.shadow.bias = -0.0004;
  light.shadow.normalBias = 0.06;
  const fill = new THREE.HemisphereLight(0xcfe6ff, 0x8a7f6a, 0.9);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(760, 32, 20), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sun: { value: new THREE.Vector3() }, moon: { value: new THREE.Vector3(-0.45, 0.62, 0.64).normalize() }, high: { value: new THREE.Color() }, low: { value: new THREE.Color() }, night: { value: 0 } },
    vertexShader: "varying vec3 d; void main() { d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `varying vec3 d; uniform vec3 sun, moon, high, low; uniform float night;
      void main() {
        vec3 to = normalize(d);
        vec3 colour = mix(low, high, pow(clamp(to.y * 1.6, 0.0, 1.0), 0.6));
        float near = max(dot(to, sun), 0.0);
        colour += vec3(1.0, 0.8, 0.48) * (pow(near, 900.0) * 3.0 + pow(near, 10.0) * 0.3) * (1.0 - night);
        colour += vec3(0.9, 0.93, 1.0) * (smoothstep(0.9993, 0.9996, dot(to, moon)) + pow(max(dot(to, moon), 0.0), 200.0) * 0.18) * night;
        gl_FragColor = vec4(colour, 1.0);
        #include <colorspace_fragment>
      }`,
  }));
  const spots = [];
  for (let i = 0; i < 700; i++) {
    const turn = i * 2.39996, up = 0.06 + 0.94 * ((i * 0.618) % 1), wide = Math.sqrt(1 - up * up);
    spots.push(Math.cos(turn) * wide * 740, up * 740, Math.sin(turn) * wide * 740);
  }
  const stars = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(spots, 3)),
    new THREE.PointsMaterial({ color: 0xffffff, size: 1.7, sizeAttenuation: false, transparent: true, opacity: 0, fog: false, depthWrite: false }));
  scene.add(light, light.target, fill, sky, stars);

  // The colours of the sky at four moments. In between, they are blended.
  const c = hex => new THREE.Color(hex);
  const LOOKS = {
    night: { high: c(0x070d1f), low: c(0x1a2745), light: c(0x8fade6), power: 0.42, fill: 0.13 },
    glow: { high: c(0x35507f), low: c(0xf0a36b), light: c(0xff9a52), power: 1.1, fill: 0.42 },
    low: { high: c(0x5f95c6), low: c(0xf5dcb8), light: c(0xffd9a3), power: 2.4, fill: 0.75 },
    noon: { high: c(0x4a90cf), low: c(0xdcecf5), light: c(0xfff7e8), power: 3.3, fill: 1.0 },
  };
  const state = { tilt, hour }, shiny = new Map();
  const smooth = (from, to, x) => { const t = Math.min(Math.max((x - from) / (to - from), 0), 1); return t * t * (3 - 2 * t); };
  function place() {
    const to = sunDirection(state.tilt, state.hour), height = Math.asin(to.y) * 180 / Math.PI;
    const night = 1 - smooth(-9, 1, height);
    const [a, b, mix] = height < 0 ? [LOOKS.night, LOOKS.glow, smooth(-12, 0, height)]
      : height < 14 ? [LOOKS.glow, LOOKS.low, smooth(0, 14, height)] : [LOOKS.low, LOOKS.noon, smooth(14, 45, height)];
    const { sun, moon, high, low } = sky.material.uniforms;
    sun.value.copy(to);
    high.value.lerpColors(a.high, b.high, mix);
    low.value.lerpColors(a.low, b.low, mix);
    sky.material.uniforms.night.value = night;
    stars.material.opacity = smooth(0.55, 1, night);
    // After sunset the light fades out, then comes back as moonlight.
    const moonlit = height < -5;
    light.position.copy(moonlit ? moon.value : to.clone().setY(Math.max(to.y, 0.05)).normalize()).multiplyScalar(300);
    light.color.lerpColors(a.light, b.light, mix);
    light.intensity = (a.power + (b.power - a.power) * mix) * (height < 0 ? Math.abs(smooth(-10, 0, height) * 2 - 1) : 1);
    if (moonlit) light.color.copy(LOOKS.night.light);
    fill.intensity = a.fill + (b.fill - a.fill) * mix;
    fill.color.lerpColors(c(0x6f86b8), c(0xcfe6ff), 1 - night);
    if (!shiny.size) scene.traverse(thing => [thing.material].flat().forEach(m => { if (m?.envMapIntensity !== undefined) shiny.set(m, m.envMapIntensity); }));
    for (const [material, full] of shiny) material.envMapIntensity = full * (0.1 + 0.9 * (1 - night));   // less glow from all around at night
    if (scene.fog) scene.fog.color.copy(low.value);
    const facing = new THREE.Vector3(0, Math.cos(panelTilt), Math.sin(panelTilt));
    changed({ ...state, height, night, square: height > 0 ? Math.max(facing.dot(to), 0) : 0 });
  }
  return { state, set(change) { Object.assign(state, change); place(); } };
}

// How far north (+) or south (-) of the equator the sun is on a date, in degrees.
// Cooper's formula: 23.45 x sin(360 x (284 + day of the year) / 365).
export function sunTilt(date) {
  const day = Math.round((Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(date.getFullYear(), 0, 0)) / 86400000);
  return 23.45 * Math.sin(2 * Math.PI * (284 + day) / 365);
}

// A drop-down calendar: today or any later date. Picking one moves the sun.
export function datePicker(sky) {
  const $ = id => document.getElementById(id);
  const now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const two = n => String(n).padStart(2, "0");
  const written = date => `${two(date.getDate())}/${two(date.getMonth() + 1)}/${date.getFullYear()}`;
  const names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  let chosen = today, shown = new Date(today.getFullYear(), today.getMonth(), 1);

  const open = on => {
    $("calendar").hidden = !on;
    $("date").setAttribute("aria-expanded", on);
  };
  const pick = date => {
    chosen = date;
    $("date").textContent = `📅 ${written(date)}`;
    $("date").setAttribute("aria-label", `Date: ${written(date)}. Change it`);
    sky.set({ tilt: sunTilt(date) });
  };
  const draw = () => {
    const year = shown.getFullYear(), month = shown.getMonth();
    const first = new Date(today.getFullYear(), today.getMonth(), 1);
    for (const choice of $("month").options) choice.disabled = year === first.getFullYear() && Number(choice.value) < first.getMonth();
    $("month").value = month;
    $("year").value = year;
    $("month-back").disabled = shown <= first;
    $("days").replaceChildren(...["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"].map(name => Object.assign(document.createElement("span"), { textContent: name })));
    const gap = (new Date(year, month, 1).getDay() + 6) % 7;   // the week starts on Monday
    for (let i = 0; i < gap; i++) $("days").append(document.createElement("span"));
    for (let day = 1; day <= new Date(year, month + 1, 0).getDate(); day++) {
      const date = new Date(year, month, day);
      const button = Object.assign(document.createElement("button"), { textContent: day, disabled: date < today });
      button.setAttribute("aria-label", written(date));
      button.setAttribute("aria-pressed", date.getTime() === chosen.getTime());
      button.onclick = () => { pick(date); open(false); $("date").focus(); };
      $("days").append(button);
    }
  };
  const go = (year, month) => {   // never to a month before this one
    const asked = new Date(year, month, 1), first = new Date(today.getFullYear(), today.getMonth(), 1);
    shown = asked < first ? first : asked;
    draw();
  };
  $("month").replaceChildren(...names.map((name, i) => new Option(name, i)));
  $("year").min = today.getFullYear();
  $("month").onchange = () => go(shown.getFullYear(), Number($("month").value));
  $("year").onchange = () => go(Math.max(today.getFullYear(), Math.min(Number($("year").value) || 0, 9999)), shown.getMonth());
  $("month-back").onclick = () => go(shown.getFullYear(), shown.getMonth() - 1);
  $("month-next").onclick = () => go(shown.getFullYear(), shown.getMonth() + 1);
  $("date").onclick = () => {
    if ($("calendar").hidden) { go(chosen.getFullYear(), chosen.getMonth()); }
    open($("calendar").hidden);
    if ($("calendar").hidden) return;
    // Sit just above the date button, without leaving the picture.
    const button = $("date").getBoundingClientRect(), box = $("calendar").getBoundingClientRect();
    $("calendar").style.left = `${Math.max(12, Math.min(button.left, innerWidth - box.width - 12))}px`;
    $("calendar").style.top = `${Math.max(12, button.top - box.height - 6)}px`;
  };
  addEventListener("keydown", event => { if (event.key === "Escape") open(false); });
  pick(today);
}

// Connects the slider and the play button to the sky.
export function skyControls(sky, still) {
  const $ = id => document.getElementById(id);
  const clock = hour => { const h = Math.floor(hour) % 24; return `${(h + 11) % 12 + 1}:${String(Math.floor(hour * 4) % 4 * 15).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`; };
  let playing = false;
  const play = on => {
    playing = on;
    $("play").textContent = on ? "Pause" : "Play day and night";
    $("play").setAttribute("aria-pressed", on);
  };
  $("hour").oninput = () => { play(false); sky.set({ hour: Number($("hour").value) }); };
  $("play").onclick = () => play(!playing);
  return {
    show({ hour, height, square }) {
      $("hour").value = hour;
      const name = height < -8 ? "Night" : height < 1 ? (hour < 12 ? "Dawn" : "Dusk") : height < 14 ? (hour < 12 ? "Sunrise" : "Sunset") : "Day";
      const note = height < 1 ? "the panels rest, and the grid or a battery takes over" : `sun ${Math.round(height)}° up, panels catch ${Math.round(square * 100)}% of its direct light`;
      $("hour").setAttribute("aria-valuetext", `${clock(hour)}, ${name}`);
      $("sunnote").textContent = `${clock(hour)}, ${name}: ${note}`;
    },
    tick(seconds) {
      if (playing) sky.set({ hour: (sky.state.hour + seconds * (still ? 3 : 1)) % 24 });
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
export function panelField(scene, panels, still, materials = panelMaterials()) {
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.05, 1), materials, panels.length);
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
