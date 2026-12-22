"""CRM: record unici, stati, doppioni, storico, statistiche. I DATI NON STANNO QUI: questo repo è pubblico.
Stanno nel database privato del pannello EMAIL WEBORA (collezione "contatti"); qui c'è solo il codice.
Uso: python3 _sistema/crm.py migra <cartella json esportata> <cartella uscita>
     python3 _sistema/crm.py numeri <cartella json esportata>"""
import datetime, glob, hashlib, json, math, os, re, sys, unicodedata
STATI = ["Nuova azienda", "Da analizzare", "Analizzata", "Demo in generazione", "Demo pronta", "Contatto autorizzato",
         "Email inviata", "Email consegnata", "Demo visitata", "Interessato", "Risposta ricevuta", "Trattativa aperta",
         "Cliente acquisito", "Non interessato", "Da ricontattare", "Non contattare"]
FINALI = {"Non contattare"}
LIBERI = {"gmail.com", "libero.it", "hotmail.com", "hotmail.it", "tiscali.it", "virgilio.it", "live.it", "outlook.it", "outlook.com",
          "yahoo.it", "yahoo.com", "alice.it", "email.it", "icloud.com", "me.com", "fastwebnet.it", "tin.it", "ymail.com", "googlemail.com"}

def norm_email(e):
    e = (e or "").strip().lower()
    if "@" not in e: return e
    l, d = e.rsplit("@", 1)
    if d in ("gmail.com", "googlemail.com"): l, d = l.split("+")[0].replace(".", ""), "gmail.com"
    return l + "@" + d

def id_azienda(email):
    return "W-" + hashlib.sha256(norm_email(email).encode()).hexdigest()[:8].upper()

def _piatto(s):
    s = unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"\b(ristorante|pizzeria|trattoria|osteria|agriturismo|b&b|bb|il|la|lo|le|i|gli|l|di|da|del|della|e|a)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)

def _tel(t):
    t = re.sub(r"\D", "", t or "")
    return t[2:] if t.startswith("39") and len(t) > 10 else t

def doppioni(rec, contatti):
    out = []; e = norm_email(rec["email"]); d = e.split("@")[-1]
    for c in contatti:
        ce = norm_email(c.get("email"))
        if c is rec or (c.get("id") and c.get("id") == rec.get("id")): continue
        stesso = ce == e or (d not in LIBERI and ce.split("@")[-1] == d) \
            or (_tel(rec.get("telefono")) and _tel(rec.get("telefono")) == _tel(c.get("telefono"))) \
            or (_piatto(rec.get("azienda")) and (_piatto(rec["azienda"]), _piatto(rec.get("citta"))) == (_piatto(c.get("azienda")), _piatto(c.get("citta"))))
        if stesso: out.append(c.get("email"))
    return out

def cambia_stato(rec, stato, nota="", quando=None):
    if stato not in STATI: raise ValueError("stato sconosciuto: " + stato)
    if rec.get("stato") in FINALI and stato != rec["stato"]: raise ValueError("%s è escluso in modo permanente" % rec.get("email"))
    q = quando or datetime.date.today().isoformat()
    rec["storico"] = (rec.get("storico") or []) + [{"data": q, "evento": stato, "nota": nota}]
    rec["stato"] = stato
    if stato == "Non contattare": rec["escluso"] = True
    return rec

def _giorni(a, oggi):
    try: return (oggi - datetime.date.fromisoformat(a[:10])).days
    except Exception: return None

def stato_da_storico(c, oggi):
    r, cons = c.get("risposta"), c.get("consegna")
    if cons in ("rimbalzata", "spam", "scartata"): return "Non contattare"
    if r == "negativa": return "Non interessato"
    if r == "positiva": return "Interessato"
    if r == "da_valutare": return "Risposta ricevuta"
    if c.get("data_invio"):
        return "Email consegnata" if (_giorni(c["data_invio"], oggi) or 0) >= 2 and cons == "inviata" else "Email inviata"
    return "Demo pronta" if c.get("link_anteprima") else "Analizzata"

