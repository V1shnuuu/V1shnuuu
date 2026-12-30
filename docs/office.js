/** The detective's office: loads the room, moves the camera and opens case files. */
import {
  AdditiveBlending, ACESFilmicToneMapping, Box3, BufferAttribute, BufferGeometry, Color, ConeGeometry, DirectionalLight, DoubleSide, EffectComposer,
  EquirectangularReflectionMapping, FrontSide, GLTFLoader, HalfFloatType, MathUtils, Mesh, MeshStandardMaterial, MeshoptDecoder, OutputPass, PCFShadowMap, PMREMGenerator,
  PerspectiveCamera, PlaneGeometry, PointLight, Points, PointsMaterial, RenderPass, SRGBColorSpace, Scene, ShaderMaterial, SpotLight, TextureLoader,
  UnrealBloomPass, Vector2, Vector3, WebGLRenderTarget, WebGLRenderer,
} from './vendor/three.js';
import { h, link } from './dom.js';
import { skin, toys } from './toys.js';

const $ = (id) => document.getElementById(id);
const calmMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Where the camera stands and what it looks at. Metres: x to the right, y up, z towards the viewer. */
const HOME = { eye: [0, 1.78, 4.75], look: [0, 1.3, -0.5] };
const OUTSIDE = { eye: [-0.9, 1.62, 6.4], look: [0.1, 1.5, -0.5] };
const STATIONS = {
  tuladhara: { eye: [-0.95, 1.34, 1.62], look: [-1.06, 1.06, 0.1], dot: [-1.06, 1.42, 0.1] },
  fever: { eye: [-0.30, 1.36, 1.35], look: [-0.42, 1.07, 0], dot: [-0.42, 1.34, 0] },
  credora: { eye: [0.32, 1.34, 1.25], look: [0.18, 0.97, 0], dot: [0.18, 1.22, 0] },
  duepilot: { eye: [0.80, 1.42, 1.32], look: [0.80, 0.94, -0.04], dot: [0.94, 1.17, -0.04] },
  rev: { eye: [1.20, 1.40, 1.55], look: [1.28, 1.05, -0.06], dot: [1.28, 1.29, -0.06] },
  aegis: { eye: [-0.95, 1.26, 1.72], look: [-0.30, 0.86, 0.70], dot: [-0.62, 1.05, 0.70] },
  chain: { eye: [-1.80, 1.36, -0.15], look: [-2.02, 1.10, -2.22], dot: [-2.02, 1.27, -2.22] },
  detective: { eye: [1.45, 1.70, 1.25], look: [1.78, 1.52, -0.98], dot: [1.78, 2.08, -0.98] },
  board: { eye: [0.42, 1.80, 0.05], look: [0.42, 1.84, -2.5], dot: [0.42, 2.36, -2.5] },
  window: { eye: [-1.75, 1.85, -0.55], look: [-2.0, 1.92, -2.7], dot: [-2.0, 2.25, -2.55] },
  phone: { eye: [0.95, 1.22, 1.75], look: [1.10, 0.86, 0.62], dot: [1.10, 1.02, 0.62] },
  cabinet: { eye: [2.55, 1.35, 0.55], look: [2.80, 0.85, -2.0], dot: [2.84, 1.42, -2.1] },
};
const HITS = { board: [[-0.65, 1.2, -2.6], [1.5, 2.5, -2.45]], window: [[-2.95, 1.36, -2.7], [-1.05, 2.66, -2.5]], cabinet: [[2.58, 0, -2.47], [3.1, 1.3, -1.8]] };

const content = await (await fetch('content.json')).json();

// ---------- what each place is called and what its file says ----------

const titles = {
  ...Object.fromEntries(Object.entries(content.cases).map(([id, { name, ask }]) => [id, { name, ask }])),
  chain: { name: 'The chain of evidence', ask: 'What if someone edits one block?' },
  detective: { name: 'The detective', ask: 'Question him. He only nods.' },
  board: { name: 'The evidence board', ask: 'Who is Vishnu?' },
  window: { name: 'The city outside', ask: 'Who left the lights on?' },
  phone: { name: 'The telephone', ask: 'Got a harder case?' },
  cabinet: { name: 'The filing cabinet', ask: 'Three more builds' },
};

