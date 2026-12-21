# Generatore anteprime (USARE QUESTO, niente HTML scritto a mano)

Costo basso: per ogni attivita' serve solo uno spec.json e le foto. Non modificare base.html.

1. Crea la cartella `<slug>/` nella radice del repo con `img/` dentro, copia le foto (jpg, max 1400px, ~150 KB l'una) e salva `<slug>/spec.json` partendo da `_generatore/esempio-spec.json` (cambia TUTTO: colori dal brand, font Google dal brand, testi, foto, recensioni vere).
2. `python3 _generatore/build.py <slug>/spec.json` scrive `<slug>/index.html`.
3. Controllo: `NODE_PATH=$(npm root -g) node _generatore/shot.js $(pwd)/<slug>` (stampa overflow false e nessun errore JS; salva s_m.png e s_d.png: guardane uno).
4. Campi spec: name, short, slug, wa (numero con 39, solo cifre), tel_href, copy_number, fonts [display, corpo], colors {bg,ink,mute,line,c,c2,a,navy,sun}, nav, chips (3), logo_img (file in img/ oppure null + logo_top/logo_name/logo_sub per il nome scritto), logo_h, eyebrow, h1, lead, marquee (parole), toggle {eyebrow,title,a{tab,img,text,btn},b{...}}, about {img,alt,eyebrow,title,text,facts}, quiz {title,q1,o1[[etichetta,titolo,testo]],q2,o2[[etichetta,frase]]}, gallery [[file,etichetta,categoria,alt]], cats [[categoria,etichetta]], reviews [[testo,fonte]] (SOLO vere; [] se non ce ne sono), rev_lead, menu_url (o null), info [righe html], links [[etichetta,url]], visit_title, visit_img, hero, xcss (css extra opzionale).
5. Dati SOLO veri, foto vere dell'attivita' (mai foto da archivi di immagini o siti di ricette), mai inventare orari, prezzi, recensioni. Sempre modalita' chiara. Poi push e verifica 200 due volte a distanza di 1 minuto.
Tempo massimo per anteprima: 10 minuti.

Banner in alto ("Anteprima gratuita creata da WEBORA..."): il link WhatsApp usa SEMPRE il numero di WEBORA 393751007718. Solo la pillola fissa "Prenota ora" usa il numero dell'attivita'.

Toggle: il pallino colorato deve seguire il tab attivo con QUALSIASI chiave (a/b o altre): nel generatore e' gia' gestito. Se scrivi HTML a mano, la regola CSS .seg[data-on=...] deve coprire la chiave del secondo tab.

Preferenza di Marco (17/12): quando cerchi i dati di un prospect, se trovi anche l'email personale del titolare (non solo info@), preferiscila e salutalo per nome. Non e' obbligatorio: usa solo email scritte in pagine reali, mai indovinate.

LOGO (regola di Marco 21/12, sostituisce le precedenti): NIENTE archetto/card centrale nel banner in alto, mai. Il logo (logo_img) va solo nell'header in alto, al posto del nome, e solo se ci sta bene (orizzontale o compatto, leggibile su sfondo chiaro, proporzioni curate). Se non ci sta bene metti logo_img null: resta solo il nome scritto. logo_top/logo_name/logo_sub non servono piu'.
