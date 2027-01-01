// Tira foto da página no Chrome do computador. uso: node testes/foto.mjs saida.png "index.html?foto=rosto&q=alta" [largura altura]
// foto = sala, rosto, maos ou roupa. Dá pra somar y= e p= (giro), z= (zoom), t= (segundos), raio= (relâmpago), hud=0 (sem botões).
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const require = createRequire(process.env.PLAYWRIGHT || '/opt/npm-tools/'); const { chromium } = require('playwright');
const RAIZ = new URL('..', import.meta.url).pathname;
const MT = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.bin': 'application/octet-stream', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const s = http.createServer((q, r) => { const p = path.join(RAIZ, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p.endsWith('/') ? p + 'index.html' : p, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': MT[path.extname(p)] || 'text/html', 'Content-Length': d.length }); r.end(d); } }); }).listen(0);
const porta = s.address().port; const sep = process.env.SEP || ",", pares = process.argv[2].split(sep), urls = process.argv[3].split(sep), W = +(process.argv[4] || 1280), H = +(process.argv[5] || 720);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--no-sandbox'] });
for (let i = 0; i < urls.length; i++) {
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +(process.env.DPR || 1), hasTouch: !!process.env.TOQUE, isMobile: !!process.env.TOQUE }); p.on('console', m => { const t = m.text(); if (!/GPU stall|swiftshader|Automatic fallback/i.test(t)) console.log('>', t.slice(0, 1500)); }); p.on('pageerror', e => console.log('ERRO', String(e).slice(0, 1500)));
  const t0 = Date.now(); await p.goto(`http://127.0.0.1:${porta}/${urls[i]}`); try { await p.waitForFunction(() => document.title === 'pronto' || document.title.startsWith('erro'), null, { timeout: +(process.env.ESPERA||240000) }); } catch (e) { console.log('demorou demais'); }
  const pt = await p.evaluate(() => JSON.stringify(window.PT || null)); if (pt !== 'null' && process.env.PT) console.log(pt); await p.screenshot({ path: pares[i], timeout: 120000 }); console.log(pares[i], ((Date.now() - t0) / 1000).toFixed(1) + 's'); await p.close();
}
await b.close(); s.close(); process.exit(0);
