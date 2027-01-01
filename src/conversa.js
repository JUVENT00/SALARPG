// A página do lobo: encosta, fala, ele reage e responde com a cabeça do Bispo.
import { comeca, $, corpo, qs, guarda } from './palco.js'; import { Corpo } from './gestos.js'; import { Voz } from './voz.js'; import { Ouvido } from './ouvido.js'; import { Toque } from './toque.js'; import { Som } from './sons.js'; import { Ponte, fazLink, leLink } from './ponte.js';
const agora = () => performance.now(), pega = l => l[Math.random() * l.length | 0];
// o que ele fala quando você encosta. Sai de vez em quando, não toda vez
const BRONCA = {
  nariz: ['Ô. No nariz, não.', 'Gelado, né? Então tira o dedo.', 'Tá querendo levar um espirro na cara?'], focinho: ['Cuidado que aqui dentro tem dente.', 'Meu focinho não é botão.'], olhoE: ['Ai. Meu olho, pô.', 'No olho não.'], orelhaE: ['Escuto tudo, viu. Não precisa puxar.', 'Orelha é coisa séria.'],
  queixo: ['Aí. Bem aí.', 'Mais pra esquerda.'], testa: ['Tô pensando, calma.', 'Bate de novo que a ideia sai.'], topo: ['Não desmancha o penteado.'], bochechaE: ['Olha o respeito.', 'Tá achando que eu sou de pelúcia?'], peito: ['Não puxa a capa.', 'Essa costura foi cara.'], ombroE: ['Fala. Tô ouvindo.', 'Pode chegar, a mesa é grande.'], maoE: ['Cuidado com a unha.', 'Aperto de mão é mais embaixo.'],
};
for (const k of ['olho', 'orelha', 'bochecha', 'ombro', 'mao']) BRONCA[k + 'D'] = BRONCA[k + 'E'];
const CARINHO = ['Hmm. Não para.', 'Tá. Isso é bom.', 'Se contar pra alguém, eu nego.', 'Atrás da orelha também vale.'], ACORDEI = ['Hã? Tava só descansando o olho.', 'Tô acordado, tô acordado.'];
const VAZIA = ['Quero te responder, mas tô sem cabeça. Liga o Bispo em mim.', 'Ouvi, mas não tem ninguém aqui dentro pra pensar. Falta ligar o Bispo.', 'Bonito. Agora põe o Bispo na minha cabeça e fala de novo.'];
const FALHA = { fora: 'O Bispo não respondeu. Vê se o tablet tá ligado e com internet.', internet: 'Fiquei sem internet. Tenta de novo daqui a pouco.', cerebro: 'Ouvi, mas a cabeça travou. Fala de novo.', negado: 'O banco não me deixou entrar. As regras ou o login do Firebase tão barrando.' };
// ordens que ele entende sozinho, mesmo sem cabeça: [palavras, gesto, som, fala]
const ORDENS = [[/\b(rosn[ae]|rosnar|bravo|mostra os dentes?)\b/, 'rosna', 'rosna'], [/\b(uiv[ae]|uivar|uivo)\b/, 'uivo', 'uivo'], [/\b(boce[jg]\w*)\b/, 'bocejo', 'bocejo'], [/\b(espirr[ae]|espirrar)\b/, 'espirro', 'espirro'], [/\b(ri|rir|risada|gargalhada)\b/, 'ri', 'ri'], [/\b(fareja|farejar|cheira|cheirar)\b/, 'fareja', 'fareja'], [/\b(lambe|mostra a l[ií]ngua|p[õo]e a l[ií]ngua)\b/, 'lambe'], [/\b(pisca|piscar|piscada)\b/, 'piscaE'], [/\b(dorme|dormir|vai dormir|fecha os? olhos?)\b/, 'dorme']];
const NOMES = { sem: 'Cabeça vazia', inseguro: 'Cabeça vazia', chamando: 'Chamando o Bispo', esquentando: 'Bispo acordando', pronta: 'Bispo na cabeça', fora: 'Bispo fora do ar', internet: 'Sem internet', negado: 'Banco barrou', cerebro: 'Cabeça travada' };
const PAINEL = {
  sem: ['O lobo pensa com o Bispo', 'O Bispo mora no tablet e manda um link no Telegram. Abre esse link aqui no Chrome, ou cola ele embaixo.\n\nSem ele o lobo ainda sente o dedo e obedece: rosna, uiva, boceja, espirra, ri, fareja, pisca.'],
  inseguro: ['Abre pelo endereço com https', 'O navegador só libera o cadeado das mensagens e o microfone em página segura.'],
  chamando: ['Chamando o Bispo', 'Mandei o recado pro tablet. Costuma responder em um ou dois segundos.'],
  esquentando: ['O Bispo tá acordando', 'Ele tá carregando o cérebro no tablet e relendo o que sabe de você. Já dá pra falar: a primeira resposta é que demora mais.'],
  pronta: ['O Bispo tá na cabeça', 'O lobo responde com o cérebro e a memória dele. O que você fala aqui, ele também lembra no Telegram.'],
  fora: ['O Bispo não respondeu', 'Vê se o tablet tá ligado, com internet e com o Bispo no ar. Eu sigo chamando de tempo em tempo.'],
  internet: ['Sem internet', 'Assim que voltar eu chamo o Bispo de novo.'], negado: ['O banco barrou a entrada', 'As regras do Firebase tão ligadas e o login anônimo não passou. Confere se ele tá ativado em Authentication.'], cerebro: ['O Bispo travou pra pensar', 'O tablet respondeu, mas o modelo não. Costuma voltar sozinho em um minuto.'],
};
const est = { modo: 'solto', carinho: 0, ult: agora(), sono: false, fim: true, falou: 0, bocejo: 0, ativo: false }; let P, C, V, O, T, S, B;
const voce = $('#voce'), lobo = $('#lobo'), dito = $('#lobo .dito'), falta = $('#lobo .falta'), mic = $('#mic');
function modo(m) { if (est.modo === m) return; est.modo = m; corpo.dataset.modo = m; mic.setAttribute('aria-label', m === 'ouvindo' ? 'Parar de ouvir' : 'Falar com o lobo'); S.fogo(m === 'ouvindo' ? 0 : m === 'falando' ? .45 : 1); acesa(m !== 'solto'); if (m !== 'solto') C.larga(); if (m === 'ouvindo') { P.vida.s.alvo = 'voce'; P.vida.s.ate = P.t + 60; } if (m === 'solto') P.vida.s.ate = P.t + 4; }
/** a tela não apaga no meio do papo */
async function acesa(a) { clearTimeout(est.apaga); if (a) { if (!est.luz) { est.luz = true; try { est.trava = await navigator.wakeLock.request('screen'); est.trava.addEventListener('release', () => { est.luz = false; }); } catch (e) { est.luz = false; } } } else est.apaga = setTimeout(() => { est.trava && est.trava.release().catch(() => { }); est.trava = null; }, 20000); }
function legenda(t, aviso) { lobo.classList.toggle('aviso', !!aviso); dito.textContent = aviso ? t : ''; falta.textContent = aviso ? '' : t; clearTimeout(est.some); if (aviso) est.some = setTimeout(() => { if (lobo.classList.contains('aviso')) dito.textContent = ''; }, 7000); }
function mexeu() { est.ult = agora(); P.cam.toque = est.ult; if (est.sono) { est.sono = false; C.faz('susto'); P.vida.s.alvo = 'voce'; P.vida.s.ate = P.t + 5; return true; } return false; }
function ativa() { if (est.ativo) { S.acorda(); return; } est.ativo = true; S.acorda(); V.destrava(); }
function gesto(g, som) { C.faz(g); if (som) S.toca(som); }
/** uma fala dele que não vem do Bispo */
function solta(texto) { est.fim = true; B.para(); V.para(); modo('falando'); V.fala(texto); }
function interrompe() { B.para(); V.para(); S.cala(); est.fim = true; }
// ---------- o que você diz
function escuta() { interrompe(); voce.textContent = ''; voce.classList.remove('fixa'); legenda(''); modo('ouvindo'); C.faz('orelhas');
  O.escuta({ parcial(t) { voce.textContent = t; P.cam.toque = agora(); }, final(t) { recebe(t); }, nada() { modo('solto'); if (!est.sozinho) legenda('Não ouvi nada. Toca de novo e fala.', true); est.sozinho = false; }, erro(t, escreve) { modo('solto'); legenda(t, true); if (escreve) painelChrome(); } }); }