def migra(c, oggi=None):
    """Aggiunge i campi 3.0 a un contatto esistente. Restituisce solo i campi nuovi; non cancella nulla."""
    oggi = oggi or datetime.date.today()
    if c.get("id"): return {}
    st = stato_da_storico(c, oggi); storico = []
    for k, ev in (("data_bozza", "Bozza preparata"), ("data_invio", "Email inviata"), ("followup", "Follow-up inviato"), ("data_risposta", "Risposta ricevuta")):
        if c.get(k): storico.append({"data": c[k], "evento": ev, "nota": ""})
    if c.get("consegna") == "rimbalzata": storico.append({"data": c.get("data") or "", "evento": "Rimbalzata", "nota": c.get("nota", "")})
    m = re.search(r"PREVIEW-E-SITI-/([^/\s]+)/?", c.get("link_anteprima") or "")
    return {"id": id_azienda(c["email"]), "stato": st, "slug": m.group(1) if m else "", "storico": storico,
            "variante": "storica" if c.get("data_invio") else "", "escluso": st in ("Non contattare", "Non interessato"),
            "base_giuridica": "", "data_creazione": c.get("data_bozza") or c.get("data_invio") or c.get("data") or "",
            "visite": None, "clic": None, "valore": None}

def campione_necessario(p1, p2):
    """Email consegnate per variante per distinguere p1 da p2 (95% di confidenza, 80% di potenza)."""
    m = (p1 + p2) / 2
    return math.ceil((1.96 * math.sqrt(2 * m * (1 - m)) + 0.84 * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)

def p_value(x1, n1, x2, n2):
    if not n1 or not n2: return 1.0
    p = (x1 + x2) / (n1 + n2)
    if p in (0, 1): return 1.0
    return math.erfc(abs(x1 / n1 - x2 / n2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) / math.sqrt(2))

def confronto_varianti(contatti, minimo=100):
    r = {}
    for v in "ABCD":
        s = [c for c in contatti if c.get("variante") == v and c.get("data_invio")]
        ok = [c for c in s if c.get("consegna") not in ("rimbalzata", "spam", "ritardo")]
        mis = [c for c in ok if c.get("visite") is not None]
        r[v] = {"inviate": len(s), "consegnate": len(ok), "misurate": len(mis), "visitate": sum(c["visite"] > 0 for c in mis),
                "risposte": sum(bool(c.get("risposta")) for c in ok), "positive": sum(c.get("risposta") == "positiva" for c in ok)}
    if min(x["misurate"] for x in r.values()) < minimo:
        return r, "dati insufficienti: servono almeno %d email consegnate e misurate per variante" % minimo
    ord_ = sorted(r, key=lambda v: -r[v]["visitate"] / r[v]["misurate"]); a = ord_[0]
    # tre confronti contro la migliore: soglia corretta (Bonferroni)
    if all(p_value(r[a]["visitate"], r[a]["misurate"], r[b]["visitate"], r[b]["misurate"]) < .05 / 3 for b in ord_[1:]):
        return r, "vince la variante " + a
    return r, "nessuna differenza significativa: continuare il test"

def numeri(cc):
    inv = [c for c in cc if c.get("data_invio")]; resp = [c for c in inv if c.get("consegna") in ("rimbalzata", "spam")]
    ok = len(inv) - len(resp); mis = [c for c in inv if c.get("visite") is not None]
    pc = lambda a, b: round(100 * a / b, 1) if b else None
    return {"aziende": len(cc), "demo": sum(bool(c.get("link_anteprima")) for c in cc), "inviate": len(inv), "respinte": len(resp),
            "consegna_%": pc(ok, len(inv)), "clic_%": pc(sum(c["visite"] > 0 for c in mis), len(mis)),
            "risposta_%": pc(sum(bool(c.get("risposta")) for c in inv), ok), "interesse_%": pc(sum(c.get("risposta") == "positiva" for c in inv), ok),
            "clienti": sum(c.get("stato") == "Cliente acquisito" for c in cc), "ricavi": sum(c.get("valore") or 0 for c in cc if c.get("stato") == "Cliente acquisito")}

def leggi(cartella):
    return [json.load(open(f, encoding="utf8")) for f in sorted(glob.glob(os.path.join(cartella, "*.json")))]

if __name__ == "__main__":
    cc = leggi(sys.argv[2])
    if sys.argv[1] == "migra":
        os.makedirs(sys.argv[3], exist_ok=True); n = 0
        for c in cc:
            m = migra(c)
            if m: n += 1; json.dump(m, open(os.path.join(sys.argv[3], c["email"] + ".json"), "w", encoding="utf8"), ensure_ascii=False)
        print("da aggiornare", n, "su", len(cc))
    print(json.dumps(numeri(cc), ensure_ascii=False)); print(confronto_varianti(cc)[1])
