import fs from 'fs'; import { MPEGDecoder } from 'mpg123-decoder';
export const SR = 32000;
export async function load(file) { const d = new MPEGDecoder(); await d.ready; const { channelData: c, sampleRate: r } = d.decode(new Uint8Array(fs.readFileSync(file))); d.free();
  let same = 0; if (c[1]) for (let i = 0; i < c[0].length; i += 7) same += c[0][i] * c[1][i];
  const m = c[0].map((v, i) => c[1] && same > 0 ? (v + c[1][i]) / 2 : v), n = Math.floor(m.length * SR / r), o = new Float32Array(n), k = r / SR;
  // simple windowed-sinc resample
  const f = Math.min(1, 1 / k) * .95; for (let i = 0; i < n; i++) { const x = i * k, a = Math.floor(x); let s = 0; for (let j = a - 15; j <= a + 16; j++) { const u = x - j, w = .5 + .5 * Math.cos(Math.PI * u / 17); s += (m[j] || 0) * w * (u ? Math.sin(Math.PI * f * u) / (Math.PI * u) : f); } o[i] = s; }
  return o; }
// pitch at one place: normalised autocorrelation
export function pitch(x, at, lo = 70, hi = 900) { const n = Math.floor(SR * .032), a = Math.max(0, at - n); if (a + 3 * n > x.length) return [0, 0, 0]; let e0 = 1e-9; for (let i = 0; i < n; i++) e0 += x[a + i] ** 2;
  const r = []; let best = 0; const L0 = Math.floor(SR / hi), L1 = Math.ceil(SR / lo); for (let L = L0; L <= L1; L++) { let s = 0, e = 1e-9; for (let i = 0; i < n; i++) { s += x[a + i] * x[a + i + L]; e += x[a + i + L] ** 2; } r[L] = s / Math.sqrt(e0 * e); if (r[L] > best) best = r[L]; }
  for (let L = L0 + 1; L < L1; L++) if (r[L] > best * .93 && r[L] >= r[L - 1] && r[L] >= r[L + 1]) return [SR / L, r[L], Math.sqrt(e0 / n)]; return [0, best, Math.sqrt(e0 / n)]; }