function recebe(t) { est.sozinho = false; t = t.trim(); if (!t) { modo('solto'); return; } interrompe(); mexeu(); voce.textContent = t; voce.classList.add('fixa'); const s = t.toLowerCase(), curto = s.split(/\s+/).length <= 5 && !/\?/.test(s), o = curto && ORDENS.find(x => x[0].test(s));
  if (o) { legenda(''); modo('solto'); if (o[1] === 'dorme') { est.sono = true; } else { gesto(o[1], o[2]); } setTimeout(() => { if (voce.textContent === t) voce.textContent = ''; }, 3500); return; }
  if (!B.c) { solta(pega(VAZIA)); return; } legenda(''); est.fim = false; modo('pensando'); B.diz(t); }
/** gesto que combina com a frase */
function atua(f) { const s = f.toLowerCase(); if (/\b(haha|kkk|rsrs|hehe)/.test(s)) C.faz('ri'); else if (/^(sim|claro|isso|exato|com certeza|pode|bora|fechado|beleza|tá certo|verdade)\b/.test(s)) C.faz('concorda'); else if (/^(não|nem|nunca|jamais|que nada)(?![\p{L}])/u.test(s)) C.faz('nega'); else if (/\?\s*$/.test(s)) C.faz('pergunta'); else if (/!/.test(s)) C.faz('animado'); }
// ---------- o dedo
function tocou(n) { const acordou = mexeu(); ativa(); if (acordou) { if (Math.random() < .7 && V.ligada) solta(pega(ACORDEI)); return; } if (est.modo === 'ouvindo') return; const k = n.replace(/[ED]$/, ''), lado = n.slice(-1); let som = '';
  if (k === 'nariz') { est.nariz = (agora() - (est.narizT || 0) < 6000 ? est.nariz || 0 : 0) + 1; est.narizT = agora(); if (est.nariz % 3 === 1) gesto('fareja', som = 'fareja'); else if (est.nariz % 3 === 2) gesto('espirro', som = 'espirro'); else gesto('rosna', som = 'rosna'); } else if (k === 'focinho') gesto(Math.random() < .5 ? 'lambe' : 'focinho'); else if (k === 'olho') gesto('pisca' + lado, som = 'ai'); else if (k === 'orelha') gesto('orelha' + lado); else if (k === 'bochecha') gesto('empurra' + lado); else if (k === 'queixo') gesto('lambe'); else if (k === 'testa' || k === 'topo') gesto('focinho'); else if (k === 'mao') gesto('mao'); else gesto('concorda');
  if (est.modo === 'solto' && BRONCA[n] && !(k === 'nariz' && est.nariz % 3) && agora() - est.falou > 5000 && Math.random() < .5) { est.falou = agora(); setTimeout(() => { if (est.modo === 'solto') solta(pega(BRONCA[n])); }, som ? 1500 : 350); } }
