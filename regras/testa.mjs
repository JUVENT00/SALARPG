// Testa as regras no emulador oficial do Firebase, como se fosse gente de verdade tentando mexer na mesa.
// uso: java -jar firebase-database-emulator.jar --host 127.0.0.1 --port 9000   e depois   node regras/testa.mjs
import fs from 'node:fs';
const B = 'http://127.0.0.1:9000', NS = 'ns=mesa-de-teste', T = { '.sv': 'timestamp' };
const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url');
const token = uid => { const t = Math.floor(Date.now() / 1000); return b64({ alg: 'none', typ: 'JWT' }) + '.' + b64({ iss: 'https://securetoken.google.com/salarpg', aud: 'salarpg', iat: t, exp: t + 3600, auth_time: t, sub: uid, user_id: uid, firebase: { sign_in_provider: 'anonymous', identities: {} } }) + '.'; };
async function req(metodo, caminho, corpo, uid, q = '') {
  const h = {}; let a = '';
  if (uid === 'ADMIN') h.Authorization = 'Bearer owner'; else if (uid) a = '&auth=' + token(uid);
  const r = await fetch(`${B}/${caminho}.json?${NS}${a}${q}`, { method: metodo, headers: h, body: corpo === undefined ? undefined : JSON.stringify(corpo) });
  return { ok: r.ok, status: r.status, v: await r.json().catch(() => null) };
}
let ok = 0, ruim = 0;
async function espera(nome, quer, p) { const r = await p; if (r.ok === quer) ok++; else { ruim++; console.log('  FALHOU:', nome, '| esperava', quer ? 'deixar' : 'barrar', '| veio', r.status, JSON.stringify(r.v)?.slice(0, 160)); } return r; }
const deixa = (n, p) => espera(n, true, p), barra = (n, p) => espera(n, false, p);
const pausa = ms => new Promise(r => setTimeout(r, ms));

const regras = fs.readFileSync(new URL('../database.rules.json', import.meta.url), 'utf8');
const up = await fetch(`${B}/.settings/rules.json?${NS}`, { method: 'PUT', headers: { Authorization: 'Bearer owner' }, body: regras });
if (!up.ok) { console.log('O emulador recusou o arquivo de regras:', await up.text()); process.exit(1); }
await req('DELETE', '', undefined, 'ADMIN');

const S = 'salas/K7F3Q', G = 'segredos/K7F3Q';
const mesa = (uid, j) => ({ info: { nome: 'Mesa do Juvent', mestre: j, criadaEm: T }, donos: { [j]: uid }, jogadores: { [j]: { nome: 'Mestra', bicho: 'mestre', entrouEm: T } } });
const entra = (uid, j, nome, bicho, n, antiga) => ({ [`donos/${j}`]: uid, [`jogadores/${j}`]: { nome, bicho, entrouEm: T, cadeira: n }, [`cadeiras/${n}`]: j, ...(antiga !== undefined ? { [`cadeiras/${antiga}`]: null } : {}) });

