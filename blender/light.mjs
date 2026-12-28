// Thins out the finished meshes part by part and writes them as .glb: node light.mjs <parts folder> <output folder> <largest error> <meshoptimizer folder> names…
import fs from 'fs'; import { pathToFileURL } from 'url';
const [, , from, to, EPS, lib, ...names] = process.argv, eps = +EPS; const { MeshoptSimplifier: M } = await import(pathToFileURL(lib + '/index.js').href); await M.ready;
for (const name of names) {
  const meta = JSON.parse(fs.readFileSync(`${from}/${name}.parts.json`)), raw = fs.readFileSync(`${from}/${name}.parts.bin`), buf = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length), groups = {};
  let before = 0, after = 0;
  for (const q of meta.parts) {
    const far = eps < .003 ? q.near ?? 1 : q.far ?? 1; if (!far) continue; // near for the detailed version, far for the light one: 0 leaves a part out, less than 1 lets it lose more
    const f = ([at, n], T = Float32Array) => new T(buf, at, n), P = f(q.P), N = f(q.N), C = f(q.C), I = f(q.I, Uint32Array), n = P.length / 3; before += I.length / 3;
    let lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], P[i]); hi[i % 3] = Math.max(hi[i % 3], P[i]); } const size = Math.max(...hi.map((h, i) => h - lo[i]));
    const A = new Float32Array(n * 6); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { A[i * 6 + k] = N[i * 3 + k]; A[i * 6 + 3 + k] = C[i * 3 + k]; }
    const e = Math.min(eps, size * .02), wn = eps * 9 / size * far, wc = (eps < .003 ? eps * 400 : eps * 40) / size * far; // small things keep their shape too
    const [J] = M.simplifyWithAttributes(I, P, 3, A, 6, [wn, wn, wn, wc, wc, wc], null, 0, e / size, []);
    after += J.length / 3; const seen = new Map(), idx = new Uint32Array(J.length); for (let i = 0; i < J.length; i++) { let v = seen.get(J[i]); if (v === undefined) seen.set(J[i], v = seen.size); idx[i] = v; }
    const keep = [...seen.keys()], pick = a => { const o = new Float32Array(keep.length * 3); keep.forEach((v, i) => { o[i * 3] = a[v * 3]; o[i * 3 + 1] = a[v * 3 + 1]; o[i * 3 + 2] = a[v * 3 + 2]; }); return o; };
    const morph = q.M.map(m => ({ name: m.name, P: pick(f(m.P)), N: pick(f(m.N)) })), key = q.mat + '|' + morph.map(m => m.name);
    ((groups[q.group] ??= {})[key] ??= []).push({ P: pick(P), N: pick(N), C: pick(C), I: idx, morph });
  }
  const g = { asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: meta.mats.map(m => ({ name: m.name, pbrMetallicRoughness: { roughnessFactor: m.rough, metallicFactor: m.metal, baseColorFactor: [1, 1, 1, m.alpha] }, ...(m.alpha < 1 && { alphaMode: 'BLEND' }) })), accessors: [], bufferViews: [], buffers: [] }, chunks = []; let at = 0;
  const put = (a, type, target, box) => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); chunks.push(b); g.bufferViews.push({ buffer: 0, byteOffset: at, byteLength: b.length, target }); at += b.length; const w = type === 'SCALAR' ? 1 : 3, c = { bufferView: g.bufferViews.length - 1, componentType: a instanceof Uint32Array ? 5125 : 5126, count: a.length / w, type }; if (box) { c.min = [Infinity, Infinity, Infinity]; c.max = [-Infinity, -Infinity, -Infinity]; for (let i = 0; i < a.length; i++) { c.min[i % 3] = Math.min(c.min[i % 3], a[i]); c.max[i % 3] = Math.max(c.max[i % 3], a[i]); } } return g.accessors.push(c) - 1; };
  const cat = (l, T = Float32Array) => { const o = new T(l.reduce((s, a) => s + a.length, 0)); let i = 0; for (const a of l) { o.set(a, i); i += a.length; } return o; };
  for (const [group, sets] of Object.entries(groups)) {
    const kids = []; g.scenes[0].nodes.push(g.nodes.push({ name: group, children: kids }) - 1);
    for (const [key, list] of Object.entries(sets)) {
      let o = 0; const I = cat(list.map(q => { const r = q.I.map(v => v + o); o += q.P.length / 3; return r; }), Uint32Array), p = { attributes: { POSITION: put(cat(list.map(q => q.P)), 'VEC3', 34962, true), NORMAL: put(cat(list.map(q => q.N)), 'VEC3', 34962), COLOR_0: put(cat(list.map(q => q.C)), 'VEC3', 34962) }, indices: put(I, 'SCALAR', 34963), material: +key.split('|')[0] };
      const m = list[0].morph.map((_, k) => ({ POSITION: put(cat(list.map(q => q.morph[k].P)), 'VEC3', 34962, true), NORMAL: put(cat(list.map(q => q.morph[k].N)), 'VEC3', 34962) })); if (m.length) p.targets = m;
      kids.push(g.nodes.push({ name: `${group}_${kids.length}`, mesh: g.meshes.push({ primitives: [p], ...(m.length && { weights: m.map(() => 0), extras: { targetNames: list[0].morph.map(q => q.name) } }) }) - 1 }) - 1);
    }
  }
  const bin = Buffer.concat(chunks); g.buffers = [{ byteLength: bin.length }]; let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]);
  const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.writeUInt32LE(0x46546C67, 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + bin.length, 8); h.writeUInt32LE(j.length, 12); h.writeUInt32LE(0x4E4F534A, 16); h2.writeUInt32LE(bin.length, 0); h2.writeUInt32LE(0x004E4942, 4);
  fs.mkdirSync(to, { recursive: true }); fs.writeFileSync(`${to}/${name}.glb`, Buffer.concat([h, j, h2, bin])); console.log(name, before / 1000 | 0, 'k ->', after / 1000 | 0, 'k');
}
