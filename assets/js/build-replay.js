// Home page: replay of one complete build recorded in our MuJoCo twin.
// The recording (tools/record_build.py) holds the arm's joint angles, the gripper fingers and every
// block pose, sampled from a real run of the project's Executor: scan, plan, pick, place, verify.
import * as THREE from "three";
import { OrbitControls } from "./vendor/OrbitControls.js";

const KIND = { thin: 0xb7865f, thick: 0x9a9ea5 };
const POSE = { upright: "standing", flat: "lying flat", side: "on its edge" };
const b64 = (s, T) => { const u = Uint8Array.from(atob(s), c => c.charCodeAt(0)); return new T(u.buffer); };

export async function mountReplay(el, caption, url, { speed = 3 } = {}) {
  caption.textContent = "Loading the recorded build…";
  const rec = await (await fetch(url)).json();
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  el.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb8c2cc, 2.0));
  const sun = new THREE.DirectionalLight(0xffffff, 1.7);
  sun.position.set(-0.6, 2.2, 1.4); scene.add(sun);

  // MuJoCo world (z up) inside a three.js world (y up)
  const world = new THREE.Group();
  world.rotation.x = -Math.PI / 2;
  scene.add(world);

  // table, build plate and supply area
  const tz = rec.table_z;
  const table = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.1), new THREE.MeshLambertMaterial({ color: 0xd9dfe6 }));
  table.position.set(0.4, 0, tz - 0.0005); world.add(table);
  for (const [area, col] of [[rec.build, 0x2a5ea6], [rec.supply, 0x8a9099]]) {
    const [w, h] = area.size, yaw = (area.yaw_deg || 0) * Math.PI / 180;
    const shape = new THREE.EdgesGeometry(new THREE.PlaneGeometry(w, h));
    const line = new THREE.LineSegments(shape, new THREE.LineBasicMaterial({ color: col }));
    line.position.set(area.center[0], area.center[1], tz + 0.0005); line.rotation.z = yaw;
    world.add(line);
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.1 }));
    fill.position.copy(line.position); fill.rotation.z = yaw; world.add(fill);
  }

  // robot: kinematic chain body -> joint -> geometry, exactly as in the MuJoCo model
  const nodes = [], joints = [];
  rec.chain.forEach((b, i) => {
    const body = new THREE.Group();
    body.position.fromArray(b.pos);
    body.quaternion.set(b.quat[1], b.quat[2], b.quat[3], b.quat[0]);
    const joint = new THREE.Group();
    const local = new THREE.Group();
    body.add(joint); joint.add(local);
    if (b.joint) {
      const p = new THREE.Vector3().fromArray(b.joint.pos);
      joint.position.copy(p); local.position.copy(p).negate();
    }
    (b.parent < 0 ? world : nodes[b.parent]).add(body);
    nodes.push(local);
    joints.push({ joint, spec: b.joint, pivot: b.joint ? new THREE.Vector3().fromArray(b.joint.pos) : null,
                  axis: b.joint ? new THREE.Vector3().fromArray(b.joint.axis) : null });
    for (const part of rec.geometry[i]) {
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(b64(part.v, Float32Array), 3));
      g.setIndex(new THREE.BufferAttribute(b64(part.f, Uint32Array), 1));
      g.computeVertexNormals();
      const c = new THREE.Color().setRGB(...part.color, THREE.SRGBColorSpace);
      local.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0.05, side: THREE.DoubleSide })));
    }
  });

  // blocks
  const edge = new THREE.LineBasicMaterial({ color: 0x1b1d21 });
  const blocks = rec.block_dims.map((dims, i) => {
    const g = new THREE.BoxGeometry(...dims);
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: KIND[rec.kinds[i]] }));
    m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g), edge));
    world.add(m);
    return m;
  });

  const camera = new THREE.PerspectiveCamera(40, 1, 0.01, 20);
  camera.position.set(1.14, 1.12, 0.95);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0.26, 0.22, 0.02);
  controls.enableZoom = false; controls.enablePan = false;
  controls.minPolarAngle = 0.3; controls.maxPolarAngle = 1.4;
  controls.update();

  function resize() {
    const w = el.clientWidth, h = el.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(el); resize();

  const F = rec.frames, nArm = rec.chain.length;
  const t0 = F[0][0], tEnd = F[F.length - 1][0];
  const steps = rec.stages.filter(([, m]) => /^Step \d+\/\d+/.test(m)).map(([t, m]) => {
    const [, k, n, id, orient] = m.match(/^Step (\d+)\/(\d+): block #(\d+) -> (\w+)/);
    const kind = rec.target_kinds ? rec.target_kinds[+id] + " block, " : "";
    return { t, text: `Step ${k} of ${n}: ${kind}${POSE[orient] || orient}` };
  });
  const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion();

  function pose(t) {
    let i = Math.min(F.length - 2, Math.max(0, Math.floor((t - t0) * rec.rate)));
    while (i < F.length - 2 && F[i + 1][0] < t) i++;
    const a = F[i], b = F[i + 1], s = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0] || 1)));
    joints.forEach((j, k) => {
      if (!j.spec) return;
      const v = a[1 + k] + (b[1 + k] - a[1 + k]) * s;
      if (j.spec.type === "hinge") j.joint.quaternion.setFromAxisAngle(j.axis, v);
      else j.joint.position.copy(j.pivot).addScaledVector(j.axis, v);
    });
    blocks.forEach((m, k) => {
      const o = 1 + nArm + 7 * k;
      m.position.set(a[o] + (b[o] - a[o]) * s, a[o + 1] + (b[o + 1] - a[o + 1]) * s, a[o + 2] + (b[o + 2] - a[o + 2]) * s);
      q1.set(a[o + 4], a[o + 5], a[o + 6], a[o + 3]); q2.set(b[o + 4], b[o + 5], b[o + 6], b[o + 3]);
      m.quaternion.slerpQuaternions(q1, q2, s);
    });
  }

  const HOLD = 3;
  let last = "";
  const start = performance.now();
  function frame(now) {
    const span = (tEnd - t0) / speed + HOLD;
    const w = reduce ? span : ((now - start) / 1000) % span;
    const t = Math.min(tEnd, t0 + w * speed);
    pose(t);
    let text = "Scanning the table and planning the build order";
    for (const s of steps) if (t >= s.t) text = s.text;
    if (t >= tEnd - 0.5) text = `Done: ${steps.length} blocks placed`;
    if (text !== last) { caption.textContent = text; last = text; }
    controls.update();
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
