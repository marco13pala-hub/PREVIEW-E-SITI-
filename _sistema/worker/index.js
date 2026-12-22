// Servizio visite, clic e richieste delle anteprime WEBORA (Cloudflare Workers + D1).
const TIPI = new Set(['visita', 'chiama', 'whatsapp', 'info', 'info_email']);
const SLUG = /^[a-z0-9]+(-[a-z0-9]+)*$/, MAX_EVENTI = 300, MAX_RICHIESTE = 5;
const giorno = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Rome' });
const testo = (v, n) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f]/g, '').trim().slice(0, n);
async function uguali(a, b) {
  const h = async x => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(x)));
  const [x, y] = await Promise.all([h(a), h(b)]); let d = 0; for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i]; return d === 0;
}
export default {
  async fetch(req, env) {
    const u = new URL(req.url), cors = { 'Access-Control-Allow-Origin': env.ORIGINE, 'Vary': 'Origin' };
    const r = (o, s = 200) => new Response(o === null ? null : JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...cors } });
    try {
      if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...cors, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400' } });
      if (req.method === 'POST') {
        if (req.headers.get('Origin') !== env.ORIGINE) return r({ errore: 'origine' }, 403);
        const grezzo = await req.text(); if (grezzo.length > 4000) return r({ errore: 'dimensione' }, 413);
        let b; try { b = JSON.parse(grezzo) } catch { return r({ errore: 'formato' }, 400) }
        if (typeof b?.s !== 'string' || b.s.length > 90 || !SLUG.test(b.s)) return r({ errore: 'anteprima' }, 400);
        if (u.pathname === '/e') {
          if (!TIPI.has(b.t)) return r({ errore: 'tipo' }, 400);
          // robot e scanner della posta non eseguono gesti; quelli dichiarati si scartano qui
          if (/bot|crawl|spider|preview|scan|headless/i.test(req.headers.get('User-Agent') || '')) return r(null, 204);
          await env.DB.prepare('INSERT INTO eventi (slug,giorno,tipo,n) VALUES (?1,?2,?3,1) ON CONFLICT(slug,giorno,tipo) DO UPDATE SET n=n+1 WHERE n<?4').bind(b.s, giorno(), b.t, MAX_EVENTI).run();
          return r(null, 204);
        }
        if (u.pathname === '/richiesta') {
          if (b.sito) return r({ ok: true }); // campo nascosto compilato: robot
          const nome = testo(b.nome, 80), contatto = testo(b.contatto, 120), messaggio = testo(b.messaggio, 800);
          if (!nome || !(/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(contatto) || contatto.replace(/\D/g, '').length >= 8)) return r({ errore: 'dati' }, 400);
          const q = await env.DB.prepare('SELECT COUNT(*) n FROM richieste WHERE slug=?1 AND substr(quando,1,10)=?2').bind(b.s, giorno()).first();
          if (q.n >= MAX_RICHIESTE) return r({ errore: 'troppe richieste' }, 429);
          await env.DB.prepare('INSERT INTO richieste (id,slug,quando,nome,contatto,messaggio) VALUES (?1,?2,?3,?4,?5,?6)').bind(crypto.randomUUID(), b.s, giorno() + new Date().toISOString().slice(10), nome, contatto, messaggio).run();
          return r({ ok: true });
        }
      }
      if (req.method === 'GET' && u.pathname === '/dati') {
        const k = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
        if (!env.CHIAVE_LETTURA || !k || !await uguali(k, env.CHIAVE_LETTURA)) return r({ errore: 'accesso' }, 401);
        const [e, q, x] = await env.DB.batch([env.DB.prepare('SELECT * FROM eventi ORDER BY giorno'), env.DB.prepare('SELECT * FROM richieste ORDER BY quando'), env.DB.prepare('SELECT * FROM errori ORDER BY quando DESC LIMIT 50')]);
        return r({ eventi: e.results, richieste: q.results, errori: x.results });
      }
      return r({ errore: 'non trovato' }, 404);
    } catch (err) {
      try { await env.DB.prepare('INSERT INTO errori VALUES (?1,?2,?3)').bind(new Date().toISOString(), u.pathname, String(err.message).slice(0, 300)).run() } catch {}
      return r({ errore: 'interno' }, 500);
    }
  }
};