const heading = (label, title, ask) => [h('p.label', {}, label), h('h2', {}, title), h('p.ask', {}, ask)];

function projectFile(item, toyView) {
  return [...heading(`${item.number}  /  ${item.field}`, item.name, item.ask), h('p', {}, item.copy), h('p.note', {}, item.note), toyView,
    h('ul.chips', {}, ...item.chips.map((chip) => h('li', {}, chip))), h('div.links', {}, ...item.links.map((entry, i) => link(entry, i === 0)))];
}

const files = {
  chain: (view) => [...heading('Four blockchains', 'The chain of evidence', titles.chain.ask), view],
  detective: (view) => [...heading('Interrogation', 'He only nods.', 'Four questions about my own code.'), h('p', {}, 'Pick yes or no, then watch his head. Every answer links to the code that proves it.'), view],
  board: () => [...heading('The evidence board', "Hi, I'm Vishnu.", 'AI and blockchain builder'), h('p', {}, content.intro),
    h('ul.plain', {}, ...content.facts.map(([name, detail]) => h('li', {}, h('b', {}, name), h('span', {}, detail)))),
    h('p.note', { style: 'margin-top:14px' }, 'Open to software engineering and AI internships'),
    ...Object.entries(content.board).flatMap(([group, names]) => [h('h3', {}, group), h('ul.chips', {}, ...names.map((name) => h('li', {}, name)))])],
  window: () => [...heading('Chennai, tonight', 'Who left the lights on?', 'One window for every day of the past year.'),
    h('img', { src: 'https://github.com/V1shnuuu/V1shnuuu/raw/main/assets/city-mobile.svg', alt: 'My GitHub contributions over the past year, drawn as a city at night' }),
    h('p', {}, 'A lit window is a day I contributed on GitHub. The city is redrawn every day.'), h('div.links', {}, link({ title: 'See it on GitHub', url: 'https://github.com/V1shnuuu' }, true))],
  phone: () => [...heading('On the line', 'Got a harder case?', "I'm open to internships and collaborations."), h('p', {}, 'The fastest way to reach me is email or LinkedIn.'),
    h('div.links', {}, ...content.contact.map((entry, i) => link(entry, i < 2)))],
  cabinet: () => [...heading('The archive', 'Three more builds', 'Closed files, open source.'),
    h('ul.plain', {}, ...content.archive.map(({ name, url, copy }) => h('li', {}, h('b', {}, h('a', { href: url, target: '_blank', rel: 'noopener' }, name)), h('span', {}, copy))))],
  secret: () => [...heading('Case 00', 'Nothing up his sleeve.', 'You found all three marks.'),
    h('p', {}, 'The mime is real. I directed mime at IIT Madras Saarang in 2024, and in 2026 I was preparing a 20-minute piece for a national-level competition.'),
    h('p', {}, 'It taught me the same thing code does: if it needs explaining, it is not clear yet.'), h('p.note', {}, 'He tips his hat to you.')],
};

// ---------- the scene ----------

const renderer = new WebGLRenderer({ canvas: $('view'), powerPreference: 'high-performance' });
renderer.toneMapping = ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = PCFShadowMap;
const scene = new Scene();
scene.background = new Color(0x05020b);
const camera = new PerspectiveCamera(42, 1, 0.12, 40);
const composer = new EffectComposer(renderer, new WebGLRenderTarget(1, 1, { type: HalfFloatType, samples: 4 }));
const bloom = new UnrealBloomPass(new Vector2(1, 1), 0.34, 0.6, 1.0);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(bloom);
composer.addPass(new OutputPass());

const mood = { lamp: 0, lampGoal: 0, night: { value: 1 }, lampLight: { value: 0 }, time: { value: 0 }, flash: { value: 0 } };

