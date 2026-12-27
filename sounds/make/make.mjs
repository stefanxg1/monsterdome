// Makes the voices and body sounds of all monsters. In this folder: npm i mpg123-decoder @breezystack/lamejs, then node make.mjs (or node make.mjs Goo,Jelly)
import { learn, script, speak, reseed, rnd, SR } from './voice.mjs'; import { load } from './lib.mjs'; import { CAST } from './cast.mjs'; import fs from 'fs'; import lame from '@breezystack/lamejs';
const SRC = "..", OUT = "../voices", only = process.argv[2]?.split(','); fs.mkdirSync(OUT, { recursive: true });
const HOP = .48, lerp = (a, b, t) => a + (b - a) * t, tau = 2 * Math.PI, clip = {}; for (const f of ['twang', 'wobble', 'splat', 'splash', 'bonk', 'bonk2', 'confetti', 'sparkle', 'zip', 'toy1', 'whistleup']) { const x = await load(`${SRC}/${f}.mp3`); let top = 0, a = 0; for (const v of x) top = Math.max(top, Math.abs(v)); while (Math.abs(x[a]) < top * .04) a++; let e = 0; const n = Math.min(x.length - a, SR * .3); for (let i = a; i < a + n; i++) e += x[i] ** 2; const g = .2 / Math.sqrt(e / n); clip[f] = x.subarray(a).map(v => v * g); }
await learn("voice.mp3", .78, 1.75, 353);
const low = (x, hz, n = 2) => { const k = 1 - Math.exp(-tau * hz / SR); for (let j = 0; j < n; j++) { let y = 0; for (let i = 0; i < x.length; i++) x[i] = y += k * (x[i] - y); } return x; }, high = (x, hz) => { const y = low(x.slice(), hz, 1); return x.map((v, i) => v - y[i]); };
const add = (o, x, at = 0, v = 1) => { at = at * SR | 0; for (let i = 0; i < x.length && at + i < o.length; i++) o[at + i] += x[i] * v; return o; }, room = sec => new Float32Array(sec * SR | 0);
// a real recording at a speed that bends from r0 to r1, cut to a length, softened
function bend(name, r0, r1, sec, { lo, hi, soft = .004 } = {}) { const s = clip[name], o = room(sec); let p = 0; for (let i = 0; i < o.length; i++) { const u = i / o.length, k = Math.floor(p), f = p - k; o[i] = ((s[k] || 0) * (1 - f) + (s[k + 1] || 0) * f) * Math.min(1, i / SR / soft) * Math.min(1, (1 - u) * 2.5) ** 1.5; p += r0 * (r1 / r0) ** u; } if (lo) low(o, lo); return hi ? high(o, hi) : o; }

