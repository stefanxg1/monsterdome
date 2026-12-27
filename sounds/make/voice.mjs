// Turns one second of a real recorded voice into the voices of 25 monsters: takes the vocal cords out of the recording (what is left without the shape of the mouth),
// plays them at a new pitch and sends them through a mouth of another size and shape
import { load, SR } from './lib.mjs';
export { SR }; const PI2 = Math.PI * 2, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
let seed = 7; export const reseed = n => { seed = n; }; export const rnd = () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; const any = (a, b) => a + (b - a) * rnd();

// ── the vocal cords of the recording
let cords = null;
export async function learn(file, from, to, hz) {
  const x = (await load(file)).subarray(from * SR, to * SR), P = 34, W = Math.floor(SR * .03), H = W >> 1, out = new Float32Array(x.length), pre = x.map((v, i) => v - .9 * (x[i - 1] || 0));
  for (let a = 0; a + W < x.length; a += H) {
    const r = []; for (let k = 0; k <= P; k++) { let s = 0; for (let i = k; i < W; i++) s += pre[a + i] * pre[a + i - k] * (.5 - .5 * Math.cos(PI2 * i / W)) * (.5 - .5 * Math.cos(PI2 * (i - k) / W)); r[k] = s; } r[0] *= 1.0005;
    let e = r[0], c = [1]; for (let i = 1; i <= P; i++) { let s = r[i]; for (let j = 1; j < i; j++) s += c[j] * r[i - j]; const k = -s / e, d = c.slice(); for (let j = 1; j < i; j++) d[j] = c[j] + k * c[i - j]; d[i] = k; c = d; e *= 1 - k * k; }
    for (let i = 0; i < W; i++) { let s = 0; for (let j = 0; j <= P; j++) s += c[j] * (pre[a + i - j] || 0); out[a + i] += s * (.5 - .5 * Math.cos(PI2 * i / W)); }
  }
  // where every swing starts: the base tone alone, forwards and backwards so it stays in place, crossing zero
  const T = SR / hz, band = d => { const w = PI2 * hz / SR, al = Math.sin(w) / 16, a0 = 1 + al; let x1 = 0, x2 = 0, y1 = 0, y2 = 0; return d.map(v => { const y = (al * v - al * x2 + 2 * Math.cos(w) * y1 - (1 - al) * y2) / a0; x2 = x1; x1 = v; y2 = y1; y1 = y; return y; }); };
  const base = band(band(Float64Array.from(x)).reverse()).reverse(), marks = []; for (let i = W; i < base.length - W; i++) if (base[i - 1] < 0 && base[i] >= 0) marks.push(i - base[i] / (base[i] - base[i - 1]));
  const C = Math.ceil(T), cut = m => Float32Array.from({ length: C * 2 + 1 }, (_, i) => { const q = m - C + i, k = Math.floor(q); return mix(out[k] || 0, out[k + 1] || 0, q - k); }), raw = marks.slice(1, -1).filter((m, i) => Math.abs(m - marks[i] - T) < T * .12 && Math.abs(marks[i + 2] - m - T) < T * .12).map(cut), near = 14, grains = [];
  for (let i = near; i < raw.length - near; i++) { const g = new Float32Array(C * 2 + 1); for (let j = -near; j <= near; j++) for (let k = 0; k < g.length; k++) g[k] += raw[i + j][k]; grains.push(g); } // neighbours together: what they share is the voice, the rest is the crowd behind it
  let top = 0, at = 0; const mean = new Float32Array(C * 2 + 1); for (const g of grains) g.forEach((v, i) => { mean[i] += v; }); for (let i = C >> 1; i < C * 1.5; i++) if (Math.abs(mean[i]) > top) { top = Math.abs(mean[i]); at = i; } // the snap goes to the middle
  const shift = at - C, sign = Math.sign(mean[at]); cords = { T: C, grains: grains.map(g => { const h = Float32Array.from(g, (_, i) => (g[i + shift] ?? 0) * sign); let e = 0, dc = 0; for (const v of h) dc += v / h.length; for (const v of h) e += (v - dc) ** 2; e = Math.sqrt(e / h.length); return h.map(v => (v - dc) / e); }) };
  return { grains: grains.length, shift, hz: marks.slice(1).map((m, i) => Math.round(SR / (m - marks[i]))).filter((_, i) => i % 15 === 0), snap: +(top / Math.sqrt(mean.reduce((s, v) => s + v * v, 0) / mean.length)).toFixed(2) };
}

