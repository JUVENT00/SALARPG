// As regras da partida: classes, ficha, itens, golpes e experiência. Nada aqui mexe em tela nem em rede: entra dado, sai conta.
// A conta inteira é uma só: joga o D20, soma o número da ficha e compara. Deu igual ou mais, conseguiu.
export const ATRIB = ['forca', 'agilidade', 'inteligencia', 'carisma'], NOMES = { forca: 'Força', agilidade: 'Agilidade', inteligencia: 'Inteligência', carisma: 'Carisma', defesa: 'Defesa', vida: 'Vida', mana: 'Mana', nivel: 'Nível', xp: 'XP', ouro: 'Ouro', classe: 'Classe' };
/** a ficha que já vem pronta. o mestre pode renomear tudo, e tirar o que não é `fixo` */
export const CAMPOS = { classe: { nome: 'Classe', tipo: 'classe', ordem: 0, fixo: 1 }, nivel: { nome: 'Nível', tipo: 'numero', ordem: 1, fixo: 1 }, xp: { nome: 'XP', tipo: 'numero', ordem: 2, fixo: 1 }, ouro: { nome: 'Ouro', tipo: 'numero', ordem: 3, fixo: 1 }, vida: { nome: 'Vida', tipo: 'vida', ordem: 4, fixo: 1 }, mana: { nome: 'Mana', tipo: 'barra', ordem: 5, fixo: 1 }, forca: { nome: 'Força', tipo: 'atributo', ordem: 6 }, agilidade: { nome: 'Agilidade', tipo: 'atributo', ordem: 7 }, inteligencia: { nome: 'Inteligência', tipo: 'atributo', ordem: 8 }, carisma: { nome: 'Carisma', tipo: 'atributo', ordem: 9 }, defesa: { nome: 'Defesa', tipo: 'numero', ordem: 10, fixo: 1 } };
export const CLASSES = {
  guerreiro: { nome: 'Guerreiro', frase: 'Aguenta a pancada e devolve em dobro.', serve: 'Bom pra quem quer bater e ficar em pé.', vida: 24, mana: 6, forca: 3, agilidade: 1, inteligencia: 0, carisma: 1, defesa: 11, principal: 'forca', ouro: 10, kit: ['espada_velha', 'escudo', 'couro', 'cura'], hab: { nome: 'Golpe Devastador', custo: 3, alvo: 'inimigo', texto: 'Ataca com +2 pra acertar. Se pegar, o dano é em dobro.' } },
  mago: { nome: 'Mago', frase: 'Frágil, curioso e muito perigoso.', serve: 'Bom pra quem quer acertar vários de uma vez.', vida: 17, mana: 14, forca: 0, agilidade: 1, inteligencia: 4, carisma: 1, defesa: 11, principal: 'inteligencia', ouro: 12, kit: ['cajado', 'mana', 'perg_luz', 'cura'], hab: { nome: 'Bola de Fogo', custo: 4, alvo: 'todos', texto: 'Queima todos os inimigos da mesa com 2 dados de 6. Não erra.' } },
  ladino: { nome: 'Ladino', frase: 'Ninguém viu entrar. Ninguém viu sair.', serve: 'Bom pra quem quer um golpe certeiro e mão leve.', vida: 19, mana: 8, forca: 1, agilidade: 4, inteligencia: 1, carisma: 1, defesa: 12, principal: 'agilidade', ouro: 15, kit: ['adaga', 'chave_mestra', 'bomba', 'cura'], hab: { nome: 'Golpe pelas Costas', custo: 3, alvo: 'inimigo', texto: 'Ataca com +4 pra acertar e soma 2 dados de 6 no dano.' } },
  clerigo: { nome: 'Clérigo', frase: 'Reza baixinho e levanta quem caiu.', serve: 'Bom pra quem gosta de salvar os outros.', vida: 21, mana: 12, forca: 1, agilidade: 0, inteligencia: 1, carisma: 3, defesa: 12, principal: 'carisma', ouro: 10, kit: ['maca', 'escudo', 'antidoto', 'cura'], hab: { nome: 'Luz que Cura', custo: 4, alvo: 'amigo', texto: 'Cura 2 dados de 6 mais o seu Carisma. Levanta até quem está caído.' } },
  cacador: { nome: 'Caçador', frase: 'Uma flecha, um problema a menos.', serve: 'Bom pra quem não gosta de errar.', vida: 20, mana: 8, forca: 1, agilidade: 3, inteligencia: 1, carisma: 0, defesa: 12, principal: 'agilidade', ouro: 12, kit: ['arco', 'couro', 'corda', 'cura'], hab: { nome: 'Flecha Certeira', custo: 3, alvo: 'inimigo', texto: 'Não precisa de D20: acerta sempre, e soma 4 no dano.' } },
  bardo: { nome: 'Bardo', frase: 'Toca mal, mas toca com coragem.', serve: 'Bom pra quem quer conversar e animar a turma.', vida: 19, mana: 12, forca: 0, agilidade: 1, inteligencia: 1, carisma: 4, defesa: 11, principal: 'carisma', ouro: 15, kit: ['alaude', 'couro', 'caneca', 'cura'], hab: { nome: 'Canção de Coragem', custo: 4, alvo: 'amigos', texto: 'Joga 1 dado de 6: a turma toda cura esse tanto e ganha +2 no próximo golpe.' } },
};
/** experiência que cada nível pede */
export const NIVEL = [0, 0, 40, 100, 180, 280, 400, 550, 750, 1000, 1300], MAXIMO = 10;
export const DIFICULDADE = { 8: 'fácil', 10: 'tranquilo', 12: 'médio', 15: 'difícil', 18: 'quase impossível' }, dificil = d => d <= 8 ? 'fácil' : d <= 10 ? 'tranquilo' : d <= 13 ? 'médio' : d <= 16 ? 'difícil' : 'quase impossível';
export const RARIDADE = [null, { nome: 'Comum', cor: '#c9b48c' }, { nome: 'Raro', cor: '#6fb0ef' }, { nome: 'Épico', cor: '#c07bf0' }, { nome: 'Lendário', cor: '#ffb340' }];
export const TIPOS_ITEM = { arma: 'Arma', corpo: 'Armadura', escudo: 'Escudo', cabeca: 'Cabeça', costas: 'Capa', pes: 'Pés', dedo: 'Anel', pescoco: 'Amuleto', pocao: 'Poção', comida: 'Comida', pergaminho: 'Pergaminho', chave: 'Chave', missao: 'Missão', tralha: 'Tralha' }, VESTE = ['arma', 'corpo', 'escudo', 'cabeca', 'costas', 'pes', 'dedo', 'pescoco'];
const int = (x, d = 0) => { const n = Math.round(+x); return Number.isFinite(n) ? n : d; }, pr = (a, b, x) => Math.min(b, Math.max(a, x));
// ---------------- efeito de item: um texto curtinho, tipo "dano=1d8;atrib=forca;acerto=1"
const LETRA = new Set(['dano', 'atrib', 'fere', 'queima']); export const CHAVES = ['dano', 'atrib', 'acerto', 'mais', ...ATRIB, 'defesa', 'vida', 'mana', 'cura', 'energia', 'levanta', 'dobro', 'veneno', 'protege', 'sorte', 'coragem', 'fere', 'queima', 'ouro', 'duvida'];
export function efeito(t) { const o = {}; for (const p of String(t || '').split(';')) { const [k, v] = p.split('='); if (!CHAVES.includes(k) || v === undefined) continue; if (LETRA.has(k)) o[k] = v.trim(); else { const n = int(v, NaN); if (Number.isFinite(n)) o[k] = n; } } return o; }
export const escreveEfeito = o => CHAVES.filter(k => o[k] !== undefined && o[k] !== '' && o[k] !== 0).map(k => `${k}=${o[k]}`).join(';').slice(0, 200);
const mais = n => (n < 0 ? '−' : '+') + Math.abs(n), dd = t => { const d = dados(t); return d.n ? (d.n > 1 ? `${d.n} dados de ${d.l}` : `1 dado de ${d.l}`) + (d.m ? ` ${mais(d.m)}` : '') : String(d.m); };
/** o efeito em português, uma frase por linha */
export function dizEfeito(i) {
  const e = typeof i === 'string' ? efeito(i) : efeito(i.efeito), L = []; if (e.dano) L.push(`Dano: ${dd(e.dano)}${e.mais ? ' ' + mais(e.mais) : ''} + ${e.atrib === 'maior' ? 'seu melhor atributo' : NOMES[e.atrib] || 'Força'}`); if (e.acerto) L.push(`${mais(e.acerto)} pra acertar`);
  for (const k of [...ATRIB, 'defesa']) if (e[k]) L.push(`${mais(e[k])} de ${NOMES[k]}`); if (e.vida) L.push(`${mais(e.vida)} de vida máxima`); if (e.mana) L.push(`${mais(e.mana)} de mana máxima`);
  if (e.levanta) L.push('Levanta quem caiu, com a vida cheia'); if (e.cura) L.push(`Cura ${e.cura} de vida`); if (e.energia) L.push(`Devolve ${e.energia} de mana`); if (e.dobro) L.push('O próximo golpe que acertar faz o dobro'); if (e.veneno) L.push(`O próximo golpe que acertar faz mais ${e.veneno}`); if (e.protege) L.push(`${mais(e.protege)} de Defesa até a briga acabar`); if (e.sorte) L.push(`${mais(e.sorte)} no próximo D20`); if (e.coragem) L.push(`A turma toda ganha ${mais(e.coragem)} no próximo golpe`); if (e.fere) L.push(`Fere um inimigo com ${dd(e.fere)}`); if (e.queima) L.push(`Queima todos os inimigos com ${dd(e.queima)}`); if (e.ouro) L.push(`Vale ${e.ouro} de ouro`); if (e.duvida) L.push('Metade das vezes cura 8. Na outra metade, tira 3');
  return L;
}
/** pra que lado o item mira quando usa: '' não usa, 'eu', 'amigo', 'inimigo', 'inimigos', 'turma' */
export function mira(i) { const e = efeito(i.efeito); if (e.fere) return 'inimigo'; if (e.queima) return 'inimigos'; if (e.coragem) return 'turma'; if (e.cura || e.energia || e.levanta) return 'amigo'; if (e.dobro || e.veneno || e.protege || e.sorte || e.ouro || e.duvida) return 'eu'; return ''; }
export const veste = i => VESTE.includes(i.tipo);
// ---------------- dados
/** "2d6+1" -> { n: 2, l: 6, m: 1 } */
export function dados(t) { const m = /^\s*(?:(\d{1,2})d(4|6|8|10|12|20))?\s*([+-]\s*\d{1,3}|\d{1,3})?\s*$/i.exec(String(t || '')); if (!m) return { n: 0, l: 6, m: 0 }; return { n: m[1] ? pr(1, 8, +m[1]) : 0, l: m[2] ? +m[2] : 6, m: m[3] ? int(m[3].replace(/\s/g, '')) : 0 }; }
export const maximo = t => { const d = dados(t); return d.n * d.l + d.m; }, media = t => { const d = dados(t); return d.n * (d.l + 1) / 2 + d.m; };
// ---------------- ficha
/** valores de quem acabou de escolher a classe */
export function nova(classe) { const c = CLASSES[classe]; if (!c) return null; return { classe, nivel: 1, xp: 0, ouro: c.ouro, vida: c.vida, vidaMax: c.vida, mana: c.mana, manaMax: c.mana, ...Object.fromEntries(ATRIB.map(a => [a, c[a]])), defesa: c.defesa }; }
/** soma ficha e equipamento: é com isso que o jogo faz conta */
export function conta(f) {
  const v = (f && f.valores) || {}, inv = (f && f.inventario) || {}, o = { classe: CLASSES[v.classe] ? v.classe : '', nivel: pr(1, MAXIMO, int(v.nivel, 1)), xp: Math.max(0, int(v.xp)), ouro: Math.max(0, int(v.ouro)), de: {} }, so = Object.fromEntries([...ATRIB, 'defesa', 'vida', 'mana', 'acerto', 'mais'].map(k => [k, 0])); let arma = null;
  for (const id in inv) { const i = inv[id]; if (!i || !i.equipado || !veste(i)) continue; const e = efeito(i.efeito); for (const k in so) if (e[k]) { so[k] += e[k]; (o.de[k] = o.de[k] || []).push([i.nome, e[k]]); } if (i.tipo === 'arma') arma = { id, nome: i.nome, icone: i.icone, ...e }; }
  for (const a of ATRIB) o[a] = int(v[a]) + so[a]; o.defesa = int(v.defesa, 10) + so.defesa; o.vidaMax = Math.max(1, int(v.vidaMax, 10) + so.vida); o.manaMax = Math.max(0, int(v.manaMax) + so.mana); o.vida = pr(0, o.vidaMax, int(v.vida, o.vidaMax)); o.mana = pr(0, o.manaMax, int(v.mana, o.manaMax));
  const pri = (CLASSES[o.classe] || {}).principal || 'forca', at = !arma ? 'forca' : arma.atrib === 'maior' ? ATRIB.reduce((a, b) => o[b] > o[a] ? b : a) : ATRIB.includes(arma.atrib) ? arma.atrib : 'forca'; o.principal = pri; o.arma = arma; o.atribArma = at; o.dano = (arma && arma.dano) || '1d4'; o.acerto = o[at] + so.acerto; o.fixo = o[at] + so.mais; return o;
}
/** quanto falta pro próximo nível: [andou, precisa] dentro do nível */
export const caminho = (n, xp) => n >= MAXIMO ? [1, 1] : [Math.max(0, xp - NIVEL[n]), NIVEL[n + 1] - NIVEL[n]];
/** soma experiência e sobe de nível quantas vezes precisar. devolve o que mudou nos valores e quantos níveis subiu */
export function ganhaXp(v, xp) { const o = { xp: Math.max(0, int(v.xp) + int(xp)) }; let n = pr(1, MAXIMO, int(v.nivel, 1)), s = 0; while (n < MAXIMO && o.xp >= NIVEL[n + 1]) { n++; s++; } if (s) { const p = (CLASSES[v.classe] || {}).principal || 'forca'; o.nivel = n; o.vidaMax = int(v.vidaMax, 10) + 5 * s; o.vida = Math.max(0, int(v.vida)) + 5 * s; o.manaMax = int(v.manaMax) + 2 * s; o.mana = int(v.mana) + 2 * s; o[p] = Math.min(12, int(v[p]) + s); } return [o, s]; }
// ---------------- golpes. `b` são as ajudas de agora: { dobro, veneno, protege, sorte, coragem }
/** o que o jogador vai jogar: soma no D20, dados de dano e o fixo. hab = usando a habilidade da classe */
export function golpe(c, hab, b = {}) { const d = dados(c.dano), g = { d20: true, soma: c.acerto + (b.coragem || 0) + (b.sorte || 0), dados: Array(Math.max(1, d.n)).fill(d.l), fixo: c.fixo + d.m + (b.coragem ? 2 : 0) + (b.veneno || 0), vezes: b.dobro ? 2 : 1, alvo: 'inimigo' }; if (!hab) return g; const k = c.classe;
  if (k === 'guerreiro') { g.soma += 2; g.vezes *= 2; } else if (k === 'ladino') { g.soma += 4; g.dados.push(6, 6); } else if (k === 'cacador') { g.d20 = false; g.fixo += 4; } else if (k === 'mago') return { d20: false, soma: 0, dados: [6, 6], fixo: Math.floor((c.nivel - 1) / 2) * 2, vezes: 1, alvo: 'todos' }; else if (k === 'clerigo') return { d20: false, soma: 0, dados: [6, 6], fixo: Math.max(0, c.carisma), vezes: 1, alvo: 'amigo', cura: true }; else if (k === 'bardo') return { d20: false, soma: 0, dados: [6], fixo: Math.floor((c.nivel - 1) / 2), vezes: 1, alvo: 'amigos', cura: true }; return g; }
