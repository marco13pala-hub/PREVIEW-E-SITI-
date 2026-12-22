"""Email di primo contatto: quattro varianti (A/B/C/D), controlli, assegnazione bilanciata.
Uso: python3 _sistema/email_gen.py azienda.json [contatti.json]  -> stampa JSON con to, subject, body, htmlBody, variante
Nessun prezzo, nessuno sconto, nessuna urgenza: se il testo ne contiene, l'email non esce."""
import hashlib, html, json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__))
VARIANTI = ("A", "B", "C", "D")
OBBLIGATORI = ("azienda", "email", "citta", "settore", "slug", "dettaglio")
# cosa valorizzare per settore (testo della variante B)
VALORE = {"ristorante": "la cucina, l'atmosfera e l'identità del locale",
          "pizzeria": "le pizze, il locale e la sua identità",
          "agriturismo": "la tavola, il luogo e la vostra storia",
          "bnb": "le camere, la posizione e l'accoglienza",
          "parrucchiere": "i lavori, l'ambiente e il vostro stile",
          "estetica": "i trattamenti, l'ambiente e il vostro stile",
          "immobiliare": "il servizio, la zona e la vostra esperienza"}
ALIAS = {"centro estetico": "estetica", "parrucchieri": "parrucchiere", "agenzia immobiliare": "immobiliare",
         "b&b": "bnb", "trattoria": "ristorante", "osteria": "ristorante", "immobiliari": "immobiliare", "ristoranti": "ristorante", "b&b e case vacanza": "bnb", "centri estetici": "estetica"}
VIETATE = r"€|\beuro\b|\bprezz|\bsconto|\bofferta|\bpromozion|\burgent|ultim[ai] (?:possibilit|giorn)|solo oggi|\bgarantit|\bpacchett|\bpreventiv|come d'accordo|come promesso|ci siamo sentiti"

class EmailNonValida(ValueError):
    pass

def config():
    return json.load(open(os.path.join(QUI, "config.json"), encoding="utf8"))

def settore(s):
    s = (s or "").strip().lower()
    return ALIAS.get(s, s)

def link(slug, cfg=None):
    return "%s/%s/" % ((cfg or config())["base_url"], slug)

def assegna_variante(rec, contatti):
    """La variante meno usata nello stesso settore; a parità, sorteggio stabile sull'email."""
    if rec.get("variante") in VARIANTI:
        return rec["variante"]
    s = settore(rec["settore"])
    uso = {v: 0 for v in VARIANTI}; tot = dict(uso)
    for c in contatti:
        v = c.get("variante")
        if v in uso:
            tot[v] += 1
            if settore(c.get("settore")) == s: uso[v] += 1
    caso = lambda v: hashlib.sha256((rec["email"].lower() + v).encode()).hexdigest()
    return min(VARIANTI, key=lambda v: (uso[v], tot[v], caso(v)))

def _corpo(v, r, url):
    n = r["azienda"]
    if v == "A":
        return ("%s, ho preparato il vostro sito web" % n, ["Buongiorno,",
            "ho scoperto %s e ho deciso di fare qualcosa di diverso dal solito." % n,
            "Ho realizzato un'anteprima di come potrebbe apparire il vostro sito web, progettata appositamente per la vostra attività.",
            "Non si tratta di un esempio generico: potete vedere direttamente il risultato che ho preparato per voi.",
            "Ecco il link:", url, "Mi farebbe piacere sapere cosa ne pensate.", "Un saluto,"])
    if v == "B":
        return ("%s: guardate cosa ho realizzato" % n, ["Buongiorno,",
            "ho preparato una sorpresa per %s." % n,
            "Ho realizzato una prima versione del vostro sito web, cercando di valorizzare %s." % VALORE[settore(r["settore"])],
            "Potete visualizzarla direttamente qui:", url,
            "L'ho preparata appositamente per voi e mi piacerebbe sapere se vi piace il risultato.", "A presto,"])
    if v == "C":
        return ("Posso mostrarvi il sito che ho preparato per voi?", ["Buongiorno,", "sono Marco di WEBORA.",
            "Ho preparato un'anteprima di un possibile nuovo sito web per %s." % n,
            "È già pronta e potete esplorarla direttamente da qui:", url,
            "Ho cercato di creare qualcosa che rispecchiasse la vostra attività, anziché inviarvi una proposta generica.",
            "Cosa ne pensate?"])
    return ("Un'idea digitale per %s" % n, ["Buongiorno,",
        "guardando %s ho avuto un'idea che ho deciso di sviluppare concretamente." % n,
        "Ho creato una prima anteprima del vostro sito web, prendendo come riferimento %s." % r["dettaglio"].strip().rstrip("."),
        "Potete vederla qui:", url, "Mi piacerebbe sapere se questa direzione vi convince.", "Un saluto,"])

