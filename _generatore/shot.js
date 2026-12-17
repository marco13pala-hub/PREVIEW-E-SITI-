const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const d=process.argv[2];
for(const [w,h,n] of [[390,844,'m'],[1280,800,'d']]){const c=await b.newContext({viewport:{width:w,height:h},colorScheme:'dark',deviceScaleFactor:1});const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
await p.goto('file://'+d+'/index.html');await p.waitForTimeout(900);
for(let y=0;y<9000;y+=700){await p.evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(120)}
await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(300);
const ov=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);const bg=await p.evaluate(()=>getComputedStyle(document.body).backgroundColor);
await p.screenshot({path:d+'/s_'+n+'.png',fullPage:true});console.log(n,'overflow',ov,bg,er)}
await b.close()})()