// ── bodies: [jump, landing, step] of every material; h is how light the monster is
const spring = (h, hi = 1.9, lo = 2600) => bend('twang', h * .85, h * .85 * hi, .34, { lo, soft: .012 }), thump = (h, lo = 700) => bend('bonk2', h * .95, h * .65, .22, { lo, soft: .006 });
const BODY = {
  flesh: h => [mixed(.38, [spring(h), 1], [bend('wobble', h * 1.1, h * 2.2, .3, { lo: 1400 }), .45]), mixed(.36, [thump(h), .7], [bend('twang', h * 1.25, h * .8, .32, { lo: 2000 }), .7]), bend('bonk2', h * 1.3, h, .1, { lo: 900 })],
  fur: h => [mixed(.38, [spring(h, 1.7, 1600), 1], [bend('confetti', .45, .75, .24, { lo: 1100, soft: .02 }), .3]), mixed(.34, [bend('confetti', .5, .3, .26, { lo: 900, soft: .01 }), .7], [thump(h, 500), .7], [bend('twang', h * 1.1, h * .8, .26, { lo: 900 }), .4]), bend('confetti', .6, .5, .09, { lo: 1200 })],
  goo: h => [mixed(.4, [bend('wobble', h * 1.2, h * 2.9, .36, { lo: 2200, soft: .012 }), 1], [bend('splat', h * 1.2, h * 2, .22, { lo: 2600, soft: .02 }), .3]), mixed(.4, [bend('splash', h * .8, h * .6, .28, { lo: 1800 }), .55], [bend('splat', h, h * .7, .3, { lo: 2600 }), .55], [bend('wobble', h * 2, h * 1.1, .36, { lo: 1600 }), .6]), bend('splat', h * 1.7, h * 2.1, .1, { lo: 2600 })],
  stone: h => [mixed(.4, [bend('confetti', .28, .42, .34, { lo: 2000, soft: .03 }), .5], [bend('bonk2', .8, 1.5, .24, { lo: 1400 }), .8], [spring(.62, 1.5, 1100), .7]), mixed(.44, [bend('bonk2', .7, .5, .34), 1.1], [bend('bonk', .42, .36, .2), .5], [bend('confetti', .32, .22, .4, { lo: 2200 }), .5]), mixed(.12, [bend('bonk2', 1.2, 1, .1), 1], [bend('confetti', .5, .4, .1, { lo: 2600 }), .4])],
  ice: h => [mixed(.4, [spring(h), 1], [bend('sparkle', 1.7, 2.3, .36, { hi: 1500, soft: .02 }), .5], [bend('confetti', .9, 1.2, .12, { hi: 500 }), .15]), mixed(.38, [bend('confetti', .9, .6, .2), .5], [bend('sparkle', 2.2, 1.8, .32, { hi: 1800 }), .4], [thump(h), .7]), bend('confetti', 1.1, .9, .08, { hi: 600, lo: 5000 })],
  robot: h => [mixed(.34, [stair(bendable('whistleup', 1.1, 2.6), 6, .3), .8], [bend('zip', 1.2, 1.7, .14, { lo: 3000, soft: .01 }), .35]), mixed(.32, [stair(bendable('whistleup', 1.5, .8), 3, .16), .35], [bend('bonk', .8, .7, .18), .7], [thump(1), .5]), bend('bonk', 1.3, 1.2, .07, { lo: 1800 })],
  leaf: h => [mixed(.38, [spring(h, 1.9, 2000), 1], [bend('confetti', .9, 1.3, .2, { hi: 900, soft: .02 }), .28]), mixed(.34, [bend('bonk', h * .75, h * .6, .2, { lo: 1200 }), .7], [bend('confetti', .8, .6, .26, { hi: 700 }), .3], [thump(h), .5]), bend('confetti', 1.2, 1, .08, { lo: 3500 })],
  cloth: h => [mixed(.36, [spring(h, 1.8, 1700), 1], [bend('zip', .5, .85, .24, { lo: 1500, soft: .02 }), .4]), mixed(.32, [bend('confetti', .55, .35, .22, { lo: 1500, soft: .008 }), .5], [thump(h), .7], [bend('twang', h * 1.1, h * .85, .24, { lo: 1100 }), .4]), bend('confetti', .7, .6, .08, { lo: 1800 })],
  cloud: h => [mixed(.42, [bend('wobble', h * 1.3, h * 2.8, .38, { lo: 1100, soft: .03 }), 1], [bend('confetti', .35, .6, .32, { lo: 1000, soft: .04 }), .4]), mixed(.38, [bend('confetti', .4, .25, .34, { lo: 700, soft: .02 }), .9], [bend('wobble', h * 1.9, h * 1.2, .34, { lo: 800, soft: .02 }), .6]), bend('confetti', .5, .4, .1, { lo: 800 })],
  suit: h => [mixed(.4, [spring(h * .9, 2, 1600), 1], [bend('zip', .7, 1.2, .2, { lo: 2600, soft: .02 }), .3]), mixed(.36, [bend('bonk2', .85, .7, .24, { lo: 900 }), .9], [bend('bonk', .55, .5, .18, { lo: 1200 }), .5]), bend('bonk2', 1.1, .9, .1, { lo: 1100 })],
  felt: h => [mixed(.38, [spring(h, 1.7, 1200), 1], [bend('confetti', .4, .6, .22, { lo: 800, soft: .02 }), .3]), mixed(.32, [bend('confetti', .4, .3, .24, { lo: 600, soft: .01 }), .8], [thump(h, 450), .8]), bend('confetti', .5, .4, .09, { lo: 750 })],
  fire: h => [mixed(.4, [spring(h), 1], [bend('confetti', .5, 1.2, .3, { lo: 3500, hi: 300, soft: .03 }), .35]), mixed(.38, [thump(h), .9], [bend('confetti', .8, .4, .3, { lo: 3000 }), .35], [bend('twang', h * 1.1, h * .8, .26, { lo: 1300 }), .4]), bend('confetti', .8, .6, .09, { lo: 2200 })],
};
function mixed(sec, ...l) { const o = room(sec); for (const [x, v] of l) add(o, x, 0, v); return o; }
const bendable = (name, r0, r1) => u => [clip[name], r0 * (r1 / r0) ** u]; function stair(f, steps, sec) { const o = room(sec); let p = 6000; for (let i = 0; i < o.length; i++) { const u = Math.floor(i / o.length * steps) / steps, w = i / o.length * steps % 1, [s, r] = f(u); const k = p | 0; o[i] = (s[k] || 0) * Math.min(1, w * 12) * Math.min(1, (1 - w) * 6); p += r; } return o; }

