// A voz do lobo é a do próprio aparelho, mais grossa. A boca é calculada letra por letra e acerta o passo a cada palavra.
const ABRE = { a: 1, á: 1, à: 1, â: .8, ã: .72, e: .60, é: .74, ê: .5, i: .36, í: .40, o: .62, ó: .78, ô: .55, õ: .52, u: .30, ú: .34, m: 0, b: 0, p: 0, f: .07, v: .08, s: .15, z: .15, x: .17, ç: .15, j: .19, r: .30, l: .30, n: .18, t: .13, d: .18, c: .20, q: .18, g: .24, h: .12, k: .2, w: .25, y: .36 };
const VOGAL = /[aeiouáàâãéêíóôõúy]/, UNI = .064;
/** roteiro da boca: pra cada letra, quando começa, quanto dura e quanto abre */
export function roteiro(texto) { const r = []; let t = 0; const s = texto.toLowerCase(); for (let i = 0; i < s.length; i++) { const l = s[i]; let d = .7, a = ABRE[l]; if (a === undefined) { a = 0; d = l === ' ' ? .30 : /[.!?…]/.test(l) ? 3.2 : /[,;:–-]/.test(l) ? 2.4 : /\d/.test(l) ? 5 : 0; if (/\d/.test(l)) a = .55; } else if (VOGAL.test(l)) d = 1.25; if (!d) continue; r.push({ i, t, d, a, v: VOGAL.test(l), l: /[lntdrz]/.test(l) ? .45 : 0 }); t += d; } return { r, total: t }; }
const limpa = s => s.replace(/[*_#`~>|]+/g, '').replace(/\p{Extended_Pictographic}|\uFE0F|\u200D/gu, '').replace(/\s+/g, ' ').trim();
/** corta em frases que dá pra falar de uma vez só */
export function frases(texto) { const f = (limpa(texto).match(/.+?(?:[.!?…]+["')\]]*(?=\s|$)|$)/g) || []).map(x => x.trim()).filter(x => /[\p{L}\d]/u.test(x)), o = []; for (const x of f) { if (x.length <= 190) { o.push(x); continue; } let b = ''; for (const p of x.split(/(?<=[,;:])\s+/)) { if ((b + ' ' + p).length > 180 && b) { o.push(b); b = p; } else b = b ? b + ' ' + p : p; } if (b) o.push(b); } return o; }
export class Voz {
  constructor(guarda) {
    this.g = guarda; this.sint = window.speechSynthesis || null; this.fila = []; this.atual = null; this.ligada = guarda('voz') !== 'nao'; this.grossa = +(guarda('grossa') || .55); this.ritmo = +(guarda('ritmo') || 1) || 1; this.semSom = !this.sint; this.ao = {};
    if (this.sint) { const p = () => { const v = this.sint.getVoices(), pt = v.filter(x => /^pt[-_]?br/i.test(x.lang)); this.v = pt.find(x => /natural|neural|premium|enhanced/i.test(x.name)) || pt.find(x => x.localService) || pt[0] || v.find(x => /^pt/i.test(x.lang)) || null; }; p(); this.sint.addEventListener?.('voiceschanged', p); }
  }
  /** precisa de um toque na tela antes, senão o navegador não deixa sair som */
  destrava() { if (!this.sint || this.livre) return; this.livre = true; try { const u = new SpeechSynthesisUtterance(' '); u.volume = 0; u.lang = 'pt-BR'; this.sint.speak(u); } catch (e) { /* segue mudo */ } }
  fala(texto, extra) { for (const f of frases(texto)) this.fila.push({ f, ...extra }); if (!this.atual) this.proxima(); }
  get falando() { return !!this.atual || this.fila.length > 0; }
  para() { this.fila.length = 0; const a = this.atual; this.atual = null; if (a) clearTimeout(a.vigia); try { this.sint && this.sint.cancel(); } catch (e) { /* nada */ } }
  proxima() {
    const x = this.fila.shift(); if (!x) { this.atual = null; this.ao.calou && this.ao.calou(); return; }
    const rt = roteiro(x.f), a = this.atual = { ...x, rt, t0: 0, ajuste: 0, esc: UNI / this.ritmo, k: 0 }; const acaba = () => { if (this.atual !== a) return; clearTimeout(a.vigia); if (a.t0 && a.som && rt.total > 25) { const real = (performance.now() - a.t0) / 1000, r = Math.min(1.7, Math.max(.55, rt.total * UNI / real)); this.ritmo += (r - this.ritmo) * .35; this.g('ritmo', this.ritmo.toFixed(2)); } this.proxima(); };
    const comeca = som => { if (this.atual !== a || a.t0) return; a.t0 = performance.now(); a.som = som; clearTimeout(a.vigia); a.vigia = setTimeout(acaba, rt.total * a.esc * 1000 * (som ? 2.6 : 1.05) + (som ? 3500 : 350)); this.ao.frase && this.ao.frase(a); };
    if (!this.ligada || this.semSom) { comeca(false); return; }
    try {
      const u = new SpeechSynthesisUtterance(x.f); u.lang = 'pt-BR'; if (this.v) u.voice = this.v; u.pitch = this.grossa; u.rate = .96; u.volume = 1; a.u = u; u.onstart = () => comeca(true); u.onend = acaba;
      u.onerror = e => { if (this.atual !== a) return; if (e.error === 'not-allowed' || !a.t0) { a.t0 = 0; comeca(false); } else acaba(); };
      u.onboundary = e => { if (!a.t0) return; const l = rt.r.find(q => q.i >= e.charIndex); if (l) a.ajuste = (performance.now() - a.t0) / 1000 - l.t * a.esc; };
      a.vigia = setTimeout(() => { if (this.atual === a && !a.t0) { this.mudas = (this.mudas || 0) + 1; if (this.mudas > 1) this.semSom = true; try { this.sint.cancel(); } catch (e) { /* nada */ } comeca(false); } }, 2200); this.sint.speak(u);
    } catch (e) { this.semSom = true; comeca(false); }
  }
  /** quanto a boca abre agora (0 a 1), a ênfase, até que letra já falou, e a língua */
  passo() {
    const a = this.atual; if (!a || !a.t0) return [0, 0, 0, 0]; const t = ((performance.now() - a.t0) / 1000 - a.ajuste) / a.esc, r = a.rt.r; while (a.k < r.length - 1 && r[a.k + 1].t <= t) a.k++; while (a.k > 0 && r[a.k].t > t) a.k--; if (t >= a.rt.total) return [0, 0, a.f.length, 0];
    const q = r[a.k], p = r[a.k + 1] || q, f = Math.min(1, Math.max(0, (t - q.t) / q.d)), b = q.a + (p.a - q.a) * f * f; return [b, q.v && q.a > .55 ? Math.sin(f * 3.14) : 0, q.i + 1, q.l];
  }
}