// ---------- criar e entrar
await barra('criar mesa sem login', req('PUT', S, mesa('x', 'M')));
await barra('criar mesa com código fora do padrão (tem O)', req('PUT', 'salas/K7O3Q', mesa('uM', 'M'), 'uM'));
await barra('criar mesa pondo outra pessoa como mestre', req('PUT', S, mesa('outro', 'M'), 'uM'));
await deixa('criar mesa', req('PUT', S, mesa('uM', 'M'), 'uM'));
const hoje = Math.floor(Date.now() / 864e5);
await deixa('marcar a mesa como usada agora', req('PATCH', '', { 'uso/K7F3Q': T, [`faxina/${hoje}/K7F3Q`]: true }, 'uM'));
await barra('marcar mesa que não existe', req('PUT', 'uso/AAAAA', T, 'uM'));
await barra('marcar faxina em outro dia', req('PUT', `faxina/${hoje - 1}/K7F3Q`, true, 'uM'));
await barra('ver quais salas foram usadas hoje', req('GET', `faxina/${hoje}`, undefined, 'uZ'));
await barra('criar outra mesa por cima da que já existe', req('PUT', S, mesa('uX', 'X'), 'uX'));
await barra('listar todas as salas', req('GET', 'salas', undefined, 'uA'));
await barra('ler sala sem login', req('GET', S));
await deixa('ler sala sabendo o código', req('GET', S, undefined, 'uA'));
await deixa('lobo entra e senta na 3', req('PATCH', S, entra('uA', 'A', 'Lobo', 'lobo', 3), 'uA'));
await barra('corvo tenta a mesma cadeira 3', req('PATCH', S, entra('uB', 'B', 'Corvo', 'corvo', 3), 'uB'));
await deixa('corvo senta na 4', req('PATCH', S, entra('uB', 'B', 'Corvo', 'corvo', 4), 'uB'));
await barra('cadeira 10 não existe', req('PATCH', S, entra('uC', 'C', 'Sapo', 'sapo', 10), 'uC'));
await barra('nome de 1 letra', req('PATCH', S, entra('uC', 'C', 'S', 'sapo', 5), 'uC'));
await barra('nome de 17 letras', req('PATCH', S, entra('uC', 'C', 'S'.repeat(17), 'sapo', 5), 'uC'));
await barra('sentar em duas cadeiras', req('PUT', `${S}/cadeiras/6`, 'A', 'uA'));
await barra('trocar de cadeira sem largar a antiga', req('PATCH', S, { 'jogadores/A/cadeira': 6, 'cadeiras/6': 'A' }, 'uA'));
await deixa('trocar de cadeira largando a antiga', req('PATCH', S, { 'jogadores/A/cadeira': 6, 'cadeiras/6': 'A', 'cadeiras/3': null }, 'uA'));
await barra('sentar o boneco do outro', req('PATCH', S, { 'jogadores/B/cadeira': 7, 'cadeiras/7': 'B', 'cadeiras/4': null }, 'uA'));
await barra('levantar o outro da cadeira', req('DELETE', `${S}/cadeiras/4`, undefined, 'uA'));
await barra('mudar o nome do outro', req('PUT', `${S}/jogadores/B/nome`, 'Bobão', 'uA'));
await deixa('mudar o próprio nome', req('PUT', `${S}/jogadores/A/nome`, 'Lobo Velho', 'uA'));
await barra('inventar campo que não existe', req('PUT', `${S}/jogadores/A/vida`, 999, 'uA'));

// dois ao mesmo tempo na mesma cadeira
{
  const r = await Promise.all([req('PATCH', S, entra('uD', 'D', 'Gato', 'gato', 8), 'uD'), req('PATCH', S, entra('uE', 'E', 'Urso', 'urso', 8), 'uE')]);
  await espera('dois na mesma cadeira ao mesmo tempo: só um senta', true, Promise.resolve({ ok: r.filter(x => x.ok).length === 1, status: r.map(x => x.status).join('/') }));
}

// ---------- mestre
await barra('jogador muda o nome da mesa', req('PUT', `${S}/info/nome`, 'Minha', 'uA'));
await barra('jogador vira mestre', req('PUT', `${S}/info/mestre`, 'A', 'uA'));
await deixa('mestre muda o nome da mesa', req('PUT', `${S}/info/nome`, 'Noite de caça', 'uM'));
await deixa('mestre pausa', req('PUT', `${S}/info/pausada`, true, 'uM'));
await deixa('mestre define campos da ficha', req('PUT', `${S}/campos`, { c1: { nome: 'Vida', tipo: 'vida', ordem: 0 }, c2: { nome: 'Força', tipo: 'numero', ordem: 1 } }, 'uM'));
await barra('jogador mexe nos campos da ficha', req('PUT', `${S}/campos/c1/nome`, 'Sorte', 'uA'));
await deixa('mestre põe mapa', req('PUT', `${S}/mapa`, { imagem: 'https://exemplo.com/mapa.jpg', miniaturas: { m1: { x: .2, y: .5, quem: 'A' } } }, 'uM'));
await barra('mapa com link esquisito', req('PUT', `${S}/mapa/imagem`, 'javascript:alert(1)', 'uM'));
await barra('jogador move miniatura', req('PUT', `${S}/mapa/miniaturas/m1/x`, .9, 'uA'));

// ---------- chat
await deixa('mandar mensagem', req('PUT', `${S}/chat/m1`, { de: 'A', texto: 'Oi, galera', hora: T }, 'uA'));
await barra('mandar mensagem como se fosse o corvo', req('PUT', `${S}/chat/m2`, { de: 'B', texto: 'sou otário', hora: T }, 'uA'));
await barra('mensagem de 301 letras', req('PUT', `${S}/chat/m3`, { de: 'A', texto: 'a'.repeat(301), hora: T }, 'uA'));
await barra('editar mensagem depois', req('PUT', `${S}/chat/m1/texto`, 'mudei', 'uA'));
await barra('hora falsa', req('PUT', `${S}/chat/m4`, { de: 'A', texto: 'oi', hora: 5 }, 'uA'));
await barra('gente de fora manda mensagem', req('PUT', `${S}/chat/m5`, { de: 'Z', texto: 'oi', hora: T }, 'uZ'));

