# Generatore anteprime 3.0 (usare sempre questo, niente HTML a mano)

1. Crea `<slug>/img/` con le foto (jpg, max 1400 px, ideale 150 KB, limite 400 KB) e `<slug>/spec.json` partendo da `_generatore/esempio-spec.json`. Cambia tutto: colori e font dal brand, testi, foto.
2. `python3 _sistema/pubblica.py <slug> --prova` costruisce e controlla in locale (360, 390, 820, 1280 px: bordi, foto, errori, interruttore, quiz, galleria).
3. `python3 _sistema/pubblica.py <slug>` pubblica e verifica il link due volte. Il link si usa in un'email solo se l'esito dice `"demo_verificata": true`.

Campi nuovi dello spec
- `settore` (obbligatorio): ristorante, pizzeria, agriturismo, bnb, parrucchiere, estetica, immobiliare. Decide i pulsanti (tavolo, appuntamento, disponibilità) e i dati per i motori di ricerca.
- `stile`: `classico` (testo al centro sulla foto), `editoriale` (testo a sinistra, angoli netti, galleria a mosaico), `vetrina` (apertura chiara divisa in due). Alternali: due attività vicine o dello stesso settore non devono sembrare uguali.
- `meta_title`, `meta_description`, `indirizzo`: facoltativi, solo dati veri.
- `voto_verificato`: es. "4,7 su 5 su Google, letto il 22/12/2026". Solo con questo campo compaiono le stelle.
- `ufficiale: true`: solo quando il cliente ha comprato il sito. Toglie il blocco a Google.
- `precedente: true`: solo per le anteprime nate prima della 3.0.

Campi già esistenti: name, short, slug, wa (39 e cifre), tel_href, copy_number, fonts [titoli, testo], colors {bg,ink,mute,line,c,c2,a,navy,sun}, nav, chips (3), logo_img e logo_h, eyebrow, h1, lead, marquee, toggle, about, quiz, gal_eyebrow, gal_title, gallery [[file, etichetta, categoria, descrizione]], cats, reviews [[testo, fonte]], rev_lead, menu_url, menu_sub, menu_btn, info, links, visit_title, visit_img, hero, xcss.

Foto: metti solo i jpg. Le versioni leggere WebP (480, 800, 1200 px), il colore di sfondo e i nuovi tentativi se una foto non carica li aggiunge da solo `_sistema/foto.py`.

Telefono: menù a tendina, testata fissa e fascia che scorre li aggiunge da solo `_sistema/mobile.py`. `nav` deve contenere solo sezioni presenti nella pagina: il controllo le prova una per una.

Regole
- Solo dati e foto veri dell'attività. Mai inventare recensioni, orari, prezzi, servizi. Mai foto da archivio.
- Nelle anteprime nuove ogni foto compare una volta sola: con ripetizioni la pubblicazione si ferma.
- Sempre modalità chiara. Nel banner in alto niente riquadro del logo: il logo sta solo nella testata e solo se è leggibile.
- In fondo c'è l'invito "Ti piace questa anteprima?" verso i contatti WEBORA. La pillola fissa usa il numero dell'attività.
- Mai prezzi di WEBORA nelle anteprime.