// ── mouths: where the four strongest tones of each vowel are, for an adult
const V = { a: [760, 1200, 2550, 3500], o: [530, 880, 2450, 3400], u: [330, 850, 2250, 3300], i: [300, 2250, 3000, 3700], e: [500, 1850, 2550, 3500], A: [680, 1700, 2450, 3500], U: [620, 1200, 2400, 3400], q: [450, 1450, 2300, 3300], r: [420, 1250, 1600, 3300], l: [380, 1100, 2700, 3500], m: [270, 1000, 2100, 3000], n: [280, 1500, 2400, 3200] };
// One syllable: [text, seconds, [pitch at the start, middle, end], loudness, gap after]. Text: opening sounds, a vowel and maybe a second one it slides to, a closing m or n
export function script(list, { drawl = 1 } = {}) {
  const K = []; let t = .02; // keys: t, vowel, amp, pitch, breath, noise, nasal, trill
  const key = (t, o) => K.push({ t, amp: 0, breath: 0, puff: 0, nasal: 0, trill: 0, ...o });
  for (const [text, sec0, p, loud = 1, gap = .02] of list) {
    const sec = sec0 * drawl, m = /^([^aeiouAUq]*)([aeiouAUq]+)([mn]?)(!?)$/.exec(text); if (!m) throw text; const [, on, vow, off, stop] = m; let a = t; const [p0, p1, p2] = p, v1 = vow[0], v2 = vow[vow.length - 1];
    key(a, { v: v1, f: p0 });
    for (const c of on) {
      if (c === 'w') { key(a += .012, { v: 'u', f: p0, amp: .35 * loud }); key(a += .055, { v: 'u', f: mix(p0, p1, .25), amp: .6 * loud }); }
      if (c === 'y') { key(a += .012, { v: 'i', f: p0, amp: .4 * loud }); key(a += .05, { v: 'i', f: mix(p0, p1, .25), amp: .65 * loud }); }
      if (c === 'h') { key(a += .02, { v: v1, f: p0, amp: .04, breath: .5 * loud }); key(a += .035, { v: v1, f: p0, amp: .1 * loud, breath: .45 * loud }); }
      if (c === 'm' || c === 'n') { key(a += .015, { v: c, f: p0, amp: .4 * loud, nasal: 1 }); key(a += .06, { v: c, f: mix(p0, p1, .3), amp: .5 * loud, nasal: 1 }); }
      if (c === 'l') { key(a += .015, { v: 'l', f: p0, amp: .4 * loud }); key(a += .05, { v: 'l', f: mix(p0, p1, .3), amp: .55 * loud }); }
      if (c === 'r') { key(a += .015, { v: 'r', f: p0, amp: .45 * loud, trill: 1 }); key(a += .11, { v: 'r', f: mix(p0, p1, .3), amp: .6 * loud, trill: 1 }); }
      if (c === 'b' || c === 'g') { key(a += .01, { v: 'u', f: p0, amp: .12 * loud }); key(a += .03, { v: c === 'g' ? 'i' : 'u', f: p0, amp: .12 * loud }); key(a += .006, { v: c === 'g' ? 'e' : 'u', f: p0, amp: .6 * loud, puff: .25 * loud }); }
      if (c === 'p' || c === 'k') { key(a += .015, { v: 'u', f: p0 }); key(a += .004, { v: c === 'k' ? 'e' : 'u', f: p0, puff: .5 * loud }); key(a += .018, { v: v1, f: p0, amp: .2 * loud, breath: .3 * loud }); }
      if (c === 's') { key(a += .02, { v: 'i', f: p0, puff: .22 * loud }); key(a += .05, { v: 'i', f: p0, puff: .22 * loud }); }
    }
    const end = Math.max(t + sec, a + .06); key(a += Math.min(.035, (end - a) * .3), { v: v1, f: mix(p0, p1, .7), amp: loud }); key(mix(a, end, .4), { v: v1, f: p1, amp: loud });
    if (off) { key(mix(a, end, .7), { v: v2, f: mix(p1, p2, .5), amp: .85 * loud }); key(mix(a, end, .8), { v: off, f: mix(p1, p2, .7), amp: .55 * loud, nasal: 1 }); key(end - .04, { v: off, f: p2, amp: .4 * loud, nasal: 1 }); } else if (stop) key(end - .018, { v: v2, f: p2, amp: .9 * loud }); else key(mix(a, end, .75), { v: v2, f: mix(p1, p2, .65), amp: .75 * loud });
    key(end, { v: off || v2, f: p2 }); t = end + gap; key(t - .001, { v: off || v2, f: p2 });
  }
  return { K, sec: t + .06 };
}
const biquad = () => ({ x1: 0, x2: 0, y1: 0, y2: 0 });
export function speak({ K, sec }, m) { // m: hz, size (of the mouth, 1 is an adult, more is smaller), soft (cut off above), air, growl [times a second, how deep], shake [..], wah [..], crack
  const n = Math.ceil(sec * SR), o = new Float32Array(n), src = new Float32Array(n), wind = new Float32Array(n), { hz, size, soft = 5200, air = .05, growl, shake, wah, crack = 0, nose = 0, sharp = 1 } = m;
  let k = 0; const now = t => { while (k < K.length - 2 && K[k + 1].t <= t) k++; const a = K[k], b = K[Math.min(k + 1, K.length - 1)], u = clamp((t - a.t) / Math.max(1e-4, b.t - a.t), 0, 1), s = u * u * (3 - 2 * u); return [a, b, s]; };
  // cords
  const drift = [any(0, 6), any(0, 6)], fNow = t => { const [a, b, s] = now(t); return hz * a.f * (b.f / a.f) ** s * (1 + .012 * Math.sin(t * 9 + drift[0]) + .008 * Math.sin(t * 23 + drift[1])) * (shake ? 1 + shake[1] * .35 * Math.sin(PI2 * shake[0] * t) : 1); };
  let e = 0, g = rnd() * cords.grains.length | 0, odd = 0; while (e < n) {
    const f = fNow(e / SR), T = SR / f, half = Math.min(cords.T, T), G = cords.grains[g]; g = clamp(g + (rnd() < .5 ? 1 : -1), 0, cords.grains.length - 1);
    const power = Math.sqrt(T / cords.T) * (crack && (odd ^= 1) ? 1 - crack * any(.6, 1) : 1), c = Math.round(e), frac = e - c;
    for (let i = -Math.floor(half); i <= half; i++) { const j = c + i; if (j < 0 || j >= n) continue; const q = i - frac + cords.T, a = Math.floor(q), v = mix(G[a] || 0, G[a + 1] || 0, q - a); src[j] += v * power * (.5 + .5 * Math.cos(Math.PI * (i - frac) / (half + 1))); }
    e += T * (1 + (crack ? any(-.05, .05) * crack : 0));
  }
  k = 0; let l1 = 0, l2 = 0, w1 = 0; const F = [0, 1, 2, 3].map(biquad), N = biquad(), tilt = 1 - Math.exp(-PI2 * Math.max(700, hz * 2.6) / SR), top = 1 - Math.exp(-PI2 * soft / SR), BW = [90, 110, 170, 250]; let s1 = 0, s2 = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR, [a, b, s] = now(t), amp = mix(a.amp, b.amp, s), breath = mix(a.breath, b.breath, s), puff = mix(a.puff, b.puff, s), nasal = Math.max(nose, mix(a.nasal, b.nasal, s)), trill = mix(a.trill, b.trill, s);
    l1 += tilt * (src[i] - l1); const white = rnd() * 2 - 1; w1 += .5 * (white - w1);
    let am = 1; if (growl) am *= 1 - growl[1] * (.5 + .5 * Math.sin(PI2 * growl[0] * t + Math.sin(t * 31))); if (shake) am *= 1 - shake[1] * (.5 + .5 * Math.sin(PI2 * shake[0] * t)); if (trill > .02) am *= 1 - trill * .75 * (.5 + .5 * Math.sin(PI2 * 27 * t));
    let v = (l1 * 3 * amp + (white - w1 * .4) * (breath * .5 + amp * air) + white * puff * .8) * am;
    const wide = wah ? 1 + wah[1] * Math.sin(PI2 * wah[0] * t) : 1;
    for (let q = 0; q < 4; q++) { // four tuned tubes one after another
      const fr = Math.min(SR * .46, mix(V[a.v][q], V[b.v][q], s) * size * (q < 2 ? wide : 1)), bw = BW[q] * Math.sqrt(size) * (1 + nasal * 1.2) * sharp, C = -Math.exp(-PI2 * bw / SR), B = 2 * Math.exp(-Math.PI * bw / SR) * Math.cos(PI2 * fr / SR), A = 1 - B - C, z = F[q], y = A * v + B * z.y1 + C * z.y2; z.y2 = z.y1; z.y1 = y; v = y;
    }
    s1 += top * (v - s1); s2 += top * (s1 - s2); o[i] = nasal ? mix(s2, s1 * .5 + s2 * .3, nasal * .3) : s2;
  }
  for (let j = 0; j < 2; j++) { const c = 1 - Math.exp(-PI2 * hz * .5 / SR); let y = 0; for (let i = 0; i < n; i++) { y += c * (o[i] - y); o[i] -= y; } } // no rumble below the voice
  return o;
}
