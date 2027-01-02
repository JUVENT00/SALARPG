// O nome em cima de cada bicho e o balão do que ele acabou de falar. É texto de verdade por cima da sala, sempre virado pra quem olha.
import { praSala } from './lugares.js';
export class Placas {
  constructor(p, raiz) { this.p = p; this.raiz = raiz; this.m = new Map(); /* o que já ocupa o canto e o alto da tela, em pontos: o nome desce pra não atropelar */ this.tapa = this.tapaE = null; this.alto = 0; this.w = innerWidth; this.h = innerHeight; }
  poe(s, { nome, cor, mestre, fora }) {
    let a = this.m.get(s); if (!a) { const e = document.createElement('div'); e.className = 'placa'; e.innerHTML = '<p class="balao" hidden></p><span class="nome"></span>'; this.raiz.append(e); a = { e, n: e.lastChild, b: e.firstChild, x: 0, y: 0, k: -1, ate: 0, c: '', vc: '', vi: null }; this.m.set(s, a); }
    const c = [nome, cor, mestre, fora].join('|'); if (a.c === c) return; a.c = c; a.n.textContent = nome; a.n.style.color = cor; a.e.classList.toggle('mestre', !!mestre); a.e.classList.toggle('fora', !!fora);
  }
  /** barrinha de vida embaixo do nome. v = { v, m } ou null */
  vida(s, v) { const a = this.m.get(s); if (!a) return; const c = v ? `${v.v}/${v.m}` : ''; if (a.vc === c) return; a.vc = c; if (!v) { if (a.vi) { a.vi.remove(); a.vi = null; } a.e.classList.remove('caiu'); return; } if (!a.vi) { a.vi = document.createElement('span'); a.vi.className = 'vidinha'; a.e.append(a.vi); } a.vi.style.setProperty('--k', Math.max(0, Math.min(1, v.v / Math.max(1, v.m))).toFixed(3)); a.vi.classList.toggle('zero', v.v <= 0); a.e.classList.toggle('caiu', v.v <= 0); }
  /** as ondinhas em cima de quem está falando. n = força do som, de 0 a 1 */
  fala(s, n) { const a = this.m.get(s); if (!a) return; if (!n) { if (a.on && !a.on.hidden) a.on.hidden = true; return; } if (!a.on) { a.on = document.createElement('span'); a.on.className = 'onda'; a.on.innerHTML = '<i></i><i></i><i></i><i></i><i></i>'; a.e.append(a.on); } a.on.hidden = false; a.on.style.setProperty('--n', Math.min(1, .15 + n * 2.2).toFixed(2)); }
  tira(s) { const a = this.m.get(s); if (a) { a.e.remove(); this.m.delete(s); } } limpa() { for (const s of [...this.m.keys()]) this.tira(s); }
  balao(s, texto) { const a = this.m.get(s); if (!a) return; a.b.textContent = texto.length > 120 ? texto.slice(0, 117).trimEnd() + '...' : texto; a.b.hidden = false; a.b.classList.remove('sai'); void a.b.offsetWidth; a.b.classList.add('entra'); a.ate = performance.now() + 2600 + Math.min(6500, texto.length * 62); }
  tamanho(w, h) { this.w = w; this.h = h; }
  passo(eu, some) {
    const { p, w, h } = this, ag = performance.now(); this.m.forEach((a, s) => {
      if (a.ate && ag > a.ate) { a.ate = 0; a.b.classList.remove('entra'); a.b.classList.add('sai'); setTimeout(() => { if (!a.ate) a.b.hidden = true; }, 320); }
      const b = p.bichos.get(s), t = b ? b.topo() : praSala(s, 0, 1.5, 0), q = s === eu || some ? null : p.cam.tela(t, w, h); let k = 0; if (q) { const f = Math.min(q[0] - 8, w - 8 - q[0]) / 34; k = Math.min(1, Math.max(0, f)) * Math.min(1, Math.max(0, (q[1] + 46) / 34)) * Math.min(1, Math.max(0, (q[2] - .45) * 4)) * Math.min(1, Math.max(0, (h - 30 - q[1]) / 40)); }
      if (k <= .01) { if (a.k !== 0) { a.k = 0; a.e.style.visibility = 'hidden'; } return; } const alt = a.b.hidden ? 26 : a.b.offsetHeight + 34, x = a.b.hidden ? q[0] : Math.min(w - 96, Math.max(96, q[0])), cob = this.tapa && q[0] > this.tapa[0] - 30 ? this.tapa[1] + 4 : this.tapaE && q[0] < this.tapaE[0] + 34 ? Math.max(this.tapaE[1], this.alto) : this.alto || 0, y = Math.max(alt + 6, cob ? cob + 30 : 0, q[1]); if (a.k <= 0) a.e.style.visibility = 'visible'; if (Math.abs(k - a.k) > .02) { a.k = k; a.e.style.opacity = k.toFixed(2); }
      if (Math.abs(x - a.x) + Math.abs(y - a.y) > .25) { a.x = x; a.y = y; a.e.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`; } const z = 200 - Math.round(q[2] * 20); if (z !== a.z) a.e.style.zIndex = a.z = z;
    });
  }
}