/** acertou? 20 no dado é golpe perfeito (dobra), 1 no dado erra sempre */
export function resolve(d20, soma, defesa, rolado, fixo, vezes = 1) { const perfeito = d20 === 20, feio = d20 === 1, ok = perfeito || (!feio && d20 + soma >= defesa); return { ok, perfeito, feio, total: d20 + soma, dano: ok ? Math.max(1, (rolado + fixo) * (vezes * (perfeito ? 2 : 1))) : 0 }; }
/** passou no teste? 20 passa sempre, 1 falha sempre */
export const passou = (d20, soma, dif) => d20 === 20 || (d20 !== 1 && d20 + soma >= dif);
/** como o monstro está, sem contar o número pra ninguém */
export const estado = (v, m) => v <= 0 ? 'caido' : v >= m ? 'inteiro' : v > m * .6 ? 'arranhado' : v > m * .3 ? 'ferido' : 'por um fio', ESTADOS = ['inteiro', 'arranhado', 'ferido', 'por um fio', 'caido'];
/** quem joga primeiro: maior iniciativa; empatou, o jogador passa na frente */
export const ordena = L => [...L].sort((a, b) => b.valor - a.valor || (a.tipo === 'm') - (b.tipo === 'm') || (a.nome < b.nome ? -1 : 1));
/** próximo de pé na fila. devolve [posição, virou a rodada?] ou null se não sobrou ninguém */
export function proximo(fila, vez, caido) { const n = fila.length; for (let k = 1; k <= n; k++) { const i = (vez + k) % n; if (!caido(fila[i])) return [i, vez + k >= n]; } return null; }
/** divide o prêmio: experiência igual pra todos, ouro dividido e a sobra pros primeiros */
export function divide(xp, ouro, n) { n = Math.max(1, n); const o = Math.floor(ouro / n), r = ouro - o * n; return Array.from({ length: n }, (_, i) => ({ xp: Math.ceil(xp / n), ouro: o + (i < r ? 1 : 0) })); }
/** quantos monstros entram, pelo tamanho da turma. regra: número fixo, ou 'x0.75' (por jogador), com mínimo e máximo opcionais 'x1:2:6' */
export function quantos(regra, jogadores) { if (typeof regra === 'number') return regra; const m = /^x([\d.]+)(?::(\d+))?(?::(\d+))?$/.exec(regra || ''); if (!m) return 1; return pr(+(m[2] || 1), +(m[3] || 8), Math.round(jogadores * +m[1])); }
/** vida de chefe cresce com a turma: pensada pra 4 */
export const vidaChefe = (v, jogadores) => Math.max(8, Math.round(v * Math.max(.42, .26 * pr(1, 10, jogadores) - .04)));
/** chefe bate mais de uma vez por rodada quando a turma é grande, senão ele não assusta ninguém */
export const golpesDe = (chefe, jogadores) => !chefe ? 1 : jogadores <= 2 ? 1 : jogadores <= 6 ? 2 : 3;
