// The 3D parts of the page. Build: see README.md. Colours come from css/tokens.css.
import {
  AmbientLight, CanvasTexture, CircleGeometry, Color, ConeGeometry,
  CylinderGeometry, DirectionalLight, ExtrudeGeometry, Group, LatheGeometry, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  NoToneMapping, Path, PCFShadowMap, PerspectiveCamera, PlaneGeometry, Scene, ShadowMaterial, Shape, SphereGeometry,
  SRGBColorSpace, TextureLoader, TorusGeometry, Vector2, Vector3, WebGLRenderer,
} from 'three';

const root = document.documentElement;
const css = (name) => getComputedStyle(root).getPropertyValue(name).trim();
const COLOR = { surface: css('--surface'), dark: css('--shadow-dark'), text: css('--text'), accent: css('--accent') };
const still = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (t) => t * t * (3 - 2 * t);
const out = (t) => 1 - (1 - t) ** 4;

const matte = (color, roughness = 0.85) => new MeshStandardMaterial({ color, roughness });
const add = (parent, geometry, material, [x, y, z] = [0, 0, 0], shadow = true) => {
  const m = new Mesh(geometry, material);
  m.position.set(x, y, z);
  m.castShadow = shadow;
  m.receiveShadow = shadow;
  parent.add(m);
  return m;
};

function stage(canvas) {
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.toneMapping = NoToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  return renderer;
}

function view({ fov, position, target = [0, 0, 0], light, spread }) {
  const scene = new Scene();
  const camera = new PerspectiveCamera(fov, 1, 0.1, 100);
  camera.position.set(...position);
  camera.lookAt(...target);
  scene.add(new AmbientLight('#ffffff', 2.1));
  const sun = new DirectionalLight('#ffffff', 1.5);
  sun.position.set(...light);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.radius = 6;
  sun.shadow.normalBias = 0.03;
  Object.assign(sun.shadow.camera, { left: -spread, right: spread, top: spread, bottom: -spread, near: 0.5, far: 50 });
  scene.add(sun);
  return { scene, camera };
}

// Draws only while something moves and the canvas is on screen.
function loop(canvas, { step, resize, render }) {
  let frame = 0, last = 0, seen = false;
  const tick = (now) => {
    frame = 0;
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    const moving = step(dt);
    render();
    if (moving) wake();
  };
  const wake = () => {
    if (frame || !seen || document.hidden) return;
    frame = requestAnimationFrame((now) => { if (now - last > 100) last = now - 16; tick(now); });
  };
  new ResizeObserver(() => { resize(); if (seen) render(); wake(); }).observe(canvas);
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake(); }, { threshold: 0.15 }).observe(canvas);
  document.addEventListener('visibilitychange', wake);
  return wake;
}

const fit = ({ renderer, camera }, canvas) => {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = 2 * Math.atan(Math.tan(14 * Math.PI / 180) * h / w) * 180 / Math.PI; // the width decides the scale
  camera.updateProjectionMatrix();
};

// A round puck with a soft edge, standing on z = 0
const puck = (r, h, bevel) => {
  const p = [new Vector2(0, 0), new Vector2(r, 0)];
  for (let i = 0; i <= 8; i++) {
    const a = (i / 8) * Math.PI / 2;
    p.push(new Vector2(r - bevel + Math.cos(a) * bevel, h - bevel + Math.sin(a) * bevel));
  }
  p.push(new Vector2(0, h));
  return new LatheGeometry(p, 72).rotateX(Math.PI / 2);
};

/* The pencil nobody holds. Its tip is at the origin and it points along +y. */
function makePencil() {
  const pen = new Group();
  const coral = matte(COLOR.accent, 0.6); coral.flatShading = true;
  add(pen, new CylinderGeometry(0.2, 0.2, 2.9, 6).translate(0, 2.1, 0), coral);
  add(pen, new ConeGeometry(0.2, 0.65, 24).rotateX(Math.PI).translate(0, 0.325, 0), matte('#E9D3B8'));
  add(pen, new ConeGeometry(0.075, 0.24, 16).rotateX(Math.PI).translate(0, 0.12, 0), matte(COLOR.text));
  add(pen, new CylinderGeometry(0.21, 0.21, 0.32, 24).translate(0, 3.7, 0), matte(COLOR.dark, 0.4));
  add(pen, new CylinderGeometry(0.19, 0.2, 0.3, 24).translate(0, 4, 0), matte(COLOR.text));
  return pen;
}

