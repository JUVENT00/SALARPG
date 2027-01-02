// O palco do RPG: abre a placa de vídeo, escolhe a qualidade, senta os bichos, ilumina e roda os quadros.
import * as THREE from 'three';
import { Revela } from '../pos.js'; import { progresso } from '../carrega.js';
import { criaSalao } from './salao.js'; import { criaChamas } from './chamas.js'; import { Bicho, carregaBicho, ilumina } from './bichos.js'; import { Olhar, VISTAS } from './olhar.js'; import { MESTRE, praSala } from './lugares.js';
export const $ = s => document.querySelector(s), corpo = document.body, qs = new URLSearchParams(location.search);
export const guarda = (k, v) => { try { if (v === undefined) return localStorage.getItem('salarpg.' + k); if (v === null) localStorage.removeItem('salarpg.' + k); else localStorage.setItem('salarpg.' + k, v); } catch (e) { return null; } };
const NIVEIS = {
  alta: { tex: 1024, sala: 1024, aniso: 8, msaa: 4, brilho: 5, mp: 2.1, poeira: 240, luzes: 5, relevo: true },
  media: { tex: 1024, sala: 512, aniso: 4, msaa: 4, brilho: 4, mp: 1.15, poeira: 150, luzes: 4, relevo: true },
  baixa: { tex: 512, sala: 256, aniso: 2, msaa: 2, brilho: 3, mp: .6, poeira: 60, luzes: 3, relevo: false, miudeza: false, luzMeia: true },
};
export function falha(titulo, texto, botao) { corpo.dataset.fase = 'erro'; $('#erro h2').textContent = titulo; $('#erro p').textContent = texto; $('#erro button').textContent = botao || 'Tentar de novo'; $('#erro button').onclick = () => location.reload(); }
function chuta(gl) {
  const e = gl.getExtension('WEBGL_debug_renderer_info'), g = String(e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)), m = navigator.deviceMemory || 8; let n;
  if (/swiftshader|llvmpipe|mali-(4|t)|mali-g(31|51|52|57)\b|adreno.{0,6} [2-5]\d\d|powervr/i.test(g) || m <= 3) n = 'baixa'; else if ((n = /adreno.{0,6} ([678])(\d)\d/i.exec(g))) n = (n[1] === '6' && n[2] < 6) || (n[1] === '7' && n[2] < 3) ? 'media' : 'alta'; else if (/mali-g(68|610|615|71|72|76|77)\b/i.test(g)) n = 'media'; else n = 'alta'; return [n, g];
}
export async function abre(o) {
  const tela = $('#tela'); let r; try { r = new THREE.WebGLRenderer({ canvas: tela, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); } catch (e) { falha('Esse navegador não abre 3D', 'A sala precisa de WebGL 2. Tenta no Chrome, no Edge ou no Safari atualizado.'); return null; }
  const gl = r.getContext(), [chute, placa] = chuta(gl), desce = { alta: 'media', media: 'baixa' }; let nivel = NIVEIS[qs.get('q')] ? qs.get('q') : NIVEIS[guarda('qualidade')] ? guarda('qualidade') : chute; const FOTO = qs.has('foto');
  if (!FOTO) { if (!qs.get('q') && guarda('abrindo') === nivel && desce[nivel]) { nivel = desce[nivel]; guarda('qualidade', nivel); } guarda('abrindo', nivel); addEventListener('pagehide', () => guarda('abrindo', '')); }
  const q = { ...NIVEIS[nivel] }; if (+qs.get('mp')) q.mp = +qs.get('mp'); q.texSala = matchMedia('(pointer: coarse)').matches ? Math.min(q.sala, 512) : q.sala; q.msaa = Math.min(q.msaa, gl.getParameter(gl.MAX_SAMPLES)); r.setPixelRatio(1); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.info.autoReset = false;
  let t = 0, abriu = 0; const vivo = () => abriu ? (performance.now() - abriu) / 1000 : 0;
  tela.addEventListener('webglcontextlost', e => { e.preventDefault(); const cedo = !document.hidden && vivo() < 45 && desce[nivel]; if (cedo) guarda('qualidade', desce[nivel]); falha('A placa de vídeo soltou a sala', cedo ? 'Faltou memória de vídeo. Vou abrir de novo um degrau mais leve.' : 'O celular ficou sem memória de vídeo ou trocou de aplicativo. É só abrir de novo.', 'Abrir de novo'); });
  const barra = $('#pavio'), diz = $('#etapa'), falas = o.falas; let vist = 0; const poe = k => { vist = Math.max(vist, k); barra.style.setProperty('--k', vist.toFixed(3)); barra.setAttribute('aria-valuenow', Math.round(vist * 100)); let f = ''; for (const [a, b] of falas) if (vist >= a) f = b; if (diz.textContent !== f) diz.textContent = f; }; progresso.ao = k => poe(k * .9);
  const V3 = THREE.Vector3, v3 = a => new V3(...a), pi = Math.PI, luz = { uCam: { value: new V3() }, uLp: { value: [0, 1, 2, 3].map(() => new V3(0, 2, 0)) }, uLc: { value: [0, 1, 2, 3].map(() => new V3()) }, uSH: { value: Array.from({ length: 9 }, () => new V3()) }, uAmb: { value: null }, uAmbF: { value: 1 } };
  let S; try { [S] = await Promise.all([criaSalao(luz, q), ...(o.antes || []).map(n => carregaBicho(n, q))]); } catch (e) { console.error(e); falha('A sala não terminou de chegar', 'A internet caiu no meio do caminho. O que já baixou fica guardado.'); return null; }
  poe(.94); luz.uT = S.un.uT; luz.uLp.value[0].set(0, .55, -3.8); luz.uLc.value[0].copy(v3(S.cab.luz.cor.fogo)).multiplyScalar(S.cab.luz.int.fogo / pi);
  const cena = new THREE.Scene(), C = criaChamas(luz, S, q), cam = new Olhar(tela), rev = new Revela(r, q); cena.add(S.grupo, C.grupo);
  let esc = +(guarda('escala2.' + nivel) || 1) || 1, W = 0, H = 0, corte = 0; const bichos = new Map(), vez = new Map(), some = [];
  const p = { r, tela, cam, C, S, rev, luz, nivel, q, cena, bichos, eu: -1, extras: [], roda: null, expo: 1, get escala() { return esc; }, get t() { return t; }, get W() { return W; }, get H() { return H; } };
  /** espera o próximo quadro, sem travar se a aba estiver escondida */
  const quadro = () => new Promise(k => { const f = setTimeout(k, 90); requestAnimationFrame(() => { clearTimeout(f); k(); }); });
  /** senta um bicho num lugar. a textura sobe num quadro, o relevo no outro, e o bicho aparece no terceiro: assim não engasga. op: { surge, ja } */
  p.senta = async (s, nome, op = {}) => { const k = (vez.get(s) || 0) + 1; vez.set(s, k); const a = bichos.get(s); if (a && a.nome === nome) return a; const d = await carregaBicho(nome, q); if (!op.ja && !d.subiu) for (const x of [d.c, d.n]) if (x) { await quadro(); r.initTexture(x); } d.subiu = true; if (vez.get(s) !== k) return null; p.tira(s, true); const b = new Bicho(nome, d, luz, q); b.senta(s); b.oc = op.ja ? 1 : 0; if (op.surge !== false && !op.ja) b.surge(); bichos.set(s, b); S.sombra(s, d.sombra); cena.add(b.raiz); b.un.uPrim.value = s === p.eu ? 1 : 0; if (op.vela !== false) C.acende(s, true, op.ja); return b; };
  p.tira = (s, troca) => { if (!troca) vez.set(s, (vez.get(s) || 0) + 1); const b = bichos.get(s); if (!b) return; bichos.delete(s); b.solta(); if (!troca) { C.acende(s, false); S.sombra(s, null); } };
  /** qual cadeira é a minha: dela só aparecem as mãos */
  p.souEu = s => { p.eu = s; bichos.forEach((b, k) => { b.un.uPrim.value = k === s ? 1 : 0; }); };
  const mede = p.mede = () => { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2.5), k = Math.min(1, Math.sqrt(q.mp * 1e6 / (w * d * h * d))) * (FOTO ? 1 : esc); W = Math.max(160, Math.round(w * d * k)); H = Math.max(120, Math.round(h * d * k)); r.setSize(W, H, false); rev.tamanho(W, H); cam.tamanho(w, h); o.mediu && o.mediu(w, h, p); };
  let adia; addEventListener('resize', () => { clearTimeout(adia); adia = setTimeout(mede, 120); });
  const passo = dt => { t += dt; const raio = C.anda(t, dt, FOTO ? +(qs.get('raio') || 0) : undefined); cam.passo(t, dt); luz.uCam.value.copy(cam.cam.position); const f = luz.uCam.value, d = cam.v.olha ? [f.x * .35, f.z * .8] : [cam.v.A.x * .6, cam.v.A.z]; C.perto(d[0], d[1]);
    bichos.forEach((b, s) => { b.oc += ((1) - b.oc) * (1 - Math.exp(-dt * 4)); S.un.uOc.value[s] = b.oc; ilumina(b, S, C, b.NL); b.passo(t, dt, p.roda); }); for (let s = 0; s < 11; s++) if (!bichos.has(s) && S.un.uOc.value[s] > 0) S.un.uOc.value[s] = Math.max(0, S.un.uOc.value[s] - dt * 3); for (const x of p.extras) x(t, dt); let nv = 0; for (let i = 0; i < 11; i++) nv += C.sai[i]; rev.fim.uniforms.ex.value += ((1.10 - .027 * nv) * p.expo - rev.fim.uniforms.ex.value) * (1 - Math.exp(-dt * 2.5)); o.passo && o.passo(t, dt, p, raio); };
  const desenha = () => { C.uEsc.value = H / (2 * Math.tan(cam.cam.fov * pi / 360)); r.info.reset(); r.setRenderTarget(rev.hdr); r.render(cena, cam.cam); rev.mostra(t); o.desenhou && o.desenhou(p); };
  cam.vai(o.vista || VISTAS.casa(), true); mede(); if (o.pronta) await o.pronta(p); passo(.016); rev.fim.uniforms.ent.value = 0; try { await r.compileAsync(cena, cam.cam); } catch (e) { /* segue */ } poe(.97); desenha(); poe(1);
  const fps = $('#fps'), aj = $('#ajustes'); let soma = 0, n = 0, lento = 0, folga = 0, ant = 0;
  function regula(dt) { soma += dt; n++; if (n < 45 && (soma < 1.5 || n < 3)) return; const m = soma / n * 1000; soma = n = 0; if (aj.open) fps.textContent = `${Math.round(1000 / m)} quadros por segundo, ${W}x${H}`; if (document.hidden) return;
    if (m > 25) { folga = 0; if (++lento < 2) return; lento = 0; if (esc > .56) { esc = Math.max(.55, esc * (m > 40 ? .78 : .88)); guarda('escala2.' + nivel, esc.toFixed(2)); mede(); } else if (m > 30 && corte < 2) { corte++; if (corte === 1) { q.brilho = 2; mede(); } else S.enxuga(); } }
    else { lento = 0; if (m < 17.6 && esc < 1 && ++folga > 12) { folga = 0; esc = Math.min(1, esc * 1.07); mede(); } } }
  p.passo = passo; p.desenha = desenha; window.mesa = p;
  if (FOTO) { corpo.dataset.foto = '1'; corpo.dataset.fase = 'dentro'; if (qs.get('hud') === '0') corpo.dataset.limpo = '1'; if (o.foto) await o.foto(p); const fim = +(qs.get('t') || 4); while (t < fim) passo(1 / 60); rev.fim.uniforms.ent.value = 1; desenha(); gl.finish(); console.log('tris', r.info.render.triangles, 'chamadas', r.info.render.calls, W + 'x' + H, nivel, placa); document.title = 'pronto'; return p; }
  await new Promise(k => setTimeout(k, 260)); corpo.dataset.fase = 'dentro'; abriu = performance.now(); setTimeout(() => guarda('abrindo', ''), 10000); o.abriu && o.abriu(p);
  // respira: enquanto a rede trabalha, celular que já está penando desenha menos, senão a conexão fica na fila atrás dos quadros
  // custo: quanto tempo um quadro prende o aparelho, contando o que o navegador faz depois do nosso código
  let custo = 0, c0 = 0; const fila = new MessageChannel(); fila.port1.onmessage = () => { custo += (performance.now() - c0 - custo) * .3; }; const roda = a => { requestAnimationFrame(roda); if (document.hidden || p.pausa) { ant = 0; return; } const d = ant ? (a - ant) / 1000 : .016, quieto = a - cam.toque > 90000 && !p.ocupado; if (ant && d < (p.respira && custo > 45 ? .4 : quieto ? .030 : .0105)) return; ant = a; c0 = performance.now(); passo(Math.min(d, .1)); rev.fim.uniforms.ent.value = Math.min(1, vivo() / 1.6); desenha(); fila.port2.postMessage(0); if (!quieto && !p.respira && vivo() > 2) regula(d); }; requestAnimationFrame(roda); corpo.dataset.pronto = '1'; return p;
}
export { VISTAS, MESTRE, praSala };