// ---------- dados
await deixa('rolar D20', req('PUT', `${S}/dados/r1`, { de: 'A', tipo: 'd20', resultado: 17, semente: 123, hora: T }, 'uA'));
await barra('D6 dando 7', req('PUT', `${S}/dados/r2`, { de: 'A', tipo: 'd6', resultado: 7, hora: T }, 'uA'));
await barra('resultado quebrado', req('PUT', `${S}/dados/r2`, { de: 'A', tipo: 'd6', resultado: 2.5, hora: T }, 'uA'));
await barra('mudar o resultado depois', req('PUT', `${S}/dados/r1/resultado`, 20, 'uA'));
await barra('rolagem secreta com o número à mostra', req('PUT', `${S}/dados/r3`, { de: 'M', tipo: 'd20', secreta: true, resultado: 3, hora: T }, 'uM'));
await deixa('mestre rola secreto (aparece só que rolou)', req('PUT', `${S}/dados/r3`, { de: 'M', tipo: 'd20', secreta: true, hora: T }, 'uM'));
await deixa('número da secreta vai pra parte separada', req('PUT', `${G}/rolagens/r3`, { tipo: 'd20', resultado: 3, hora: T }, 'uM'));
await barra('jogador faz rolagem secreta', req('PUT', `${S}/dados/r4`, { de: 'A', tipo: 'd20', secreta: true, hora: T }, 'uA'));

// ---------- segredos
await barra('jogador lê a rolagem secreta', req('GET', `${G}/rolagens/r3`, undefined, 'uA'));
await barra('jogador lê todos os segredos', req('GET', G, undefined, 'uA'));
await deixa('mestre lê a rolagem secreta', req('GET', `${G}/rolagens`, undefined, 'uM'));
await deixa('lobo manda bilhete', req('PUT', `${G}/bilhetes/b1`, { de: 'A', texto: 'vou roubar o corvo', hora: T }, 'uA'));
await barra('corvo lê o bilhete do lobo', req('GET', `${G}/bilhetes/b1`, undefined, 'uB'));
await barra('nem o lobo relê depois de mandar', req('GET', `${G}/bilhetes/b1`, undefined, 'uA'));
await barra('bilhete assinado como outro', req('PUT', `${G}/bilhetes/b2`, { de: 'B', texto: 'mentira', hora: T }, 'uA'));
await deixa('mestre lê o bilhete', req('GET', `${G}/bilhetes`, undefined, 'uM'));
await deixa('mestre marca como lido', req('PUT', `${G}/bilhetes/b1/lido`, true, 'uM'));
await barra('mestre muda o texto do bilhete', req('PUT', `${G}/bilhetes/b1/texto`, 'outra coisa', 'uM'));
await deixa('mestre anota', req('PUT', `${G}/anotacoes/n1`, { titulo: 'Plano', texto: 'o taverneiro é o vilão', hora: T }, 'uM'));
await barra('jogador lê anotação do mestre', req('GET', `${G}/anotacoes`, undefined, 'uB'));
await barra('jogador escreve na anotação do mestre', req('PUT', `${G}/anotacoes/n1/texto`, 'hahaha', 'uB'));
await deixa('mestre cria monstro', req('PUT', `${G}/monstros/o1`, { nome: 'Ogro', vida: 40, vidaMax: 59 }, 'uM'));
await barra('jogador vê a vida do monstro', req('GET', `${G}/monstros/o1/vida`, undefined, 'uA'));

// ---------- ficha e itens
await deixa('lobo preenche a ficha', req('PUT', `${G}/fichas/A/valores`, { c1: 12, c2: 3 }, 'uA'));
await barra('corvo vê a ficha do lobo', req('GET', `${G}/fichas/A`, undefined, 'uB'));
await deixa('mestre vê a ficha do lobo', req('GET', `${G}/fichas/A`, undefined, 'uM'));
await deixa('mestre edita a ficha do lobo', req('PUT', `${G}/fichas/A/valores/c1`, 8, 'uM'));
await barra('lobo inventa item pra si', req('PUT', `${G}/fichas/A/inventario/i1`, { nome: 'Espada lendária' }, 'uA'));
await deixa('mestre dá item', req('PUT', `${G}/fichas/A/inventario/i1`, { nome: 'Espada enferrujada', descricao: 'corta mal' }, 'uM'));
await deixa('lobo joga o item fora', req('DELETE', `${G}/fichas/A/inventario/i1`, undefined, 'uA'));

