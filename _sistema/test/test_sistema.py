import datetime, json, os, shutil, subprocess, sys, tempfile, unittest
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [R + "/_sistema", R + "/_generatore"]
import build, crm, email_gen as eg, pubblica
CFG = eg.config()
def rec(**k):
    return {"azienda": "Trattoria Prova", "email": "prova@example.com", "citta": "Ferrara", "settore": "ristorante", "slug": "trattoria-prova", "dettaglio": "la pasta fatta in casa", **k}
class Email(unittest.TestCase):
    def test_quattro_varianti(self):
        for v in "ABCD":
            m = eg.genera(rec(variante=v)); self.assertEqual(m["variante"], v)
            self.assertIn("/trattoria-prova/", m["body"]); self.assertIn('href="%s"' % m["link"], m["htmlBody"]); self.assertNotIn("€", m["body"])
        self.assertIn("la pasta fatta in casa", eg.genera(rec(variante="D"))["body"])
    def test_blocca_errori(self):
        for k in ({"azienda": ""}, {"dettaglio": None}, {"slug": ""}, {"email": "a@b.it, c@d.it"}, {"email": "noreply@x.it"}, {"settore": "carrozzeria"}, {"azienda": "[Nome attività]"},
                  {"variante": "D", "dettaglio": "lo sconto del locale"}, {"variante": "D", "dettaglio": "https://altro.it/x"}):
            with self.assertRaises(eg.EmailNonValida, msg=str(k)): eg.genera(rec(**k))
    def test_link_di_un_altra_azienda(self):
        m = eg.genera(rec(variante="A"))
        with self.assertRaises(eg.EmailNonValida): eg.controlla(m, rec(slug="altra-azienda"))
    def test_bilanciamento(self):
        cc = []
        for s in ("ristorante", "bnb"):
            for i in range(40): r = rec(email="a%d@%s.it" % (i, s), settore=s); r["variante"] = eg.assegna_variante(r, cc); cc.append(r)
        for s in ("ristorante", "bnb"): self.assertEqual({v: sum(c["variante"] == v and c["settore"] == s for c in cc) for v in "ABCD"}, dict.fromkeys("ABCD", 10))
    def test_cancello(self):
        si = {**CFG, "invii_attivi": True, "richiedi_base_giuridica": True}; self.assertEqual(eg.puo_partire(rec(demo_verificata=True), [], {**si, "richiedi_base_giuridica": False}), []); ok = rec(base_giuridica="ha chiesto l'anteprima dal sito il 20/12", demo_verificata=True)
        self.assertEqual(eg.puo_partire(ok, [], si), []); self.assertTrue(eg.puo_partire(ok, [], {**CFG, "invii_attivi": False}))
        for k in ({"base_giuridica": ""}, {"escluso": True}, {"data_invio": "2026-12-01"}, {"demo_verificata": False}): self.assertTrue(eg.puo_partire({**ok, **k}, [], si), k)
        self.assertTrue(eg.puo_partire(ok, [{"email": "PROVA@example.com"}], si))
class Crm(unittest.TestCase):
    def test_id_unico(self): self.assertEqual(crm.id_azienda("Da.Mario@gmail.com"), crm.id_azienda("damario@gmail.com")); self.assertNotEqual(crm.id_azienda("a@x.it"), crm.id_azienda("b@x.it"))
    def test_doppioni(self):
        c = [{"email": "info@damario.it", "azienda": "Ristorante Da Mario", "citta": "Bari (BA)", "telefono": "3331234567"}]
        self.assertTrue(crm.doppioni(rec(email="mario@damario.it"), c)); self.assertTrue(crm.doppioni(rec(telefono="+39 333 1234567"), c)); self.assertTrue(crm.doppioni(rec(azienda="Trattoria da Mario", citta="Bari"), c)); self.assertFalse(crm.doppioni(rec(), c))
    def test_esclusione_permanente(self):
        r = crm.cambia_stato(rec(), "Non contattare", "ha chiesto stop"); self.assertTrue(r["escluso"])
        with self.assertRaises(ValueError): crm.cambia_stato(r, "Email inviata")
        with self.assertRaises(ValueError): crm.cambia_stato(rec(), "boh")
    def test_migrazione(self):
        o = datetime.date(2026, 12, 22); f = lambda **k: crm.migra({"email": "a@b.it", **k}, o)
        self.assertEqual(f(data_invio="2026-12-01", consegna="inviata")["stato"], "Email consegnata"); self.assertEqual(f(data_invio="2026-12-21", consegna="inviata")["stato"], "Email inviata")
        self.assertTrue(f(data_invio="2026-12-01", consegna="rimbalzata")["escluso"]); self.assertEqual(crm.migra({"email": "a@b.it", "id": "W-1"}), {})
    def test_vincitore_solo_con_dati(self):
        mk = lambda v, n, x: [{"variante": v, "data_invio": "2026-12-01", "consegna": "inviata", "visite": int(i < x)} for i in range(n)]
        self.assertIn("insufficienti", crm.confronto_varianti(mk("A", 10, 9) + mk("B", 10, 0) + mk("C", 10, 0) + mk("D", 10, 0))[1])
        self.assertIn("vince la variante A", crm.confronto_varianti(mk("A", 200, 60) + mk("B", 200, 10) + mk("C", 200, 12) + mk("D", 200, 9))[1])
        self.assertIn("nessuna differenza", crm.confronto_varianti(mk("A", 200, 20) + mk("B", 200, 18) + mk("C", 200, 17) + mk("D", 200, 19))[1])
class Demo(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(); self.d = self.t + "/usignolo-san-giovanni-in-marignano"; shutil.copytree(R + "/usignolo-san-giovanni-in-marignano", self.d); self.S = json.load(open(self.d + "/spec.json"))
    def tearDown(self): shutil.rmtree(self.t)
    def spec(self, **k): json.dump({**self.S, **k}, open(self.d + "/spec.json", "w")); return pubblica.controlla_spec(self.d, "usignolo-san-giovanni-in-marignano")[1]
    def test_spec(self):
        self.assertEqual(self.spec(), []); self.assertTrue(self.spec(precedente=False)); self.assertTrue(self.spec(hero="manca.jpg")); self.assertTrue(self.spec(slug="altra")); self.assertTrue(self.spec(wa="123")); self.assertTrue(self.spec(settore="falegname")); self.assertTrue(self.spec(reviews=[["Bello", ""]]))
    def test_settori_e_stili(self):
        for s in build.SETTORI:
            for st in build.STILI:
                h = build.build({**self.S, "settore": s, "stile": st}); self.assertIn(build.SETTORI[s][1], h); self.assertIn("Ti piace questa anteprima?", h); self.assertIn('name="robots" content="noindex"', h); self.assertNotIn("★★★★★", h)
        self.assertNotIn(">Prenota un tavolo<", build.build({**self.S, "settore": "parrucchiere"}).split("mqw")[-2])
        self.assertNotIn("navigator.webdriver", build.build(self.S) if not CFG["endpoint_statistiche"] else "")
    def test_niente_segreti(self):
        for f in subprocess.run(["git", "-C", R, "ls-files", "-co", "--exclude-standard", "_sistema", "_generatore"], capture_output=True, text=True).stdout.split():
            if "/test/" not in f and f.endswith((".py", ".js", ".json", ".toml", ".mjs")): self.assertNotRegex(open(R + "/" + f, encoding="utf8").read(), r"(?i)(ghp_|sk-ant|api[_-]?key\s*[=:]\s*[\"'][a-z0-9]{12})")
if __name__ == "__main__": unittest.main()
