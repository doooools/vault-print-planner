// Makes src/scale-objects.json, the objects for scale of the 3D view (Dols, 2026-12-01: "des assets for scale… une
// chaise, une table, un établi, un mur, un bureau, un meuble TV… il faudra évidemment une banane aussi"; "ne génère pas
// les modèles mais télécharge-les sur des sites ou dans des banques open source"). Each is a free model downloaded from
// its bank (OBJECTS below: where, who, which licence), read as it is, simplified, its colours taken from its own
// textures at each corner, and packed small for the page (build.py embeds it as window.SCALE_OBJECTS; the page decodes
// one only when it is first put in the view). The downloads themselves are not committed (tools/check.py refuses mesh
// files): download them again from the addresses below into one folder, each in the subfolder named by `file`.
//
//   npm install --prefix <dir> @gltf-transform/core@4 meshoptimizer@1.3.0 jpeg-js@0.4.4 pngjs@7
//   node tools/scale_objects.mjs --modules <dir>/node_modules --from <downloads> [--only chair,banana]
//
// Poly Haven's models: https://api.polyhaven.com/files/<id> → gltf["1k"].gltf: the .gltf, its .bin and its textures
// (the "include" list), in <downloads>/<id>/. Kenney's Furniture Kit: the zip from https://kenney.nl/assets/furniture-kit,
// unzipped in <downloads>/kenney-furniture-kit/; its Survival Kit (https://kenney.nl/assets/survival-kit) in
// <downloads>/kenney-survival-kit/.
//
// The object's frame is the 3D view's: mm, x to the right, y up, z towards the viewer (its front faces +z), the
// middle of its footprint at the origin, standing on y = 0. Sizes are the bank's own (Poly Haven's models are measured
// in metres) or, for a model with no real size (Kenney), scaled to the height in `height` or stretched to `size`.
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import { pathToFileURL } from 'url';

const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const args = process.argv.slice(2), opt = { modules: null, from: null, only: null, out: path.join(here, '..', 'src', 'scale-objects.json') };
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--modules') opt.modules = args[++i];
  else if (args[i] === '--from') opt.from = args[++i];
  else if (args[i] === '--only') opt.only = args[++i].split(',');
  else if (args[i] === '--out') opt.out = args[++i];
}
if (!opt.modules || !opt.from) { console.error('usage: node tools/scale_objects.mjs --modules <dir>/node_modules --from <downloads> [--only id,id]'); process.exit(2); }
const need = async (p, file) => import(pathToFileURL(path.join(opt.modules, p, file)).href);