// ---------- código de volta
await deixa('lobo guarda o código', req('PUT', `${G}/volta/A`, 'LOBO-7K3F', 'uA'));
await barra('corvo lê o código do lobo', req('GET', `${G}/volta/A`, undefined, 'uB'));
await deixa('lobo vê o próprio código', req('GET', `${G}/volta/A`, undefined, 'uA'));
await deixa('mestre vê os códigos', req('GET', `${G}/volta`, undefined, 'uM'));
await barra('código fora do padrão', req('PUT', `${G}/volta/A`, 'lobo', 'uA'));
await barra('aparelho novo toma o lobo sem código', req('PUT', `${S}/donos/A`, 'uNovo', 'uNovo'));
await deixa('aparelho novo chuta um código', req('PUT', `${G}/pedidos/uNovo`, { jogador: 'A', codigo: 'LOBO-2222', hora: T }, 'uNovo'));
await barra('código errado não entra', req('PUT', `${S}/donos/A`, 'uNovo', 'uNovo'));
await barra('chutar de novo na mesma hora', req('PUT', `${G}/pedidos/uNovo`, { jogador: 'A', codigo: 'LOBO-7K3F', hora: T }, 'uNovo'));
await pausa(3200);
await deixa('3 segundos depois, código certo', req('PUT', `${G}/pedidos/uNovo`, { jogador: 'A', codigo: 'LOBO-7K3F', hora: T }, 'uNovo'));
await barra('código do lobo não abre o corvo', req('PUT', `${S}/donos/B`, 'uNovo', 'uNovo'));
await deixa('código certo devolve o lobo', req('PUT', `${S}/donos/A`, 'uNovo', 'uNovo'));
await barra('aparelho velho perde o controle', req('PUT', `${S}/jogadores/A/nome`, 'Velho', 'uA'));
await deixa('aparelho novo controla', req('PUT', `${S}/jogadores/A/nome`, 'Lobo', 'uNovo'));
{
  const r = await req('GET', `${S}/jogadores/A/cadeira`, undefined, 'uNovo');
  await espera('voltou na mesma cadeira', true, Promise.resolve({ ok: r.v === 6, status: r.v }));
  const f = await req('GET', `${G}/fichas/A/valores/c1`, undefined, 'uNovo');
  await espera('ficha continua igual', true, Promise.resolve({ ok: f.v === 8, status: f.v }));
}
await deixa('mestre também tem código', req('PUT', `${G}/volta/M`, 'MESTRE-9QXP', 'uM'));
await deixa('mestre pede de volta em outro celular', req('PUT', `${G}/pedidos/uM2`, { jogador: 'M', codigo: 'MESTRE-9QXP', hora: T }, 'uM2'));
await deixa('mestre recupera a mesa', req('PUT', `${S}/donos/M`, 'uM2', 'uM2'));
await deixa('e manda nela', req('PUT', `${S}/info/pausada`, false, 'uM2'));
await barra('celular antigo do mestre não manda mais', req('PUT', `${S}/info/pausada`, true, 'uM'));

// ---------- presença, voz, expulsar
await deixa('lobo avisa que tá online', req('PUT', `${S}/presenca/A`, { on: true, sinal: T }, 'uNovo'));
await barra('corvo derruba o lobo', req('PUT', `${S}/presenca/A`, { on: false, sinal: T }, 'uB'));
await deixa('corvo manda recado de voz pro lobo', req('PUT', `${G}/sinais/A/B/s1`, { t: 'offer', d: 'v=0...' }, 'uB'));
await barra('gato lê recado de voz dos outros', req('GET', `${G}/sinais/A`, undefined, 'uD'));
await deixa('lobo lê o recado dele', req('GET', `${G}/sinais/A`, undefined, 'uNovo'));
await barra('corvo muta o lobo', req('PUT', `${S}/voz/mudos/A`, true, 'uB'));
await deixa('mestre muta o corvo', req('PUT', `${S}/voz/mudos/B`, true, 'uM2'));
await barra('lobo expulsa o corvo', req('PATCH', S, { 'donos/B': null, 'jogadores/B': null, 'cadeiras/4': null }, 'uNovo'));
await deixa('mestre expulsa o corvo', req('PATCH', S, { 'donos/B': null, 'jogadores/B': null, 'cadeiras/4': null, 'presenca/B': null, 'banidos/uB': true }, 'uM2'));
await barra('expulso não lê mais a mesa', req('GET', S, undefined, 'uB'));
await barra('expulso não entra de novo', req('PATCH', S, entra('uB', 'B2', 'Corvo', 'corvo', 4), 'uB'));

