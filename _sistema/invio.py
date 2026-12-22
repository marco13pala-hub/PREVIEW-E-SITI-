"""Invio con lo script di Marco. Indirizzo e chiave stanno nel pannello privato (meta/script): mai nel repo, mai nei messaggi.
Uso: python3 _sistema/invio.py accesso.json stato | attiva | prova email.json | invia email.json   (accesso.json: {"url": ..., "chiave": ...})"""
import json, subprocess, sys

def chiama(acc, dati):
    if not acc["url"].startswith("https://script.google.com/macros/s/"): raise ValueError("indirizzo dello script non valido")
    # dati e chiave passano da stdin; nessun nuovo tentativo automatico, per non rischiare doppi invii
    r = subprocess.run(["curl", "-sSL", "-m", "60", "-H", "Content-Type: application/json", "--data-binary", "@-", acc["url"]],
                       input=json.dumps({**dati, "chiave": acc["chiave"]}, ensure_ascii=False).encode(), capture_output=True)
    try: return json.loads(r.stdout)
    except Exception: return {"ok": False, "errore": "esito incerto: cercare l'email in Gmail prima di riprovare", "dettaglio": r.stderr.decode()[:200]}

if __name__ == "__main__":
    acc = json.load(open(sys.argv[1])); d = {"azione": sys.argv[2]}
    if sys.argv[2] in ("invia", "prova"):
        m = json.load(open(sys.argv[3], encoding="utf8")); d.update(to=m["to"][0], subject=m["subject"], body=m["body"], htmlBody=m["htmlBody"])
    o = chiama(acc, d); print(json.dumps(o, ensure_ascii=False)); sys.exit(0 if o.get("ok") else 1)
