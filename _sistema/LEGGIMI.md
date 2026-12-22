# Sistema WEBORA 3.0

Questo repo è pubblico: qui solo codice e anteprime. Contatti, note, statistiche e richieste stanno nel database privato del pannello EMAIL WEBORA. Mai scrivere qui email di aziende contattate, chiavi o listini.

| Passo | File | Stato al 22/12/2026 |
|---|---|---|
| Costruzione anteprima | `_generatore/build.py` | attivo |
| Controllo e pubblicazione | `_sistema/pubblica.py`, `verifica.js` | attivo su GitHub Pages |
| Email A/B/C/D e controlli | `_sistema/email_gen.py` | attivo |
| Record unici, stati, doppioni, numeri | `_sistema/crm.py` | attivo |
| Visite, clic, modulo richieste | `_sistema/worker/` | pronto e provato in locale, da attivare su Cloudflare |
| Prove automatiche | `python3 _sistema/test/test_sistema.py` | attive |

## Regola degli invii
Il 22/12/2026 Marco, informato del rischio normativo, ha deciso di riattivare gli invii a freddo: `invii_attivi: true` e `richiedi_base_giuridica: false`. Restano obbligatori: contatto non escluso, mai contattato prima, anteprima verificata, nessun doppione (`puo_partire()` in `email_gen.py`).
`base_giuridica` si compila solo se il consenso esiste davvero. I due interruttori li cambia solo Marco. Chi chiede di non essere contattato è escluso per sempre.

## Test A/B/C/D
La variante è assegnata in modo bilanciato dentro ogni settore. La misura principale è: anteprime visitate su email consegnate. Nessun vincitore sotto 100 email misurate per variante; per distinguere il 5% dal 10% ne servono circa 434 per variante. "Consegnata" vuol dire nessun rimbalzo: Gmail non dà altra conferma. Le aperture non si misurano.

## Attivare il servizio visite (una volta, serve l'account Cloudflare di Marco)
1. In `_sistema/worker/`: `npx wrangler login`, poi `npx wrangler d1 create webora` e copiare l'id in `wrangler.toml`.
2. `npx wrangler d1 execute webora --remote --file schema.sql`
3. `npx wrangler secret put CHIAVE_LETTURA` (una chiave lunga, non salvata nel repo), poi `npx wrangler deploy`.
4. Mettere l'indirizzo ottenuto in `endpoint_statistiche` di `config.json`, ricostruire le anteprime con `pubblica.py`.
Prima di accenderlo serve l'informativa privacy per il modulo (nome, contatto, messaggio). Le visite sono conteggi per anteprima e giorno: nessun cookie, IP o identificativo. Chi ha attivo "non tracciarmi" non è contato.

## Tornare indietro
Ogni modifica è un commit: `git revert <commit>`. Il generatore precedente è in `_sistema/storico/build-v2.py`.
