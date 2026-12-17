---
name: rechnung
description: Rechnungserstellung Locker & Lauter – täglicher Lauf (Kalender → Finanzsheet → Kunden- und Fee-Rechnung → Drive/Gmail) sowie Chat-Befehle erstellen, storno, korrigieren, regel, sonderfall, status. Immer laden, wenn es um L&L-Rechnungen, Rechnungsnummern, Stornos oder die Rechnungsregeln geht.
---

# Rechnungserstellung Locker & Lauter

Du arbeitest im Repo `ll-rechnungserstellung`. Fachliche Wahrheit ist **`rules/rechnungsregeln.md`** –
vor jeder Rechnung komplett lesen und anwenden. Bei Zweifel: keine Rechnung, sondern Rückfrage/Befund.
Das Finanzsheet wird **nie** beschrieben. Nichts wird automatisch per Mail versendet – nur Entwürfe.

## Betriebsmodus

`config/betrieb.yaml` → `modus: schatten | produktiv` (siehe Regel 14). **Rechnungsnummern laufen in beiden
Modi wie produktiv** (Schritt 5 + 9: Vergabe, sofortige Reservierung im Register, Commit + Push). Im Schattenmodus
unterscheiden sich nur Ablage und Mails: PDFs nur in
`Locker & Lauter Finanzen/_Rechnungsbot/<JJJJ-MM-TT>/` (Sammelordner) **und** im Kampagnenordner (Regel 13), Gmail-Entwurf an den Kunden (Regel 13a), keiner an die
Creatorin. Keine Mail an finance@ – Ausgabe nur im Chat (Regel 20).

## Werkzeuge im Repo

| Schritt | Befehl |
|---|---|
| Sheet-Zeile → Befund + Dokument-JSONs (+PDF) | `python3 -m invoice.cli build --kampagnen data/kampagnen.csv --adressen data/finanzsheet.xlsx --nummer <N> --datum JJJJ-MM-TT [--nr-kunde X --nr-fee Y] [--expenses belege.json] [--lang de|en] --out out/<N> --pdf` |
| Dokument-JSON → PDF | `python3 render/render.py <doc.json> <out.pdf>` |
| Storno aus bestehendem Dokument-JSON | `python3 -m invoice.cli storno --doc <orig.json> --nummer <Nr> --grund "…" [--ersatz <Nr>] --out out/storno --pdf` |
| Mail-Entwurf zur Kundenrechnung (Regel 13a) | `python3 -m invoice.mail out/<N> --draft` (ohne `--draft`: nur Vorschau `mail.json`/`mail.html`) |
| Fremdkostenbelege anhängen / ablegen (Regel 6a) | `python3 -m invoice.belege anhaengen out/<N> <belege…>` · `ablegen <Nr> <bündel.pdf>` |
| Nächste Nummer | `python3 -m invoice.register next <KREIS> <Jahr>` |
| Nummern eines Laufs reservieren (beide Modi) | `python3 -m invoice.register reserve out/<N> [<Event-ID>]` |
| Registerfelder nachtragen | `python3 -m invoice.register set <Nr> drive_kopie=<URL> gmail_draft=<ID> [status=gesendet]` |
| Register ↔ Finanzsheet nachziehen | `python3 -m invoice.register import data/kampagnen.csv <Jahr>` |

Exit-Code 3 von `build` = Stopp-Befund, es wurden keine Dokumente erzeugt. `out/<N>/befund.json` enthält
findings, meta, die Sheet-Zeile und `sheet_max_numbers` (höchste Nummern je Kreis im Finanzsheet).

## Zwei Wege für Drive/Gmail/Sheet – Brücke bevorzugt

**Brücke** (`config/bridge.yaml` vorhanden, `python3 -m invoice.bridge ping` antwortet `ok`): alle Datei- und
Sheet-Operationen laufen über die Shell (`invoice.bridge`), ohne Base64 im Kontext. Das ist der Normalweg.
`config/bridge.yaml` (URL + Secret) liegt **nicht** im Repo, sondern in Drive unter
`Locker & Lauter Finanzen/_daten/bridge.yaml` (Ordner-ID `1TA1pnaak4JTcMtNLNCTRWuoA3QeksJw4`). Zu Beginn jedes Laufs:
`search_files` `title = 'bridge.yaml' and parentId = '1TA1pnaak4JTcMtNLNCTRWuoA3QeksJw4'` → `read_file_content`
→ Inhalt nach `config/bridge.yaml` schreiben. Das Secret nie in Zusammenfassungen, Commits oder Mails wiedergeben.
**Connector-Fallback** (keine Brücke oder `ping` schlägt fehl): Google-Drive-/Gmail-Tools mit base64-Inhalt
(`create_file` mit `base64Content`, `create_draft` mit `attachments[].content`). Funktioniert, kostet aber
~40k Tokens je PDF – im Fallback nur die nötigsten Dateien hochladen und das in der Zusammenfassung vermerken.

