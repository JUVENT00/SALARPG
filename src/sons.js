// Os sons do lobo e da lareira, calculados amostra por amostra: pulso de garganta, sopro e ressonância de focinho. Nenhum arquivo de áudio.
const PI2 = 6.283185307, liga = (x, a, b) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
/** interpola uma lista [tempo, valor, tempo, valor...] */
export const curva = (p, t) => { if (t <= p[0]) return p[1]; for (let i = 2; i < p.length; i += 2) if (t < p[i]) { const k = (t - p[i - 2]) / (p[i] - p[i - 2]); return p[i - 1] + (p[i + 1] - p[i - 1]) * k * k * (3 - 2 * k); } return p[p.length - 1]; };
/** ressonância: um pedaço do focinho que vibra na frequência f */
export class Res { constructor(f, l, g) { this.f = f; this.l = l; this.g = g; this.a = this.b = 0; } vai(x, sr, esc = 1) { const r = Math.exp(-Math.PI * this.l / sr), w = PI2 * this.f * esc / sr, y = (1 - r) * Math.sqrt(1 - 2 * r * Math.cos(2 * w) + r * r) * x + 2 * r * Math.cos(w) * this.a - r * r * this.b; this.b = this.a; this.a = y; return y * this.g; } }
/** garganta: f = altura no tempo, forca = volume no tempo, sopro = ar junto, rouco = tremida do pulso, treme = [vezes por segundo, quanto] */
function garganta(sr, dur, { f, forca, sopro = .1, rouco = .01, treme, dobra = 0, boca, abre, agudo = .5, dureza = 1.2, lab = .97 }) {
  const n = sr * dur | 0, o = new Float32Array(n), R = boca.map(b => new Res(...b)); let fase = 0, jit = 1, am = 1, par = 1, lp = 0, tr = Math.random() * 6, ruido = 0, y0 = 0;
  for (let i = 0; i < n; i++) {
    const t = i / sr, F = curva(f, t) * jit; fase += F / sr; if (fase >= 1) { fase -= 1; jit = 1 + (Math.random() * 2 - 1) * rouco; par = -par; am = (1 - Math.random() * rouco * 3.5) * (par > 0 ? 1 : 1 - dobra); }
    const g = fase < .44 ? .5 - .5 * Math.cos(Math.PI * fase / .44) : fase < .62 ? Math.cos(Math.PI / 2 * (fase - .44) / .18) : 0; // a garganta abre devagar e fecha de uma vez
    ruido += (Math.random() * 2 - 1 - ruido) * .75; let x = (g - .32) * am + ruido * sopro * (.35 + g); lp += (x - lp) * agudo; x = lp;
    let v = forca ? curva(forca, t) : 1; if (treme) { tr += PI2 * treme[0] * (1 + .25 * Math.sin(t * 7.3)) / sr; v *= 1 - treme[1] * (.5 + .5 * Math.sin(tr)) * (.7 + .3 * Math.sin(tr * .37)); }
    const e = abre ? curva(abre, t) : 1; let y = 0; for (const r of R) y += r.vai(x, sr, e); o[i] = (y - y0 * lab) * v; y0 = y; // sair pela boca tira o grave, como em voz de verdade
  } let p = 0; for (const x of o) p = Math.max(p, Math.abs(x)); for (let i = 0; i < n; i++) o[i] = Math.tanh(o[i] / (p || 1) * dureza); return o;
}
/** ar passando: sem voz, só sopro com ressonância */
export function ar(sr, dur, { forca, boca, abre }) { const n = sr * dur | 0, o = new Float32Array(n), R = boca.map(b => new Res(...b)); for (let i = 0; i < n; i++) { const t = i / sr, x = Math.random() * 2 - 1, e = abre ? curva(abre, t) : 1; let y = 0; for (const r of R) y += r.vai(x, sr, e); o[i] = y * curva(forca, t); } return o; }
export const soma = (...p) => { const o = new Float32Array(Math.max(...p.map(x => x.length))); for (const x of p) for (let i = 0; i < x.length; i++) o[i] += x[i]; return o; };
export function nivel(o, alvo) { let p = 0; for (const x of o) p = Math.max(p, Math.abs(x)); const k = alvo / (p || 1); for (let i = 0; i < o.length; i++) o[i] *= k; const f = Math.min(400, o.length >> 2); for (let i = 0; i < f; i++) { o[i] *= i / f; o[o.length - 1 - i] *= i / f; } return o; }
const A = [[640, 110, 9], [1080, 130, 5], [2380, 220, 2.2], [3300, 320, .8]], U = [[430, 80, 10], [820, 110, 3.4], [2250, 220, .7]], M = [[290, 60, 10], [1020, 160, 1.6], [2100, 260, .45]];
export const SONS = {
  rosna: sr => nivel(garganta(sr, 2.35, { f: [0, 66, .5, 78, 1.3, 72, 2.35, 58], forca: [0, 0, .28, .8, .9, 1, 1.5, .85, 2.3, 0], sopro: .55, rouco: .085, dobra: .45, treme: [26, .55], boca: [[430, 120, 11], [900, 160, 7], [1650, 240, 3.6], [2800, 380, 1.8]], abre: [0, .92, .8, 1.08, 2.3, .95], agudo: .34, dureza: 2.0, lab: .995 }), .62),
  espirro: sr => { const a = ar(sr, 1.5, { forca: [0, 0, .06, 0, .3, .16, .42, .04, .5, .05, .78, .42, .83, 0, .855, 0, .862, 2.6, .90, 1.7, 1.06, .35, 1.3, 0], boca: [[1100, 500, 2], [2900, 1400, 3], [5400, 2400, 2.6]], abre: [0, .7, .8, 1.15, .86, 1.05, 1.2, .8] }), v = garganta(sr, 1.5, { f: [0, 190, .82, 250, .86, 330, .95, 210, 1.3, 120], forca: [0, 0, .5, .02, .8, .10, .84, 0, .858, 0, .872, 1.25, .97, .8, 1.25, 0], sopro: .5, rouco: .03, boca: [[420, 110, 8], [1750, 260, 4], [2700, 320, 2]], agudo: .6, dureza: 1.6 }); return nivel(soma(a, v), .72); },
  bocejo: sr => nivel(soma(ar(sr, 3.9, { forca: [0, 0, .5, .05, 1.4, .30, 1.65, .08, 2.6, .07, 3.5, 0], boca: [[700, 260, 3], [1500, 500, 2], [3100, 900, 1.2]], abre: [0, .7, 1.5, 1.15, 3.5, .6] }), garganta(sr, 3.9, { f: [0, 150, 1.5, 150, 1.95, 205, 2.5, 172, 3.2, 104, 3.7, 78], forca: [0, 0, 1.45, 0, 1.85, .8, 2.5, .95, 3.1, .5, 3.65, 0], sopro: .32, rouco: .022, boca: A, abre: [1.4, .78, 2.1, 1.1, 2.7, 1.05, 3.5, .58], agudo: .32 })), .5),
  ri: sr => { const p = [.096, .288, .481, .673, .865, 1.058].map((t, k) => [t, .95 * .86 ** k, 132 * .955 ** k]), f = [0, 128], v = [0, 0], s = [0, 0]; for (const [t, g, h] of p) { f.push(t - .05, h * 1.06, t + .07, h * .86); v.push(t - .055, 0, t - .005, g, t + .045, g * .55, t + .088, 0); s.push(t - .088, 0, t - .05, g * .25, t, g * .07, t + .088, 0); } return nivel(soma(garganta(sr, 1.3, { f, forca: v, sopro: .3, rouco: .035, boca: A, agudo: .42, dureza: 1.5 }), ar(sr, 1.3, { forca: s, boca: [[900, 400, 2], [1900, 700, 2]] })), .5); },
  fareja: sr => { const v = [0, 0]; for (let k = 0; k < 5; k++) { const t = .0735 + k * .294; v.push(Math.max(.001 + k * .294, t - .075), 0, t, k % 2 ? .55 : .9, t + .05, .35, t + .1, 0); } return nivel(ar(sr, 1.5, { forca: v, boca: [[1350, 420, 2.4], [2600, 800, 2.2], [4600, 1800, 1.5]] }), .30); },
  uivo: sr => nivel(soma(garganta(sr, 3.9, { f: [0, 185, .55, 395, 1.1, 452, 2.3, 438, 3.0, 340, 3.75, 235], forca: [0, 0, .25, .5, .9, 1, 2.4, .9, 3.2, .45, 3.8, 0], sopro: .05, rouco: .007, treme: [5.1, .10], boca: U, abre: [0, .85, .8, 1.08, 2.4, 1.02, 3.8, .78], agudo: .2 }), ar(sr, 3.9, { forca: [0, 0, .5, .03, 2.4, .035, 3.8, 0], boca: [[900, 300, 2], [2300, 800, 1]] })), .6),
  hum: sr => nivel(garganta(sr, 1.5, { f: [0, 88, .35, 101, .9, 90, 1.5, 74], forca: [0, 0, .22, .8, .7, 1, 1.45, 0], sopro: .07, rouco: .02, treme: [19, .16], boca: M, agudo: .22, lab: .99 }), .46),
  ai: sr => nivel(garganta(sr, .42, { f: [0, 620, .07, 760, .22, 560, .42, 400], forca: [0, 0, .035, 1, .16, .7, .4, 0], sopro: .14, rouco: .012, boca: [[780, 160, 6], [1650, 260, 4], [3000, 400, 2]], agudo: .5 }), .34),
  /** lareira: 9 segundos que dão a volta sem emenda */
  fogo: sr => { const d = 9, n = sr * d, o = new Float32Array(n); let b = 0, h = 0; const e = sr * .5 | 0, r = new Float32Array(n + e); for (let i = 0; i < n + e; i++) { const w = Math.random() * 2 - 1; b += (w - b) * .012; h += (w - h) * .35; r[i] = b * .55 * (1 + .35 * Math.sin(i / sr * PI2 * 2 / d * 3)) + (w - h) * .010; } for (let i = 0; i < n; i++) o[i] = i < e ? r[i] * (i / e) + r[n + i] * (1 - i / e) : r[i];
    const estalo = (t, g) => { const f = 900 + Math.random() ** 2 * 4200, R = new Res(f, f * .5, 9), q = .0006 + Math.random() * .0028; for (let i = 0; i < sr * .03; i++) { const y = R.vai((Math.random() * 2 - 1) * Math.exp(-i / sr / q), sr); o[((t * sr | 0) + i) % n] += y * g; } }; for (let t = 0; t < d; t += -Math.log(1 - Math.random()) * .19) { const g = .05 + .5 * Math.random() ** 5; estalo(t, g); if (g > .22) for (let k = 0, u = t; k < 2 + Math.random() * 5; k++) estalo((u += .004 + Math.random() * .03) % d, g * (.3 + Math.random() * .5)); } let p = 0; for (const x of o) p = Math.max(p, Math.abs(x)); for (let i = 0; i < n; i++) o[i] *= .5 / p; return o; },
};
const TAXA = 44100;
/** a caixa de som da página. Só nasce depois do primeiro toque, senão o navegador não deixa */
export class Som {
  constructor(ligado) { this.ligado = ligado; this.c = null; this.b = {}; this.d = {}; this.abafa = 1; }
  /** calcula os sons um por um com a página já aberta, pra não engasgar o primeiro toque */
  prepara(lista = Object.keys(SONS)) { const n = lista.find(k => !this.d[k]); if (!n) return; this.onda(n); setTimeout(() => this.prepara(lista), 140); }
  onda(n) { return this.d[n] || (this.d[n] = SONS[n](TAXA)); }
  acorda() { if (!this.ligado) return; if (this.c) { if (this.c.state === 'suspended' && !document.hidden) this.c.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try { const c = this.c = new AC({ latencyHint: 'interactive' }); this.m = c.createGain(); this.m.gain.value = .9; const comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 3; this.m.connect(comp).connect(c.destination); this.eco = c.createConvolver(); this.eco.buffer = this.sala(); const g = c.createGain(); g.gain.value = .26; this.eco.connect(g).connect(comp); this.gf = c.createGain(); this.gf.gain.value = 0; this.gf.connect(this.m);
      setTimeout(() => this.acende(), 250); document.addEventListener('visibilitychange', () => { if (document.hidden) c.suspend(); else if (this.ligado) c.resume(); }); } catch (e) { this.c = null; } }
  sala() { const c = this.c, n = c.sampleRate * .55 | 0, b = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let l = 0; for (let i = 0; i < n; i++) { l += ((Math.random() * 2 - 1) - l) * (.55 - .4 * i / n); d[i] = l * Math.exp(-i / n * 6.2); } } return b; }
  buf(n) { if (!this.b[n]) { const d = this.onda(n), b = this.c.createBuffer(1, d.length, TAXA); b.copyToChannel(d, 0); this.b[n] = b; } return this.b[n]; }
  toca(nome, vol = 1, tom = 1) { if (!this.ligado || !this.c || !SONS[nome]) return; try { const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.buf(nome); s.playbackRate.value = (.96 + Math.random() * .08) * tom; g.gain.value = vol; s.connect(g); g.connect(this.m); g.connect(this.eco); s.start(); this.ult = [s, g]; s.onended = () => { if (this.ult && this.ult[0] === s) this.ult = null; }; } catch (e) { /* segue mudo */ } }
  /** corta o som que tá tocando, quando ele começa a falar por cima */
  cala() { if (this.ult && this.c) { this.ult[1].gain.setTargetAtTime(0, this.c.currentTime, .05); this.ult = null; } }
  acende() { if (this.nf || !this.c) return; const s = this.nf = this.c.createBufferSource(); s.buffer = this.buf('fogo'); s.loop = true; s.connect(this.gf); s.start(); this.fogo(this.abafa); }
  /** volume da lareira: some enquanto ele escuta, pra não atrapalhar o microfone */
  fogo(k) { this.abafa = k; if (this.c) this.gf.gain.setTargetAtTime(this.ligado ? .30 * k : 0, this.c.currentTime, .25); }
  muda(l) { this.ligado = l; if (l) { this.acorda(); this.c && this.c.resume(); this.fogo(1); } else if (this.c) this.c.suspend(); }
}