// ── what the material does to a voice
const comb = (x, hz, back) => { const d = Math.round(SR / hz), o = x.slice(); for (let i = d; i < o.length; i++) o[i] += o[i - d] * back; return o; };
const FX = {
  snorkel: x => { const y = comb(x, 310, .42); return low(y.map((v, i) => v * .7 + x[i] * .5), 4000, 1); },
  gurgle: x => { const g = room(x.length / SR + .01); let env = 0; for (let t = 0; t < x.length / SR; t += .09 + rnd() * .07) add(g, bend('splat', 1.6 + rnd() * 1.4, 2.4 + rnd() * 1.6, .09, { lo: 2600 }), t, .5); return x.map((v, i) => { env += .002 * (Math.abs(v) - env); return v + g[i] * env * 1.1; }); },
  robot: x => { const y = comb(x, 165, .5); return y.map((v, i) => (v * .55 + x[i] * .5) * (.72 + .28 * Math.sign(Math.sin(tau * 82.5 * i / SR)))); },
  helmet: x => { const o = room(x.length / SR + .08), y = high(low(x.slice(), 3000, 1), 450); add(o, y, 0, 1.1); add(o, comb(y, 520, .45), .011, .5); return o; },
  glitter: x => { const o = room(x.length / SR + .02); add(o, x); let env = 0; const s = bend('sparkle', 2, 2.2, Math.min(1.2, o.length / SR), { hi: 2500 }); return o.map((v, i) => { env = Math.max(env * .9999, Math.abs(v)); return v + (s[i] || 0) * env * .16; }); },
  spell: x => { const o = room(x.length / SR + .16); add(o, x); add(o, low(x.slice(), 2600, 1), .085, .34); add(o, low(x.slice(), 1800, 1), .16, .16); return o; },
  gravel: x => { let env = 0, h = 0; return x.map(v => { env += .004 * (Math.abs(v) - env); if (rnd() < .012) h = rnd() * 2 - 1; else h *= .93; return v + h * env * 1.5; }); },
};

// ── what they say
const M = (n, a, b) => Array.from({ length: n }, (_, i) => lerp(a, b, i / Math.max(1, n - 1)));
function lines(m) {
  const { wave, yay, laugh, hup, dash, oof } = m.say, d = m.slow || 1, bit = m.sharp ? '!' : '';
  return {
    wave: [[1, 1.12, 1.25, 1.12, 1.35].map(k => [wave + bit, .3 * d, [.82 * k, 1.3 * k, .98 * k], 1, .03]), 1],
    happy: [[1, 1.12, 1.24, 1.36, 1.55].map((k, i) => [yay + bit, .33, [.85 * k, 1.35 * k, 1.12 * k], .9 + i * .025, HOP - .33]), 1],
    laugh: [[...M(4, 1.2, 1).map(k => [laugh, .13 * d, [1.12 * k, 1.05 * k, .85 * k], 1, .03]), [laugh, .2, [1.1, 1.45, 1.25], 1, .06], ...M(4, 1.35, .95).map((k, i) => [laugh, (.12 + i * .012) * d, [1.1 * k, 1.05 * k, .8 * k], .95 - i * .08, .03])], 1],
    hup: [[[hup[0] + '!', .13, [.9, 1.35, 1.5]]], 1], hup2: [[[hup[1] + '!', .15, [.95, 1.5, 1.6]]], 1], hup3: [[[hup[2] + '!', .14, [1, 1.25, 1.55]]], 1],
    dash: [[[dash, .42, [.95, 1.7, 1.15]]], 1], oof: [[[oof, .24, [1.45, 1.1, .7]]], 1],
    fall: [[[dash, .8, [1.7, 1.45, .75]]], 1], hi: [[[wave, .2, [.95, 1.2, 1.1], 1, .03], [wave, .3, [1.1, 1.6, 1.2]]], 1],
    yay: [[[hup[0], .14, [1, 1.2, 1.2], .9, .03], [yay, .85, [1.05, 1.7, 1.35]]], 1], aww: [[[oof, .8, [1.25, 1.05, .62]]], 1],
  };
}
const raspberry = m => { // tongue out: the lips flap, and the voice hums along
  const x = room(.85), v = speak(script([['mu', .8, [1.05, .85, .7]]]), { ...m, hz: m.hz * .8, growl: 0, shake: 0, wah: 0 }); let y1 = 0, y2 = 0, ph = 0; const s = 1.1 * Math.sqrt(m.size);
  for (let i = 0; i < x.length; i++) { const u = i / x.length; ph += lerp(31, 22, u) * Math.sqrt(m.hz / 250) ** .6 / SR; const flap = Math.max(0, Math.sin(tau * ph)) ** 1.6, w = (rnd() * 2 - 1), f = Math.min(6000, 950 * s), b = Math.exp(-tau * 330 / SR), y = w * .16 + 2 * b * Math.cos(tau * f / SR) * y1 - b * b * y2; y2 = y1; y1 = y; x[i] = (y * .8 + (v[i] || 0) * .45 / 3) * (flap * .95 + .05) * Math.min(1, i / SR / .02) * Math.min(1, (1 - u) * 7); }
  return low(x, 5200, 1); };