/* The opening: the pencil draws the town along the foot of the screen, once, and then stands still in it.
   --d on the town says how much is drawn. The camera moves and the pencil stays at the origin, so its shadow always fits. */
function hero(town) {
  const canvas = document.createElement('canvas');
  const renderer = stage(canvas);
  const s = view({ fov: 20, position: [0, 0, 30], light: [-4, 6, 9], spread: 6 });
  const paper = new Mesh(new PlaneGeometry(60, 60), new ShadowMaterial({ color: new Color(COLOR.text), opacity: 0.2 }));
  paper.receiveShadow = true;
  s.scene.add(paper);
  const pen = makePencil();
  s.scene.add(pen);
  canvas.className = 'pencil';
  town.append(canvas);
  const DRAW = 4.6, MOVE = 1.1; // seconds
  let t = still.matches ? DRAW + MOVE : 0, W = 1, H = 1, unit = 40;
  const resize = () => {
    W = canvas.clientWidth; H = canvas.clientHeight;
    if (!W || !H) return;
    unit = clamp(W / 24, 30, 58);
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(W, H, false);
    s.camera.aspect = W / H;
    s.camera.fov = 2 * Math.atan(H / unit / 2 / 30) * 180 / Math.PI;
    s.camera.updateProjectionMatrix();
  };
  const step = (dt) => {
    t = still.matches ? DRAW + MOVE : Math.min(t + dt, DRAW + MOVE);
    const d = smooth(clamp(t / DRAW)), m = smooth(clamp((t - DRAW) / MOVE));
    town.style.setProperty('--d', d.toFixed(4));
    // Strokes up and down along the drawing's edge; at the end one hop back to the place where it rests.
    const top = canvas.offsetTop, h = town.clientHeight;
    const edge = d * 1.12 - 0.06;
    const beat = d * Math.PI * 26;
    const y = 0.56 + Math.sin(beat) * 0.17 + Math.sin(beat * 0.37) * 0.07;
    const x = edge + Math.cos(beat) * 0.008;
    const px = (x + (0.8 - x) * m) * W, py = (y + (0.5 - y) * m) * h - top;
    s.camera.position.x = -(px - W / 2) / unit;
    s.camera.position.y = (py - H / 2) / unit;
    pen.position.z = Math.sin(m * Math.PI) * 1.6;
    pen.rotation.set(0.75, 0, -0.42 + Math.sin(beat) * 0.05 * (1 - m));
    return t < DRAW + MOVE;
  };
  const render = () => renderer.render(s.scene, s.camera);
  resize();
  step(0);
  const wake = loop(canvas, { step, resize, render });
  // Whoever scrolls on while it is being drawn finds it finished.
  let seen = false;
  new IntersectionObserver(([e], o) => {
    if (e.isIntersecting) { seen = true; return; }
    if (!seen) return;
    o.disconnect();
    t = DRAW + MOVE;
    step(0);
    render();
  }, { threshold: 0.4 }).observe(town);
  still.addEventListener('change', wake);
  canvas.addEventListener('webglcontextlost', () => { town.style.setProperty('--d', 1); canvas.remove(); });
}

const slab = (w, h, d, r = 0.12, bevel = 0.05) => {
  const x = w / 2 - bevel, y = h / 2 - bevel, q = new Shape();
  q.moveTo(-x + r, -y); q.lineTo(x - r, -y); q.quadraticCurveTo(x, -y, x, -y + r); q.lineTo(x, y - r); q.quadraticCurveTo(x, y, x - r, y);
  q.lineTo(-x + r, y); q.quadraticCurveTo(-x, y, -x, y - r); q.lineTo(-x, -y + r); q.quadraticCurveTo(-x, -y, -x + r, -y);
  return new ExtrudeGeometry(q, { depth: d - bevel * 2, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 4, curveSegments: 8 }).translate(0, 0, -d / 2 + bevel);
};
const rod = (parent, a, b, r, material) => {
  const from = new Vector3(...a), dir = new Vector3(...b).sub(from);
  const m = add(parent, new CylinderGeometry(r, r, dir.length(), 12), material, from.clone().addScaledVector(dir, 0.5).toArray());
  m.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), dir.normalize());
};