async function furnish(progress) {
  const textures = new TextureLoader();
  const models = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  let done = 0;
  const jobs = ['room.glb', 'office.glb', 'room-lamp.webp', 'room-night.webp', 'desk-lamp.webp', 'desk-night.webp', 'skyline.webp', 'reflections.webp'];
  const [room, office, ...maps] = await Promise.all(jobs.map(async (file) => {
    const loaded = await (file.endsWith('.glb') ? models : textures).loadAsync(file);
    progress((done += 1) / jobs.length);
    return loaded;
  }));
  const [roomLamp, roomNight, deskLamp, deskNight, skyline, reflections] = maps;
  for (const map of maps.slice(0, 4)) map.flipY = false;

  reflections.mapping = EquirectangularReflectionMapping;
  reflections.colorSpace = SRGBColorSpace;
  scene.environment = new PMREMGenerator(renderer).fromEquirectangular(reflections).texture;

  room.scene.traverse((part) => {
    if (!part.isMesh) return;
    part.material = part.name.startsWith('desk') ? baked(deskLamp, deskNight) : baked(roomLamp, roomNight);
  });
  office.scene.traverse((part) => {
    if (part.isMesh) dress(part);
    part.userData.y = part.position.y;
  });
  scene.add(room.scene, office.scene, view(skyline), beam(), dust());
  lights();
  return office.scene;
}

/** The room's light was baked in Blender, one picture for the lamp and one for the night. */
function baked(lamp, night) {
  return new ShaderMaterial({
    uniforms: { lamp: { value: lamp }, night: { value: night }, lampLight: mood.lampLight, nightLight: mood.night },
    vertexShader: 'varying vec2 spot; void main() { spot = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D lamp, night; uniform float lampLight, nightLight; varying vec2 spot;
      vec3 light(sampler2D map) { vec3 stored = texture2D(map, spot).rgb; return stored * stored * 2.0; }
      void main() { gl_FragColor = vec4(light(lamp) * lampLight + light(night) * nightLight, 1.0); }`,
  });
}

/** Simplify the exported materials, and add what the file format cannot carry. */
function dress(part) {
  const { color, roughness, metalness, emissive, emissiveIntensity, transmission, side } = part.material;
  const material = new MeshStandardMaterial({ color, roughness, metalness, emissive, emissiveIntensity, side });
  material.name = part.material.name;
  if (emissiveIntensity > 0 && emissive.getHex()) material.userData.glow = emissiveIntensity;
  if (transmission > 0) glaze(material);
  part.castShadow = !material.transparent && !material.userData.glow;
  part.receiveShadow = part.castShadow;
  part.material = material;
  if (material.name.startsWith('stripes')) stripe(material);
}

/** Glass: clear when you look straight through it, bright towards the edge. */
function glaze(material) {
  Object.assign(material, { transparent: true, roughness: 0.03, metalness: 0, depthWrite: false, side: FrontSide });
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
      float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.6);
      diffuseColor.a = clamp(0.035 + 0.5 * rim + 0.5 * max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b)) * rim, 0.0, 0.9);
      #include <opaque_fragment>`);
  };
}

function stripe(material) {
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying float tall;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntall = position.y;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float tall;')
      .replace('#include <color_fragment>', 'diffuseColor.rgb = mix(vec3(0.012, 0.010, 0.02), vec3(0.78, 0.76, 0.86), smoothstep(-0.12, 0.12, sin(tall * 150.0)));');
  };
}

function lights() {
  const lamp = new SpotLight(0xffab66, 0, 8, 1.05, 0.7, 1.6);
  lamp.position.set(0.05, 2.22, 0.3);
  lamp.target.position.set(0.05, 0.7, 0.25);
  lamp.castShadow = true;
  lamp.shadow.mapSize.set(1024, 1024);
  lamp.shadow.bias = -0.0004;
  lamp.shadow.normalBias = 0.014;
  lamp.shadow.radius = 5;
  const moon = new DirectionalLight(0x9a66ff, 1.5);
  moon.position.set(-3.6, 4.6, -6.2);
  const sign = new PointLight(0xa040ff, 3, 5, 1.6);
  sign.position.set(2.2, 2.55, -2.0);
  const fill = new DirectionalLight(0xb894ff, 0.55);
  fill.position.set(0.6, 2.4, 6);
  scene.add(lamp, lamp.target, moon, sign, fill);
  Object.assign(mood, { lampSpot: lamp, sign });
}

