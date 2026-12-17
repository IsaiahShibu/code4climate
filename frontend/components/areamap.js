// A small satellite map. Search for a place, click to mark corners; the corners
// are sent to Python. With data.viewOnly it only shows the given outlines.
const SIZE = 256;   // every map picture ("tile") is 256 pixels wide
const TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile";
const COLOURS = ["#FBBF24", "#34D399", "#60A5FA", "#F472B6"];
// Two free place searches: each knows places the other misses.
const SEARCH = "https://photon.komoot.io/api/";   // OpenStreetMap places
const ESRI = "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer";
const OSM = "https://api.openstreetmap.org/api/0.6/map.json";
const OVERPASS = "https://overpass-api.de/api/interpreter";
const views = new WeakMap();   // remembers each map between Streamlit reruns
const tagsOf = new WeakMap();  // what the map says about each outline

// Latitude and longitude to pixels on the whole-world map at this zoom, and back.
function toPixels(lat, lon, zoom) {
  const world = SIZE * 2 ** zoom, s = Math.sin(lat * Math.PI / 180);
  return [(lon + 180) / 360 * world, (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * world];
}
function toLatLon(x, y, zoom) {
  const world = SIZE * 2 ** zoom;
  return [Math.atan(Math.sinh(Math.PI * (1 - 2 * y / world))) * 180 / Math.PI, x / world * 360 - 180];
}

// Do the lines a-b and c-d cross each other?
function cross(a, b, c, d) {
  const side = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]));
  return side(a, b, c) * side(a, b, d) < 0 && side(c, d, a) * side(c, d, b) < 0;
}

// Latitude and longitude typed by hand, or inside a Google Maps link.
function readCoordinates(text) {
  // In a Google Maps link, "!3d..!4d.." is the pin itself; "@lat,lon" is only the screen's centre.
  const found = text.match(/!3d(-?\d{1,2}\.\d+)!4d(-?\d{1,3}\.\d+)/) || text.match(/(-?\d{1,2}\.\d+)\s*,\s*(-?\d{1,3}\.\d+)/);
  return found ? [Number(found[1]), Number(found[2])] : null;
}

async function openStreetMapPlaces(text) {
  const reply = await (await fetch(`${SEARCH}?q=${encodeURIComponent(text)}&limit=8&lat=12.97&lon=77.59`)).json();
  return reply.features.filter(f => f.properties.countrycode === "IN").map(f => {
    const p = f.properties, [lon, lat] = f.geometry.coordinates;
    const name = p.name || p.street || text;
    const rest = [p.street, p.district, p.city].filter(part => part && part !== name);
    return { name, detail: [...new Set(rest)].join(", "), lat, lon };
  });
}

// Esri's suggestions have no position yet: "key" is used to ask for it once picked.
async function esriPlaces(text) {
  const link = `${ESRI}/suggest?f=json&countryCode=IND&location=77.59,12.97&maxSuggestions=8&text=${encodeURIComponent(text)}`;
  const reply = await (await fetch(link)).json();
  return reply.suggestions.filter(s => !s.isCollection).map(s => {
    const [name, ...rest] = s.text.split(", ");
    return { name, detail: rest.filter(part => part !== "IND").join(", "), full: s.text, key: s.magicKey };
  });
}

async function esriPosition(option) {
  const link = `${ESRI}/findAddressCandidates?f=json&maxLocations=1&singleLine=${encodeURIComponent(option.full)}&magicKey=${encodeURIComponent(option.key)}`;
  const { x, y } = (await (await fetch(link)).json()).candidates[0].location;
  return { ...option, lat: y, lon: x };
}

// The closest match to a whole address. Unlike suggestions, it copes with house
// numbers and spelling mistakes, and falls back to the street or the area.
const KINDS = { PointAddress: "Address", StreetAddress: "Address", StreetName: "Street", Locality: "Area", Postal: "PIN code", POI: "Place" };
async function closestPlaces(text) {
  const link = `${ESRI}/findAddressCandidates?f=json&countryCode=IND&location=77.59,12.97&maxLocations=4&outFields=Addr_type&singleLine=${encodeURIComponent(text)}`;
  const reply = await (await fetch(link)).json();
  return reply.candidates.filter(c => KINDS[c.attributes.Addr_type]).map(c => {
    const [name, ...rest] = c.address.split(", "), kind = KINDS[c.attributes.Addr_type];
    return { name, detail: `${kind} · ${rest.join(", ")}`, rough: ["Street", "Area", "PIN code"].includes(kind),
             wide: ["Area", "PIN code"].includes(kind), lat: c.location.y, lon: c.location.x };
  });
}