function carinhou() { mexeu(); ativa(); S.toca('hum', .8); if (est.modo === 'solto' && agora() - est.falou > 9000 && Math.random() < .55) { est.falou = agora(); setTimeout(() => { if (est.modo === 'solto') solta(pega(CARINHO)); }, 1300); } }
// ---------- painéis
const pn = $('#ponte'), noChrome = $('#nochrome'); function painelPonte(a) { pn.hidden = !a; $('#estado').setAttribute('aria-expanded', a); if (a) { P.painel(false); pintaPonte(); } }
function pintaPonte() { const e = B.estado, [h, t] = PAINEL[e] || PAINEL.sem; $('#ponte h2').textContent = h; $('#ponte .explica').textContent = t; $('#cola').hidden = !!B.c || e === 'inseguro'; $('#chama').hidden = !B.c || !/fora|internet|negado|cerebro/.test(e); $('#desliga').hidden = !B.c; noChrome.hidden = O.tem || !/android/i.test(navigator.userAgent); if (!noChrome.hidden) noChrome.href = intencao(B.c); }
function painelChrome() { if (!O.tem) { painelPonte(true); $('#ponte .nota').textContent = 'Este navegador não escuta. No Chrome o microfone funciona; aqui dá pra escrever.'; } }
function teclado(a) { $('#escreve').hidden = !a; $('#teclado').setAttribute('aria-expanded', a); if (a) { corpo.dataset.escreve = '1'; interrompe(); O.para(); modo('solto'); $('#texto').focus(); } else { delete corpo.dataset.escreve; $('#texto').blur(); } }
function liga(p) {
  P = p; C = new Corpo(p.vida); S = new Som(guarda('som') !== 'nao'); V = new Voz(guarda); O = new Ouvido(); V.ligada = S.ligado;
  V.ao = { frase(a) { modo('falando'); S.cala(); legenda(a.f); atua(a.f); }, calou() { dito.textContent += falta.textContent; falta.textContent = ''; if (!est.fim) return; acabou(); } };
  B = new Ponte(guarda, { estado(e) { corpo.dataset.bispo = e; $('#estado span').textContent = NOMES[e] || e; if (e === 'pronta') { if (!est.chegou) { est.chegou = true; C.faz('orelhas'); } } if (!pn.hidden) pintaPonte(); }, ouvi() { modo('pensando'); }, fala(x) { P.cam.toque = agora(); V.fala(x); }, fim() { est.fim = true; if (!V.falando) acabou(); }, erro(q) { est.fim = true; solta(FALHA[q] || FALHA.cerebro); est.calado = true; } });
  T = new Toque(p, { segura(n) { const s = p.vida.s; if (est.modo !== 'ouvindo') { s.dedo = T.dedo; s.alvo = 'dedo'; s.ate = p.t + 30; } }, solta() { const s = p.vida.s; s.alvo = 'voce'; s.ate = p.t + 3; }, toque: tocou, carinho: carinhou });
  mic.addEventListener('click', () => { ativa(); mexeu(); painelPonte(false); if (est.modo === 'ouvindo') { O.para(); modo('solto'); voce.textContent = ''; return; } escuta(); });
  $('#estado').addEventListener('click', () => painelPonte(pn.hidden)); p.tela.addEventListener('pointerdown', () => { painelPonte(false); if (corpo.dataset.escreve) teclado(false); }); $('#engrenagem').addEventListener('click', () => painelPonte(false));
  $('#cola').addEventListener('submit', async e => { e.preventDefault(); const i = $('#link'), ok = await B.liga(i.value.trim()); $('#ponte .nota').textContent = ok ? '' : 'Esse link não é o do Bispo. Copia ele inteiro lá no Telegram.'; if (ok) { i.value = ''; i.blur(); } pintaPonte(); });
  $('#chama').addEventListener('click', () => B.acorda(true)); $('#desliga').addEventListener('click', () => { B.desliga(); pintaPonte(); });
  $('#teclado').addEventListener('click', () => { ativa(); teclado(true); }); $('#escreve').addEventListener('submit', e => { e.preventDefault(); ativa(); const i = $('#texto'), t = i.value; if (!t.trim()) return; i.value = ''; recebe(t); });
  $('#texto').addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') teclado(false); });
  const sm = $('#som'); sm.setAttribute('aria-pressed', S.ligado); sm.addEventListener('click', () => { const l = !S.ligado; guarda('som', l ? 'sim' : 'nao'); V.ligada = l; if (!l) V.para(); S.muda(l); sm.setAttribute('aria-pressed', l); if (l) ativa(); if (est.modo === 'falando') acabou(); });
  const gr = $('#grossa'); gr.value = V.grossa; gr.addEventListener('change', () => { V.grossa = +gr.value; guarda('grossa', gr.value); ativa(); if (est.modo === 'solto' || est.modo === 'falando') solta('Assim tá bom?'); });
  const so = $('#solto'); so.checked = guarda('solto') !== 'nao'; so.addEventListener('change', () => guarda('solto', so.checked ? 'sim' : 'nao'));
  const vv = window.visualViewport; if (vv) { const f = () => corpo.style.setProperty('--teclado', Math.max(0, innerHeight - vv.height - vv.offsetTop).toFixed(0) + 'px'); vv.addEventListener('resize', f); vv.addEventListener('scroll', f); }
  addEventListener('keydown', e => { if (e.target.closest && e.target.closest('input,button,a')) return; if (e.key === ' ') { e.preventDefault(); mic.click(); } else if (e.key === 'Enter') { e.preventDefault(); teclado(true); } else if (e.key === 'Escape') painelPonte(false); });
  p.conversa = { est, C, V, O, T, S, B, recebe, tocou, carinhou, modo };
}
/** ele terminou de responder: se for conversa, volta a ouvir */
function acabou() { const papo = est.modo !== 'solto' && B.c && !est.calado && voce.textContent && O.tem && $('#solto').checked && !corpo.dataset.escreve && !document.hidden; est.calado = false; modo('solto'); clearTimeout(est.limpa); est.limpa = setTimeout(() => { if (est.modo === 'solto') { dito.textContent = ''; voce.textContent = ''; } }, 6500); if (papo) setTimeout(() => { if (est.modo === 'solto') { escuta(); est.sozinho = true; } }, 350); }
function antes(t, dt) {
  const [b, enf, ate, lg] = V.passo(), a = V.atual; if (a && a.t0 && ate !== est.ate) { est.ate = ate; const k = a.f.indexOf(' ', Math.max(0, ate - 1)), m = k < 0 ? a.f.length : k; dito.textContent = a.f.slice(0, m); falta.textContent = a.f.slice(m); }
  T.passo(dt); C.lado = -T.lado; const e = T.esfrega > .25 ? Math.min(1, (T.esfrega - .25) * 1.9) : 0, q = agora();
  if (est.modo !== 'solto' || T.id !== null) { est.ult = q; P.cam.toque = q; } else if (!est.sono && q - est.ult > 75000 && q - est.bocejo > 50000) { est.bocejo = q; gesto('bocejo', est.ativo ? 'bocejo' : ''); } if (!est.sono && q - est.ult > 240000) est.sono = true;
  C.passo(t, dt, { ouvindo: est.modo === 'ouvindo' ? 1 : 0, pensando: est.modo === 'pensando' ? 1 : 0, carinho: T.parte === 'queixo' ? 0 : e, queixo: T.parte === 'queixo' ? e : 0, dormindo: est.sono ? 1 : 0 }, b, enf, lg);
}
function mediu(w, h, p) { p.cam.sobe = h > w ? .20 : .06; }
/** aberto de dentro do Telegram (ou outro navegador sem ouvido): antes de baixar a sala toda, manda pro Chrome */
function desvio() {
  const c = leLink(location.hash), R = window.SpeechRecognition || window.webkitSpeechRecognition; if (R || !c || !/android/i.test(navigator.userAgent) || qs.get('foto')) return Promise.resolve();
  return new Promise(segue => { const d = $('#desvio'), url = fazLink(c, location.origin + location.pathname); d.hidden = false; $('#desvio a').href = intencao(c); $('#copia').addEventListener('click', async () => { let foi = false; try { await navigator.clipboard.writeText(url); foi = true; } catch (e) { const t = document.createElement('textarea'); t.value = url; corpo.append(t); t.select(); try { foi = document.execCommand('copy'); } catch (x) { /* não deu */ } t.remove(); } $('#copia').textContent = foi ? 'Copiado. Cola no Chrome' : 'Não deixou copiar'; }); $('#fica').addEventListener('click', () => { d.hidden = true; segue(); }); });
}
const intencao = c => 'intent://' + location.host + location.pathname + (c ? fazLink(c, '') : '') + '#Intent;scheme=https;package=com.android.chrome;end';
desvio().then(() => comeca({
  vista: 'conversa', liga, antes, mediu,
  falas: [[0, 'Pondo lenha na lareira'], [.22, 'Puxando a cadeira dele'], [.45, 'Costurando a capa'], [.72, 'Penteando o pelo, fio por fio'], [.93, 'Acordando o lobo']],
  foto(p) { const c = p.conversa; if (qs.get('modo')) c.modo(qs.get('modo')); if (qs.get('voce')) { voce.textContent = qs.get('voce'); voce.classList.add('fixa'); } if (qs.get('diz')) { const t = qs.get('diz'), m = +(qs.get('ate') || 999); dito.textContent = t.slice(0, m); falta.textContent = t.slice(m); } if (qs.get('bispo')) { corpo.dataset.bispo = qs.get('bispo'); $('#estado span').textContent = NOMES[qs.get('bispo')]; } if (qs.get('ponte')) { painelPonte(true); } if (qs.get('escreve')) teclado(true); if (qs.get('gesto') || qs.get('jeito') || qs.get('fb')) { const g = qs.get('gesto'), ini = +(qs.get('t') || 5) - +(qs.get('u') || 1); c.g = g && { nome: g, ini }; const a0 = c.C.passo.bind(c.C); c.C.passo = (t, dt, j, b, e, l) => { if (c.g && t >= c.g.ini) { c.C.faz(c.g.nome); c.g = null; } const k = qs.get('jeito'); if (k) { j = { [k]: 1 }; c.C.lado = +(qs.get('lado') || 1); } a0(t, dt, j, +(qs.get('fb') || 0) || b, e, l); }; } for (const k in p.vida.c) if (qs.get(k)) { const z = p.vida.zero; z[k] = +qs.get(k); } },
  abriu() { est.ult = agora(); setTimeout(() => S.prepara(), 2500); setTimeout(() => { if (!est.ativo && !dito.textContent) legenda(O.tem ? 'Encosta nele. Ou toca no selo e fala.' : 'Encosta nele. Ou toca na pena e escreve.', true); }, 1800); const h = location.hash; if (/[#&]b=/.test(h)) { B.liga(h).then(ok => { if (ok && O.tem) history.replaceState(null, '', location.pathname + location.search); if (!ok) painelPonte(true); }); } else B.liga(); addEventListener('hashchange', () => { if (/[#&]b=/.test(location.hash)) B.liga(location.hash); }); },
}));