/** The city behind the glass, with rain running down and the odd flash of lightning. */
function view(skyline) {
  skyline.colorSpace = SRGBColorSpace;
  const glass = new Mesh(new PlaneGeometry(6.4, 3.6), new ShaderMaterial({
    uniforms: { city: { value: skyline }, time: mood.time, flash: mood.flash },
    vertexShader: 'varying vec2 spot; void main() { spot = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D city; uniform float time, flash; varying vec2 spot;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float rain(vec2 p, float columns, float speed, float len) {
        p.x += p.y * 0.10; float column = floor(p.x * columns); float seed = hash(vec2(column, columns));
        float fall = fract(p.y * 1.6 + time * speed * (0.7 + seed * 0.6) + seed * 17.0);
        float thin = smoothstep(0.32, 0.0, abs(fract(p.x * columns) - 0.5));
        return thin * smoothstep(len, 0.0, fall) * step(0.45, seed);
      }
      void main() {
        vec2 p = spot;
        vec2 cell = vec2(floor(p.x * 90.0), floor(p.y * 50.0 + time * 0.25 * hash(vec2(floor(p.x * 90.0), 3.0))));
        float drop = step(0.93, hash(cell));
        vec3 color = texture2D(city, p + drop * vec2(0.006, 0.010)).rgb;
        color = color * 1.25 + vec3(0.55, 0.45, 0.85) * (rain(p, 150.0, 1.5, 0.10) * 0.20 + rain(p, 90.0, 2.2, 0.16) * 0.16);
        color += vec3(0.62, 0.50, 1.0) * flash * smoothstep(0.35, 1.0, p.y);
        gl_FragColor = vec4(color, 1.0);
      }`,
  }));
  glass.position.set(-1.9, 2.0, -3.9);
  return glass;
}

/** The lamp's visible cone. */
function beam() {
  const height = 1.55;
  const cone = new Mesh(new ConeGeometry(1.35, height, 64, 1, true), new ShaderMaterial({
    uniforms: { lampLight: mood.lampLight }, transparent: true, depthWrite: false, side: DoubleSide, blending: AdditiveBlending,
    vertexShader: 'varying float fall; varying vec3 facing, eye; void main() { fall = uv.y; vec4 p = modelViewMatrix * vec4(position, 1.0); eye = normalize(-p.xyz); facing = normalize(normalMatrix * normal); gl_Position = projectionMatrix * p; }',
    fragmentShader: 'uniform float lampLight; varying float fall; varying vec3 facing, eye; void main() { float edge = pow(abs(dot(facing, eye)), 2.2); gl_FragColor = vec4(vec3(1.0, 0.62, 0.34) * edge * pow(fall, 1.8) * 0.20 * lampLight, 1.0); }',
  }));
  cone.position.set(0.05, 2.28 - height / 2, 0.3);
  return cone;
}

function dust() {
  const spots = new Float32Array(Array.from({ length: 160 }, () => [MathUtils.randFloatSpread(2.6), MathUtils.randFloat(0.85, 2.3), 0.3 + MathUtils.randFloatSpread(1.8)]).flat());
  const cloud = new Points(new BufferGeometry().setAttribute('position', new BufferAttribute(spots, 3)), new PointsMaterial({ color: 0xffd2a0, size: 0.0065, transparent: true, opacity: 0.5, depthWrite: false, blending: AdditiveBlending }));
  mood.dust = cloud;
  return cloud;
}

// ---------- moving about ----------

const eye = new Vector3(...OUTSIDE.eye), look = new Vector3(...OUTSIDE.look);
const eyeGoal = eye.clone(), lookGoal = look.clone();
const turn = { x: 0, y: 0, goalX: 0, goalY: 0 };
let pace = 1.1, slide = 0;

function go({ eye: [ex, ey, ez], look: [lx, ly, lz] }, speed = 2.3) {
  // tall screens see less to the sides, so step back
  const back = Math.max(1, 1.15 / Math.min(camera.aspect, 1.15)) ** 0.9;
  lookGoal.set(lx, ly, lz);
  eyeGoal.set(lx + (ex - lx) * back, ly + (ey - ly) * back, lz + (ez - lz) * back);
  Object.assign(turn, { goalX: 0, goalY: 0 });
  pace = speed;
}

function steer(dt) {
  const step = calmMotion ? 1 : 1 - Math.exp(-pace * dt);
  eye.lerp(eyeGoal, step);
  look.lerp(lookGoal, step);
  const soft = 1 - Math.exp(-7 * dt);
  turn.x += (turn.goalX - turn.x) * soft;
  turn.y += (turn.goalY - turn.y) * soft;
  const arm = eye.clone().sub(look);
  const reach = arm.length();
  const around = Math.atan2(arm.x, arm.z) + turn.x;
  const above = MathUtils.clamp(Math.asin(arm.y / reach) + turn.y, -0.12, 1.2);
  camera.position.set(look.x + reach * Math.sin(around) * Math.cos(above), look.y + reach * Math.sin(above), look.z + reach * Math.cos(around) * Math.cos(above));
  camera.position.x = MathUtils.clamp(camera.position.x, -3.1, 3.1);
  camera.lookAt(look);

  // make room for the open file
  const { clientWidth: w, clientHeight: tall } = document.documentElement;
  const wide = w > 760;
  const wanted = open ? 1 : 0;
  slide += (wanted - slide) * (calmMotion ? 1 : 1 - Math.exp(-4 * dt));
  const [dx, dy] = wide ? [Math.min(442, w * 0.44 + 22) / 2, 0] : [0, tall * 0.27];
  camera.setViewOffset(w, tall, dx * slide, dy * slide, w, tall);
}

function resize() {
  const { clientWidth: w, clientHeight: tall } = document.documentElement;
  const ratio = Math.min(devicePixelRatio, w > 760 ? 1.75 : 1.5);
  renderer.setPixelRatio(ratio);
  renderer.setSize(w, tall, false);
  composer.setPixelRatio(ratio);
  composer.setSize(w, tall);
  camera.aspect = w / tall;
  camera.updateProjectionMatrix();
  go(open ? STATIONS[open.id] : started ? HOME : OUTSIDE);
}

// ---------- opening and closing files ----------

let open = null, started = false, office;
const found = new Set();
const node = (name) => {
  const part = office.getObjectByName(name);
  if (!part) throw new Error(`The office has no part called "${name}"`);
  return part;
};

function show(id) {
  if (open?.id === id) return;
  open?.toy?.leave();
  $('index').hidden = true;
  $('index-toggle').setAttribute('aria-expanded', 'false');
  const toy = toys[id]?.({ node, content });
  open = { id, toy };
  const file = $('file');
  const parts = content.cases[id] ? projectFile(content.cases[id], toy.view) : files[id](toy?.view);
  const close = h('button.close', { type: 'button', 'aria-label': 'Close the file', onclick: () => leave() }, '×');
  file.replaceChildren(close, ...parts);
  file.hidden = false;
  file.scrollTop = 0;
  file.style.animation = 'none';
  void file.offsetWidth; // restart the slide-in
  file.style.animation = '';
  close.focus({ preventScroll: true });
  document.body.classList.add('reading');
  go(STATIONS[id === 'secret' ? 'detective' : id]);
  if (id !== 'secret') history.replaceState(null, '', `#${id}`);
}

function leave() {
  if (!open) return;
  open.toy?.leave();
  const { id } = open;
  open = null;
  $('file').hidden = true;
  document.body.classList.remove('reading');
  history.replaceState(null, '', location.pathname);
  go(HOME);
  spots.get(id)?.button.focus({ preventScroll: true });
}

const spots = new Map();

function addSpot(id, place, name, ask, onclick, kind = 'button.spot') {
  const button = h(kind, { type: 'button', 'aria-label': `${name}. ${ask}`, onclick }, h('i'), h('span', {}, name, h('small', {}, ask)));
  $('hotspots').append(button);
  spots.set(id, { button, place: new Vector3(...place) });
}

const spotted = new Vector3();
function pinSpots() {
  const { clientWidth: w, clientHeight: tall } = document.documentElement;
  for (const { button, place } of spots.values()) {
    spotted.copy(place).project(camera);
    button.style.transform = `translate(${((spotted.x + 1) / 2) * w}px, ${((1 - spotted.y) / 2) * tall}px)`;
  }
}

// ---------- lamp, clues and rain ----------

function setLamp(on) {
  mood.lampGoal = on ? 1 : 0;
  $('lamp-toggle').textContent = `Lamp ${on ? 'on' : 'off'}`;
  $('lamp-toggle').setAttribute('aria-pressed', on);
  for (let i = 0; i < 3; i++) {
    node(`clue_${i}`).visible = !on;
    spots.get(`clue_${i}`).button.hidden = on || found.has(i);
  }
  $('hint').textContent = on ? 'Drag to look around. Pick a light to open a case.' : `Someone left marks that only show in the dark. Found: ${found.size} of 3.`;
}

function findClue(i) {
  found.add(i);
  setLamp(false);
  if (found.size === 3) { mood.bow = 1; show('secret'); }
}

let rain;
function setRain(on) {
  if (!rain) {
    const audio = new AudioContext();
    const noise = audio.createBuffer(1, audio.sampleRate * 4, audio.sampleRate);
    const samples = noise.getChannelData(0);
    let last = 0;
    for (let i = 0; i < samples.length; i++) { last = last * 0.72 + (Math.random() * 2 - 1) * 0.28; samples[i] = last * (0.75 + 0.25 * Math.sin((i / samples.length) * Math.PI * 2)); }
    const source = new AudioBufferSourceNode(audio, { buffer: noise, loop: true });
    const soft = new BiquadFilterNode(audio, { type: 'lowpass', frequency: 2600 });
    const level = new GainNode(audio, { gain: 0 });
    source.connect(soft).connect(level).connect(audio.destination);
    source.start();
    rain = { audio, level };
  }
  rain.level.gain.setTargetAtTime(on ? 0.28 : 0, rain.audio.currentTime, 0.5);
  $('rain-toggle').textContent = `Rain ${on ? 'on' : 'off'}`;
  $('rain-toggle').setAttribute('aria-pressed', on);
}

// ---------- input ----------

function listen() {
  const canvas = $('view');
  const boxes = Object.keys(STATIONS).map((id) => ({ id, box: HITS[id] ? new Box3(new Vector3(...HITS[id][0]), new Vector3(...HITS[id][1])) : new Box3().setFromObject(node(id)) }));
  let press = null;
  canvas.addEventListener('pointerdown', (event) => { press = { x: event.clientX, y: event.clientY, far: 0 }; canvas.setPointerCapture(event.pointerId); canvas.classList.add('dragging'); });
  canvas.addEventListener('pointermove', (event) => {
    if (!press) return;
    const dx = event.clientX - press.x, dy = event.clientY - press.y;
    press = { x: event.clientX, y: event.clientY, far: press.far + Math.abs(dx) + Math.abs(dy) };
    const range = open ? 0.75 : camera.aspect < 1 ? 0.62 : 0.42;
    turn.goalX = MathUtils.clamp(turn.goalX - dx * 0.0032, -range, range);
    turn.goalY = MathUtils.clamp(turn.goalY + dy * 0.0026, -0.18, 0.45);
  });
  canvas.addEventListener('pointerup', (event) => {
    canvas.classList.remove('dragging');
    const tapped = press && press.far < 8;
    press = null;
    if (tapped && !open) { const id = pick(event, boxes); if (id) show(id); }
  });
  canvas.addEventListener('pointercancel', () => { press = null; canvas.classList.remove('dragging'); });
  addEventListener('keydown', (event) => { if (event.key === 'Escape') { $('index').hidden = true; leave(); } });
  addEventListener('resize', resize);
  addEventListener('hashchange', () => { const id = location.hash.slice(1); if (STATIONS[id]) show(id); });
  $('home').addEventListener('click', leave);
  $('lamp-toggle').addEventListener('click', () => setLamp(mood.lampGoal === 0));
  $('rain-toggle').addEventListener('click', () => setRain($('rain-toggle').getAttribute('aria-pressed') === 'false'));
  $('index-toggle').addEventListener('click', () => { const list = $('index'); list.hidden = !list.hidden; $('index-toggle').setAttribute('aria-expanded', !list.hidden); });
}

function pick(event, boxes) {
  const { clientWidth: w, clientHeight: tall } = document.documentElement;
  const way = new Vector3((event.clientX / w) * 2 - 1, 1 - (event.clientY / tall) * 2, 0.5).unproject(camera).sub(camera.position).normalize();
  let best = null, nearest = Infinity;
  for (const { id, box } of boxes) {
    let near = 0, far = Infinity;
    for (const axis of ['x', 'y', 'z']) {
      const a = (box.min[axis] - camera.position[axis]) / way[axis], b = (box.max[axis] - camera.position[axis]) / way[axis];
      near = Math.max(near, Math.min(a, b));
      far = Math.min(far, Math.max(a, b));
    }
    if (near <= far && near < nearest) { nearest = near; best = id; }
  }
  return best;
}

// ---------- run ----------

function enter() {
  started = true;
  document.body.classList.remove('outside');
  $('intro').classList.add('gone');
  setTimeout(() => $('intro').remove(), 1100);
  mood.lampFrom = mood.time.value + 0.5;
  setLamp(true);
  go(HOME, 1.25);
  const id = location.hash.slice(1);
  if (STATIONS[id]) show(id);
}

let before = performance.now();
function frame(now) {
  const dt = Math.min(0.05, (now - before) / 1000);
  before = now;
  const time = (mood.time.value += dt);

  mood.lamp += (mood.lampGoal - mood.lamp) * (1 - Math.exp(-6 * dt));
  const since = time - (mood.lampFrom ?? -9);
  const spark = !calmMotion && since > 0 && since < 0.9 ? Number(Math.sin(since * 47) > 0.1) : 1; // the lamp stutters as it comes on
  mood.lampLight.value = 0.62 * mood.lamp * spark;
  mood.lampSpot.intensity = 13 * mood.lampLight.value;
  mood.bulb.emissiveIntensity = mood.bulb.userData.glow * (0.03 + mood.lampLight.value);
  mood.dust.material.opacity = 0.5 * mood.lampLight.value;
  mood.dust.rotation.y = Math.sin(time * 0.05) * 0.2;
  scene.environmentIntensity = 0.32 + 0.62 * mood.lampLight.value;

  const storm = calmMotion ? 0 : Math.max(0, 1 - Math.abs((time % 19) - 11) * 5) * (0.55 + 0.45 * Math.sin(time * 60));
  mood.flash.value = storm * 0.8;
  mood.night.value = 1 + storm * 0.7;
  const hum = !calmMotion && Math.sin(time * 0.9) > 0.985 ? 0.35 : 1;
  for (const tube of mood.neon) tube.emissiveIntensity = tube.userData.glow * hum;
  mood.sign.intensity = 3 * hum;

  if (mood.bow > 0) {
    mood.bow = Math.max(0, mood.bow - dt * 0.3);
    const lift = Math.sin(Math.min(1, mood.bow * 1.4) * Math.PI);
    mood.hat.position.y = mood.hatRest + lift * 0.11;
    mood.hat.rotation.x = lift * 0.35;
  }
  open?.toy?.update(dt, time);
  steer(dt);
  pinSpots();
  composer.render(dt);
}

document.body.classList.add('outside');
office = await furnish((share) => { $('enter').textContent = `Opening the door… ${Math.round(share * 100)}%`; });
Object.assign(mood, { bulb: skin(node('lamp_bulb')), neon: [skin(node('neon_letters')), skin(node('neon_frame'))], hat: node('detective_hat') });
mood.hatRest = mood.hat.position.y;
for (const [id, { dot }] of Object.entries(STATIONS)) {
  const { name, ask } = titles[id];
  addSpot(id, dot, name, ask, () => show(id));
  $('index').append(h('button', { type: 'button', onclick: () => show(id) }, name, h('small', {}, ask)));
}
for (let i = 0; i < 3; i++) addSpot(`clue_${i}`, node(`clue_${i}`).getWorldPosition(new Vector3()).toArray(), 'A mark on the wall', 'Look closer', () => findClue(i), 'button.spot.clue');
setLamp(false);
listen();
resize();
eye.copy(eyeGoal);
look.copy(lookGoal);
renderer.setAnimationLoop(frame);
$('enter').disabled = false;
$('enter').textContent = 'Enter the office';
$('enter').addEventListener('click', enter);