// Words too common to tell one place from another.
const COMMON = ["bangalore", "bengaluru", "india", "karnataka", "road", "street", "cross", "main", "near",
                "apartment", "apartments", "society", "layout", "phase", "block", "flat", "building"];
// Do the telling words appear in the result? Three or more words may miss one.
// The first four letters are enough, so a wrong ending still counts.
function looksLike(typed, option) {
  const words = (typed.toLowerCase().match(/[a-z]{3,}/g) || []).filter(word => !COMMON.includes(word));
  const label = `${option.name} ${option.detail}`.toLowerCase();
  const found = words.filter(word => label.includes(word.slice(0, 4)));
  return found.length >= words.length - (words.length > 2 ? 1 : 0);
}

// Places matching what has been typed, from all the searches.
async function suggestions(text) {
  const replies = await Promise.allSettled([openStreetMapPlaces(text), esriPlaces(text), closestPlaces(text)]);
  if (replies.every(reply => reply.status === "rejected")) throw new Error("no search answered");
  const [first, second, closest] = replies.map(reply => reply.value || []);
  const mixed = first.flatMap((option, i) => [option, second[i]]).concat(second.slice(first.length)).filter(Boolean);
  // Something with a number or a comma is an address, so the closest match goes on top.
  const ordered = /[\d,]/.test(text) ? [...closest, ...mixed] : [...mixed.slice(0, 6), ...closest, ...mixed.slice(6)];
  const seen = new Set();
  return ordered.filter(option => looksLike(text, option)).filter(option => {
    const label = `${option.name}|${option.detail.split(",")[0]}`.toLowerCase();
    return seen.has(label) ? false : seen.add(label);
  }).slice(0, 8);
}

// Is the point [lat, lon] inside the outline?
function inside([y, x], corners) {
  let yes = false;
  corners.forEach(([ay, ax], i) => {
    const [by, bx] = corners[(i + 1) % corners.length];
    if ((ay > y) !== (by > y) && x < ax + (bx - ax) * (y - ay) / (by - ay)) yes = !yes;
  });
  return yes;
}

// A courtyard building is stored as several pieces. Join pieces end to end into rings.
function joinRings(pieces) {
  const rings = [], left = pieces.map(piece => [...piece]);
  while (left.length) {
    let ring = left.shift();
    while (ring[0] !== ring[ring.length - 1]) {
      const end = ring[ring.length - 1];
      const i = left.findIndex(piece => piece[0] === end || piece[piece.length - 1] === end);
      if (i < 0) break;
      const [piece] = left.splice(i, 1);
      ring = ring.concat((piece[0] === end ? piece : piece.reverse()).slice(1));
    }
    if (ring[0] === ring[ring.length - 1]) rings.push(ring.slice(0, -1));
  }
  return rings;
}

// Which way round a ring is drawn: +1 or -1.
const turn = ring => Math.sign(ring.reduce((sum, [y, x], i) => {
  const [y2, x2] = ring[(i + 1) % ring.length];
  return sum + x * y2 - x2 * y;
}, 0));

// Cut a courtyard out: walk round the outside, step in, go round the hole the
// opposite way, and step back. The area formula then subtracts the hole.
function cutHole(outer, hole) {
  const back = turn(hole) === turn(outer) ? [...hole].reverse() : [...hole];
  // Step in where the two walls are closest, so the joining line is short.
  let best = [Infinity, 0, 0];
  outer.forEach(([y, x], i) => back.forEach(([y2, x2], j) => {
    const gap = Math.hypot(y2 - y, x2 - x);
    if (gap < best[0]) best = [gap, i, j];
  }));
  const [, i, j] = best;
  const loop = [...back.slice(j), ...back.slice(0, j)];
  return [...outer.slice(0, i + 1), ...loop, loop[0], outer[i], ...outer.slice(i + 1)];
}

