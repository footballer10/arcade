// Blender models (.glb, made by tools/blender/*.py) in the arcade's look: toon shading, ink outlines, party colors.
//   const lib = await loadModels(url, { joints: ['armL', ...] })
//   const coin = lib.get('coin')                    // a fresh copy of the top-level Blender object named 'coin'
//   const hat = lib.get('hat_cap', { tint: 0xff0000 })  // recolor parts by material name
//   const many = lib.instanced('coin', 200)          // InstancedMesh with outline
//   lib.dispose()                                   // frees the geometry (copies share it)
// Each top-level object (and each joint: a name in `joints`, or any name starting with 'j_') becomes ONE merged mesh with
// a material group per part color, plus one outline mesh, so a model costs a few draw calls however detailed it is.
// Material names choose the look: '...Glow' / ink / mouth / halo / star = unlit, 'gold...' = warm glow, '...Flat' =
// faceted, cheek = see-through; NO_INK names (face details, glowing bits) get no outline. Shared materials (by name +
// color) are never disposed.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const GRAD = new THREE.DataTexture(new Uint8Array([90, 170, 255]), 3, 1, THREE.RedFormat); GRAD.needsUpdate = true;
const NO_INK = /^(white|ink|mouth|cheek|tongue|star|halo|brow)$|Glow$|NoInk$/;
const UNLIT = /^(ink|mouth|halo|star)$|Glow$/;
export const OUTLINE = new THREE.MeshBasicMaterial({ color: 0x1d1633, side: THREE.BackSide });
OUTLINE.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normalize(normal) * 0.022;'); };
const MAT_CACHE = new Map();
export const sharedMaterials = new Set([OUTLINE]);

export function modelMaterial(name, color) {
  const key = name + ':' + color;
  let m = MAT_CACHE.get(key);
  if (!m) {
    m = UNLIT.test(name) ? new THREE.MeshBasicMaterial({ color })
      : name === 'cheek' ? new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.45, depthWrite: false })
      : new THREE.MeshToonMaterial({ color, gradientMap: GRAD, ...(name.startsWith('gold') ? { emissive: 0x332200 } : {}) });
    MAT_CACHE.set(key, m); sharedMaterials.add(m);
  }
  return m;
}

function bake(root, isJoint, geos) {
  root.updateMatrixWorld(true);
  const joints = []; root.traverse((o) => { if (o === root || isJoint(o)) joints.push(o); });
  const m4 = new THREE.Matrix4();
  for (const j of joints) {
    const inv = new THREE.Matrix4().copy(j.matrixWorld).invert(), parts = {};
    const visit = (o) => {
      for (const c of [...o.children]) {
        if (isJoint(c)) continue;
        visit(c);
        if (c.isMesh) {
          const src = c.geometry, g = new THREE.BufferGeometry();
          for (const k of ['position', 'normal']) {   // de-quantize (meshopt stores small ints) into plain floats
            const a = src.attributes[k], f = new Float32Array(a.count * 3);
            for (let i = 0; i < a.count; i++) { f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i); }
            g.setAttribute(k, new THREE.BufferAttribute(f, 3));
          }
          g.setIndex(src.index ? Array.from(src.index.array) : [...Array(src.attributes.position.count).keys()]);
          g.applyMatrix4(m4.multiplyMatrices(inv, c.matrixWorld));
          (parts[c.material.name] ||= []).push(g);
          src.dispose();
        }
        c.removeFromParent();
      }
    };
    visit(j);
    const names = Object.keys(parts); if (!names.length) continue;
    const per = names.map((n) => mergeGeometries(parts[n]));
    const merged = mergeGeometries(per, true);
    const mesh = new THREE.Mesh(merged); mesh.userData.mats = names; mesh.castShadow = true; j.add(mesh); geos.add(merged);
    const inked = per.filter((_, i) => !NO_INK.test(names[i]));
    if (inked.length) { const og = mergeGeometries(inked); const ol = new THREE.Mesh(og, OUTLINE); ol.userData.outline = true; j.add(ol); geos.add(og); }
    for (const g of [...per, ...Object.values(parts).flat()]) g.dispose();
  }
}

/** Load a .glb of Blender models. Rejects if it cannot load (callers keep a code-drawn fallback). */
export function loadModels(url, { joints = [] } = {}) {
  const J = new Set(joints);
  return new Promise((resolve, reject) => {
    const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
    loader.load(url, (gltf) => {
      const base = {}, models = {}, geos = new Set();
      gltf.scene.traverse((o) => { if (o.material) for (const mm of [o.material].flat()) base[mm.name] = mm.color.getHex(); });
      const mats = new Set(); gltf.scene.traverse((o) => { if (o.material) for (const mm of [o.material].flat()) mats.add(mm); });
      for (const o of [...gltf.scene.children]) {
        bake(o, (n) => J.has(n.name) || n.name.startsWith('j_') || /^(hair_|hat_)/.test(n.name), geos);
        o.removeFromParent(); o.position.set(0, 0, 0); models[o.name] = o;
      }
      for (const m of mats) m.dispose();
      resolve({
        names: Object.keys(models), geometries: geos, base,
        has: (name) => !!models[name],
        get(name, colors = {}) {
          const src = models[name]; if (!src) return null;
          const o = src.clone();
          o.traverse((m) => { if (m.isMesh && m.userData.mats) m.material = m.userData.mats.map((n) => modelMaterial(n, colors[n] ?? base[n] ?? 0xffffff)); });
          return o;
        },
        /** Just the shape (merged, one piece) of a model with no joints, for a game that keeps its own materials/shaders. */
        geometry(name) { return models[name]?.children.find((c) => c.isMesh && !c.userData.outline)?.geometry || null; },
        /** The shape with its part colours baked into a 'color' attribute (for games that merge / instance with vertexColors). */
        colored(name) {
          const body = models[name]?.children.find((c) => c.isMesh && !c.userData.outline); if (!body) return null;
          const g = body.geometry.clone(), col = new Float32Array(g.attributes.position.count * 3), c = new THREE.Color();
          for (const gr of g.groups) { c.setHex(base[body.userData.mats[gr.materialIndex]] ?? 0xffffff); for (let i = gr.start; i < gr.start + gr.count; i++) c.toArray(col, g.index.getX(i) * 3); }
          g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.clearGroups(); return g;
        },
        /** Many copies in one draw: an InstancedMesh (+ its outline, which follows it) for a model with no joints.
         *  Use setMatrixAt / instanceMatrix.needsUpdate / count as usual; setColorAt tints every part. */
        instanced(name, count, colors = {}) {
          const src = models[name]; if (!src) return null;
          const body = src.children.find((c) => c.isMesh && !c.userData.outline), line = src.children.find((c) => c.userData?.outline);
          const im = new THREE.InstancedMesh(body.geometry, body.userData.mats.map((n) => modelMaterial(n, colors[n] ?? base[n] ?? 0xffffff)), count);
          im.frustumCulled = false; im.castShadow = true;
          if (line) {
            const ol = new THREE.InstancedMesh(line.geometry, OUTLINE, count); ol.instanceMatrix = im.instanceMatrix; ol.frustumCulled = false;
            ol.userData.outline = true; ol.onBeforeRender = () => { ol.count = im.count; }; im.add(ol);
          }
          return im;
        },
        dispose() { for (const g of geos) g.dispose(); geos.clear(); },
      });
    }, undefined, reject);
  });
}
