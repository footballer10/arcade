// dev helper: node model-preview.mjs games/<id>/models.glb out.png  — renders every model in the file in a grid
import { startStatic, launch, openPage, sleep } from './harness.mjs';
const [file, out] = process.argv.slice(2);
const srv = await startStatic(8095);
const { browser, context } = await launch();
const P = await openPage(await context({ viewport: { width: 1400, height: 800 } }), 'http://127.0.0.1:8095/admin.html', 'P');
await sleep(300);
const info = await P.evaluate(async ({ file, rot }) => {
  const THREE = await import('three'); const M = await import('/core/models.js');
  const lib = await M.loadModels('/' + file);
  document.body.innerHTML = '';
  const r = new THREE.WebGLRenderer({ antialias: true }); r.setSize(1400, 800); r.setClearColor(0x6b5ce0); r.domElement.style.cssText = 'position:fixed;inset:0;z-index:999'; document.body.appendChild(r.domElement);
  const sc = new THREE.Scene(); sc.add(new THREE.HemisphereLight(0xffffff, 0x8899cc, 2.2));
  const d = new THREE.DirectionalLight(0xffffff, 1.8); d.position.set(3, 6, 5); sc.add(d);
  const n = lib.names.length, cols = Math.ceil(Math.sqrt(n * 1.75)), rows = Math.ceil(n / cols);
  const cam = new THREE.PerspectiveCamera(30, 1400 / 800, 0.1, 500);
  const info = [];
  lib.names.forEach((name, i) => {
    const o = lib.get(name); const b = new THREE.Box3().setFromObject(o), s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
    const k = 1 / Math.max(s.x, s.y, s.z); o.scale.setScalar(k); o.position.set((i % cols - (cols - 1) / 2) * 1.5 - c.x * k, -(Math.floor(i / cols) - (rows - 1) / 2) * 1.5 - c.y * k, -c.z * k);
    o.rotation.y = rot; sc.add(o);
    let tris = 0; o.traverse((m) => { if (m.isMesh && !m.userData.outline) tris += m.geometry.index.count / 3; });
    info.push(`${name}:${Math.round(tris)}t ${s.x.toFixed(1)}x${s.y.toFixed(1)}x${s.z.toFixed(1)}`);
  });
  const w = cols * 1.5, h = rows * 1.5; cam.position.set(0, h * 0.35 + (rot ? 2 : 0), Math.max(w / 1.75, h) / (2 * Math.tan(15 * Math.PI / 180)) + 1); cam.lookAt(0, 0, 0);
  r.render(sc, cam); return info;
}, { file, rot: +(process.env.ROT || 0) });
console.log(info.join('\n'));
await P.screenshot({ path: out });
await browser.close(); srv.close(); process.exit();