/* A film camera running next to an empty chair */
function filmSet(scene) {
  const dark = matte(COLOR.text, 0.6), coral = matte(COLOR.accent, 0.7), pale = matte(COLOR.dark);
  const cam = new Group();
  cam.position.set(-1.5, 0, 0);
  cam.rotation.y = -0.35;
  scene.add(cam);
  add(cam, slab(1.7, 1.05, 0.8), pale, [0, 2.35, 0]);
  add(cam, new CylinderGeometry(0.27, 0.34, 0.7, 32).rotateZ(Math.PI / 2), dark, [1.1, 2.4, 0]);
  add(cam, new CylinderGeometry(0.12, 0.12, 0.25, 24).rotateZ(Math.PI / 2), dark, [-0.95, 2.6, 0]);
  const wheel = new Shape();
  wheel.absarc(0, 0, 0.62, 0, Math.PI * 2);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2, hole = new Path();
    hole.absarc(Math.cos(a) * 0.37, Math.sin(a) * 0.37, 0.14, 0, Math.PI * 2, true);
    wheel.holes.push(hole);
  }
  const disc = new ExtrudeGeometry(wheel, { depth: 0.2, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2, curveSegments: 28 }).translate(0, 0, -0.1);
  const reels = [[-0.62, 3.42], [0.66, 3.42]].map(([x, y]) => { const m = add(cam, disc, coral, [x, y, 0]); add(m, new CylinderGeometry(0.1, 0.1, 0.32, 20).rotateX(Math.PI / 2), dark); return m; });
  for (const [x, z] of [[-0.8, 0.55], [0.8, 0.55], [0, -0.9]]) rod(cam, [0, 1.85, 0], [x, 0, z], 0.055, dark);

  const chair = new Group();
  chair.position.set(1.75, 0, 0.1);
  chair.rotation.y = -0.55;
  scene.add(chair);
  for (const z of [-0.5, 0.5]) { rod(chair, [-0.6, 0, z], [0.6, 1.15, z], 0.05, dark); rod(chair, [0.6, 0, z], [-0.6, 1.15, z], 0.05, dark); }
  add(chair, slab(1.35, 0.12, 1.15, 0.05, 0.03), coral, [0, 1.2, 0]);
  for (const x of [-0.62, 0.62]) { rod(chair, [x, 1.15, -0.5], [x, 2.6, -0.5], 0.05, dark); rod(chair, [x, 1.65, -0.5], [x, 1.65, 0.5], 0.05, dark); }
  add(chair, slab(1.35, 0.6, 0.08, 0.05, 0.03), coral, [0, 2.25, -0.5]);
  return (p) => { reels.forEach((r) => { r.rotation.z = -p * 9; }); cam.rotation.y = -0.6 + p * 0.45; };
}

/* Steps that rise one by one while a ball climbs them */
function steps(scene) {
  const N = 5, W = 1.05, pale = matte(COLOR.surface), tops = [];
  const all = Array.from({ length: N }, (_, i) => {
    const h = 0.5 + i * 0.5;
    tops.push(h);
    return add(scene, slab(W - 0.06, h, 1.5, 0.08), i === N - 1 ? matte(COLOR.dark) : pale, [(i - (N - 1) / 2) * W, h / 2, 0]);
  });
  const ball = add(scene, new SphereGeometry(0.34, 40, 28), matte(COLOR.accent, 0.5));
  return (p) => {
    const at = p * (N - 1), i = Math.min(N - 2, Math.floor(at)), t = smooth(at - i);
    all.forEach((m, k) => { const s = 0.12 + 0.88 * out(clamp(at - k + 1.6)); m.scale.y = s; m.position.y = tops[k] * s / 2; });
    const top = (k) => all[k].scale.y * tops[k];
    ball.position.set((i + t - (N - 1) / 2) * W, top(i) + (top(i + 1) - top(i)) * t + 0.34 + Math.sin(t * Math.PI) * 0.75, 0);
    ball.rotation.z = -at * 2;
  };
}

const sheet = (size, paint) => {
  const c = Object.assign(document.createElement('canvas'), { width: size, height: size });
  const g = c.getContext('2d');
  g.scale(size / 256, size / 256);
  g.lineCap = g.lineJoin = 'round';
  g.strokeStyle = g.fillStyle = COLOR.text;
  paint(g);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};
const strokes = (g, width, color, ...lines) => {
  g.lineWidth = width;
  g.strokeStyle = color;
  for (const [a, ...rest] of lines) { g.beginPath(); g.moveTo(...a); rest.forEach((q) => g.lineTo(...q)); g.stroke(); }
};

