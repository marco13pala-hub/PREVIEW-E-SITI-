import json,re,sys,html,os
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.html')
src=open(BASE,encoding='utf8').read()
css=re.search(r'<style>(.*?)</style>',src,re.S).group(1)
# togli blocco :root (verra' rigenerato)
css=re.sub(r':root\{.*?\}\n','',css,count=1,flags=re.S)
_a=src.index("var tiles=$$('.tile')");js_tail=src[_a:src.index("</script>",_a)]
e=lambda s:html.escape(s,quote=True)
SPECDIR='.'
def js(s):return json.dumps(s,ensure_ascii=False)
def build(S):
    c=S['colors'];wa=S['wa'];nm=S['name'];tel=S.get('tel_href',wa)
    wal=lambda t:'https://wa.me/%s?text=%s'%(wa,t.replace(' ','%20').replace(',','%2C').replace("'",'%27'))
    fd,fb=S['fonts']
    fam='&family='.join(['family='+fd.replace(' ','+'),fb.replace(' ','+')+':wght@400;500;600'])
    root=':root{--bg:%(bg)s;--surface:#ffffff;--ink:%(ink)s;--mute:%(mute)s;--line:%(line)s;--c:%(c)s;--c2:%(c2)s;--a:%(a)s;--navy:%(navy)s;--navy2:%(navy)s;--on-navy:#fff;--sun:%(sun)s;--fd:"%(fd)s",Georgia,serif;--fb:"%(fb)s",system-ui,sans-serif;--r:20px;color-scheme:light}'%dict(c,fd=fd,fb=fb)
    nav=''.join('<li><a href="#%s">%s</a></li>'%(i,l) for i,l in S['nav'])
    chips=''.join('<span class="chip">%s</span>'%e(x) for x in S['chips'])
    # logo (regola Marco 21/12): niente archetto/card centrale nel banner. Il logo, se c'e' e sta bene, va solo nell'header in alto; altrimenti solo il nome scritto.
    brand=e(S['short'])
    if S.get('logo_img'):
        brand='<img src="img/%s" alt="Logo %s" style="height:%spx;width:auto;max-width:170px;display:block">'%(S['logo_img'],e(nm),S.get('logo_h',36))
    lc='<div class="logo-card" id="lc" style="display:none"></div>'
    # sezione toggle
    t=S['toggle']
    tog='''<section id="locale"><div class="wrap rv"><div class="head"><p class="eyebrow">%s</p><h2>%s</h2>
<div class="seg" id="seg" data-on="a" role="tablist"><i></i><button role="tab" aria-selected="true" data-f="a">%s</button><button role="tab" aria-selected="false" data-f="b">%s</button></div></div>
<div class="floors"><div class="fimg"><img id="fi-a" src="img/%s" alt="%s"><img id="fi-b" class="off" src="img/%s" alt="%s"></div><div class="ftxt" id="ft"></div></div></div></section>'''%(e(t['eyebrow']),e(t['title']),e(t['a']['tab']),e(t['b']['tab']),t['a']['img'],e(t['a']['tab']),t['b']['img'],e(t['b']['tab']))
    ab=S['about']
    facts=''.join('<span>%s</span>'%x for x in ab.get('facts',[]))
    about='''<section id="storia" style="background:var(--surface);border-block:1px solid var(--line)"><div class="wrap chef rv"><div class="ph"><img loading="lazy" src="img/%s" alt="%s"></div><div><p class="eyebrow">%s</p><h2>%s</h2><p class="lead">%s</p>%s</div></div></section>'''%(ab['img'],e(ab['alt']),e(ab['eyebrow']),e(ab['title']),e(ab['text']),('<div class="facts">%s</div>'%facts) if facts else '')
    q=S['quiz']
    quiz='''<section class="band" id="serata"><div class="wrap rv"><div class="head"><p class="eyebrow">Due domande</p><h2>%s</h2></div><div class="quiz"><div class="qbar"><i id="qb"></i></div><div id="qa"></div></div></div></section>'''%e(q['title'])
    tiles=''.join('<button class="tile" data-k="%s"><img loading="lazy" src="img/%s" alt="%s"><span>%s</span></button>'%(k,i,e(a),e(l)) for i,l,k,a in S['gallery'])
    cats=''.join('<button aria-pressed="false" data-k="%s">%s</button>'%(k,e(l)) for k,l in S['cats'])
    gal='''<section id="foto"><div class="wrap rv"><div class="head"><p class="eyebrow">%s</p><h2>%s</h2></div><div class="filters" id="flt"><button aria-pressed="true" data-k="all">Tutto</button>%s</div><div class="gal" id="gal">%s</div></div></section>'''%(e(S['gal_eyebrow']),e(S['gal_title']),cats,tiles)
    rev=''
    if S.get('reviews'):
        sl=''.join('<div class="slide%s"><q>%s</q><cite>%s</cite></div>'%(' on' if i==0 else '',e(a),e(b)) for i,(a,b) in enumerate(S['reviews']))
        rev='''<section style="padding-top:0"><div class="wrap rv"><div class="head"><div class="stars">★★★★★</div><h2>Dicono di noi</h2><p class="lead">%s</p></div><div class="car" id="car"><div class="slides">%s</div><div class="dots" id="dots"></div></div></div></section>'''%(e(S['rev_lead']),sl)
    menu=''
    if S.get('menu_url'):
        menu='''<section id="menu" style="background:var(--surface);border-block:1px solid var(--line)"><div class="wrap rv"><a class="menucard" target="_blank" rel="noopener" href="%s"><div><small>Sfoglia la carta</small><b>Il menù</b><span>%s</span></div><span class="btn p">%s</span></a></div></section>'''%(S['menu_url'],e(S['menu_sub']),e(S.get('menu_btn','Apri il menù')))
    info=''.join('<span>%s</span>'%x for x in S['info'])
    btns=''.join('<a class="btn s" target="_blank" rel="noopener" href="%s">%s</a>'%(u,e(l)) for l,u in S['links'])
    visit='''<section id="vieni"><div class="wrap visit rv"><div><p class="eyebrow">Passa a trovarci</p><h2>%s</h2><div class="info">%s</div><div class="row"><a class="btn p" href="tel:+%s">Chiama</a>%s</div></div><div class="ph"><img loading="lazy" src="img/%s" alt="%s" style="object-position:center 40%%"></div></div></section>'''%(e(S['visit_title']),info,tel,btns,S['visit_img'],e(nm))
    body='''<body>
<div class="bar">Anteprima gratuita creata da WEBORA per %(nm)s · <a href="%(walink)s">scrivici su WhatsApp</a></div>
<header id="hd"><div class="wrap nav"><a class="brand" href="#top">%(brand)s</a><ul>%(nav)s</ul><a class="btn p" href="tel:+%(tel)s" style="padding:10px 20px">Prenota</a></div><div class="prog"></div></header>
<main id="top">
<section class="hero" id="heroS"><div class="hero-bg"><img src="img/%(hero)s" alt="%(nm)s"></div><div class="wrap hero-in">%(lc)s<p class="eyebrow">%(eyebrow)s</p><h1 id="h1">%(h1)s</h1><p class="lead">%(lead)s</p><div class="row"><a class="btn p" href="tel:+%(tel)s">Prenota un tavolo</a><a class="btn w" href="#serata">Trova la tua serata</a></div><div class="chips">%(chips)s</div></div></section>
<div class="mqw"><div class="mq" aria-hidden="true"><div class="t" id="mqt"></div></div></div>
%(tog)s%(about)s%(quiz)s%(gal)s%(rev)s%(menu)s%(visit)s
</main>
<footer>Anteprima dimostrativa realizzata da WEBORA con foto e informazioni pubbliche di %(nm)s. Nessun dato è stato inventato.</footer>
<div class="fix"><a class="pill" href="%(walink2)s"><i></i>Prenota ora · WhatsApp</a></div>
'''%dict(nm=e(nm),walink='https://wa.me/393751007718?text='+('Ciao, ho visto l\'anteprima del sito per '+nm).replace(' ','%20').replace(',','%2C').replace("'",'%27'),brand=brand,nav=nav,tel=tel,hero=S['hero'],lc=lc,eyebrow=e(S['eyebrow']),h1=e(S['h1']),lead=e(S['lead']),chips=chips,tog=tog,about=about,quiz=quiz,gal=gal,rev=rev,menu=menu,visit=visit,walink2=wal('Ciao, vorrei prenotare da '+nm))
    cfg=dict(words=S['marquee'],toggle={'a':{'t':t['a']['tab'],'p':t['a']['text'],'b':t['a']['btn']},'b':{'t':t['b']['tab'],'p':t['b']['text'],'b':t['b']['btn']}},
             q1=q['q1'],o1=q['o1'],q2=q['q2'],o2=q['o2'],wa=wa,tel=tel,copy=S.get('copy_number',''),wamsg=wal('Ciao, vorrei prenotare'))
    script='''<script>
(function(){
var CFG=%s;
var $=function(s,c){return (c||document).querySelector(s)},$$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
var h1=$('#h1');h1.innerHTML=h1.textContent.split(' ').map(function(w,i){return '<span class="w" style="--i:'+i+'">'+w+'&nbsp;</span>'}).join('');
var words=CFG.words,m='';for(var k=0;k<2;k++){words.concat(words).forEach(function(w){m+='<span>'+w+'</span>'})}$('#mqt').innerHTML=m;
var hd=$('#hd'),ticking=false;
function onScroll(){var st=window.scrollY,h=document.documentElement.scrollHeight-innerHeight;hd.style.setProperty('--sp',h>0?Math.min(1,st/h):0);hd.classList.toggle('sc',st>8);ticking=false}
addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
function glow(el){el.addEventListener('pointermove',function(e){var b=el.getBoundingClientRect();el.style.setProperty('--mx',((e.clientX-b.left)/b.width*100)+'%%');el.style.setProperty('--my',((e.clientY-b.top)/b.height*100)+'%%')})}
glow($('#heroS'));glow($('.band'));
var lc=$('#lc');
if(matchMedia('(hover:hover)').matches){lc.addEventListener('pointermove',function(e){var b=lc.getBoundingClientRect(),x=(e.clientX-b.left)/b.width-.5,y=(e.clientY-b.top)/b.height-.5;lc.style.transform='perspective(800px) rotateY('+(x*10)+'deg) rotateX('+(-y*10)+'deg)'});lc.addEventListener('pointerleave',function(){lc.style.transform=''})}
try{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});$$('.rv').forEach(function(el){io.observe(el)})}catch(e){$$('.rv').forEach(function(el){el.classList.add('in')})}
function setSpot(k){var f=CFG.toggle[k];$('#seg').setAttribute('data-on',k==='a'?'a':'b');
  $$('#seg button').forEach(function(b){b.setAttribute('aria-selected',b.dataset.f===k)});
  $('#fi-a').className=k==='a'?'':'off';$('#fi-b').className=k==='b'?'':'off';
  var ft=$('#ft');ft.style.animation='none';ft.offsetHeight;ft.style.animation='';
  ft.innerHTML='<h3>'+f.t+'</h3><p>'+f.p+'</p><div class="row"><a class="btn p" href="tel:+'+CFG.tel+'">'+f.b+'</a></div>';}
$$('#seg button').forEach(function(b){b.addEventListener('click',function(){setSpot(b.dataset.f)})});setSpot('a');
var qa=$('#qa'),qb=$('#qb'),ans={};
function q1(){qb.style.setProperty('--q','10%%');qa.innerHTML='<div class="step"><p class="qt">'+CFG.q1+'</p><div class="opts">'+CFG.o1.map(function(o,i){return '<button data-v="'+i+'">'+o[0]+'</button>'}).join('')+'</div></div>';$$('button',qa).forEach(function(b){b.onclick=function(){ans.m=+b.dataset.v;q2()}})}
function q2(){qb.style.setProperty('--q','55%%');qa.innerHTML='<div class="step"><p class="qt">'+CFG.q2+'</p><div class="opts">'+CFG.o2.map(function(o,i){return '<button data-v="'+i+'">'+o[0]+'</button>'}).join('')+'</div><button class="back" id="bk">\\u2190 Indietro</button></div>';$$('.opts button',qa).forEach(function(b){b.onclick=function(){ans.c=+b.dataset.v;rs()}});$('#bk').onclick=q1}
function rs(){var r=CFG.o1[ans.m];qb.style.setProperty('--q','100%%');qa.innerHTML='<div class="res"><p class="eyebrow">La tua scelta</p><h3>'+r[1]+'</h3><p>'+r[2]+' '+CFG.o2[ans.c][1]+'</p><div class="row"><a class="btn p" href="'+CFG.wamsg+'">Prenota su WhatsApp</a><a class="btn s" href="tel:+'+CFG.tel+'">Chiama</a></div></div><button class="back" id="rt">Ricomincia</button>';$('#rt').onclick=q1}
q1();
'''%js(cfg)
    js2=js_tail
    if not S.get('reviews'):
        js2=js2[:js2.index("var sl=$$('.slide')")]+js2[js2.index("var cp=$('#cp')"):]
    cp="var cp=$('#cp');if(cp)cp.addEventListener('click',function(){try{navigator.clipboard.writeText(%s)}catch(e){}cp.textContent='Copiato';setTimeout(function(){cp.textContent='Copia'},1600)});"%js(S.get('copy_number',''))
    js2=re.sub(r"var cp=\$\('#cp'\);.*?\n",cp+'\n',js2,count=1,flags=re.S)
    css_=css+'.logo-card.sq{width:min(230px,62%);aspect-ratio:1/1;padding:0;display:flex;align-items:center;justify-content:center;overflow:hidden}.logo-card.sq img{width:70%;height:70%;object-fit:contain;margin-top:14%}.nav .brand{display:flex;align-items:center}.menucard,.menucard *{text-decoration:none}'+S.get('xcss','')
    out='<!doctype html>\n<html lang="it"><head><meta charset="utf-8"><script>document.documentElement.className+=" js";setTimeout(function(){document.querySelectorAll(".rv").forEach(function(e){e.classList.add("in")})},3500)</script><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>%s, anteprima sito</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet" media="print" onload="this.media=\'all\'"><noscript><link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet"></noscript><style>%s%s</style></head>\n%s%s%s</script>\n</body></html>'%(e(nm),fam,fam,root,css_,body,script,js2)
    return out
if __name__=='__main__':
    SPECDIR=os.path.dirname(os.path.abspath(sys.argv[1]));S=json.load(open(sys.argv[1]));o=build(S)
    d=os.path.dirname(os.path.abspath(sys.argv[1]));open(d+'/index.html','w',encoding='utf8').write(o);print('ok',len(o))