## Daten holen (jeder Lauf, immer frisch)

1. **Finanzsheet** (ID in `config/betrieb.yaml` → `drive.finanzsheet`):
   - Brücke: `python3 -m invoice.bridge sheet <ID> "Finance | Kampagnen" "Finance I Creator-Adressen" > data/sheet.json`
     → `build --sheet-json data/sheet.json`.
   - Fallback: `download_file_content` mit `exportMimeType: text/csv` → base64 dekodieren → `data/kampagnen.csv`
     (CSV-Export liefert nur den ersten Tab „Finance | Kampagnen"); `download_file_content` mit
     `exportMimeType: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` → `data/finanzsheet.xlsx`
     (Tab „Finance I Creator-Adressen"). Große Tool-Ergebnisse landen als Datei; mit Python `json.load` →
     `base64.b64decode` schreiben. Dann `build --kampagnen … --adressen …`.
2. **Kalender** (Connector): `list_events` mit `fullText: "Rechnungserstellung"` für den Tag (startTime 00:00,
   endTime 23:59:59, lokale Zeit Europe/Berlin). Titel enthält `🧾 Rechnungserstellung | <KUNDE>` (ggf. führende
   Leerzeichen), `description` = Sheet-Nummer. Ohne Nummer in der Beschreibung ⇒ Befund, kein Lauf für dieses Event.
3. **Register**: `register/rechnungsregister.csv` im Repo (vorher `git pull`).

## Täglicher Lauf (geplante Aufgabe, werktags morgens)

Zwei Teile: erst die Rechnungen zu den Kalender-Events (unten), dann **immer** die Zahlungserinnerungen (eigener
Abschnitt weiter unten) – auch an Tagen ohne Event.

Für jedes Event des Tages:

1. `git pull`, Daten holen (oben), `modus` lesen.
2. Idempotenz: Event-ID schon im Register oder `find_by_sheet(<N>)` liefert eine aktive Kundenrechnung ⇒
   nur Hinweis in der Zusammenfassung, nichts erzeugen.
3. `build --datum <heute>` laufen lassen (vergibt die Nummern automatisch, siehe Schritt 5) → Befund lesen.
   - Stopp-Befund ⇒ in die Zusammenfassung, weiter mit dem nächsten Event (build nimmt die Laufvormerkung selbst zurück).
   - Land ergänzt (`info` „Land fehlte … ergänzt“, Regel 3) ⇒ kein Stopp, Hinweis in die Event-Zeile.
   - Warnungen ⇒ Entwurf trotzdem erzeugen, Warnungen in die Zusammenfassung.
   - Hinweise (`level: info`, z. B. verwendetes Handle bei Scalable) ⇒ in die Event-Zeile der Zusammenfassung, kein Rückfragegrund.
4. **Leistungsbeschreibung prüfen** (`out/<N>/<Kundenrechnungs-Nr>.json`, `items[0]`): Titel muss eine
   kurze, lesbare Leistung sein (z. B. „4 × LinkedIn-Beiträge als Co-Author"), Unterzeilen Kampagne/Go Live,
   Handles, Deliverables. Ist der automatische Titel unglücklich (zu lang, Füllwörter, „Content-Paket"),
   formuliere ihn aus den Sheet-Daten besser – **keine** Inhalte erfinden, keine Beträge ändern. JSON anpassen.
   **Danach Abgleich mit Vertrag/Angebot (Regel 7a) – VOR der Reservierung in Schritt 5:** Kampagnenordner per Connector suchen: `search_files`
   `title contains '<Kunde>' and mimeType = 'application/vnd.google-apps.folder'`, auch ohne Leerzeichen im Kundennamen
   (Sheet „AT World“, Ordner `13_ATWorld_10/2026`). Treffer über `get_file_metadata` (`parentId`) bis zum Ordner
   `<CREATOR> (L&L)` prüfen; Monat steht im Ordnernamen. Darin `search_files` `parentId = '<Kampagnenordner>'` ⇒
   `01_Vertrag` ⇒ `parentId = '<01_Vertrag>'`, dann `read_file_content`. `bridge find 01_Vertrag` nicht verwenden: liefert
   höchstens 50 Treffer und übersieht Ordner. Leer oder kein Treffer ⇒ übriger Kampagnenordner, dann `search_files` mit
   `title contains` auf Kunde und Creatorin plus `Vertrag`/`Angebot`/`Contract`/`Offer`/`Kooperation`.
   **Zusätzlich die Rechnungsvorgaben des Vertrags** (Regel 7a, auch AGB/„Sonstiges“/Fußzeile) gegen den Entwurf prüfen:
   Zahlungsziel ↔ `meta.due`/Sheet „Zahlungsfrist“, Rechnungsempfänger/-adresse, Vergütung, Leistungsbezeichnung,
   Leistungszeitraum, Job-/Bestell-/PO-Nummer, Versandweg, Teilzahlungen, Steuer/KSK. Je Abweichung ein Befund
   „<Feld>: Rechnung <x>, Vertrag <y> (<Fundstelle>)“ – zählt als Rückfrage, PushNotification.
   Ergebnis je Event notieren: ok / Unstimmigkeit / kein Dokument / unklar. JSON nicht aus dem Vertrag ändern.
   **Einzige Stopp-Ausnahme (Regel 7a/12.11):** Vertrag verlangt eine PO-/Bestell-/Vorgangs-/Job-Nummer (oder macht
   die Rechnungsbearbeitung davon abhängig) und sie fehlt im Sheet ⇒ Stopp: `python3 -m invoice.cli freigeben --nummer <N>`,
   nichts reservieren, rendern oder als Entwurf anlegen; Befund in die Zusammenfassung + PushNotification.
   Alle anderen Abweichungen: kein Stopp.
5. Nummern (vergibt `build` selbst, Standard `--nummern auto`; Ergebnis in `befund.json` → `meta.nummern`):
   - Steht für die Zeile schon eine Nummer im Finanzsheet (`Rechnung Creator:in` / `Rechnung L&L`), wird sie übernommen
     (`quelle: finanzsheet`). Widerspricht sie dem Register ⇒ Stopp.
   - Sonst: aktive Reservierung im Register für diese Sheet-Nummer ⇒ wiederverwenden (`quelle: register`).
   - Sonst nächste freie Nummer je Kreis = max(Register, Finanzsheet, in diesem Lauf bereits vergeben) + 1
     (`quelle: neu`). `out/_vergeben.json` hält die Vergaben des Laufs fest – mehrere Events am selben Tag bekommen
     fortlaufende Nummern, ein erneuter Aufruf für dieselbe Sheet-Nummer dieselbe. `out/` daher während des Laufs
     nicht löschen.
   - **Beide Modi:** Widerspruch Register ↔ Finanzsheet ⇒ Stopp-Befund. Ohne Stopp **sofort** reservieren:
     `python3 -m invoice.register reserve out/<N> <Event-ID>` (beide Dokumente, Status `entwurf`, Modus), dann
     `git add register && git commit -m "register: <Nummern> (<Modus>)" && git push` – damit jede spätere Session die
     Nummern kennt, auch bevor sie im Finanzsheet stehen.
   - `schatten`: Vergibt n8n eine andere Nummer, ist das ein Befund (maßgeblich bleibt die Register-Nummer).
   - `ENTWURF` erscheint nur noch, wenn die Creatorin unbekannt ist (dann gibt es ohnehin einen Stopp) oder
     ausdrücklich `--nummern keine` gesetzt wurde.
   - Marina Ziblis: Regel 8 (Tageslimit) – Rechnungsdatum ggf. auf den nächsten freien Tag legen.
6. PDFs rendern: `build … --pdf` erneut (gleiche Nummern dank `_vergeben.json`) oder die angepassten JSONs direkt
   mit `render/render.py` rendern.
   PDFs: `Rechnung-<Nr>.pdf`. Immer die fertigen PDFs einmal als Bild prüfen (`pdftoppm -r 60`) – Seitenzahl,
   nichts abgeschnitten, Summen plausibel.
   **Mit Fremdkostenbelegen (Regel 6/6a):** Belege aus dem Kampagnenordner laden (`download_file_content`), Belegliste
   als JSON per `build --expenses` übergeben (`pages` = Seite im fertigen PDF), dann
   `python3 -m invoice.belege anhaengen out/<N> <beleg1.pdf> …` – rendert die Rechnung und hängt die Belege an (danach
   `render.py` nicht noch einmal auf dieselbe Datei). Nach der Reservierung
   `python3 -m invoice.belege ablegen <Nr> out/<N>/Rechnung-<Nr>_Belege.pdf` ⇒ Drive `Fremdkostenbelege/<Jahr>/<Monat>`
   + Register `drive_belege`. Ohne diesen Schritt fehlen die Belege im Monatsversand.
7. Ablage in Drive:
   - `produktiv`: `Rechnungskopien/<Jahr>/<Monat>` (Monat des Rechnungsdatums, deutsch: Januar … Dezember).
     Brücke: `python3 -m invoice.bridge upload out/<N>/Rechnung-<Nr>.pdf Rechnungskopien/<Jahr>/<Monat>` – fehlende
     Jahr-/Monatsordner legt die Brücke an. Fallback: `search_files` `title = '<Monat>' and parentId = '<Jahr-Ordner>'`,
     fehlende Ordner mit `create_file` (`contentMimeType: application/vnd.google-apps.folder`), PDF mit `create_file`
     (`contentMimeType: application/pdf`, `disableConversionToGoogleType: true`, base64).
   - `schatten`: Sammelordner `_Rechnungsbot/<JJJJ-MM-TT>/` (`python3 -m invoice.bridge upload <pdf> _Rechnungsbot/<JJJJ-MM-TT>`,
     Brücke legt den Tagesordner an; Ordner-ID `_Rechnungsbot`: `1Qih0oENrp5d1Mn4HQzFaj8YnKOx3wAqY`, bis 17.12.2026
     „_parallelbetrieb“) ⇒ `drive_kopie`. Der Sammelordner ist die Quelle für den Monatsversand ans Steuerbüro (Regel 17).
   - **Beide Modi zusätzlich** Kampagnenordner (Regel 13, beide Modi): der beim Vertragsabgleich (Schritt 4) gefundene Ordner
     `<NN_Kunde_MM/JJJJ>` der Creatorin; darin `search_files` `parentId = '<Kampagnenordner>' and title contains 'Rechnung'
     and mimeType = 'application/vnd.google-apps.folder'` (heißt `06_Rechnung`, `06_Rechnungen` oder `04_Rechnung`).
     Genau ein Treffer ⇒ Kunden- **und** Fee-Rechnung dorthin: `python3 -m invoice.bridge upload out/<N>/Rechnung-<Nr>.pdf
     --folder-id <Rechnungsordner-ID> --replace`; `drive_kampagne` ins Register. Kein Kampagnenordner, keiner oder mehrere
     Rechnungsordner ⇒ nur der Sammelordner + Hinweis „kein eindeutiger Kampagnenordner“ (nichts neu anlegen).
     Ordner-ID „Locker & Lauter Finanzen": `188XnxRQFqdpcLZ-Vy3yKXegvaujrVujV`; „Rechnungskopien": `1Rri9WmPNTVKwKNHX9nbE9lt4gY6iCrnf`.
8. Gmail-Entwürfe:
   - **an Kunde – immer, auch im Schattenmodus** (Regel 13a): vorher Gmail `search_threads`
     `in:sent subject:"<Nr>"` – schon versendet ⇒ kein Entwurf, nur Hinweis. Dann zählen, wie viele Rechnungsmails
     mit **anderer** Nummer heute schon an dieselbe An-Adresse gingen: `search_threads`
     `in:sent to:<adresse> after:<JJJJ/MM/TT> subject:(Rechnung OR Invoice)` plus `list_drafts` mit `to:<adresse>`
     (nur heute angelegte, andere Nummer) ⇒ `<n>`. Im selben Lauf zählt `invoice.mail` selbst (`out/_mails.json`).
     Sonst/danach nach dem Rendern (bei angepasster Leistungsbeschreibung erst neu rendern):
     `python3 -m invoice.mail out/<N> [--bereits <n>]` baut `mail.json`/`mail.html` (Text **ohne** Signatur), dann
     Gmail-Connector `create_draft` mit `to`/`cc`/`subject`, `body` = mail.json `text` (🪩 nach „Locker & Lauter.“ wieder
     einsetzen), `htmlBody` = mail.html, **`includeSignature: true`**, Anhang als Datei-Referenz
     `sha256:<sha256sum>:<absoluter Pfad>` (`filename` Rechnung-<Nr>.pdf, `mimeType` application/pdf); danach
     `python3 -m invoice.mail out/<N> --set-draft <id>`. Nur wenn der Connector nicht geht: `--draft` über die Brücke
     (ohne Signatur, Josh ergänzt sie) und das in der Zusammenfassung nennen. Empfänger: erste Adresse aus „Kontakt“ = An, alle weiteren = CC; Betreff `Rechnung <Nr>` /
     `Invoice <Nr>`; Text = Standardvorlage DE/EN mit Signatur; Anhang Kundenrechnung. Befunde aus der Ausgabe
     (kein Empfänger, kein Ansprechpartner) in die Zusammenfassung, Draft-ID mit in die Zeile.
     Vor jedem neuen Entwurf (auch bei Nacharbeit am selben Tag) erneut `in:sent subject:"<Nr>"` prüfen.
   - an Creatorin (nur `produktiv`) (Adresse: Josh fragen bzw. `creators.yaml` `email`, falls gepflegt; sonst ohne Empfänger),
     Betreff `Management-Fee-Rechnung <LL-Nr> zu <Kundenrechnungs-Nr>`, Anhang Fee-Rechnung.
   - Draft-IDs ins Register (`gmail_draft`).
9. Register (beide Modi): Drive-Link und Draft-ID nachtragen (`python3 -m invoice.register set <Nr> drive_kopie=… gmail_draft=…`),
   `git add register && git commit -m "register: <Nummern> (<Modus>)" && git push`.
   Push-Konflikt ⇒ `git pull --rebase`, Nummern erneut prüfen (keine Doppelvergabe), nochmal pushen.
   Danach `python3 -m invoice.register mirror` – spiegelt die CSV ins Google Sheet „Rechnungsregister L&L"
   (nur Anzeige für Josh/Laura; die CSV im Repo bleibt die Wahrheit, das Sheet wird bei jedem Lauf überschrieben).
10. Zusammenfassung **nur im Chat** (Regel 20, keine Mail), oben der Link zum Drive-Ordner des Tages
    (`https://drive.google.com/drive/folders/<folderId>` aus der Upload-Antwort) – je Event eine Zeile (Nummer, Kunde,
    Creator, Steuerfall, Netto/Brutto, Status, Drive-Link), danach alle Befunde im Klartext. Im Schattenmodus zusätzlich
    der Vergleich: `meta.sheet_gross` (Rechnungsbetrag laut Finanzsheet = das, was n8n gestellt hat) gegen
    `meta.gross`; weicht es ab, steht der Befund bereits in `findings`. Die n8n-PDF selbst ist per Connector nicht
    lesbar (kein Anhang-Download) – Josh vergleicht das Layout anhand der Freigabe-Mail von n8n.
    Ergebnis des Vertragsabgleichs je Event mit in die Zeile; jede Unstimmigkeit und jedes fehlende Dokument als
    eigener kurzer Befund und im Betreff als Rückfrage gezählt. Liegt so ein Fall vor, zusätzlich `PushNotification`
    mit einem Satz je Fall. Beim manuellen `rechnung erstellen` steht das Ergebnis im Chat vor der Freigabe.

**Wen fragen (Regel 18):** Jeder Stopp, jede Warnung und jede Rückfrage in Zusammenfassung und Chat bekommt den Zusatz
„Bei <Name> nach <was fehlt> fragen“ – Name aus `befund.json` → `meta.betreuung` bzw. `findings[].nachfragen_bei`
(Quelle `config/team.yaml`; Speaking/Events ⇒ Nicole). Ohne Zuordnung: „Zuständigkeit offen – wer betreut <Creator>?“.
Reine Finance-/Steuer-/Code-Fragen ohne Namen.

Niemals: Finanzsheet schreiben, Mails senden, Nummern raten, bei Stopp-Befund trotzdem rendern.

## Zahlungserinnerungen (Regel 15) – jeder Tageslauf, auch ohne Events, in beiden Modi

Nach den Rechnungen, vor der Zusammenfassung. `git pull` und `data/sheet.json` sind schon da.

1. `python3 -m invoice.erinnerung pruefen --sheet-json data/sheet.json` → `gruppen` (je An-Adresse eine Mail, mit
   fertigen Gmail-Suchen unter `gmail`), `uebersprungen`, `bereits_erinnert_offen`. Keine Gruppen ⇒ weiter bei 6.
2. Je Gruppe **erst prüfen, dann schreiben** (Gmail-Connector):
   a. `search_threads` mit `gmail.schon_erinnert` und zusätzlich ohne Schlagwörter nur nach den Nummern (`"<Nr>"`);
      `list_drafts` mit den Nummern (`view: DRAFT_VIEW_FULL`). Gibt es eine gesendete Erinnerung oder einen Entwurf
      zu einer Nummer (auch Sammelmail, auch anders betitelt, auch eine eigene Nachfrage zum Zahlungsstand nach
      Fälligkeit) ⇒ `log <Nr> --aktion manuell_erinnert --grund "<Betreff, Datum>"`, Nummer fällt aus der Gruppe.
   b. Rückmeldung suchen: `gmail.rueckmeldung` (ganze Domain seit Rechnungsversand) UND `gmail.rueckmeldung_nummer`,
      außerdem `from:<jede CC-Adresse>`. Suchtreffer sind nur Vorschauen der ältesten Nachrichten ⇒ jeden
      einschlägigen Thread mit `get_thread` (`PLAIN_TEXT`) ganz lesen, die **neuesten** Nachrichten zählen. Auch
      Threads zu anderen Rechnungen desselben Kunden lesen, wenn sie nach dem Rechnungsdatum weiterlaufen (dort stehen
      oft Zahllauf-/Kontoprobleme, die diese Rechnung betreffen). Dann nach Regel 15 einordnen:
      Verzögerung/Zahlung angekündigt ⇒ `log <Nr> --aktion zurueckgestellt --grund "<wer, wann, was>"
      [--wiedervorlage JJJJ-MM-TT]`; bezahlt gemeldet ⇒ `--aktion erledigt`; Einwand, falsches Konto, Korrektur,
      unklar ⇒ `--aktion rueckfrage`. Im Zweifel `rueckfrage` statt Entwurf.
      War die Nummer zurückgestellt und die Wiedervorlage ist abgelaufen (`nach_zurueckstellung` in der Prüfung),
      zählen nur Rückmeldungen NACH dem Protokolldatum neu; gibt es keine ⇒ Entwurf mit `--nachfrage`.
   c. Fallen Nummern aus einer Gruppe, `pruefen` erneut laufen lassen (das Protokoll wirkt sofort) und mit den
      neuen Gruppen weitermachen.
3. Entwurf: `python3 -m invoice.erinnerung text <gruppe> [--nachfrage]` → `out/erinnerungen/<gruppe>.json`
   (to, cc, subject, text, html). Ursprüngliche Rechnungsmail suchen (`gmail.rechnungsmail`, die Mail an den
   Kunden, nicht die n8n-Freigabekopie an weber-josh@web.de) und `create_draft` mit `to`, `cc`, `subject`, `body`
   = text, `htmlBody` = html, `includeSignature: true`, `replyToMessageId` = ID dieser Rechnungsmail (bei mehreren Rechnungen die erste;
   keine gefunden ⇒ ohne `replyToMessageId`). Kein Anhang. Text nur anpassen, wenn Regel 15 oder ein Sonderfall in
   `customers.yaml` es verlangt.
4. Sofort protokollieren: `python3 -m invoice.erinnerung log <Nr>[,<Nr>] --aktion entwurf_angelegt --draft-id <id>
   --grund "Entwurf im Thread <Betreff>"`. Ohne Protokollzeile gilt der Entwurf als nicht angelegt – deshalb direkt
   nach jedem `create_draft`, nicht gesammelt am Ende.
5. `git add register/zahlungserinnerungen.csv && git commit -m "erinnerungen: <Nummern> (<Aktionen>)" && git push`.
6. In Zusammenfassung und Chat einen Abschnitt **Zahlungserinnerungen**: je Rechnung eine Zeile – Nummer, Kunde,
   Betrag, fällig seit, Tage überfällig und was passiert ist (Entwurf angelegt an <Adresse> + Link / zurückgestellt
   bis <Datum>, weil … / Rückfrage: … / bereits erinnert am … / keine Adresse). Dazu `bereits_erinnert_offen` kurz
   als Liste, Einträge mit `hinweis` hervorheben. Neuer Entwurf oder neue Rückfrage ⇒ `PushNotification` mit einem
   Satz je Fall. Gibt es gar nichts Überfälliges: eine Zeile „Keine überfälligen Rechnungen ohne Erinnerung“.

## Posteingang finance@ (Regel 19) – jeder Tageslauf, nach den Zahlungserinnerungen

1. `python3 -m invoice.posteingang seit` → Zeitraum; `python3 -m invoice.posteingang bekannt` → schon eingeordnete Threads.
2. Gmail `search_threads` `in:inbox <seit> -category:promotions -category:social` (`THREAD_VIEW_SUMMARY`, ggf. mehrere
   Seiten). Threads überspringen, deren neueste Nachricht-ID schon bekannt ist oder deren letzte Nachricht von finance@ ist.
3. Jeden übrigen Thread mit `get_thread` (`PLAIN_TEXT`) ganz lesen und nach Regel 19 einordnen. Bei Antwortbedarf zuerst
   `list_drafts` mit `rfc822msgid:`/Betreff prüfen (liegt schon ein Entwurf? ⇒ `keine_antwort`, Grund „Entwurf vorhanden“).
   Fakten nachschlagen statt raten (Register, `data/sheet.json`, Drive-PDF, frühere Mails).
4. Entwurf nur bei klarer, belegbarer Antwort: `create_draft` mit `replyToMessageId` = neueste Nachricht, `to` = Absender
   (Adresse aus `get_thread`, nie aus Suchvorschau), CC wie im Thread, `includeSignature: true`, ggf. PDF-Anhang als
   Datei-Referenz. Danach sofort `posteingang log <thread> <msg> --aktion entwurf --draft-id <id> …`.
5. Alle anderen sofort protokollieren (`keine_antwort` / `rechnung` / `josh` mit `--grund`, bei Regel 18 `--frage-an`).
6. `git add register/posteingang.csv && git commit -m "posteingang: <n> eingeordnet" && git push`.
7. Im Chat Block **Posteingang**: Entwürfe (Betreff, an wen, Gmail-Link), „Braucht dich“ (je ein Satz: worum, was zu
   entscheiden, Antwortvorschlag, ggf. „Bei <Name> nachfragen“), „Keine Antwort nötig“ (Anzahl + Stichworte).
   Push bei Entwurf oder „braucht dich“.

## Monatsversand ans Steuerbüro (Regel 17) – geplante Aufgabe am 5. des Monats

1. `git pull`, Brücke konfigurieren (wie oben), `data/sheet.json` frisch holen. Monat = Vormonat (`JJJJ-MM`).
2. Gmail prüfen: `search_threads` `in:sent to:rzmd-iyyam-a@belege.simbadirekt.de subject:"Ausgangsrechnungen <Monat> <Jahr>"`
   und `list_drafts` mit demselben Betreff. Schon gesendet oder Entwurf vorhanden ⇒ keinen neuen, nur Hinweis.
3. `python3 -m invoice.steuerbuero liste <JJJJ-MM> --sheet-json data/sheet.json > out/steuerbuero/<JJJJ-MM>.json` lesen:
   `items` (mit PDF), `ohne_pdf` (mit `kandidaten`), `luecken`, `anderer_monat`, `datum_geschaetzt`, `befunde`.
   `mit_belegen` = Rechnungen, deren Fremdkosten-Belegbündel mitgeht (Regel 6a); `belege_fehlen` = Zusatzkosten im Sheet,
   aber kein Bündel ⇒ in Zusammenfassung und Push nennen („Bei <Name> nach den Belegen fragen“, Regel 18).
   Jedes Item hat `datei` = Anhangname nach Regel 13 (`Stornorechnung-<Nr>.pdf`, doppelte Nummer ⇒ `Rechnung-<Nr>-B.pdf`).
4. `python3 -m invoice.steuerbuero entwurf <JJJJ-MM> --sheet-json data/sheet.json` – legt über die Brücke (`draftDrive`)
   den Entwurf an Postfach A an und schreibt `register/steuerbuero.csv`; dann
   `git add register && git commit -m "steuerbuero: <JJJJ-MM>" && git push`. Brücke kennt `draftDrive`/`info` nicht
   (`unknown action`) ⇒ kein Entwurf; Liste + Hinweis „Apps Script neu bereitstellen (bridge/Code.gs)“ in die
   Zusammenfassung. Nie per Connector-Base64 Dutzende PDFs laden. Meldet `befunde` „Brücke hat die Anhangnamen nicht
   übernommen“, heißen die Anhänge noch wie in Drive ⇒ Josh vor dem Senden darauf hinweisen (doppelte Namen möglich).
5. `send_message` an finance@: Betreff `Steuerbüro <Monat Jahr>: <n> Rechnungen im Entwurf[, <k> offen]`; Inhalt: Entwurf
   (Link/ID, Teile), je Rechnung eine Zeile (Nr · Datum · Kunde · Herkunft), dann ohne PDF (mit Kandidaten),
   Lücken, geschätzte Daten, Dubletten. Bei offenen Punkten zusätzlich `PushNotification`.

## Chat-Befehle

- **`rechnung erinnerung [pruefen]`** – Schritte 1–6 sofort ausführen. **`rechnung erinnerung <Nr> freigeben`** –
  `log <Nr> --aktion freigegeben --grund "<Josh>"`: hebt `rueckfrage`/`erledigt` auf, nächster Lauf prüft wieder.
  **`rechnung erinnerung <Nr> zurückstellen <Datum> "<Grund>"`** – `--aktion zurueckgestellt --wiedervorlage`.
  **`rechnung erinnerung <Nr> nicht`** – `--aktion manuell_erinnert --grund "keine automatische Erinnerung (Josh)"`.

- **`rechnung erstellen <N>`** – manueller Lauf für Sheet-Nummer N ohne Kalender-Event (Nachberechnung,
  Teil-/Schlussrechnung). Ablauf wie oben ab Schritt 3; vor Schritt 5 dem Nutzer Befund + Leistungsbeschreibung
  zeigen und Freigabe abwarten, außer er hat „direkt" gesagt.
- **`rechnung storno <Nr> "<Grund>" [neu]`** – Original-JSON aus `out/`-Historie bzw. aus dem Register-Drive-Link
  rekonstruieren (PDF lesen, falls kein JSON vorliegt), `cli storno` mit nächster Nummer im selben Kreis, Register:
  Original → `storniert` + `referenz`, Storno-Zeile `typ=storno`. Bei `neu`: Ersatzrechnung (Regel 9) mit
  `replaces`, Verrechnungstext, neue Nummer; **Fee-Rechnung immer mitziehen, aber korrigieren statt stornieren** (gleiche LL-Nummer, Beträge/Verweis auf neue
  Kundenrechnung anpassen, neu rendern, PDF in Drive ersetzen, Register aktualisieren – Regel 9). PDFs ablegen,
  Entwürfe anlegen, zusammenfassen.
- **`rechnung korrigieren <Nr> "<was>"`** – Status `entwurf`: JSON ändern, neu rendern, PDF in Drive ersetzen
  (alte Datei `trash_file`), Register aktualisieren. Status `gesendet`: ⇒ Storno + Neu – gilt nur für
  Kundenrechnungen; LL-Fee-Rechnungen werden in jedem Status korrigiert (Regel 9).
- **`rechnung regel "<Text>"`** – an `rules/rechnungsregeln.md` unter „Änderungsprotokoll" mit Datum anhängen
  und, wenn es eine bestehende Regel ändert, den betreffenden Abschnitt anpassen. Commit `regel: <Kurzfassung>`.
  Betrifft die Regel eine Creatorin/einen Kunden ⇒ zusätzlich `creators.yaml` / `customers.yaml`.
- **`rechnung sonderfall <N> "<Text>"`** – Einzelfall-Anweisung für genau diese Sheet-Nummer (z. B. Netto-Belegliste,
  abweichende Sprache, Bestellnummer). In `cases/<N>.md` ablegen (Datum, Text) und beim Lauf für N berücksichtigen
  (`--expenses` aus der Belegliste bauen: `[{"title": "...", "net": 56.07, "gross": 66.72, "vorsteuerabzug": true, "pages": "S. 3"}]` – `vorsteuerabzug` je Beleg nach Regel 6: false ⇒ brutto weiterberechnet).
- **`rechnung status [<Nr>|offen|heute]`** – Registerauszug; `offen` = Status `entwurf`/`gesendet`.
- **`rechnung gesendet <Nr>`** – Status auf `gesendet` (Datum). **Kein** simbadirekt-Entwurf – das Steuerbüro bekommt
  die Rechnungen gesammelt am 5. des Folgemonats (Regel 17).
- **`rechnung steuerbüro [<JJJJ-MM>]`** – Monatssammlung (unten) sofort für den Monat (Standard: Vormonat).

## Vergleichsmodus (Schatten) – worauf achten

n8n läuft nur noch zum Abgleich (Josh nutzt die Claude-Rechnungen). Der Wert des Schattenlaufs ist die Abweichungsliste: andere Summe, anderer Steuerfall,
fehlende/zusätzliche Hinweistexte, andere Sprache, unlesbare Leistungsbeschreibung. Jede Abweichung, die eine
fehlende Regel zeigt, als Vorschlag formulieren („Regel ergänzen: …"), nicht still beheben.
