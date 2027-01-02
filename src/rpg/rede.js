// A rede da mesa: cria e acha mesa pelo código, senta, conversa, rola dado, avisa quem está e quem caiu, e devolve a cadeira de quem volta.
// Tudo aqui já obedece às regras do database.rules.json, e também funciona com o banco aberto do modo teste.
import { initializeApp } from 'firebase/app';
import { initializeAuth, indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence, signInAnonymously } from 'firebase/auth';
import { getDatabase, connectDatabaseEmulator, ref, get, set, update, push, onValue, onChildAdded, query, orderByKey, limitToLast, onDisconnect, serverTimestamp, runTransaction, goOffline } from 'firebase/database';
const CONFIG = { apiKey: 'AIzaSyDNR7ud4y5l8xxc383TA2lBQxFoMODMGoI', authDomain: 'salarpg.firebaseapp.com', databaseURL: 'https://salarpg-default-rtdb.firebaseio.com', projectId: 'salarpg', storageBucket: 'salarpg.firebasestorage.app', messagingSenderId: '395080105906', appId: '1:395080105906:web:fd12cb95f05255f95c6eab' };
const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', DIA = 864e5, MUDO = 60000, GRACA = 7000, ts = serverTimestamp;
export const CODIGO = /^[A-HJ-NP-Z2-9]{5}$/, VOLTA = /^[A-Z]{3,10}-[A-HJ-NP-Z2-9]{4}$/;
export const sorteia = n => [...crypto.getRandomValues(new Uint8Array(n))].map(x => LETRAS[x & 31]).join('');
/** sorteio justo de 1 até o número de lados */
export const sorteiaDado = lados => { const fim = Math.floor(4294967296 / lados) * lados, v = new Uint32Array(1); do crypto.getRandomValues(v); while (v[0] >= fim); return 1 + v[0] % lados; };
export const semente = () => crypto.getRandomValues(new Uint32Array(1))[0];
/** tipo: rede, nao-achei, cadeira, bicho, codigo, espera, tirado, barrado, e dois que só o dono do banco resolve: anonimo, trancado */
export class Falha extends Error { constructor(tipo, x) { super(tipo + (x ? ': ' + (x.message || x) : '')); this.tipo = tipo; } }
const negou = e => /permission.?denied/i.test(`${e && e.code} ${e && e.message}`), prazo = (p, ms = 16000) => { let t; return Promise.race([p, new Promise((_, n) => { t = setTimeout(() => n(new Falha('rede')), ms); })]).finally(() => clearTimeout(t)); };
const rede = e => { throw e instanceof Falha ? e : new Falha('rede', e); }, dorme = ms => new Promise(r => setTimeout(r, ms));
/** abre o banco. o = { id, emulador, aberto }. id é o crachá guardado no aparelho, usado enquanto o login anônimo estiver desligado */
export async function conecta(o) {
  const app = initializeApp(CONFIG), db = getDatabase(app), c = { db, dif: 0, uid: o.id, cracha: false };
  if (o.emulador) { const [h, p] = o.emulador.split(':'); connectDatabaseEmulator(db, h, +p, o.aberto ? undefined : { mockUserToken: { user_id: o.id, sub: o.id } }); c.cracha = !o.aberto; }
  else { try { const a = initializeAuth(app, { persistence: [indexedDBLocalPersistence, browserLocalPersistence, inMemoryPersistence] }); c.uid = (await prazo(signInAnonymously(a), 14000)).user.uid; c.cracha = true; } catch (e) { if (e instanceof Falha || /network/.test(e.code || '')) throw new Falha('rede', e); /* login anônimo desligado: segue com o crachá do aparelho */ } }
  onValue(ref(db, '.info/serverTimeOffset'), s => { c.dif = s.val() || 0; }); c.agora = () => Date.now() + c.dif;
  // um lugar sem regra nenhuma: se deixa ler, o banco ainda está no modo teste
  try { await prazo(get(ref(db, 'porta'))); c.aberto = true; } catch (e) { if (negou(e)) c.aberto = false; else rede(e); }
  if (!c.aberto && !c.cracha) throw new Falha('anonimo'); return c; // as regras ligaram e o login anônimo ficou esquecido
}
/** fecha a linha com o banco, como quem fecha o jogo (usado nos testes) */
export const desliga = c => goOffline(c.db);
export class Mesa {
  constructor(c, codigo) { Object.assign(this, { c, codigo, info: null, jogadores: {}, cadeiras: {}, presenca: {}, nomes: {}, eu: null, volta: null, ligada: false, ja: false, itens: [], _ao: {}, _solta: [], _viu: new Set() }); }
  no(p) { return ref(this.c.db, `salas/${this.codigo}${p ? '/' + p : ''}`); } seg(p) { return ref(this.c.db, `segredos/${this.codigo}/${p}`); }
  /** mudou, rede(ligada), fala(item), dado(item), fora(motivo), cadeira(perdi) */
  ao(n, f) { this._ao[n] = f; return this; } diz(n, ...a) { const f = this._ao[n]; if (f) f(...a); }
  get mestre() { return this.info && this.info.mestre; } get souMestre() { return !!this.eu && this.eu === this.mestre; }
  cadeiraDe(j) { for (const n in this.cadeiras) if (this.cadeiras[n] === j) return +n; return -1; } get minha() { return this.cadeiraDe(this.eu); }
  /** está com o jogo aberto? caiu de vez só depois de um tempinho, pra recarregar a página não derrubar ninguém */
  ligado(j) { const x = this.presenca[j], a = this.c.agora(); if (j === this.eu) return true; if (!x) { const q = this.jogadores[j]; return !!q && a - q.entrouEm < 15000; } return a - x.sinal < (x.on ? MUDO : GRACA); }
  static async procura(c, codigo) { try { const i = (await prazo(get(ref(c.db, `salas/${codigo}/info`)))).val(); if (!i || !i.mestre) throw new Falha('nao-achei'); return new Mesa(c, codigo); } catch (e) { if (!negou(e)) rede(e); let so = true; try { await prazo(get(ref(c.db, `uso/${codigo}`))); } catch (x) { so = !negou(x); } throw new Falha(so ? 'barrado' : 'trancado'); } }
  static async cria(c, { nome, mesa }) {
    let nao = 0; for (let k = 0; k < 8; k++) { const cod = sorteia(5), m = new Mesa(c, cod); try { if ((await prazo(get(m.no('info')))).exists()) continue; const j = push(m.no('jogadores')).key; await prazo(set(m.no(), { info: { nome: mesa, mestre: j, criadaEm: ts() }, donos: { [j]: c.uid }, jogadores: { [j]: { nome, bicho: 'mestre', entrouEm: ts() } } })); await m.ouve(); await m.assume(j, 'MESTRE'); m.limpa(); return m; } catch (e) { m.solta(); if (!negou(e)) rede(e); nao++; } } throw new Falha(nao > 7 ? 'trancado' : 'rede');
  }
  /** começa a acompanhar a mesa: quem está, onde, e quem caiu */
  ouve() {
    if (this._ouve) return this._ouve; let avisa = false; const muda = () => { if (avisa || !this.ja) return; avisa = true; queueMicrotask(() => { avisa = false; this.confere(); this.diz('mudou'); }); }; const um = (p, f) => new Promise((ok, n) => { this._solta.push(onValue(this.no(p), s => { f(s.val()); ok(); muda(); }, e => { n(negou(e) ? new Falha('barrado') : e); if (this.ja) this.diz('fora', 'barrado'); })); });
    return this._ouve = prazo(Promise.all([um('info', v => { this.info = v; }), um('jogadores', v => { this.jogadores = v || {}; for (const j in this.jogadores) this.nomes[j] = this.jogadores[j]; }), um('cadeiras', v => { const o = {}; for (const n in v || {}) if (v[n]) o[n] = v[n]; this.cadeiras = o; }), um('presenca', v => { this.presenca = v || {}; })])).then(() => { this.ja = true; let ant = ''; const olha = () => { const s = Object.keys(this.jogadores).map(j => this.ligado(j) ? 1 : 0).join(''); if (s !== ant) { ant = s; this.diz('mudou'); } }; this._olha = setInterval(olha, 1500); return this; }, rede);
  }
  /** percebe quando o mestre me tirou, a mesa foi apagada ou perdi a cadeira */
  confere() { if (!this.eu || this._saindo) return; if (!this.info || !this.jogadores[this.eu]) { this._foi = true; return this.diz('fora', this.info ? 'tirado' : 'apagada'); } const n = this.minha; if (this._tinha >= 0 && n < 0 && !this._mudando) { this._tinha = -1; this.diz('cadeira'); } else if (n >= 0) this._tinha = n; }
  /** senta pela primeira vez: cria o jogador e pega a cadeira num passo só. quem decide é o banco */
  async entra({ nome, bicho, cadeira }) { const j = push(this.no('jogadores')).key; await this.pega(cadeira, j, { [`donos/${j}`]: this.c.uid, [`jogadores/${j}`]: { nome, bicho, entrouEm: ts(), cadeira } }); await this.assume(j); }
  /** troca de lugar */
  async muda(cadeira) { const j = this.eu, a = this.minha; if (a === cadeira) return; this._mudando = true; try { await this.pega(cadeira, j, { [`jogadores/${j}/cadeira`]: cadeira, ...(a >= 0 ? { [`cadeiras/${a}`]: null } : {}) }); } finally { this._mudando = false; } }
  async pega(n, j, mais) {
    if (this.cadeiras[n]) throw new Falha('cadeira'); const no = this.no('cadeiras/' + n);
    try { if (this.c.aberto) { const r = await prazo(runTransaction(no, v => v === null || v === j ? j : undefined)); if (!r.committed || r.snapshot.val() !== j) throw new Falha('cadeira'); } await prazo(update(this.no(), { ...mais, [`cadeiras/${n}`]: j })); if ((await prazo(get(no))).val() !== j) throw new Falha('cadeira'); } catch (e) { if (negou(e)) throw new Falha(this.cadeiras[n] && this.cadeiras[n] !== j ? 'cadeira' : 'negado', e); rede(e); }
  }
  /** vira dono do jogador j nesta aba: presença, conversa, dados e código de volta */
  async assume(j, prefixo) {
    this.eu = j; this._tinha = this.minha; this.prefixo = prefixo || this.prefixo; const c = this.c, P = this.no('presenca/' + j), on = () => ({ on: true, sinal: ts() });
    this._solta.push(onValue(ref(c.db, '.info/connected'), async s => { const l = s.val() === true; if (l !== this.ligada) { this.ligada = l; this.diz('rede', l); } if (!l) return; try { await onDisconnect(P).set({ on: false, sinal: ts() }); if (!this._saindo) await set(P, on()); } catch (e) { /* perdi o lugar: o confere avisa */ } }));
    this._solta.push(onValue(P, s => { const v = s.val(); if (v && !v.on && this.ligada && !this._saindo) set(P, on()).catch(() => { }); })); // outra aba minha fechou e me deu como fora
    this._solta.push(onValue(this.no('donos/' + j), s => { const v = s.val(); if (v && v !== c.uid && !this._saindo) this.diz('fora', 'outro'); }, () => { }));
    this._bate = setInterval(() => this.bate(), 20000); this._marca = setInterval(() => this.marca(), 6 * 36e5); this.marca(); this.segue('chat', 60); this.segue('dados', 40); await this.codigoDeVolta().catch(() => { });
  }
  bate() { if (this.eu && this.ligada && !this._saindo && !(globalThis.document && document.hidden)) set(this.no('presenca/' + this.eu), { on: true, sinal: ts() }).catch(() => { }); }
  async codigoDeVolta() { if (this.volta) return this.volta; const no = this.seg('volta/' + this.eu); let v = null; try { v = (await prazo(get(no))).val(); } catch (e) { if (!negou(e)) throw e; } if (!VOLTA.test(v || '')) { v = this.prefixo + '-' + sorteia(4); await prazo(set(no, v)); } this.volta = v; this.diz('mudou'); return v; }
  /** conversa e dados, na ordem em que aconteceram. novo = acabou de acontecer (dá pra animar). chegou = veio depois de eu abrir a mesa, mesmo que atrasado */
  segue(ramo, n) { const q = query(this.no(ramo), orderByKey(), limitToLast(n)); let pronto = false; this._solta.push(onChildAdded(q, s => { if (this._viu.has(s.key)) return; this._viu.add(s.key); const v = s.val(), i = { id: s.key, tipo: ramo === 'chat' ? 'fala' : 'dado', ...v, novo: pronto && this.c.agora() - v.hora < 9000, chegou: pronto, dado: v.tipo }; i.tipo = ramo === 'chat' ? 'fala' : 'dado'; const L = this.itens; let k = L.length; while (k && L[k - 1].id > i.id) k--; L.splice(k, 0, i); if (L.length > 240) L.splice(0, L.length - 200); this.diz(i.tipo, i, k); }, () => { })); this._solta.push(onValue(q, () => { if (!pronto) { pronto = true; this.diz('historia', ramo); } }, () => { }, { onlyOnce: true })); }
  async fala(texto) { texto = texto.replace(/\s+/g, ' ').trim().slice(0, 300); if (!texto || !this.eu) return; try { await push(this.no('chat'), { de: this.eu, texto, hora: ts() }); } catch (e) { rede(e); } }
  async rola(tipo) { const r = sorteiaDado(+tipo.slice(1)); try { await push(this.no('dados'), { de: this.eu, tipo, resultado: r, semente: semente(), hora: ts() }); } catch (e) { rede(e); } return r; }
  /** anota que a mesa está viva. mesa parada por 30 dias é apagada */
  marca() { const c = this.c, d = Math.floor(c.agora() / DIA); return update(ref(c.db), { [`uso/${this.codigo}`]: ts(), [`faxina/${d}/${this.codigo}`]: true }).catch(() => { }); }
  /** quem cria uma mesa varre as que ninguém abre há 30 dias */
  async limpa(espera = 8000) { const c = this.c, hoje = Math.floor(c.agora() / DIA); await dorme(espera); for (let d = hoje - 31; d > hoje - 62 && !this._saindo; d--) { try { const v = (await get(ref(c.db, 'faxina/' + d))).val(); for (const cod in v || {}) { const u = (await get(ref(c.db, 'uso/' + cod))).val(); if (!u || u < c.agora() - 30 * DIA) for (const r of ['segredos', 'salas', 'uso']) await set(ref(c.db, `${r}/${cod}`), null).catch(() => { }); await set(ref(c.db, `faxina/${d}/${cod}`), null); } } catch (e) { return; } await dorme(400); } }
  /** volta pra cadeira de sempre, neste aparelho ou em outro */
  async retoma({ jogador, volta, prefixo }) { await this.ouve(); if (!this.jogadores[jogador]) throw new Falha('tirado'); this.prefixo = prefixo; const d = (await prazo(get(this.no('donos/' + jogador))).catch(rede)).val(); if (d !== this.c.uid) await this.reivindica(volta, [jogador]); else if (volta) this.volta = volta; await this.assume(jogador); }
  /** confere o código de volta. alvos = jogadores com aquele bicho */
  async reivindica(codigo, alvos) {
    if (!VOLTA.test(codigo || '')) throw new Falha('codigo'); const u = this.c.uid, pede = j => prazo(set(this.seg('pedidos/' + u), { jogador: j, codigo, hora: ts() }));
    for (const j of alvos) { let certo = null; try { certo = (await prazo(get(this.seg('volta/' + j)))).val(); } catch (e) { if (!negou(e)) rede(e); } if (certo !== null && certo !== codigo) continue; // com o banco aberto dá pra conferir aqui; com as regras ligadas quem confere é o banco
      try { await pede(j); } catch (e) { if (!negou(e)) rede(e); await dorme(3200); try { await pede(j); } catch (x) { if (negou(x)) throw new Falha('espera'); rede(x); } } try { await prazo(set(this.no('donos/' + j), u)); this.volta = codigo; return j; } catch (e) { if (!negou(e)) rede(e); } }
    throw new Falha('codigo');
  }
  /** só o mestre: libera a cadeira de alguém */
  async tira(j) { const n = this.cadeiraDe(j); update(ref(this.c.db), { [`salas/${this.codigo}/vidas/${j}`]: null, [`salas/${this.codigo}/voz/ligados/${j}`]: null, [`salas/${this.codigo}/voz/mudos/${j}`]: null, [`segredos/${this.codigo}/fichas/${j}`]: null }).catch(() => { }); try { await prazo(update(this.no(), { [`donos/${j}`]: null, [`jogadores/${j}`]: null, [`presenca/${j}`]: null, ...(n >= 0 ? { [`cadeiras/${n}`]: null } : {}) })); } catch (e) { rede(e); } }
  /** sai e a cadeira continua guardada. deVez = entrega a cadeira */
  async sai(deVez) { this._saindo = true; const j = this.eu, P = j && this.no('presenca/' + j); try { if (j) { await prazo(onDisconnect(P).cancel(), 2500); if (deVez && !this.souMestre) { const n = this.minha; await prazo(update(ref(this.c.db), { [`salas/${this.codigo}/vidas/${j}`]: null, [`segredos/${this.codigo}/fichas/${j}`]: null }), 4000).catch(() => { }); await prazo(update(this.no(), { [`donos/${j}`]: null, [`jogadores/${j}`]: null, [`presenca/${j}`]: null, ...(n >= 0 ? { [`cadeiras/${n}`]: null } : {}) }), 6000); } else await prazo(set(P, { on: false, sinal: ts() }), 2500); } } catch (e) { if (deVez) { this._saindo = false; rede(e); } } this.solta(); }
  /** só o mestre: apaga a mesa toda, com conversa, dados e segredos */
  async apaga() { const c = this.c; this._saindo = true; try { if (this.eu) await prazo(onDisconnect(this.no('presenca/' + this.eu)).cancel(), 2500).catch(() => { }); await prazo(update(ref(c.db), { [`segredos/${this.codigo}`]: null, [`salas/${this.codigo}`]: null, [`uso/${this.codigo}`]: null })); } catch (e) { this._saindo = false; rede(e); } this.solta(); }
  /** para de ouvir. desarma também o aviso de queda, senão o banco guardaria a presença de quem já não está na mesa */
  solta() { if (this.eu && !this._desarmado) { this._desarmado = true; const P = this.no('presenca/' + this.eu); onDisconnect(P).cancel().catch(() => { }); if (this._foi) set(P, null).catch(() => { }); } this._saindo = true; this._solta.splice(0).forEach(f => f()); clearInterval(this._bate); clearInterval(this._olha); clearInterval(this._marca); }
}
