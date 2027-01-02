// Junta o código em js/principal.js e anota o tamanho e a marca de cada arquivo. uso: node monta.mjs
import { build } from 'esbuild'; import fs from 'node:fs'; import crypto from 'node:crypto';
const marca = (...x) => { const h = crypto.createHash('sha1'); x.forEach(b => h.update(b)); return h.digest('hex').slice(0, 8); }, le = f => fs.readFileSync(f);
const pesos = {}; (function anda(d) { for (const f of fs.readdirSync('assets/' + d).sort()) { const c = d + f; if (fs.statSync('assets/' + c).isDirectory()) anda(c + '/'); else { const b = le('assets/' + c); pesos[c] = [b.length, marca(b)]; } } })('');
const teste = process.argv.slice(2);
// as duas páginas (o jogo e a conversa com o lobo) dividem o motor: o pedaço comum sai num arquivo só, com a marca no nome
if (!teste.length) for (const f of fs.readdirSync('js')) fs.unlinkSync('js/' + f);
await build({ entryPoints: teste.length ? teste : ['src/rpg/jogo.js', 'src/conversa.js', 'src/rpg/prova.js'], splitting: !teste.length, entryNames: '[name]', chunkNames: 'pedaco-[hash]', bundle: true, format: 'esm', minify: true, target: 'es2022', outdir: teste.length ? 'out' : 'js', define: { PESOS: JSON.stringify(pesos) }, legalComments: teste.length ? 'none' : 'linked', logLevel: 'warning' });
if (!teste.length) {
  const m = { jogo: marca(le('js/jogo.js')), conversa: marca(le('js/conversa.js')), estilo: marca(le('estilo.css')), cconversa: marca(le('conversa.css')), cjogo: marca(le('jogo.css')), cpartida: marca(le('partida.css')), prova: marca(le('js/prova.js')) };
  for (const f of ['index.html', 'lobo.html', 'voz.html']) fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(/(js\/jogo\.js\?v=)\w+/, '$1' + m.jogo).replace(/("jogo\.css\?v=)\w+/, '$1' + m.cjogo).replace(/("partida\.css\?v=)\w+/, '$1' + m.cpartida).replace(/(js\/conversa\.js\?v=)\w+/, '$1' + m.conversa).replace(/(js\/prova\.js\?v=)\w+/, '$1' + m.prova).replace(/("estilo\.css\?v=)\w+/, '$1' + m.estilo).replace(/("conversa\.css\?v=)\w+/, '$1' + m.cconversa));
  console.log('montado', Object.values(m).join(' '), (Object.values(pesos).reduce((a, x) => a + x[0], 0) / 1e6).toFixed(1) + ' MB de arquivos', fs.readdirSync('js').filter(x => x.endsWith('.js')).map(x => x + ' ' + (fs.statSync('js/' + x).size / 1e3 | 0) + 'KB').join(', '));
}