// Every mapped building outline within about 130 m of the spot.
async function buildingsNear(lat, lon) {
  const reach = 0.0012;
  try {
    const reply = await (await fetch(`${OSM}?bbox=${lon - reach},${lat - reach},${lon + reach},${lat + reach}`)).json();
    const nodes = new Map(reply.elements.filter(e => e.type === "node").map(e => [e.id, [e.lat, e.lon]]));
    const ways = new Map(reply.elements.filter(e => e.type === "way").map(e => [e.id, e]));
    const points = ring => ring.map(id => nodes.get(id));
    const found = [...ways.values()].filter(way => way.tags?.building).map(way => {
      const corners = points(way.nodes.slice(0, -1));
      tagsOf.set(corners, way.tags);
      return corners;
    });
    for (const relation of reply.elements.filter(e => e.type === "relation" && e.tags?.building)) {
      const rings = role => joinRings(relation.members
        .filter(m => m.role === role && ways.has(m.ref)).map(m => ways.get(m.ref).nodes)).map(points);
      for (const outer of rings("outer")) {
        const corners = rings("inner").filter(hole => inside(hole[0], outer)).reduce(cutHole, outer);
        tagsOf.set(corners, relation.tags);
        found.push(corners);
      }
    }
    return found;
  } catch {   // the backup server
    const query = `[out:json][timeout:10];way(around:80,${lat},${lon})[building];out geom;`;
    const reply = await (await fetch(`${OVERPASS}?data=${encodeURIComponent(query)}`)).json();
    return reply.elements.map(way => {
      const corners = way.geometry.slice(0, -1).map(point => [point.lat, point.lon]);
      tagsOf.set(corners, way.tags);
      return corners;
    });
  }
}

// Metres from a spot to the nearest wall of an outline.
function metresTo([lat, lon], corners) {
  const flat = ([a, b]) => [(b - lon) * 111320 * Math.cos(lat * Math.PI / 180), (a - lat) * 111320];
  return Math.min(...corners.map((corner, i) => {
    const [ax, ay] = flat(corner), [bx, by] = flat(corners[(i + 1) % corners.length]);
    const dx = bx - ax, dy = by - ay;
    const along = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1)));
    return Math.hypot(ax + along * dx, ay + along * dy);
  }));
}

// The building at a spot. Photo and map can be a few metres apart, so a spot
// just outside a wall (within "reach" metres) still counts.
function pickBuilding(spot, buildings, reach = 8) {
  const hit = buildings.find(corners => inside(spot, corners));
  if (hit) return hit;
  const close = buildings.filter(corners => metresTo(spot, corners) <= reach);
  return close.sort((a, b) => metresTo(spot, a) - metresTo(spot, b))[0];
}

// Does any wall of the outline cross another wall?
function crossesItself(points) {
  const n = points.length;
  return points.some((a, i) => points.some((c, j) => j > i && cross(a, points[(i + 1) % n], c, points[(j + 1) % n])));
}

