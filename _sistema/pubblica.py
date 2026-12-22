"""Dallo spec al link verificato. Il link è utilizzabile in un'email SOLO se l'esito contiene "demo_verificata": true.
Uso: python3 _sistema/pubblica.py <slug> --prova      costruisce e controlla in locale (ambiente di prova), senza pubblicare
     python3 _sistema/pubblica.py <slug>              controlla, fa commit e push, verifica il link online due volte
     python3 _sistema/pubblica.py <slug> --online     ricontrolla solo il link già pubblicato"""
import datetime, glob, hashlib, json, os, re, subprocess, sys, time, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, os.path.join(RADICE, "_generatore"))
CFG = json.load(open(os.path.join(QUI, "config.json"), encoding="utf8"))

def controlla_spec(d, slug):
    import build
    S = json.load(open(os.path.join(d, "spec.json"), encoding="utf8")); err, avv = [], []
    for k in ("name", "short", "slug", "wa", "colors", "fonts", "h1", "lead", "chips", "hero", "toggle", "about", "quiz", "gallery", "visit_img", "info"):
        if not S.get(k): err.append("campo mancante: " + k)
    if err: return S, err, avv
    if S["slug"] != slug: err.append("lo slug nello spec (%s) non è quello della cartella" % S["slug"])
    if not S.get("settore"): avv.append("settore non indicato: uso ristorante")
    elif S["settore"] not in build.SETTORI: err.append("settore non ammesso: " + S["settore"])
    if S.get("stile", "classico") not in build.STILI: err.append("stile sconosciuto")
    if not re.fullmatch(r"39\d{8,11}", S["wa"]): err.append("numero WhatsApp non valido")
    usi = [S["hero"], S["toggle"]["a"]["img"], S["toggle"]["b"]["img"], S["about"]["img"], S["visit_img"]] + [g[0] for g in S["gallery"]]
    if S.get("logo_img"): usi.append(S["logo_img"])
    imp = {}
    for f in sorted(set(usi)):
        p = os.path.join(d, "img", f)
        if not os.path.isfile(p): err.append("foto mancante: " + f); continue
        kb = os.path.getsize(p) // 1024
        if kb > CFG["foto_max_kb"]: err.append("foto troppo pesante: %s (%d KB)" % (f, kb))
        h = hashlib.md5(open(p, "rb").read()).hexdigest()
        # "precedente": anteprime nate prima della 3.0, già inviate: le ripetizioni restano segnalate senza bloccare
        if h in imp: (avv if S.get("precedente") else err).append("stessa foto con due nomi: %s e %s" % (imp[h], f))
        imp[h] = f
    if len(set(usi)) < CFG["foto_minime"]: err.append("servono almeno %d foto diverse" % CFG["foto_minime"])
    rip = sorted({f for f in usi if usi.count(f) > 1})
    if rip: (avv if S.get("precedente") else err).append("foto ripetute nella pagina: " + ", ".join(rip))
    if re.search(r"lorem|TODO|\[[A-Z ]+\]|esempio-spec", json.dumps({k: v for k, v in S.items()}, ensure_ascii=False)): err.append("testo segnaposto")
    if re.search(r"€|\bprezz", " ".join([S["h1"], S["lead"]]), re.I): err.append("prezzi in evidenza")
    for r in S.get("reviews", []):
        if len(r) != 2 or not r[1].strip(): err.append("recensione senza fonte")
    return S, err, avv

def scarica(url, prove=4):
    for i in range(prove):
        try: return _scarica(url)
        except Exception:
            if i == prove - 1: raise
            time.sleep(3 * (i + 1))

def _scarica(url):
    q = urllib.request.Request(url + "?v=%d" % time.time(), headers={"User-Agent": "WEBORA-controllo", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(q, timeout=20) as r: return r.status, r.read()

def controlla_online(slug, tentativi=10, attesa=20, tra=60):
    url = "%s/%s/" % (CFG["base_url"], slug); locale = open(os.path.join(RADICE, slug, "index.html"), "rb").read(); motivo = ""
    for i in range(tentativi):
        try:
            st, b = scarica(url)
            if st == 200 and b == locale: break
            motivo = "online c'è ancora la versione precedente" if st == 200 else "risposta %d" % st
        except Exception as e: motivo = str(e)
        if i < tentativi - 1: time.sleep(attesa)
    else: return False, motivo
    for f in sorted(set(re.findall(r'(img/[^"\s,]+\.(?:jpe?g|png|webp|svg))', locale.decode()))):
        try:
            if scarica(url + f)[0] != 200: return False, "foto non raggiungibile: " + f
        except Exception as e: return False, "foto non raggiungibile: %s (%s)" % (f, e)
    time.sleep(tra)
    try: ok = scarica(url)[0] == 200
    except Exception as e: return False, str(e)
    return ok, "" if ok else "secondo controllo fallito"

def git(*a): return subprocess.run(["git", "-C", RADICE, *a], capture_output=True, text=True)

def esegui(slug, prova=False, solo_online=False):
    d = os.path.join(RADICE, slug); r = {"slug": slug, "link_anteprima": "%s/%s/" % (CFG["base_url"], slug), "demo_verificata": False, "errori": [], "avvisi": [],
         "controllato": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug): r["errori"] = ["slug non valido"]; return r
    if not solo_online:
        import build
        try: S, r["errori"], r["avvisi"] = controlla_spec(d, slug)
        except Exception as e: r["errori"] = ["spec illeggibile: %s" % e]
        if r["errori"]: return r
        build.SPECDIR = d; open(os.path.join(d, "index.html"), "w", encoding="utf8").write(build.build(S))
        np = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        v = subprocess.run(["node", os.path.join(QUI, "verifica.js"), d], capture_output=True, text=True, env={**os.environ, "NODE_PATH": np}, timeout=180)
        try: r["errori"] = json.loads(v.stdout.strip().splitlines()[-1])
        except Exception: r["errori"] = ["controllo nel browser non riuscito: " + v.stderr[-300:]]
        if r["errori"] or prova: r["stato"] = "errore" if r["errori"] else "Demo in generazione"; return r
        git("add", slug)
        if git("diff", "--cached", "--quiet", "--", slug).returncode: git("commit", "-m", "Anteprima " + slug, "--", slug)
        for i in range(4):
            p = git("push", "origin", "HEAD:main")
            if p.returncode == 0: break
            git("pull", "--rebase", "origin", "main"); time.sleep(2 ** i)
        else: r["errori"] = ["pubblicazione non riuscita: " + p.stderr[-200:]]; return r
    ok, m = controlla_online(slug); r["demo_verificata"] = ok
    if ok: r["stato"] = "Demo pronta"
    else: r["errori"] = ["link non utilizzabile: " + m]
    return r

if __name__ == "__main__":
    r = esegui(sys.argv[1], "--prova" in sys.argv, "--online" in sys.argv)
    print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit(1 if r["errori"] else 0)
