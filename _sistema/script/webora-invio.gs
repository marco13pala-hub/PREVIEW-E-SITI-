/**
 * WEBORA - invio email dalla casella in cui è installato, con i link puliti.
 * Può solo INVIARE: non legge, non cancella e non modifica la posta.
 * Parte in modalità prova: finché non viene attivato scrive soltanto a questa stessa casella.
 *
 * 1. Scegli la funzione "installa" qui sopra, premi Esegui e autorizza.
 * 2. Esegui il deployment > Nuovo deployment > App web. Esegui come: Me. Accesso: Chiunque.
 * 3. Copia l'indirizzo che finisce con /exec e mandalo a Claude.
 */
var LINK = 'https://marco13pala-hub.github.io/PREVIEW-E-SITI-/';
var MASSIMO = 20;

function installa() {
  var p = PropertiesService.getScriptProperties(), casella = Session.getEffectiveUser().getEmail().toLowerCase();
  if (!p.getProperty('chiave')) p.setProperty('chiave', (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, ''));
  p.setProperty('casella', casella);
  p.setProperty('modo', 'prova');
  MailApp.sendEmail({ to: casella, subject: 'WEBORA-SCRIPT chiave', body: 'Chiave per Claude, da non inoltrare a nessuno:\n' + p.getProperty('chiave') });
}
/** Per bloccare tutto subito: esegui questa funzione. */
function ferma() { PropertiesService.getScriptProperties().setProperty('modo', 'fermo'); }

function doGet() { return esito_({ ok: true, nome: 'WEBORA invio' }); }
function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
    var p = PropertiesService.getScriptProperties(), d = JSON.parse(e.postData.contents), k = p.getProperty('chiave');
    if (!k || d.chiave !== k) return esito_({ ok: false, errore: 'accesso negato' });
    var modo = p.getProperty('modo') || 'prova', oggi = Utilities.formatDate(new Date(), 'Europe/Rome', 'yyyy-MM-dd');
    var conto = JSON.parse(p.getProperty('conto') || '{}'); if (conto.giorno !== oggi) conto = { giorno: oggi, n: 0 };
    if (d.azione === 'stato') return esito_({ ok: true, modo: modo, oggi: conto.n, massimo: MASSIMO });
    if (modo === 'fermo') return esito_({ ok: false, errore: 'fermato da Marco' });
    if (d.azione === 'attiva') { p.setProperty('modo', 'attivo'); return esito_({ ok: true, modo: 'attivo' }); }
    if (d.azione !== 'invia' && d.azione !== 'prova') return esito_({ ok: false, errore: 'azione sconosciuta' });
    var prova = d.azione === 'prova', a = prova ? p.getProperty('casella') : String(d.to || '').trim().toLowerCase();
    if (!/^[^@\s,;<>]+@[^@\s,;<>]+\.[a-z]{2,}$/.test(a)) return esito_({ ok: false, errore: 'destinatario non valido' });
    if (modo === 'prova' && !prova) return esito_({ ok: false, errore: 'modalità prova: scrivo solo alla casella' });
    if (!d.subject || !d.body || !d.htmlBody || String(d.subject).length > 150 || String(d.htmlBody).length > 8000) return esito_({ ok: false, errore: 'email incompleta' });
    var urls = (String(d.body) + ' ' + String(d.htmlBody)).match(/https?:\/\/[^\s"<]+/g) || [];
    if (!urls.length || urls.some(function (u) { return u.indexOf(LINK) !== 0; })) return esito_({ ok: false, errore: 'link non ammesso' });
    if (conto.n >= MASSIMO) return esito_({ ok: false, errore: 'limite di oggi raggiunto' });
    var id = 'i_' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, a)).slice(0, 16);
    if (!prova && p.getProperty(id)) return esito_({ ok: false, errore: 'già scritto il ' + p.getProperty(id) });
    if (!prova) p.setProperty(id, oggi);
    MailApp.sendEmail({ to: a, subject: String(d.subject), body: String(d.body), htmlBody: String(d.htmlBody), name: 'Marco - WEBORA' });
    conto.n++; p.setProperty('conto', JSON.stringify(conto));
    return esito_({ ok: true, oggi: conto.n });
  } catch (x) { return esito_({ ok: false, errore: String(x && x.message || x) }); }
  finally { try { lock.releaseLock(); } catch (y) {} }
}
function esito_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
