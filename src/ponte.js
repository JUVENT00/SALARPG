// A ponte com o Bispo: a página escreve um recado trancado no Firebase, o tablet lê, pensa e responde frase por frase.
import { criaCofre, acaso, b64, de64 } from './cofre.js';
const ENTRA = 'https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=', RENOVA = 'https://securetoken.googleapis.com/v1/token?key=';
/** lê o link que o Bispo manda no Telegram. Aceita o link inteiro ou só o pedaço depois do # */
export function leLink(s) { try { const m = /[#&]b=([\w-]+)/.exec(s) || /^\s*([\w-]{80,})\s*$/.exec(s), o = JSON.parse(new TextDecoder().decode(de64(m[1]))), u = new URL(o.u); return o.v === 1 && /^https?:$/.test(u.protocol) && (u.protocol === 'https:' || /^(127\.0\.0\.1|localhost)$/.test(u.hostname)) && /^[\w-]{20,60}$/.test(o.c) && de64(o.k).length === 32 ? { u: u.origin, c: o.c, k: o.k, a: typeof o.a === 'string' ? o.a : '' } : null; } catch (e) { return null; } }
export const fazLink = (c, pagina) => pagina + '#b=' + b64(new TextEncoder().encode(JSON.stringify({ v: 1, u: c.u, c: c.c, k: c.k, ...(c.a ? { a: c.a } : {}) })));
/** ao = { estado(nome), ouvi(), fala(texto), fim(), erro(qual) } */
export class Ponte {
  constructor(guarda, ao) { this.g = guarda; this.ao = ao; this.c = null; this.d = acaso(6); this.n = 0; this.estado = 'sem'; this.pedido = null; this.ois = new Set(); this.vistos = new Set(); this.fila = Promise.resolve(); this.passe = ''; this.vence = 0; this.sinal = 0; this.vivo = false; this.rel = {};
    addEventListener('online', () => this.vivo && this.acorda(true)); addEventListener('offline', () => this.vivo && this.diz_estado('internet')); document.addEventListener('visibilitychange', () => { if (!this.vivo) return; if (document.hidden) this.sumiu = performance.now(); else if (performance.now() - (this.sumiu || 0) > 15000) this.acorda(true); }); }
  diz_estado(e) { if (this.estado === e) return; this.estado = e; this.ao.estado(e); }
  /** começa com o que tá guardado, ou com o link novo */
  async liga(link) { let c = link ? leLink(link) : null; if (link && !c) return false; if (!c) { const g = this.g('bispo'); c = g ? leLink('#b=' + g) : null; } if (!c) { this.diz_estado('sem'); return false; }
    if (!globalThis.crypto?.subtle) { this.diz_estado('inseguro'); return false; }
    if (link) { this.g('bispo', fazLink(c, '').slice(3)); this.g('bilhete', null); } this.solta(); this.c = c; this.cofre = await criaCofre(c.k, c.c); this.vivo = true; this.acorda(true); return true; }
  desliga() { this.solta(); this.c = null; this.g('bispo', null); this.g('bilhete', null); this.diz_estado('sem'); }
  solta() { this.vivo = false; this.es && this.es.close(); this.es = null; for (const k in this.rel) clearTimeout(this.rel[k]); this.pedido = null; this.s = null; this.passe = ''; }
  relogio(nome, ms, f) { clearTimeout(this.rel[nome]); this.rel[nome] = ms ? setTimeout(f, ms) : 0; }
  url(no, mais = '') { return `${this.c.u}/lobo/${this.c.c}${no ? '/' + no : ''}.json?${this.passe ? 'auth=' + this.passe + '&' : ''}${mais}`; }
  // ---------- linha aberta
  acorda(oi) { if (!this.vivo) return; this.es && this.es.close(); const es = this.es = new EventSource(this.url('')); this.sinal = performance.now(); es.addEventListener('put', e => { if (es !== this.es) return; this.sinal = performance.now(); this.tenta = 0; try { const { path, data } = JSON.parse(e.data); this.anda(path === '/' ? '' : path, data); } catch (x) { /* recado quebrado */ } });
    es.addEventListener('keep-alive', () => { this.sinal = performance.now(); }); for (const n of ['cancel', 'auth_revoked']) es.addEventListener(n, () => { if (es === this.es) this.caiu(es, true); }); es.onerror = () => { if (es === this.es && es.readyState === 2) this.caiu(es); };
    this.relogio('vigia', 20000, () => this.vigia()); if (oi) this.oi(); }
  vigia() { if (!this.vivo) return; if (!document.hidden && performance.now() - this.sinal > 50000) { this.acorda(false); return; } this.relogio('vigia', 20000, () => this.vigia()); }
  async caiu(es, login) { es.close(); this.tenta = (this.tenta || 0) + 1; let espera = Math.min(20000, 1500 * this.tenta); try { const r = await fetch(this.url('sinal')); if (r.status === 401) login = true; if (login) { this.passe = ''; await this.entra(); espera = 50; } } catch (e) { if (e.message === 'negado') { this.diz_estado('negado'); espera = 30000; } } this.relogio('volta', espera, () => this.acorda(true)); }
  anda(c, v) { if (typeof v === 'string') { if (!c.startsWith('/ouve') && !this.vistos.has(v)) { this.vistos.add(v); if (this.vistos.size > 400) this.vistos.delete(this.vistos.values().next().value); this.fila = this.fila.then(() => this.chega(v)).catch(e => console.error(e)); } } else if (v) for (const k of Object.keys(v).sort()) this.anda(c + '/' + k, v[k]); }
  /** login anônimo. Dois pedidos ao mesmo tempo esperam a mesma entrada, pra não criar conta à toa */
  entra() { return this.entrando || (this.entrando = this.entraSo().finally(() => { this.entrando = null; })); }
  async entraSo() { if (!this.c.a) throw new Error('negado'); const b = this.g('bilhete'); let r = null;
    if (b) { const q = await fetch(RENOVA + this.c.a, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: 'grant_type=refresh_token&refresh_token=' + encodeURIComponent(b) }); if (q.ok) { const x = await q.json(); r = { p: x.id_token, b: x.refresh_token, s: x.expires_in }; } }
    if (!r) { const q = await fetch(ENTRA + this.c.a, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"returnSecureToken":true}' }); if (!q.ok) throw new Error('negado'); const x = await q.json(); r = { p: x.idToken, b: x.refreshToken, s: x.expiresIn }; }
    this.passe = r.p; this.vence = Date.now() + (+r.s - 120) * 1000; this.g('bilhete', r.b); }
  async poe(o) { const v = JSON.stringify(await this.cofre.fecha(o)); for (let i = 0; ; i++) { if (this.passe && Date.now() > this.vence) await this.entra(); let r; try { r = await fetch(this.url('ouve', 'print=silent'), { method: 'PUT', body: v }); } catch (e) { if (i > 2) throw e; await new Promise(k => setTimeout(k, 500 * (i + 1))); continue; } if (r.ok) return; if (r.status === 401 && i < 2) { this.passe = ''; await this.entra(); this.acorda(false); continue; } throw new Error(r.status === 401 ? 'negado' : 'banco ' + r.status); } }
  // ---------- conversa
  oi() { if (!this.vivo) return; if (!this.s) this.diz_estado(this.estado === 'fora' ? 'fora' : 'chamando'); const id = acaso(9); this.ois.add(id); if (this.ois.size > 20) this.ois.delete(this.ois.values().next().value);
    this.poe({ t: 'oi', d: this.d, id }).then(() => this.relogio('oi', 9000, () => { this.s = null; this.diz_estado('fora'); this.faltas = (this.faltas || 0) + 1; if (this.pedido && !this.pedido.ouvi) this.falhou('fora'); this.relogio('oi', Math.min(40000, 8000 * this.faltas), () => document.hidden ? 0 : this.oi()); }), e => { this.diz_estado(e.message === 'negado' ? 'negado' : 'internet'); this.relogio('oi', 8000, () => this.oi()); }); }
  /** manda o que você falou. A resposta chega aos pedaços em ao.fala */
  diz(texto) { const p = this.pedido = { id: acaso(9), texto, k: 0, ouvi: false, t: performance.now() }; if (!this.s) { p.espera = true; this.oi(); } else this.envia(p); }
  envia(p) { p.espera = false; this.poe({ t: 'diz', d: this.d, s: this.s, n: ++this.n, id: p.id, x: p.texto }).then(() => this.relogio('pedido', 11000, () => { if (this.pedido === p && !p.ouvi) { this.falhou('fora'); this.s = null; this.oi(); } }), e => { if (this.pedido === p) this.falhou(e.message === 'negado' ? 'negado' : 'internet'); }); }
  falhou(q) { this.pedido = null; this.relogio('pedido', 0); this.ao.erro(q); }
  /** você falou por cima ou mandou parar */
  para() { const p = this.pedido; this.pedido = null; this.relogio('pedido', 0); if (p && this.s) this.poe({ t: 'para', d: this.d, s: this.s, n: ++this.n, id: acaso(9) }).catch(() => { }); }
  async chega(v) { const m = await this.cofre.abre(v); if (!m) return; const p = this.pedido;
    if (m.t === 'aqui') { const meu = this.ois.has(m.para), velho = m.de_novo && p && m.para === p.id; if (!meu && !velho) return; this.relogio('oi', 0); this.faltas = 0; if (this.s !== m.s) { this.s = m.s; this.n = 0; } this.diz_estado(m.quente ? 'pronta' : 'esquentando'); if (p && (p.espera || velho)) { p.id = acaso(9); this.envia(p); } return; }
    if (m.t === 'erro') { if (p && m.para === p.id) this.falhou('cerebro'); else if (this.ois.has(m.para)) this.diz_estado('cerebro'); return; }
    if (!p || m.para !== p.id) return; p.ouvi = true; this.relogio('pedido', 0);
    if (m.t === 'ouvi') { this.ao.ouvi(); this.relogio('pedido', 180000, () => { if (this.pedido === p) this.falhou('cerebro'); }); } else if (m.t === 'fala') { this.diz_estado('pronta'); this.ao.fala(String(m.x)); this.relogio('pedido', 120000, () => { if (this.pedido === p) { this.pedido = null; this.ao.fim(); } }); } else if (m.t === 'fim') { this.pedido = null; this.ao.fim(); } }
}