// The objects, in the order the menu lists them. file: the model in the downloads; nodes: only the nodes whose name
// matches (one banana of Poly Haven's five); turn: quarter turns about y (counterclockwise seen from above) to face
// +z; height: mm, for a model with no real size; tris: how many triangles to keep at most.
const POLYHAVEN = 'CC0 1.0', PH = id => `https://polyhaven.com/a/${id}`;
const OBJECTS = [
  // an indoor chair (Dols, 2026-12-02: the monobloc was an outdoor one)
  { id: 'chair', label: 'Chair', what: 'Dining chair', file: 'dining_chair_02/dining_chair_02_1k.gltf',
    src: PH('dining_chair_02'), author: 'James Ray Cock', bank: 'Poly Haven', licence: POLYHAVEN, tris: 1200 },
  { id: 'table', label: 'Table', what: 'Wooden table', file: 'wooden_table_02/wooden_table_02_1k.gltf',
    src: PH('wooden_table_02'), author: 'Serhii Khromov', bank: 'Poly Haven', licence: POLYHAVEN, tris: 2000 },
  // the simplest one (Dols, 2026-12-02: "il faut juste qu'il soit le plus simple possible"): the bench alone (its paper
  // and hammer left out), square and with no real size in the model: stretched to a workbench's 1500 × 700 × 900 mm
  { id: 'workbench', label: 'Workbench', what: 'Plain workbench', file: 'kenney-survival-kit/Models/GLB format/workbench.glb',
    nodes: /^workbench$/, size: [1500, 700, 900],
    src: 'https://kenney.nl/assets/survival-kit', author: 'Kenney', bank: 'Kenney', licence: 'CC0 1.0', tris: 2000 },
  { id: 'wall', label: 'Wall', what: 'Wall', file: 'kenney-furniture-kit/Models/GLTF format/wall.glb', height: 2500,
    src: 'https://kenney.nl/assets/furniture-kit', author: 'Kenney', bank: 'Kenney', licence: 'CC0 1.0', tris: 500 },
  { id: 'desk', label: 'Desk', what: 'Metal office desk', file: 'metal_office_desk/metal_office_desk_1k.gltf',
    src: PH('metal_office_desk'), author: 'Ulan Cabanilla', bank: 'Poly Haven', licence: POLYHAVEN, tris: 1500 },
  { id: 'tvstand', label: 'TV stand', what: 'Low wooden cabinet', file: 'modern_wooden_cabinet/modern_wooden_cabinet_1k.gltf',
    src: PH('modern_wooden_cabinet'), author: 'Patrik Pangerl', bank: 'Poly Haven', licence: POLYHAVEN, tris: 1500 },
  // its glTF is in tenths of metres: sized to Poly Haven's own dimensions (info.json, 1097 × 502 × 2140.5 mm)
  { id: 'shelves', label: 'Steel shelves', what: 'Steel frame shelves', file: 'steel_frame_shelves_01/steel_frame_shelves_01_1k.gltf', height: 2140.5,
    src: PH('steel_frame_shelves_01'), author: 'James Ray Cock', bank: 'Poly Haven', licence: POLYHAVEN, tris: 1200 },
  { id: 'banana', label: 'Banana', what: 'Banana, for scale', file: 'bananas/bananas_1k.gltf', nodes: /^bananas_a$/,
    src: PH('bananas'), author: 'Alexander Shulha', bank: 'Poly Haven', licence: POLYHAVEN, tris: 600 },
];
const LICENCES = { 'CC0 1.0': 'https://creativecommons.org/publicdomain/zero/1.0/', 'CC BY 3.0': 'https://creativecommons.org/licenses/by/3.0/' };

const { NodeIO } = await need('@gltf-transform/core', 'dist/index.js');
const { MeshoptSimplifier } = await need('meshoptimizer', 'index.js');
const jpeg = (await need('jpeg-js', 'index.js')).default;
const { PNG } = (await need('pngjs', 'lib/png.js')).default;
await MeshoptSimplifier.ready;

const io = new NodeIO();
// A texture as RGBA pixels, once per image
const images = new Map();
const pixels = tex => {
  if (!tex) return null;
  if (images.has(tex)) return images.get(tex);
  const buf = Buffer.from(tex.getImage()), mime = tex.getMimeType();
  let img = null;
  if (/png/.test(mime)) { const p = PNG.sync.read(buf); img = { w: p.width, h: p.height, d: p.data }; }
  else if (/jpe?g/.test(mime)) { const j = jpeg.decode(buf, { useTArray: true, maxMemoryUsageInMB: 1024 }); img = { w: j.width, h: j.height, d: j.data }; }
  images.set(tex, img);
  return img;
};
// The texture's colour at (u, v), averaged over a few texels around it (sRGB 0..1)
const sample = (img, u, v) => {
  u -= Math.floor(u); v -= Math.floor(v);
  const out = [0, 0, 0];
  let n = 0;
  for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
    const x = Math.min(img.w - 1, Math.max(0, Math.floor(u * img.w) + dx * 2)), y = Math.min(img.h - 1, Math.max(0, Math.floor(v * img.h) + dy * 2)), k = (y * img.w + x) * 4;
    out[0] += img.d[k]; out[1] += img.d[k + 1]; out[2] += img.d[k + 2]; n++;
  }
  return out.map(c => c / n / 255);
};
const mul = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
const mulN = (m, x, y, z) => { const a = [m[0] * x + m[4] * y + m[8] * z, m[1] * x + m[5] * y + m[9] * z, m[2] * x + m[6] * y + m[10] * z], l = Math.hypot(...a) || 1; return a.map(c => c / l); };
const lin = c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4, srgb = c => c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055;