def genera(rec, contatti=(), cfg=None):
    cfg = cfg or config()
    manca = [k for k in OBBLIGATORI if not str(rec.get(k) or "").strip()]
    if manca: raise EmailNonValida("campi mancanti: " + ", ".join(manca))
    if settore(rec["settore"]) not in VALORE: raise EmailNonValida("settore non ammesso: " + rec["settore"])
    v = assegna_variante(rec, contatti); url = link(rec["slug"], cfg)
    oggetto, par = _corpo(v, rec, url)
    nota = "* Se compare un avviso di Google, cliccate sul link che vi indica." if cfg["nota_google"] else ""
    piede = [cfg["piede"]]
    if cfg["riga_opposizione"]:
        piede.append("Se preferite non ricevere altri messaggi, basta rispondere: non vi scriverò più.")
    testo, ht = [], []
    for p in par:
        if p == url:
            testo.append(url + ("\n" + nota if nota else ""))
            ht.append('<p><a href="%s">%s</a>%s</p>' % (url, url, "<br>" + html.escape(nota, quote=False) if nota else ""))
        else:
            testo.append(p); ht.append("<p>%s</p>" % html.escape(p, quote=False))
    testo.append("\n".join(cfg["firma"])); ht.append("<p>%s</p>" % "<br>".join(cfg["firma"]))
    body = "\n\n".join(testo) + "\n\n\n\n" + "\n".join(piede)
    hb = "".join(ht) + "<p><br></p><p>%s</p>" % "<br>".join(html.escape(x, quote=False) for x in piede)
    out = {"to": [rec["email"].strip()], "subject": oggetto, "body": body, "htmlBody": hb, "variante": v, "link": url}
    controlla(out, rec, cfg)
    return out

def controlla(m, rec, cfg=None):
    cfg = cfg or config(); err = []
    t = m["subject"] + "\n" + m["body"]
    if len(m["to"]) != 1 or not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[a-zA-Z]{2,}", m["to"][0]): err.append("destinatario non valido")
    if re.search(r"^(no-?reply|postmaster|mailer-daemon)@", m["to"][0], re.I): err.append("indirizzo di servizio")
    if re.search(r"[\[\]{}]|\bNone\b|\bnull\b|undefined|TODO", t): err.append("segnaposto non riempito")
    if re.search(VIETATE, t, re.I): err.append("parola vietata nella prima email: " + re.search(VIETATE, t, re.I).group(0))
    if re.findall(r"https?://\S+", m["body"]) != [link(rec["slug"], cfg)]: err.append("link assente, doppio o di un'altra azienda")
    if m["variante"] != "C" and rec["azienda"] not in m["subject"]: err.append("oggetto senza nome attività")
    if rec["azienda"] not in m["body"]: err.append("corpo senza nome attività")
    if "!" in t: err.append("punto esclamativo")
    n = len(re.sub(r"https?://\S+", "", m["body"]).split())
    if n > 120: err.append("email troppo lunga (%d parole)" % n)
    if err: raise EmailNonValida("; ".join(err))
    return True

def puo_partire(rec, contatti=(), cfg=None):
    """Ultimo cancello prima dell'invio. Restituisce la lista dei motivi di blocco (vuota = può partire)."""
    cfg = cfg or config(); no = []
    if not cfg["invii_attivi"]: no.append("invii bloccati: " + cfg["motivo_blocco"])
    if cfg.get("richiedi_base_giuridica", True) and not str(rec.get("base_giuridica") or "").strip(): no.append("base giuridica non registrata per questo contatto")
    if rec.get("escluso") or rec.get("stato") in ("Non contattare", "Non interessato"): no.append("contatto escluso")
    if rec.get("data_invio"): no.append("già contattato il " + rec["data_invio"])
    if rec.get("demo_verificata") is not True: no.append("anteprima non verificata online")
    from crm import doppioni
    d = doppioni(rec, contatti)
    if d: no.append("possibile doppione di " + ", ".join(d))
    return no

if __name__ == "__main__":
    rec = json.load(open(sys.argv[1], encoding="utf8"))
    altri = json.load(open(sys.argv[2], encoding="utf8")) if len(sys.argv) > 2 else []
    m = genera(rec, altri); m["blocchi"] = puo_partire(rec, altri)
    print(json.dumps(m, ensure_ascii=False, indent=1))