/* A flipbook of the kick. In the last drawing the hero has a third hand. */
function flipbook(scene) {
  const N = 8, book = new Group();
  book.rotation.x = -0.7;
  book.position.set(0, 0.95, 0);
  scene.add(book);
  add(book, slab(2.1, 2.1, 0.1, 0.06, 0.03), matte(COLOR.accent), [1.05, 0, -0.1]);
  const pages = Array.from({ length: N }, (_, k) => {
    const t = k / (N - 1), kick = Math.PI / 2 - t * 1.95;
    const art = sheet(384, (g) => {
      g.fillStyle = COLOR.surface; g.fillRect(0, 0, 256, 256);
      const hip = [118 - t * 14, 152], neck = [112 - t * 34, 88 + t * 8], hand = [neck[0] + 3, neck[1] + 14];
      strokes(g, 9, COLOR.text, [neck, hip], [hip, [hip[0] - 14, 190], [hip[0] - 20, 228]], [hip, [hip[0] + Math.cos(kick) * 82, hip[1] + Math.sin(kick) * 78]],
        [hand, [hand[0] + 34, hand[1] + 14 - t * 10], [hand[0] + 52, hand[1] - 8]], [hand, [hand[0] - 30, hand[1] + 16], [hand[0] - 48, hand[1] - 6 - t * 14]]);
      if (k === N - 1) strokes(g, 9, COLOR.accent, [hand, [hand[0] + 14, hand[1] - 34], [hand[0] + 44, hand[1] - 52]]);
      g.fillStyle = COLOR.text; g.beginPath(); g.arc(neck[0] - 4, neck[1] - 22, 20, 0, 7); g.fill();
    });
    const hinge = new Group();
    book.add(hinge);
    const face = add(hinge, new PlaneGeometry(2, 2), new MeshStandardMaterial({ map: art, roughness: 0.9 }), [1, 0, 0.002]);
    face.castShadow = false;
    add(hinge, new PlaneGeometry(2, 2).rotateY(Math.PI), new MeshBasicMaterial({ color: '#FFFFFF' }), [1, 0, 0]).castShadow = false;
    return hinge;
  });
  return (p) => pages.forEach((h, k) => {
    const t = k === N - 1 ? 0 : smooth(clamp(p * (N + 0.6) - k - 0.3));
    h.rotation.y = -t * Math.PI * 0.985;
    h.position.z = 0.012 * (t < 0.5 ? N - k : k + 1);
  });
}

/* Nine drawings turn over. Only the last one stops smiling. */
function nine(scene) {
  const cards = Array.from({ length: 9 }, (_, k) => {
    const last = k === 8, m = new Group();
    m.position.set((k % 3 - 1) * 0.98, 2.42 - Math.floor(k / 3) * 0.98, 0);
    scene.add(m);
    add(m, slab(0.86, 0.86, 0.1, 0.1, 0.03), matte(last ? COLOR.accent : COLOR.surface));
    const face = sheet(192, (g) => {
      g.fillStyle = '#FFFFFF'; g.strokeStyle = COLOR.text; g.lineWidth = 9;
      for (const [x, y, q] of [[70, 86, 26], [62, 124, 24], [70, 160, 22], [186, 86, 26], [194, 124, 24], [186, 160, 22], [96, 58, 28], [128, 48, 30], [160, 58, 28]]) { g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); g.stroke(); }
      g.beginPath(); g.ellipse(128, 132, 54, 66, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = COLOR.text;
      for (const x of [108, 148]) { g.beginPath(); g.arc(x, 122, 7, 0, 7); g.fill(); }
      g.beginPath(); if (last) { g.moveTo(108, 164); g.lineTo(148, 164); } else g.arc(128, 146, 24, 0.25, Math.PI - 0.25); g.stroke();
    });
    add(m, new PlaneGeometry(0.74, 0.74), new MeshBasicMaterial({ map: face, transparent: true }), [0, 0, 0.056], false);
    return m;
  });
  return (p) => cards.forEach((m, k) => {
    const t = smooth(clamp(p * 10.5 - k));
    m.rotation.y = Math.PI * (1 - t);
    m.position.z = Math.sin(t * Math.PI) * 0.6;
  });
}

