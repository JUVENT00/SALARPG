// Junta o código em js/principal.js e anota o tamanho e a marca de cada arquivo. uso: node monta.mjs
import { build } from 'esbuild'; import fs from 'node:fs'; import crypto from 'node:crypto';
const marca = (...x) => { const h = crypto.createHash('sha1'); x.forEach(b => h.update(b)); return h.digest('hex').slice(0, 8); }, le = f => fs.readFileSync(f);
const pesos = {}; (function anda(d) { for (const f of fs.readdirSync('assets/' + d).sort()) { const c = d + f; if (fs.statSync('assets/' + c).isDirectory()) anda(c + '/'); else { const b = le('assets/' + c); pesos[c] = [b.length, marca(b)]; } } })('');
const teste = process.argv.slice(2);
await build({ entryPoints: teste.length ? teste : ['src/principal.js'], bundle: true, format: 'esm', minify: true, target: 'es2022', outdir: teste.length ? 'out' : 'js', define: { PESOS: JSON.stringify(pesos) }, legalComments: teste.length ? 'none' : 'linked', logLevel: 'warning' });
if (!teste.length) { const j = marca(le('js/principal.js')), c = marca(le('estilo.css')); fs.writeFileSync('index.html', fs.readFileSync('index.html', 'utf8').replace(/(principal\.js\?v=)\w+/, '$1' + j).replace(/(estilo\.css\?v=)\w+/, '$1' + c)); console.log('montado', j, c, (Object.values(pesos).reduce((a, x) => a + x[0], 0) / 1e6).toFixed(1) + ' MB de arquivos'); }
