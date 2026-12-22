"""Foto leggere: versioni WebP in più misure, colore di sfondo mentre caricano, nuovi tentativi se una foto non arriva.
Usato da build.py. Per una pagina già scritta a mano: python3 _sistema/foto.py <slug>"""
import os, re, sys
MISURE = (480, 800, 1200)
RIPROVA = """<script>/*foto*/addEventListener('error',function(e){var i=e.target;if(!i||i.tagName!=='IMG'||!i.getAttribute('src'))return;var n=+(i.dataset.r||0);if(n>=5)return;i.dataset.r=n+1;setTimeout(function(){var s=i.dataset.o||(i.dataset.o=i.getAttribute('src')),q=i.dataset.q||(i.dataset.q=i.getAttribute('srcset')||'');i.removeAttribute('srcset');if(n%2&&q)i.setAttribute('srcset',q.replace(/\\.webp/g,'.webp?r='+n));i.src=s+'?r='+n},400*Math.pow(2,n))},true)</script>"""

def varianti(d, f):
    """crea le versioni WebP mancanti; restituisce [(file, larghezza)], colore medio"""
    from PIL import Image
    p = os.path.join(d, "img", f); base = os.path.splitext(f)[0]; out = []
    with Image.open(p) as im:
        im = im.convert("RGB"); w, h = im.size; col = "#%02x%02x%02x" % im.resize((1, 1), Image.BOX).getpixel((0, 0))
        for m in [x for x in MISURE if x < w] + ([w] if w <= MISURE[-1] else []):
            n = "%s-%d.webp" % (base, m); q = os.path.join(d, "img", n)
            if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p):
                im.resize((m, round(h * m / w)), Image.LANCZOS).save(q, "WEBP", quality=74, method=6)
            out.append((n, m))
    return out, col, (w, h)

def ottimizza(h, d):
    if "/*foto*/" in h: return h
    hero = re.search(r'class="hero-bg"[^>]*>\s*<img[^>]*src="img/([^"]+)"', h); pre = []
    def img(m):
        t = m.group(0); s = re.search(r'src="img/([^"]+\.jpe?g)"', t)
        if not s or "srcset" in t or not os.path.isfile(os.path.join(d, "img", s.group(1))): return t
        V, col, (w, a) = varianti(d, s.group(1)); prima = h[max(0, m.start() - 160):m.start()]
        apre = bool(hero) and s.group(1) == hero.group(1) and "hero-bg" in prima
        sz = "100vw" if apre else "(max-width:600px) 46vw, 380px" if re.search(r'class="tile"[^>]*>\s*$', prima) else "(max-width:820px) 80vw, 560px"
        ss = ", ".join("img/%s %dw" % v for v in V); agg = ' srcset="%s" sizes="%s"' % (ss, sz)
        if "width=" not in t: agg += ' width="%d" height="%d"' % (w, a)
        if not apre and "loading=" not in t: agg += ' loading="lazy"'
        if "decoding=" not in t: agg += ' decoding="async"'
        if "fi-a" not in t and "fi-b" not in t and "logo" not in s.group(1).lower():
            t = t.replace('style="', 'style="background:%s;' % col) if 'style="' in t else t[:-1].rstrip("/") + ' style="background:%s">' % col
        if apre:
            if "fetchpriority" not in t: agg += ' fetchpriority="high"'
            pre.append('<link rel="preload" as="image" href="img/%s" imagesrcset="%s" imagesizes="100vw" fetchpriority="high">' % (V[-1][0], ss))
        return t[:-1].rstrip("/") + agg + ">"
    h = re.sub(r"<img\b[^>]*>", img, h)
    h = h.replace("t.querySelector('img').src;", "(t.querySelector('img').currentSrc||t.querySelector('img').src);")
    return h.replace("<title>", RIPROVA + "".join(pre) + "<title>", 1)

if __name__ == "__main__":
    d = sys.argv[1]; p = os.path.join(d, "index.html"); t = open(p, encoding="utf8").read(); open(p, "w", encoding="utf8").write(ottimizza(t, d))
