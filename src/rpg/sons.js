// Os sons da mesa, calculados na hora: dado de resina batendo na madeira, pavio acendendo, lacre de cera, papel, sininho do mestre.
import { Som, SONS, Res, ar, soma, nivel } from '../sons.js';
const PI2 = Math.PI * 2;
/** como o nivel, mas sem amaciar o começo: pancada precisa do estalo */
const seca = (o, alvo) => { let p = 0; for (const x of o) p = Math.max(p, Math.abs(x)); const k = alvo / (p || 1), n = o.length; for (let i = 0; i < n; i++) o[i] *= k * Math.min(1, i / 8) * Math.min(1, (n - 1 - i) / 300); return o; };
/** pancada: cada modo é [altura, segundos até sumir, força]. estalo = o toque seco do começo */
function pancada(sr, dur, modos, estalo = .5, seco = .0012) { const n = sr * dur | 0, o = new Float32Array(n); for (const [f, t, g] of modos) { const w = PI2 * f / sr, k = Math.exp(-1 / (t * sr)); let a = g; for (let i = 0; i < n; i++) { o[i] += Math.sin(w * i) * a; a *= k; } } const R = new Res(3400, 2600, 1.4); for (let i = 0; i < sr * seco * 6; i++) o[i] += R.vai((Math.random() * 2 - 1) * Math.exp(-i / sr / seco), sr) * estalo * 6; return o; }
const corda = (sr, dur, notas) => { const n = sr * dur | 0, o = new Float32Array(n); for (const [t0, f, g, cai] of notas) for (let h = 1; h < 6; h++) { const w = PI2 * f * h * (1 + .0004 * h * h) / sr, k = Math.exp(-(h ** .7) / (cai * sr)); let a = g / h ** 1.5 * (h % 2 ? 1 : .6); const i0 = t0 * sr | 0; for (let i = i0; i < n; i++) { const at = Math.min(1, (i - i0) / (sr * .003)); o[i] += Math.sin(w * (i - i0)) * a * at; a *= k; } } return o; };
const sino = (sr, dur, f, lista) => { const n = sr * dur | 0, o = new Float32Array(n); for (const [r, g, t] of lista) { const w = PI2 * f * r / sr, k = Math.exp(-1 / (t * sr)); let a = g; for (let i = 0; i < n; i++) { o[i] += Math.sin(w * i) * a * Math.min(1, i / (sr * .002)); a *= k; } } return o; };
Object.assign(SONS, {
  dado: sr => seca(pancada(sr, .16, [[1870, .0085, .8], [3120, .0055, .55], [4710, .0036, .3], [242, .030, .55], [415, .019, .45], [790, .012, .4]], .55), .62),
  dado2: sr => seca(pancada(sr, .16, [[2140, .0075, .8], [3480, .0050, .5], [5230, .0030, .3], [226, .034, .50], [452, .017, .5], [860, .011, .35]], .6), .58),
  dado3: sr => seca(pancada(sr, .18, [[1620, .0095, .7], [2790, .0065, .5], [4180, .0040, .3], [205, .038, .7], [378, .022, .5], [705, .014, .4]], .45), .64),
  chama: sr => nivel(soma(ar(sr, .9, { forca: [0, 0, .018, 1, .07, .42, .22, .30, .5, .08, .85, 0], boca: [[1500, 900, 1.4], [3600, 1800, 1.8], [6200, 2600, 1]], abre: [0, 1.25, .2, .9, .9, .75] }), ar(sr, .9, { forca: [0, 0, .04, .8, .18, .3, .5, 0], boca: [[140, 90, 7]] })), .30),
  recado: sr => seca(pancada(sr, .14, [[610, .026, .8], [1225, .012, .4], [2050, .006, .18]], .10), .26),
  selo: sr => seca(soma(pancada(sr, .34, [[92, .060, 1], [158, .036, .6], [310, .016, .3]], .22, .003), ar(sr, .34, { forca: [0, 0, .02, .3, .08, .8, .2, .3, .32, 0], boca: [[520, 380, 2], [1400, 900, 1]] }).map(x => x * .35)), .55),
  papel: sr => { const a = ar(sr, .34, { forca: [0, 0, .03, .7, .09, .35, .15, .9, .24, .4, .33, 0], boca: [[2300, 1400, 1.6], [4700, 2600, 2], [7600, 3000, 1]], abre: [0, .8, .34, 1.15] }); let g = .5; for (let i = 0; i < a.length; i++) { if (Math.random() < 160 / sr) g = .25 + Math.random(); a[i] *= g; } return nivel(a, .22); },
  sino: sr => nivel(sino(sr, 2.2, 587, [[1, .5, .95], [2.01, .42, .60], [2.42, .30, .42], [3.03, .22, .30], [4.21, .14, .16], [5.4, .08, .09]]), .30),
  critico: sr => nivel(corda(sr, 2.6, [[0, 293.7, .6, .8], [.07, 440, .55, .8], [.14, 587.3, .55, .8], [.21, 740, .5, .8], [.29, 880, .5, .9], [.38, 1174.7, .45, 1.0]]), .42),
  ruim: sr => nivel(soma(corda(sr, 1.9, [[.02, 146.8, .7, .5], [.20, 138.6, .6, .5], [.42, 110, .7, .7]]), pancada(sr, .6, [[58, .16, .9], [87, .10, .5]], .05)), .46),
});
export const LISTA = ['dado', 'dado2', 'dado3', 'selo', 'papel', 'chama', 'recado', 'fogo', 'sino', 'critico', 'ruim'];
export class SomMesa extends Som { constructor(l) { super(l); this.vez = 0; } bate(f) { if (!this.c) return; const a = this.c.currentTime; if (a - (this.ub || 0) < .022) return; this.ub = a; this.toca(['dado', 'dado2', 'dado3'][this.vez = (this.vez + 1 + (Math.random() * 2 | 0)) % 3], .10 + .90 * f * f, .94 + Math.random() * .14); } }