export default function ({ data, parentElement, setStateValue }) {
  const canvas = parentElement.querySelector("canvas");
  const place = data.centre.join(",");
  let view = views.get(parentElement);
  if (!view) {
    view = { pictures: new Map() };
    views.set(parentElement, view);
  }
  if (view.place === undefined) {
    Object.assign(view, { place, lat: data.centre[0], lon: data.centre[1], zoom: data.zoom || 18,
                          shapes: [[]], done: false, auto: false, options: [], picked: 0 });
  }
  const $ = selector => parentElement.querySelector(selector);
  parentElement.querySelector(".wrap").classList.toggle("viewing", Boolean(data.viewOnly));
  parentElement.querySelector(".wrap").classList.toggle("searching", Boolean(data.searchOnly));
  const pen = canvas.getContext("2d");

  function corner() {   // world pixel at the top left of the canvas
    const [x, y] = toPixels(view.lat, view.lon, view.zoom);
    return [x - canvas.clientWidth / 2, y - canvas.clientHeight / 2];
  }
  function picture(column, row) {
    const link = `${TILES}/${view.zoom}/${row}/${column}`;
    if (!view.pictures.has(link)) {
      const image = new Image();
      image.onload = draw;
      image.src = link;
      view.pictures.set(link, image);
    }
    return view.pictures.get(link);
  }
  function draw() {
    const width = canvas.clientWidth, height = canvas.clientHeight, ratio = window.devicePixelRatio || 1;
    if (!width) return;   // search-only: there is no map to draw
    if (canvas.width !== Math.round(width * ratio)) {
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
    }
    pen.setTransform(ratio, 0, 0, ratio, 0, 0);
    pen.fillStyle = "#3b4a3f";
    pen.fillRect(0, 0, width, height);
    const [left, top] = corner();
    for (let column = Math.floor(left / SIZE); column * SIZE < left + width; column++)
      for (let row = Math.floor(top / SIZE); row * SIZE < top + height; row++) {
        const image = picture(column, row);
        if (image.complete && image.naturalWidth) pen.drawImage(image, column * SIZE - left, row * SIZE - top);
      }
    if (view.pin) {   // the place that was searched for
      const [x, y] = toPixels(...view.pin, view.zoom), px = x - left, py = y - top;
      pen.fillStyle = "#DC2626"; pen.strokeStyle = "#fff"; pen.lineWidth = 2;
      pen.beginPath(); pen.moveTo(px, py); pen.lineTo(px - 8, py - 16); pen.arc(px, py - 20, 9, Math.PI * 0.85, Math.PI * 0.15); pen.closePath();
      pen.fill(); pen.stroke();
    }
    const shown = data.viewOnly ? (view.hideOutlines ? [] : data.outlines) : view.shapes;
    shown.forEach((shape, i) => {
      const points = shape.map(([lat, lon]) => { const [x, y] = toPixels(lat, lon, view.zoom); return [x - left, y - top]; });
      pen.strokeStyle = pen.fillStyle = COLOURS[data.viewOnly ? 0 : i % COLOURS.length];
      pen.lineWidth = 3;
      pen.beginPath();
      points.forEach(([x, y], n) => n ? pen.lineTo(x, y) : pen.moveTo(x, y));
      if (points.length > 2) {
        pen.closePath();
        pen.globalAlpha = data.viewOnly ? 0.12 : 0.3;
        pen.fill();
        pen.globalAlpha = 1;
      }
      pen.stroke();
      if (!data.viewOnly) points.forEach(([x, y]) => { pen.beginPath(); pen.arc(x, y, 5, 0, 7); pen.fill(); });
    });
  }
  const send = () => { draw(); setStateValue("shapes", view.shapes.filter(shape => shape.length)); };
  const last = () => view.shapes[view.shapes.length - 1];
  function finish() {   // close the shape; the next click starts a new one
    if (last().length > 2) { view.done = true; window.solarFeedback?.("done"); }
    send();
  }
  function addCorner(x, y) {   // x and y are pixels on the canvas
    const [left, top] = corner();
    const onScreen = ([lat, lon]) => { const [px, py] = toPixels(lat, lon, view.zoom); return [px - left, py - top]; };
    if (view.done) { view.shapes.push([]); view.done = false; }
    const points = last().map(onScreen), here = [x, y], n = points.length;
    const near = p => Math.hypot(p[0] - x, p[1] - y) < 12;
    if (n > 2 && near(points[0])) return finish();
    if (points.some(near)) return;
    for (let i = 0; i + 1 < n - 1; i++)
      if (cross(points[i], points[i + 1], points[n - 1], here)) return;   // no lines crossing
    last().push(toLatLon(left + x, top + y, view.zoom));
    window.solarFeedback?.("click");
    send();
  }

  // Tell Python about the selected building, so the page can describe it.
  function tell(building, option = {}) {
    const tags = building ? tagsOf.get(building) || {} : {};
    setStateValue("found", building ? {
      name: tags.name || option.name || "", address: option.detail || "",
      kind: tags.building || "", floors: tags["building:levels"] || "",
    } : null);
  }
  function mark(building, option) {
    view.shapes.push(building);
    view.done = true;
    window.solarFeedback?.("done");
    tell(building, option);
    send();
  }
  // After a search, select the whole building at that place.
  async function selectBuilding(option) {
    const spot = [option.lat, option.lon], pin = view.pin;
    say("Finding the whole building...");
    let buildings;
    try { buildings = await buildingsNear(...spot); }
    catch { return say("The free map server didn't answer. Click the corners yourself."); }
    if (view.pin !== pin) return;   // another search has started since
    const hit = pickBuilding(spot, buildings, 40);
    if (!hit) return say("No building is drawn on OpenStreetMap here. Click its corners yourself.");
    view.shapes = [];
    say("Whole building selected. Drag any corner to fit it, or click another with Auto outline.");
    mark(hit, option);
  }

  const press = (name, action) => { parentElement.querySelector(`[data-do="${name}"]`).onclick = action; };
  const say = text => { $(".note").textContent = text; };
  function setAuto(on) {   // stays on until pressed again, so several roofs can be picked
    view.auto = on;
    $('[data-do="auto"]').setAttribute("aria-pressed", on);
    $('[data-do="auto"]').textContent = on ? "Stop auto outline" : "Auto outline a building";
    say(on ? "Click any roof. Click more roofs to add them." : "");
  }
  // Fetch the outline of the mapped building under the clicked point.
  async function autoOutline(x, y) {
    const [left, top] = corner();
    const spot = toLatLon(left + x, top + y, view.zoom);
    say("Fetching the outline...");
    let buildings;
    try { buildings = await buildingsNear(...spot); }
    catch { return say("The free map server didn't answer. Try again, or click the corners yourself."); }
    const hit = pickBuilding(spot, buildings);
    if (!hit) return say("That building isn't drawn on OpenStreetMap yet. Click its corners yourself.");
    const same = view.shapes.some(shape => JSON.stringify(shape) === JSON.stringify(hit));
    if (same) return say("Already marked. Drag its corners to fit the roof.");
    if (!view.done && last().length) view.shapes.pop();   // drop a half-drawn shape
    if (view.shapes.length && !last().length) view.shapes.pop();
    say("Outline added. Drag any corner to fit it to the roof.");
    mark(hit);
  }

  // Search box: suggestions while typing, Enter goes to the highlighted one.
  const box = $("input"), list = $("ul");
  function show(options) {
    view.options = options;
    view.picked = 0;
    list.replaceChildren(...options.map((option, i) => {
      const row = document.createElement("li"), name = document.createElement("b"), detail = document.createElement("span");
      name.textContent = option.name;
      detail.textContent = option.detail;
      row.append(name, detail);
      row.className = i === 0 ? "picked" : "";
      row.onpointerdown = event => { event.preventDefault(); go(option); };
      return row;
    }));
  }
  async function go(option) {
    box.value = option.name;
    show([]);
    if (option.key) {
      try { option = await esriPosition(option); }
      catch { return say("Couldn't get that place's position. Try another suggestion."); }
    }
    if (data.searchOnly) {
      say("");
      return setStateValue("picked", { name: option.name, detail: option.detail, lat: option.lat, lon: option.lon });
    }
    Object.assign(view, { lat: option.lat, lon: option.lon, zoom: option.wide ? 16 : 18, shapes: [[]], done: false,
                          pin: [option.lat, option.lon] });
    setAuto(false);
    tell(null);
    send();
    if (option.rough) say("This is the closest we have. Drag the map to your building.");
    else await selectBuilding(option);
  }
  async function lookUp(text) {
    const spot = readCoordinates(text);
    if (spot) return [{ name: text, detail: "Go to these coordinates", lat: spot[0], lon: spot[1] }];
    if (!text) return data.places || [];
    if (text.length < 3) return [];
    if (/maps\.app\.goo\.gl|goo\.gl\/maps/.test(text)) {
      say("Opening the Google Maps link...");
      view.link = `${text} ${Date.now()}`;   // the time lets the same link be tried again
      setStateValue("link", view.link);   // Python opens it and answers in data.opened
      return [];
    }
    try {
      const options = await suggestions(text);
      say(options.length ? "" : "Location not found. Check the spelling, or paste its Google Maps link.");
      return options;
    } catch {
      say("Search needs the internet. You can still paste coordinates.");
      return [];
    }
  }
  // Python's answer about a short link: coordinates, a place name, or nothing.
  async function useOpened({ link, found }) {
    if (view.link !== link) return;
    view.link = null;
    const option = found && (await lookUp(found))[0];
    if (option) go(option);
    else say("Location not found. That link didn't open, so paste the long address from your browser.");
  }
  if (data.opened) useOpened(data.opened);

  press("locate", () => {
    if (!navigator.geolocation) return say("This browser can't share its location.");
    say("Finding you. Press Allow if the browser asks...");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        go({ name: "My location", lat: coords.latitude, lon: coords.longitude });
        const metres = Math.round(coords.accuracy), next = data.searchOnly ? "Click your roof" : "Drag the map to your roof";
        say(metres > 40
          ? `Your device only knows where you are to within about ${metres} m, so this may not be your building. Type your address for an exact result.`
          : `You're within about ${metres} m of the pin. ${next} if this isn't it.`);
      },
      () => say("Couldn't get your location. Allow it in the browser, or type your address."),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 });   // a fresh fix, not an old one
  });
  box.onfocus = () => { if (!box.value) show(data.places || []); };
  box.onblur = () => show([]);
  box.oninput = () => {
    clearTimeout(view.timer);
    const text = box.value.trim();
    view.timer = setTimeout(async () => {
      const options = await lookUp(text);
      if (box.value.trim() !== text) return;   // ignore late replies
      show(options);
      view.optionsFor = text;
    }, 250);
  };
  box.onkeydown = async event => {
    event.stopPropagation();   // stop Streamlit treating letters as shortcuts
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (step && view.options.length) {
      event.preventDefault();
      view.picked = (view.picked + step + view.options.length) % view.options.length;
      [...list.children].forEach((row, i) => row.classList.toggle("picked", i === view.picked));
    } else if (event.key === "Escape") {
      show([]);
    } else if (event.key === "Enter") {
      clearTimeout(view.timer);
      const text = box.value.trim();   // don't use suggestions for older, shorter text
      const option = (view.optionsFor === text && view.options[view.picked]) || (await lookUp(text))[0];
      if (option) return go(option);
      if (data.searchOnly && !view.link) {
        say("");   // the page shows the message, once
        setStateValue("picked", { missing: true });   // and clears the old 3D model
      }
    }
  };

  // The corner under the mouse, if any.
  function cornerAt(x, y) {
    const [left, top] = corner();
    for (const shape of data.viewOnly ? [] : view.shapes)
      for (const point of shape) {
        const [px, py] = toPixels(...point, view.zoom);
        if (Math.hypot(px - left - x, py - top - y) < 10) return { shape, point };
      }
    return null;
  }
  function moveCorner(x, y) {
    const [left, top] = corner();
    const to = toLatLon(left + x, top + y, view.zoom);
    // A courtyard shape lists some corners twice, so move every copy.
    const same = start.held.shape.map(p => p[0] === start.held.point[0] && p[1] === start.held.point[1]);
    const moved = start.held.shape.map((p, i) => same[i] ? to : p);
    if (crossesItself(moved.map(p => toPixels(...p, view.zoom)))) return;   // no lines crossing
    start.held.shape.splice(0, moved.length, ...moved);
    start.held.point = to;
    draw();
  }
  const onCanvas = event => {
    const area = canvas.getBoundingClientRect();
    return [event.clientX - area.left, event.clientY - area.top];
  };

  // Drag a corner to move it, or drag elsewhere to move the map. A click marks a corner.
  let start = null;
  canvas.onpointerdown = event => {
    canvas.setPointerCapture(event.pointerId);
    const [x, y] = toPixels(view.lat, view.lon, view.zoom);
    start = { px: event.clientX, py: event.clientY, x, y, moved: false, held: cornerAt(...onCanvas(event)) };
  };
  canvas.onpointermove = event => {
    if (!start) return;
    const dx = event.clientX - start.px, dy = event.clientY - start.py;
    if (Math.abs(dx) + Math.abs(dy) > 5) start.moved = true;
    if (!start.moved) return;
    if (start.held) moveCorner(...onCanvas(event));
    else { [view.lat, view.lon] = toLatLon(start.x - dx, start.y - dy, view.zoom); draw(); }
  };
  canvas.onpointerup = event => {
    if (start?.moved && start.held) send();   // the shape changed, so work out the power again
    if (start && !start.moved) {
      const [x, y] = onCanvas(event);
      if (view.auto) autoOutline(x, y);
      else if (!data.viewOnly) addCorner(x, y);
    }
    start = null;
  };

  press("in", () => { view.zoom = Math.min(view.zoom + 1, 19); draw(); });
  press("out", () => { view.zoom = Math.max(view.zoom - 1, 14); draw(); });
  press("next", finish);
  press("auto", () => setAuto(!view.auto));
  press("outlines", () => {
    view.hideOutlines = !view.hideOutlines;
    $('[data-do="outlines"]').setAttribute("aria-pressed", !view.hideOutlines);   // yellow while they show
    draw();
  });
  press("undo", () => {
    if (!last().length && view.shapes.length > 1) view.shapes.pop();
    last().pop();
    view.done = false;
    send();
  });
  press("clear", () => { view.shapes = [[]]; view.done = false; say(""); tell(null); send(); });

  view.observer?.disconnect();
  view.observer = new ResizeObserver(draw);
  view.observer.observe(canvas);
  draw();
}