async function make(o) {
  const file = path.join(opt.from, o.file), doc = await io.read(file), scene = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
  const P = [], N = [], C = [], I = [];
  scene.traverse(node => {
    const mesh = node.getMesh(); if (!mesh) return;
    if (o.nodes && !o.nodes.test(node.getName())) return;
    const m = node.getWorldMatrix(), det = m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]);
    for (const prim of mesh.listPrimitives()) {
      if (prim.getMode() !== 4) continue; // triangles only
      const pos = prim.getAttribute('POSITION'), nrm = prim.getAttribute('NORMAL'), uv = prim.getAttribute('TEXCOORD_0'), vc = prim.getAttribute('COLOR_0'), idx = prim.getIndices();
      const mat = prim.getMaterial(), f = mat ? mat.getBaseColorFactor() : [1, 1, 1, 1], tex = mat ? mat.getBaseColorTexture() : null;
      const img = tex && uv ? pixels(tex) : null, base = P.length / 3, a = [], b = [], c = [];
      for (let i = 0; i < pos.getCount(); i++) {
        pos.getElement(i, a); P.push(...mul(m, ...a));
        if (nrm) { nrm.getElement(i, b); N.push(...mulN(m, ...b)); } else N.push(0, 1, 0);
        // the colour: the material's factor (linear) times its texture (sRGB) and its vertex colours, kept as sRGB
        let col = [srgb(f[0]), srgb(f[1]), srgb(f[2])];
        if (img) { uv.getElement(i, c); const s = sample(img, c[0], c[1]); col = col.map((x, k) => srgb(lin(x) * lin(s[k]))); }
        if (vc) { const d = []; vc.getElement(i, d); col = col.map((x, k) => srgb(lin(x) * d[k])); }
        C.push(...col);
      }
      const n = idx ? idx.getCount() : pos.getCount();
      for (let i = 0; i + 2 < n; i += 3) {
        const t = idx ? [idx.getScalar(i), idx.getScalar(i + 1), idx.getScalar(i + 2)] : [i, i + 1, i + 2];
        if (det < 0) t.reverse();
        I.push(...t.map(x => x + base));
      }
    }
  });
  if (!I.length) throw new Error(`${o.id}: no triangles in ${o.file}`);
  // Turned to face +z, then sized: Poly Haven's metres to mm, or to the height asked
  const turn = (o.turn || 0) * Math.PI / 2, cs = Math.cos(turn), sn = Math.sin(turn);
  for (let i = 0; i < P.length; i += 3) {
    const x = P[i], z = P[i + 2]; P[i] = x * cs + z * sn; P[i + 2] = -x * sn + z * cs;
    const nx = N[i], nz = N[i + 2]; N[i] = nx * cs + nz * sn; N[i + 2] = -nx * sn + nz * cs;
  }
  const box = (pts) => { const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity]; for (let i = 0; i < pts.length; i += 3) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], pts[i + k]); hi[k] = Math.max(hi[k], pts[i + k]); } return [lo, hi]; };
  let [lo, hi] = box(P);
  const s = o.height ? o.height / (hi[1] - lo[1]) : 1000;
  // `size` [w, d, h] mm stretches a model with no real size to a real one (Kenney's square workbench)
  const k = o.size ? [o.size[0] / (hi[0] - lo[0]), o.size[2] / (hi[1] - lo[1]), o.size[1] / (hi[2] - lo[2])] : [s, s, s];
  const cx = (lo[0] + hi[0]) / 2, cz = (lo[2] + hi[2]) / 2;
  for (let i = 0; i < P.length; i += 3) {
    P[i] = (P[i] - cx) * k[0]; P[i + 1] = (P[i + 1] - lo[1]) * k[1]; P[i + 2] = (P[i + 2] - cz) * k[2];
    if (o.size) { const n = [N[i] / k[0], N[i + 1] / k[1], N[i + 2] / k[2]], l = Math.hypot(...n) || 1; N[i] = n[0] / l; N[i + 1] = n[1] / l; N[i + 2] = n[2] / l; }
  }
  // Corners welded where the file writes the same place, normal and colour (texture seams split them), then simplified
  // keeping the shading and the colours
  const key = new Map(), remap = [], V = [];
  for (let i = 0; i < P.length / 3; i++) {
    const k = [0, 1, 2].map(j => Math.round(P[i * 3 + j] * 20)).join(',') + '|' + [0, 1, 2].map(j => Math.round(N[i * 3 + j] * 8)).join(',') + '|' + [0, 1, 2].map(j => Math.round(C[i * 3 + j] * 24)).join(',');
    let v = key.get(k); if (v == null) { v = V.length; key.set(k, v); V.push(i); }
    remap.push(v);
  }
  const pos = new Float32Array(V.length * 3), att = new Float32Array(V.length * 6);
  V.forEach((i, v) => { for (let k = 0; k < 3; k++) { pos[v * 3 + k] = P[i * 3 + k]; att[v * 6 + k] = N[i * 3 + k]; att[v * 6 + 3 + k] = C[i * 3 + k]; } });
  let idx = new Uint32Array(I.map(i => remap[i]));
  idx = idx.filter((_, k, a) => { const t = k - k % 3; return a[t] !== a[t + 1] && a[t + 1] !== a[t + 2] && a[t] !== a[t + 2]; });
  const before = idx.length / 3;
  if (idx.length / 3 > o.tris) {
    let err = 0.002, got = idx;
    for (let k = 0; k < 12 && got.length / 3 > o.tris; k++, err *= 1.8)
      [got] = MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, att, 6, [0.5, 0.5, 0.5, 1, 1, 1], null, o.tris * 3, err, ['Permissive']);
    idx = got;
  }
  // Only the corners kept, in the order they are used
  const used = new Map(), out = [];
  const ix = Uint32Array.from(idx, v => { let u = used.get(v); if (u == null) { u = out.length; used.set(v, u); out.push(v); } return u; });
  const nv = out.length; if (nv > 65535) throw new Error(`${o.id}: ${nv} corners, more than 65535`);
  const pts = new Float32Array(nv * 3); out.forEach((v, j) => pts.set(pos.subarray(v * 3, v * 3 + 3), j * 3));
  [lo, hi] = box(pts);
  // Packed: corners on 16 bits across the box, normals on 8 bits, colours sRGB on 8 bits, triangles on 16 bits; each
  // column written as the difference with the value before it (wrapping), which deflate packs much smaller. The page's
  // scaleGeometry reads it back.
  const buf = Buffer.alloc(nv * 6 + nv * 3 + nv * 3 + ix.length * 2);
  let at = 0;
  for (let k = 0; k < 3; k++) { let was = 0; for (let j = 0; j < nv; j++) { const q = Math.round((pts[j * 3 + k] - lo[k]) / ((hi[k] - lo[k]) || 1) * 65535); buf.writeUInt16LE((q - was + 65536) & 65535, at); at += 2; was = q; } }
  for (let k = 0; k < 3; k++) { let was = 0; for (const v of out) { const q = Math.max(-127, Math.min(127, Math.round(att[v * 6 + k] * 127))) & 255; buf.writeUInt8((q - was + 256) & 255, at++); was = q; } }
  for (let k = 0; k < 3; k++) { let was = 0; for (const v of out) { const q = Math.max(0, Math.min(255, Math.round(att[v * 6 + 3 + k] * 255))); buf.writeUInt8((q - was + 256) & 255, at++); was = q; } }
  { let was = 0; for (const v of ix) { buf.writeUInt16LE((v - was + 65536) & 65535, at); at += 2; was = v; } }
  const data = zlib.deflateRawSync(buf, { level: 9 }).toString('base64');
  const r1 = x => Math.round(x * 10) / 10;
  console.log(`${o.id}: ${before} → ${ix.length / 3} triangles, ${nv} corners, ${r1(hi[0] - lo[0])} × ${r1(hi[2] - lo[2])} × ${r1(hi[1] - lo[1])} mm, ${data.length} characters`);
  return { id: o.id, label: o.label, what: o.what, size: [r1(hi[0] - lo[0]), r1(hi[2] - lo[2]), r1(hi[1] - lo[1])], box: [...lo, ...hi].map(r1),
    nv, nt: ix.length / 3, data, src: o.src, author: o.author, bank: o.bank, licence: o.licence, licenceUrl: LICENCES[o.licence] };
}

const old = fs.existsSync(opt.out) ? JSON.parse(fs.readFileSync(opt.out, 'utf8')).objects : [];
const objects = [];
for (const o of OBJECTS) {
  if (opt.only && !opt.only.includes(o.id)) { const k = old.find(x => x.id === o.id); if (k) objects.push(k); continue; }
  objects.push(await make(o));
}
fs.writeFileSync(opt.out, JSON.stringify({ note: 'Made by tools/scale_objects.mjs from the models it lists: free models (CC0, or CC BY with the credit shown in About), not USSA\'s.', objects }, null, 0).replace(/\},\{"id"/g, '},\n{"id"') + '\n');
console.log(`wrote ${opt.out}`);