/* One coin, two sides: you, and the husky in the same glasses */
function coin(scene, box) {
  const g = new Group();
  g.position.y = 1.5;
  scene.add(g);
  add(g, puck(1.3, 0.13, 0.06), matte(COLOR.surface));
  add(g, puck(1.3, 0.13, 0.06).rotateY(Math.PI), matte(COLOR.surface));
  add(g, new TorusGeometry(1.3, 0.05, 12, 80), matte(COLOR.accent));
  const you = sheet(512, (c) => {
    c.fillStyle = COLOR.dark; c.fillRect(0, 0, 256, 256);
    c.fillStyle = COLOR.surface; c.lineWidth = 6;
    c.beginPath(); c.ellipse(128, 262, 82, 62, 0, 0, 7); c.fill(); c.stroke();
    c.beginPath(); c.ellipse(128, 124, 54, 66, 0, 0, 7); c.fill(); c.stroke();
    c.fillStyle = COLOR.text; c.beginPath(); c.ellipse(128, 84, 58, 38, 0, Math.PI, 0); c.quadraticCurveTo(150, 92, 112, 80); c.quadraticCurveTo(90, 86, 70, 104); c.fill();
    c.lineWidth = 8; c.strokeRect(82, 110, 40, 28); c.strokeRect(134, 110, 40, 28); strokes(c, 8, COLOR.text, [[122, 122], [134, 122]]);
    c.lineWidth = 6; c.beginPath(); c.arc(128, 152, 16, 0.3, Math.PI - 0.3); c.stroke();
  });
  add(g, new CircleGeometry(1.16, 64), new MeshBasicMaterial({ map: you }), [0, 0, 0.136], false);
  const dog = new MeshBasicMaterial({ color: COLOR.surface });
  add(g, new CircleGeometry(1.16, 64).rotateY(Math.PI), dog, [0, 0, -0.136], false);
  new TextureLoader().load(new URL('../img/husky-round.webp', import.meta.url).href, (t) => { t.colorSpace = SRGBColorSpace; t.anisotropy = 8; dog.map = t; dog.color.set('#ffffff'); dog.needsUpdate = true; box.dispatchEvent(new Event('redraw')); });
  return (p) => { g.rotation.y = 0.3 + smooth(p) * (Math.PI * 3 - 0.55); g.position.y = 1.5 + Math.sin(p * Math.PI) * 0.35; };
}

/* The delivery ride: potholes, a cart and a chicken come down the alley */
function ride(scene) {
  const dark = matte(COLOR.text, 0.6), coral = matte(COLOR.accent, 0.6), pale = matte(COLOR.surface);
  const L = 5.6;
  add(scene, slab(2.7, 0.16, L, 0.05, 0.04), matte(COLOR.dark), [0, 0.08, 0]);
  const bike = new Group();
  scene.add(bike);
  const tyre = new TorusGeometry(0.2, 0.075, 14, 32).rotateY(Math.PI / 2);
  add(bike, tyre, dark, [0, 0.27, -0.52]); add(bike, tyre, dark, [0, 0.27, 0.48]);
  add(bike, slab(0.3, 0.12, 0.85, 0.04, 0.03), coral, [0, 0.36, 0]);
  add(bike, slab(0.34, 0.36, 0.5, 0.06, 0.04), coral, [0, 0.52, 0.34]);
  add(bike, slab(0.27, 0.09, 0.5, 0.03, 0.03), dark, [0, 0.74, 0.22]);
  add(bike, slab(0.62, 0.52, 0.5, 0.06, 0.04), coral, [0, 1.02, 0.56]);
  add(bike, slab(0.36, 0.62, 0.12, 0.08, 0.04), coral, [0, 0.62, -0.42]);
  rod(bike, [0, 0.3, -0.52], [0, 1.0, -0.38], 0.04, dark); rod(bike, [-0.32, 1.02, -0.36], [0.32, 1.02, -0.36], 0.035, dark);
  const hen = new Group();
  add(hen, new SphereGeometry(0.2, 24, 18).scale(1.25, 1, 0.9), pale, [0, 0.33, 0]); add(hen, new SphereGeometry(0.115, 20, 16), pale, [0.22, 0.55, 0]);
  add(hen, new ConeGeometry(0.04, 0.12, 12).rotateZ(-Math.PI / 2), matte('#E9D3B8'), [0.36, 0.55, 0]); add(hen, new SphereGeometry(0.05, 12, 10).scale(1.3, 1, 0.6), coral, [0.21, 0.68, 0]);
  add(hen, new ConeGeometry(0.13, 0.3, 16).rotateZ(0.9), pale, [-0.27, 0.45, 0]);
  for (const z of [-0.06, 0.06]) rod(hen, [0, 0, z], [0, 0.2, z], 0.015, dark);
  const hole = () => { const g = new Group(); add(g, new CylinderGeometry(0.36, 0.36, 0.02, 32), dark, [0, 0.005, 0], false); return g; };
  const cart = new Group();
  add(cart, slab(0.7, 0.36, 0.5, 0.05, 0.03), pale, [0, 0.42, 0]); for (const x of [-0.36, 0.36]) add(cart, tyre, dark, [x, 0.27, 0]);
  const things = [[hole(), -0.55, -3], [cart, 0.62, -5.4], [hole(), -0.55, -7.8], [hen, 0.5, -10.2]];
  const dashes = Array.from({ length: 6 }, () => add(scene, new PlaneGeometry(0.09, 0.5).rotateX(-Math.PI / 2), new MeshBasicMaterial({ color: '#FFFFFF' }), [0, 0.165, 0], false));
  things.forEach(([m]) => scene.add(m));
  const path = [[0, 0], [2, 0.55], [3.6, 0.55], [4.6, -0.6], [6.2, -0.6], [7, 0.55], [8.3, 0.55], [9.2, -0.6], [20, -0.6]];
  const lane = (d) => { const i = path.findIndex(([q]) => q > d) || 1, a = path[i - 1], b = path[i]; return a[1] + (b[1] - a[1]) * smooth((d - a[0]) / (b[0] - a[0])); };
  return (p) => {
    const d = p * 9.6, x = lane(d), turn = lane(d + 0.2) - x;
    bike.position.set(x, 0.16, 0.7);
    bike.rotation.set(0, -turn * 1.4, -turn * 1.3);
    things.forEach(([m, mx, z]) => {
      const at = z + 0.7 + d, edge = clamp((L / 2 - 0.35 - Math.abs(at)) / 0.35);
      m.visible = edge > 0;
      m.scale.setScalar(Math.max(edge, 0.001));
      m.position.set(m === hen ? mx + 0.5 - p * 0.5 : mx, 0.165, at);
    });
    hen.rotation.y = Math.PI; hen.rotation.z = Math.sin(d * 9) * 0.08;
    dashes.forEach((m, i) => { m.position.z = ((i * 0.92 + d) % 5.5) - 2.75; m.visible = Math.abs(m.position.z) < 2.45; });
  };
}