// everybody equally loud: the loudest tenth of a second counts, low tones less, as for an ear
function level(x, want = .2) { const h = high(x, 350); let best = 0, e = 0; const n = SR * .08 | 0; for (let i = 0; i < x.length; i++) { e += h[i] ** 2 - (i >= n ? h[i - n] ** 2 : 0); best = Math.max(best, e / n); } const g = want / Math.sqrt(best + 1e-9), o = x.map(v => { v *= g; const a = Math.abs(v); return a < .6 ? v : Math.sign(v) * (.6 + .38 * Math.tanh((a - .6) / .38)); }); for (let i = 0; i < 60; i++) { o[i] *= i / 60; o[o.length - 1 - i] *= i / 60; } return o; }
// speech slots, and where they are in the file (the same for everybody)
export const SLOTS = { wave: 2.1, happy: 2.5, laugh: 2.3, rude: .95, hup: .34, hup2: .36, hup3: .36, dash: .65, oof: .46, fall: 1.05, hi: .8, yay: 1.25, aww: 1, jump: .44, land: .46, step: .16 }; const GAP = .12;
const mp3 = (file, chans, kbps) => { const e = new lame.Mp3Encoder(chans.length, SR, kbps), c = chans.map(x => Int16Array.from(x, v => Math.max(-1, Math.min(1, v)) * 32000)), parts = []; for (let i = 0; i < c[0].length; i += 1152) { const b = e.encodeBuffer(...c.map(x => x.subarray(i, i + 1152))); if (b.length) parts.push(Buffer.from(b)); } parts.push(Buffer.from(e.flush())); fs.writeFileSync(file, Buffer.concat(parts)); };
export const VOICES = {}; let who = 0;
for (const [name, m] of Object.entries(CAST)) {
  who++; if (only && !only.includes(name)) continue; reseed(who * 97 + 5); const fx = FX[m.fx] || (x => x), v = {}, mouth = { ...m, hz: m.hz };
  for (const [k, [list]] of Object.entries(lines(m))) { let S = script(list); if (m.fx === 'robot') for (const q of S.K) q.f = 2 ** (Math.round(Math.log2(q.f) * 6) / 6); v[k] = level(fx(speak(S, mouth))); }
  v.rude = level(m.fx === 'robot' ? fx(speak(script([['bU', .28, [.6, .6, .6], 1, .05], ['bU', .45, [.42, .42, .42]]]), mouth)) : fx(raspberry(m)));
  const [jump, land, step] = BODY[m.body](m.heavy); v.jump = level(jump); v.land = level(land); v.step = level(step); VOICES[name] = v;
  const o = room(Object.values(SLOTS).reduce((s, x) => s + x + GAP, .05)); let at = .05; for (const [k, sec] of Object.entries(SLOTS)) { const x = v[k]; if (x.length / SR > sec + .03) console.log('long', name, k, (x.length / SR).toFixed(2), sec); const y = x.slice(0, sec * SR); if (y.length < x.length) for (let i = 0; i < 640; i++) y[y.length - 1 - i] *= i / 640; add(o, y, at); at += sec + GAP; } mp3(`${OUT}/${name.toLowerCase()}.mp3`, [o], 56);
}
if (!only) for (const [file, part, sec] of [['crowd-yay', 'yay', 2.6], ['crowd-aww', 'aww', 1.9], ['crowd-happy', 'happy', 3.2]]) { reseed(41); const L = room(sec), R = room(sec); for (let n = 0; n < 2; n++) for (const v of Object.values(VOICES)) { const p = rnd(), at = rnd() * (part === 'aww' ? .35 : .6) + n * (part === 'happy' ? .2 : .45), g = .5 + rnd() * .5; add(L, v[part], at, g * Math.cos(p * 1.57)); add(R, v[part], at, g * Math.sin(p * 1.57)); } const g = .32 / Math.sqrt(L.reduce((s, v) => s + v * v, 0) / L.length); for (const c of [L, R]) for (let i = 0; i < c.length; i++) { const u = i / c.length; c[i] = Math.tanh(c[i] * g * .8) * Math.min(1, (1 - u) * 3); } mp3(`${SRC}/${file}.mp3`, [L, R], 96); }
