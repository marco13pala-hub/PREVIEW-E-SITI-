"""Ritocchi per telefono, su ogni anteprima: menù a tendina, testata che segue lo scorrimento, fascia che scorre.
Usato da build.py. Per una pagina scritta a mano: python3 _sistema/mobile.py <slug>"""
import os, re, sys
CSS = """/*mobile*/body{overflow-x:clip}header{z-index:70;background:color-mix(in srgb,var(--bg) 97%,transparent)}section[id]{scroll-margin-top:64px}
.mq .t{animation:mq 34s linear infinite!important}@media(hover:none){.mq:hover .t{animation-play-state:running!important}}
.fix{pointer-events:none}.fix .pill{pointer-events:auto}.fix.su .pill{pointer-events:none}
.mb{display:none}
@media(max-width:820px){.nav{gap:10px}.nav .brand{flex:1;min-width:0;font-size:1.3rem}.nav>.btn{padding:10px 18px!important}
.mb{display:grid;place-items:center;flex:none;order:3;width:46px;height:46px;border:1px solid var(--line);border-radius:12px;background:var(--surface);color:var(--ink);cursor:pointer;-webkit-tap-highlight-color:transparent}
.mb i,.mb i::before,.mb i::after{content:"";display:block;width:20px;height:2px;border-radius:2px;background:currentColor;transition:transform .25s,background .2s}
.mb i{position:relative}.mb i::before,.mb i::after{position:absolute;left:0}.mb i::before{top:-6px}.mb i::after{top:6px}
.mb[aria-expanded=true] i{background:transparent}.mb[aria-expanded=true] i::before{transform:translateY(6px) rotate(45deg)}.mb[aria-expanded=true] i::after{transform:translateY(-6px) rotate(-45deg)}
header .nav ul{display:grid;gap:0;position:absolute;left:0;right:0;top:100%;margin:0;padding:6px 20px 14px;background:var(--bg);border-bottom:1px solid var(--line);box-shadow:0 24px 34px -22px rgba(0,0,0,.55);max-height:calc(100vh - 80px);overflow-y:auto;visibility:hidden;opacity:0;transform:translateY(-10px);transition:opacity .22s,transform .22s,visibility .22s}
header.menu .nav ul{visibility:visible;opacity:1;transform:none}
header .nav ul li+li{border-top:1px solid var(--line)}header .nav ul a{display:flex;align-items:center;justify-content:space-between;min-height:52px;padding:0 2px;font-size:1.08rem;font-weight:600;color:var(--ink)}
header .nav ul a::after{position:static!important;content:"\\2192"!important;height:auto!important;width:auto!important;background:none!important;transform:none!important;color:var(--a)}
.fix{transition:opacity .25s,transform .25s}.fix.su{opacity:0;transform:translateY(20px);pointer-events:none}}
"""
JS = """<script>/*mobile*/(function(){var h=document.getElementById('hd'),b=h&&h.querySelector('.mb'),f=document.querySelector('.fix');
function apri(v){h.classList.toggle('menu',v);b.setAttribute('aria-expanded',v);b.setAttribute('aria-label',v?'Chiudi il men\\u00f9':'Apri il men\\u00f9')}
if(b){b.addEventListener('click',function(e){e.stopPropagation();apri(!h.classList.contains('menu'))});
h.querySelectorAll('.nav ul a').forEach(function(a){a.addEventListener('click',function(e){var t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;e.preventDefault();apri(false);t.scrollIntoView({behavior:'smooth',block:'start'});try{history.replaceState(null,'',a.getAttribute('href'))}catch(x){}})});
document.addEventListener('click',function(e){if(!h.contains(e.target))apri(false)});addEventListener('keydown',function(e){if(e.key==='Escape')apri(false)})}
if(f){var s=function(){f.classList.toggle('su',scrollY<260)};addEventListener('scroll',s,{passive:true});s()}})();</script>"""

def ritocca(h):
    if "/*mobile*/" in h: return h
    i = h.index("</style>"); h = h[:i] + CSS + h[i:]
    a, b = h.index("<header"), h.index("</header>"); t = h[a:b]
    if "</ul>" not in t: raise ValueError("testata senza menù")
    t = t.replace("</ul>", '</ul><button class="mb" type="button" aria-expanded="false" aria-label="Apri il menù"><i></i></button>', 1)
    h = h[:a] + t + h[b:]
    j = h.rindex("</body>"); return h[:j] + JS + h[j:]

if __name__ == "__main__":
    p = os.path.join(sys.argv[1], "index.html"); t = open(p, encoding="utf8").read(); open(p, "w", encoding="utf8").write(ritocca(t))