/* One tall stack of notes. Most sheets move to sorted piles, and the stack gets short. */
function notes(scene) {
  const N = 20, T = 0.13, GAP = 0.02, pale = matte(COLOR.surface), dark = matte(COLOR.dark), coral = matte(COLOR.accent);
  const spots = [[-2, 0.5], [2, 0.5], [-1.1, -1.7], [1.1, -1.7]], heights = [0, 0, 0, 0], stay = 4;
  const all = Array.from({ length: N }, (_, i) => {
    const m = add(scene, slab(1.5, T, 1.15, 0.05, 0.02), i === stay - 1 ? coral : i % 5 === 4 ? dark : pale);
    const twist = Math.sin(i * 12.9) * 0.09;
    const y = T / 2 + i * (T + GAP);
    if (i < stay) return { m, twist, from: [0, y, 0.6] };
    const k = i % 4, to = [spots[k][0], T / 2 + heights[k]++ * (T + GAP), spots[k][1]];
    return { m, twist, from: [0, y, 0.6], to, at: (N - 1 - i) / (N - stay) * 0.7 };
  });
  return (p) => all.forEach(({ m, twist, from, to, at }) => {
    const t = to ? smooth(clamp((p - at) / 0.3)) : 0;
    const q = to ?? from;
    m.position.set(...from.map((a, k) => a + (q[k] - a) * t));
    m.position.y += Math.sin(t * Math.PI) * 0.7;
    m.rotation.y = twist * (1 - t) + t * twist * 0.4;
  });
}

