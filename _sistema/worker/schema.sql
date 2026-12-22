-- Solo conteggi per anteprima e giorno: nessun IP, cookie, identificativo del visitatore.
CREATE TABLE IF NOT EXISTS eventi (slug TEXT NOT NULL, giorno TEXT NOT NULL, tipo TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (slug, giorno, tipo));
CREATE TABLE IF NOT EXISTS richieste (id TEXT PRIMARY KEY, slug TEXT NOT NULL, quando TEXT NOT NULL, nome TEXT NOT NULL, contatto TEXT NOT NULL, messaggio TEXT NOT NULL DEFAULT '', gestita INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS errori (quando TEXT NOT NULL, dove TEXT NOT NULL, testo TEXT NOT NULL);
