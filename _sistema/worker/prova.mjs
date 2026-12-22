// prova locale con il motore vero di Cloudflare (miniflare): nessun account necessario. npm i miniflare@4 && node prova.mjs
import { Miniflare } from 'miniflare'; import fs from 'fs'; import assert from 'assert'; import path from 'path'; import { fileURLToPath } from 'url';
const Q = path.dirname(fileURLToPath(import.meta.url)), O = 'https://marco13pala-hub.github.io';
const mf = new Miniflare({ modules: true, script: fs.readFileSync(Q + '/index.js', 'utf8'), compatibilityDate: '2025-06-01', d1Databases: { DB: 'x' }, bindings: { ORIGINE: O, CHIAVE_LETTURA: 'prova' } });
const db = await mf.getD1Database('DB');
for (const s of fs.readFileSync(Q + '/schema.sql', 'utf8').replace(/--.*\n/g, '').split(';').map(x => x.trim().replace(/\s+/g, ' ')).filter(Boolean)) await db.exec(s);
const post = (p, b, h = {}) => mf.dispatchFetch('http://w' + p, { method: 'POST', headers: { Origin: O, 'User-Agent': 'Mozilla/5.0', ...h }, body: typeof b === 'string' ? b : JSON.stringify(b) });
const st = async (p, b, h) => (await post(p, b, h)).status;
assert.equal(await st('/e', { s: 'pintun-carru', t: 'visita' }), 204); assert.equal(await st('/e', { s: 'pintun-carru', t: 'visita' }), 204);
assert.equal(await st('/e', { s: 'pintun-carru', t: 'info' }), 204); assert.equal(await st('/e', { s: 'da-leonardo-lipari', t: 'visita' }), 204);
assert.equal(await st('/e', { s: 'pintun-carru', t: 'visita' }, { 'User-Agent': 'GoogleBot' }), 204); // non contato
assert.equal(await st('/e', { s: 'pintun-carru', t: 'visita' }, { Origin: 'https://altro.it' }), 403);
assert.equal(await st('/e', { s: "x'; DROP TABLE eventi", t: 'visita' }), 400); assert.equal(await st('/e', { s: 'a', t: 'boh' }), 400); assert.equal(await st('/e', '{'), 400);
assert.equal(await st('/richiesta', { s: 'pintun-carru', nome: 'Prova', contatto: 'prova@example.com', messaggio: 'ciao' }), 200);
assert.equal(await st('/richiesta', { s: 'pintun-carru', nome: 'Prova', contatto: 'no' }), 400);
assert.equal(await st('/richiesta', { s: 'pintun-carru', nome: 'Robot', contatto: 'r@example.com', sito: 'spam' }), 200); // scartata
for (let i = 0; i < 4; i++) await post('/richiesta', { s: 'pintun-carru', nome: 'P', contatto: 'prova@example.com' });
assert.equal(await st('/richiesta', { s: 'pintun-carru', nome: 'P', contatto: 'prova@example.com' }), 429);
assert.equal((await mf.dispatchFetch('http://w/dati')).status, 401); assert.equal((await mf.dispatchFetch('http://w/dati', { headers: { Authorization: 'Bearer sbagliata' } })).status, 401);
const d = await (await mf.dispatchFetch('http://w/dati', { headers: { Authorization: 'Bearer prova' } })).json();
const n = (s, t) => d.eventi.find(x => x.slug === s && x.tipo === t)?.n; assert.equal(n('pintun-carru', 'visita'), 2); assert.equal(n('pintun-carru', 'info'), 1); assert.equal(n('da-leonardo-lipari', 'visita'), 1); assert.equal(d.richieste.length, 5);
assert.deepEqual(Object.keys(d.eventi[0]).sort(), ['giorno', 'n', 'slug', 'tipo']); await mf.dispose(); console.log('servizio visite: tutte le prove superate');