/* An editor's timeline: the clips drop onto their tracks and the playhead runs across. */
function timeline(scene) {
  const pale = matte(COLOR.surface), dark = matte(COLOR.dark), ink = matte(COLOR.text), coral = matte(COLOR.accent);
  add(scene, slab(5.6, 0.14, 3, 0.08, 0.03), pale, [0, 0.07, 0]);
  const clips = [[-2.5, 1.7, 0], [-0.7, 1.1, 0], [0.5, 2, 0], [-2.5, 1, 1], [-1.4, 2.3, 1], [1.2, 1.3, 1], [-2.1, 4.2, 2]].map(([x, w, track], i) =>
    ({ at: i * 0.08, m: add(scene, slab(w - 0.08, 0.3, 0.68, 0.06, 0.03), [dark, pale, ink][track], [x + w / 2, 0, (track - 1) * 0.86]) }));
  const head = new Group();
  scene.add(head);
  add(head, slab(0.07, 0.62, 2.75, 0.02, 0.01), coral, [0, 0.45, 0]);
  add(head, slab(0.36, 0.3, 0.26, 0.05, 0.03), coral, [0, 0.72, -1.4]);
  return (p) => {
    clips.forEach(({ m, at }) => { const t = out(clamp((p - at) / 0.25)); m.position.y = 0.29 + (1 - t) * 1.6; m.visible = t > 0; });
    head.position.x = -2.5 + smooth(clamp((p - 0.25) / 0.75)) * 4.2;
  };
}

/* The ghost's lantern: it swings on its stick and its shadow swings with it. */
function lantern(scene) {
  const dark = matte(COLOR.dark), ink = matte(COLOR.text), coral = matte(COLOR.accent), pale = matte(COLOR.surface);
  rod(scene, [-1.9, 0, 0], [-1.9, 3.5, 0], 0.07, ink);
  rod(scene, [-1.9, 3.5, 0], [0.5, 3.5, 0], 0.06, ink);
  add(scene, slab(1.5, 0.16, 1.5, 0.06, 0.03), dark, [-1.9, 0.08, 0]);
  const g = new Group();
  g.position.set(0.4, 3.45, 0);
  scene.add(g);
  rod(g, [0, 0, 0], [0, -0.6, 0], 0.025, ink);
  for (let i = 0; i < 9; i++) { // paper rings, widest in the middle
    const r = 0.62 + Math.sin((i + 0.5) / 9 * Math.PI) * 0.5;
    add(g, new TorusGeometry(r - 0.13, 0.13, 12, 48).rotateX(Math.PI / 2), i === 4 ? coral : pale, [0, -0.85 - i * 0.2, 0]);
  }
  add(g, slab(0.8, 0.12, 0.8, 0.05, 0.02), ink, [0, -0.66, 0]);
  add(g, slab(0.8, 0.12, 0.8, 0.05, 0.02), ink, [0, -2.64, 0]);
  return (p) => { g.rotation.z = Math.sin(p * Math.PI * 4) * 0.34 * (1 - p * 0.75); g.rotation.x = Math.sin(p * Math.PI * 3) * 0.1; };
}

/* A family on a sofa. One after the other they turn round and have ears. */
function sofa(scene) {
  const dark = matte(COLOR.dark), pale = matte(COLOR.surface), ink = matte(COLOR.text), coral = matte(COLOR.accent);
  add(scene, slab(5.8, 0.6, 1.7, 0.2, 0.06), dark, [0, 0.5, 0]);
  add(scene, slab(5.8, 1.7, 0.45, 0.2, 0.06), dark, [0, 1.35, -0.85]);
  [-3.05, 3.05].forEach((x) => add(scene, slab(0.5, 1.25, 1.9, 0.2, 0.06), dark, [x, 0.72, -0.05]));
  const people = [[-2, 1, pale], [-0.7, 1.05, ink], [0.6, 0.72, coral], [1.9, 0.95, pale]].map(([x, s, coat], i) => {
    const g = new Group();
    g.position.set(x, 0.8, 0.05);
    g.scale.setScalar(s);
    scene.add(g);
    add(g, slab(0.95, 1.05, 0.65, 0.25, 0.06), coat, [0, 0.55, 0]);
    const head = new Group();
    head.position.y = 1.5;
    g.add(head);
    add(head, slab(0.78, 0.78, 0.7, 0.3, 0.08), pale);
    [-0.16, 0.16].forEach((e) => [-1, 1].forEach((z) => add(head, slab(0.09, 0.13, 0.05, 0.04, 0.01), ink, [e, 0.04, z * 0.4], false)));
    const ears = new Group();
    head.add(ears);
    const tall = [0.3, 0.26, 0.36, 0.85][i];
    [-1, 1].forEach((e) => { const m = add(ears, slab(0.22, tall, 0.14, 0.1, 0.03), i === 2 ? coral : pale, [e * 0.24, 0.36 + tall / 2, 0]); m.rotation.z = -e * 0.16; });
    return { head, ears, at: 0.08 + i * 0.18 };
  });
  return (p) => people.forEach(({ head, ears, at }) => {
    const t = smooth(clamp((p - at) / 0.3));
    head.rotation.y = t * Math.PI * 2;
    head.position.y = 1.5 + Math.sin(t * Math.PI) * 0.35;
    ears.scale.y = Math.max(0.001, clamp((t - 0.4) / 0.4));
    ears.visible = t > 0.4;
  });
}

