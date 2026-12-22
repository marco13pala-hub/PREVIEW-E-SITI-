// controllo reale nel browser: telefono, tablet, computer. Uso: node verifica.js <cartella con index.html | url>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
(async()=>{let t=process.argv[2],srv;const shot=process.argv[3];
if(!/^https?:/.test(t)){const root=path.resolve(t);const mt={html:'text/html;charset=utf-8',jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',svg:'image/svg+xml'};
 srv=http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root)){r.writeHead(403);return r.end()}if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':mt[f.split('.').pop()]||'text/plain'});r.end(d)})}).listen(0);
 await new Promise(k=>srv.once('listening',k));t='http://127.0.0.1:'+srv.address().port+'/'}
const b=await chromium.launch(),err=[];
for(const [w,h] of [[360,740],[390,844],[820,1180],[1280,800]]){const p=await(await b.newContext({viewport:{width:w,height:h}})).newPage();
 p.on('pageerror',e=>err.push(w+'px errore JS: '+e.message));p.on('response',r=>{if(r.status()>=400&&!r.url().includes('favicon'))err.push(w+'px '+r.status()+' '+r.url())});
 await p.goto(t,{waitUntil:'load'});await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}});await p.waitForTimeout(400);
 const r=await p.evaluate(()=>({ov:document.documentElement.scrollWidth-innerWidth,rotte:[...document.images].filter(i=>i.getAttribute('src')&&(!i.complete||!i.naturalWidth)).map(i=>i.src),h1:document.querySelectorAll('h1').length,titolo:document.title,descr:!!document.querySelector('meta[name=description]'),demo:document.querySelector('meta[name=webora-demo]')?.content,cta:[...document.querySelectorAll('#webora a,.pill')].map(a=>a.href),vuoti:[...document.querySelectorAll('a')].filter(a=>!a.getAttribute('href')).length}));
 if(r.ov>0)err.push(w+'px la pagina esce dai bordi di '+r.ov+'px');r.rotte.forEach(x=>err.push(w+'px foto non caricata: '+x));
 if(r.h1!==1)err.push('titoli h1: '+r.h1);if(!r.descr||!r.titolo)err.push('titolo o descrizione mancanti');if(!r.demo)err.push('manca il codice anteprima');
 if(!r.cta.some(x=>x.includes('wa.me/393751007718')))err.push('manca il contatto WEBORA');if(r.vuoti)err.push('link vuoti');
 // interazioni: interruttore, quiz, galleria
 const clic=async q=>{await p.evaluate(q=>document.querySelector(q).scrollIntoView({block:'center',behavior:'instant'}),q);await p.waitForTimeout(600);await p.click(q,{timeout:10000})};await clic('#seg button[data-f=b]');if(await p.getAttribute('#seg','data-on')!=='b')err.push(w+'px interruttore fermo');
 await clic('#qa .opts button');await clic('#qa .opts button');if(!await p.$('#qa .res'))err.push(w+'px quiz senza risultato');
 await clic('.tile:not(.hide)');if(!await p.$('.lb'))err.push(w+'px la foto non si apre');else await p.keyboard.press('Escape');
 // telefono: testata che segue, menù a tendina che porta alla sezione, fascia che scorre
 await p.evaluate(()=>scrollTo(0,1500));await p.waitForTimeout(700);const y=await p.evaluate(()=>Math.round(document.querySelector('header').getBoundingClientRect().top));if(y!==0)err.push(w+'px la testata non segue lo scorrimento ('+y+')');
 const mx=()=>p.evaluate(()=>new DOMMatrix(getComputedStyle(document.querySelector('.mq .t')).transform).e);const x1=await mx();await p.waitForTimeout(500);if(await mx()===x1)err.push(w+'px la fascia è ferma');
 if(w<=820){const n=await p.$$eval('header .nav ul a',l=>l.length);for(let i=0;i<n;i++){await p.click('.mb');await p.waitForTimeout(300);const a=(await p.$$('header .nav ul a'))[i],id=(await a.getAttribute('href')).slice(1);if(!await a.isVisible()){err.push(w+'px menù chiuso');break}await a.click();
  let d=999;for(let k=0;k<30&&Math.abs(d)>12;k++){await p.waitForTimeout(150);d=await p.evaluate(id=>{const e=document.getElementById(id);if(!e)return 9999;const f=Math.ceil(scrollY+innerHeight)>=document.documentElement.scrollHeight-2;return f?0:Math.round(e.getBoundingClientRect().top-document.querySelector('header').getBoundingClientRect().bottom)},id)}
  if(Math.abs(d)>12)err.push(w+'px il menù non arriva a '+id+' ('+d+')');if(await p.evaluate(()=>document.querySelector('header').classList.contains('menu')))err.push(w+'px il menù resta aperto')}}
 if(shot&&(w===390||w===1280)){await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(500);await p.screenshot({path:shot+'_'+w+'.png',fullPage:true})}
 await p.context().close()}
await b.close();if(srv)srv.close();console.log(JSON.stringify([...new Set(err)]));process.exit(err.length?1:0)})().catch(e=>{console.log(JSON.stringify(['controllo non riuscito: '+e.message]));process.exit(1)});