// ---------- faxina dos 30 dias
const velho = Date.now() - 31 * 864e5, dv = hoje - 31;
await barra('apagar sala em uso', req('DELETE', S, undefined, 'uZ'));
await barra('listar a faxina inteira', req('GET', 'faxina', undefined, 'uZ'));
await barra('listar o uso inteiro', req('GET', 'uso', undefined, 'uZ'));
await req('PUT', 'salas/VELHA', { info: { nome: 'x', mestre: 'V', criadaEm: velho }, donos: { V: 'uV' }, jogadores: { V: { nome: 'Vv', bicho: 'lobo', entrouEm: velho } } }, 'ADMIN');
await req('PATCH', '', { 'uso/VELHA': velho, [`faxina/${dv}/VELHA`]: true, [`faxina/${dv}/K7F3Q`]: true, 'segredos/VELHA': { volta: { V: 'LOBO-2345' } } }, 'ADMIN');
await barra('29 dias atrás ainda não pode olhar', req('GET', `faxina/${hoje - 29}`, undefined, 'uZ'));
{
  const r = await deixa('olhar as de 31 dias atrás', req('GET', `faxina/${dv}`, undefined, 'uZ'));
  await espera('aparecem as duas daquele dia', true, Promise.resolve({ ok: Object.keys(r.v || {}).length === 2, status: JSON.stringify(r.v) }));
}
await deixa('qualquer um varre a sala parada', req('PATCH', '', { 'salas/VELHA': null, 'segredos/VELHA': null, 'uso/VELHA': null, [`faxina/${dv}/VELHA`]: null }, 'uZ'));
await barra('mas não varre a que tá viva', req('PATCH', '', { 'salas/K7F3Q': null, 'segredos/K7F3Q': null, 'uso/K7F3Q': null }, 'uZ'));
await deixa('só tira o lembrete velho da que tá viva', req('DELETE', `faxina/${dv}/K7F3Q`, undefined, 'uZ'));
await deixa('mestre apaga a própria mesa', req('PATCH', '', { 'salas/K7F3Q': null, 'segredos/K7F3Q': null, 'uso/K7F3Q': null }, 'uM2'));
await barra('escrever fora do combinado', req('PUT', 'lixo', { a: 1 }, 'uZ'));

// ---------- linha do lobo com o Bispo
{
  const C = 'lobo/' + 'aB3_-'.repeat(5), T_ = 'x'.repeat(120);
  await barra('lobo: escrever sem login', req('PUT', C + '/ouve', T_)); await barra('lobo: ler sem login', req('GET', C));
  await deixa('lobo: página escreve', req('PUT', C + '/ouve', T_, 'uA')); await deixa('lobo: Bispo responde', req('PUT', C + '/fala', { k000: T_ }, 'uB')); await deixa('lobo: Bispo continua', req('PUT', C + '/fala/k001', T_, 'uB')); await deixa('lobo: sinal', req('PUT', C + '/sinal', T_, 'uB'));
  await deixa('lobo: página lê o canal', req('GET', C, undefined, 'uA')); await deixa('lobo: apaga o sinal', req('DELETE', C + '/sinal', undefined, 'uB'));
  await barra('lobo: listar os canais', req('GET', 'lobo', undefined, 'uA')); await barra('lobo: canal de nome curto', req('PUT', 'lobo/curto/ouve', T_, 'uA'));
  await barra('lobo: recado gigante', req('PUT', C + '/ouve', 'x'.repeat(12001), 'uA')); await barra('lobo: recado que não é texto', req('PUT', C + '/ouve', { a: 1 }, 'uA')); await barra('lobo: gaveta inventada', req('PUT', C + '/outra', T_, 'uA')); await barra('lobo: pedaço com nome errado', req('PUT', C + '/fala/x1', T_, 'uA'));
}

console.log(`\n${ok} testes certos, ${ruim} errados`);
process.exit(ruim ? 1 : 0);