const PROPS = {
  lantern: { build: lantern, position: [1.6, 3, 9], target: [-0.4, 1.8, 0], speed: 0.4 },
  sofa: { build: sofa, position: [1.4, 3.4, 9.4], target: [0, 1.4, 0], speed: 0.4 },
  timeline: { build: timeline, position: [-3.4, 5.4, 8.4], target: [0, 0.3, 0.1], speed: 0.5 },
  notes: { build: notes, position: [2.6, 4.6, 9.6], target: [0, 1.1, -0.2], speed: 0.45 },
  film: { build: filmSet, position: [0.6, 3.8, 10.2], target: [0, 1.75, 0], rest: 0.6 },
  steps: { build: steps, position: [-2.7, 4, 10.4], target: [0, 1.35, 0], stops: 4, speed: 0.55 },
  flipbook: { build: flipbook, position: [0.5, 3.4, 8.2], target: [0, 0.9, 0], stops: 8, speed: 0.6 },
  nine: { build: nine, position: [-1.5, 2.4, 7.4], target: [0, 1.42, 0], speed: 0.6 },
  coin: { build: coin, position: [0, 2.1, 7.6], target: [0, 1.5, 0], speed: 0.7 },
  ride: { build: ride, position: [5, 5.2, 7.4], target: [0, 0.3, 0] },
};

// All the props share one renderer; each picture is copied to its own canvas
let shared;
function prop(box) {
  const kind = PROPS[box.dataset.prop];
  const canvas = document.createElement('canvas');
  const paper = canvas.getContext('2d');
  shared ??= stage(document.createElement('canvas'));
  const s = view({ fov: 26, position: kind.position, target: kind.target, light: [-5, 9, 6], spread: 5 });
  const floor = new Mesh(new PlaneGeometry(40, 40).rotateX(-Math.PI / 2), new ShadowMaterial({ color: new Color(COLOR.text), opacity: 0.15 }));
  floor.receiveShadow = true;
  s.scene.add(floor);
  const pose = kind.build(s.scene, box);
  box.append(canvas);
  let p = null;
  const goal = () => {
    if (still.matches) return kind.rest ?? 1;
    const b = box.getBoundingClientRect();
    const seen = clamp((innerHeight * 0.92 - (b.top + b.height / 2)) / (innerHeight * 0.5));
    return kind.stops ? Math.round(seen * kind.stops) / kind.stops : seen;
  };
  const step = (dt) => {
    const g = goal();
    if (still.matches) p = g;
    else if (p === null) p = 0;
    else if (kind.speed) p += clamp(g - p, -dt * kind.speed, dt * kind.speed);
    else p += (g - p) * (1 - Math.exp(-dt * 7));
    if (Math.abs(g - p) < 0.0005) p = g;
    pose(p);
    return p !== g;
  };
  const render = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight, k = Math.min(devicePixelRatio, 2);
    if (!w || !h || !box.isConnected) return;
    const W = Math.round(w * k), H = Math.round(h * k);
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    shared.setPixelRatio(1);
    const size = shared.getSize(new Vector2());
    if (size.x !== W || size.y !== H) shared.setSize(W, H, false);
    s.camera.aspect = W / H;
    s.camera.fov = 2 * Math.atan(Math.tan(13 * Math.PI / 180) * Math.max(1, 1.3 / s.camera.aspect)) * 180 / Math.PI; // never crop the sides
    s.camera.updateProjectionMatrix();
    shared.render(s.scene, s.camera);
    paper.clearRect(0, 0, W, H);
    paper.drawImage(shared.domElement, 0, 0);
  };
  const wake = loop(canvas, { step, resize: () => {}, render });
  addEventListener('scroll', wake, { passive: true });
  still.addEventListener('change', wake);
  box.addEventListener('redraw', wake);
  shared.domElement.addEventListener('webglcontextlost', () => box.remove());
}

const town = document.querySelector('.town');
if (town) {
  try { hero(town); } catch { town.style.setProperty('--d', 1); }
}

document.querySelectorAll('[data-prop]').forEach((box) => {
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return;
    o.disconnect();
    try { prop(box); } catch { box.remove(); }
  }, { rootMargin: '400px' }).observe(box);
});
