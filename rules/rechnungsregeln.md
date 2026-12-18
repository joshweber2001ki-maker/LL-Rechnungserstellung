# Rechnungsregeln Locker & Lauter

Diese Datei ist die fachliche Wahrheit für die Rechnungserstellung. Claude liest sie bei jedem Lauf
komplett und wendet sie an. Neue Regeln werden unten unter „Änderungsprotokoll" mit Datum ergänzt
(Befehl `rechnung regel "..."`). Bei Widerspruch gilt die jüngere Regel.

Stand: 2026-12-01 · Quelle: bisherige Rechnungen 2026, n8n-Workflow, Absprachen mit Josh/Steuerberatung.

---

## 1. Grundprinzip

- Jeder Vorgang (= eine Zeile im Finanzsheet, Tab „Finance | Kampagnen", identifiziert über die Spalte
  **Nummer**) erzeugt **zwei Dokumente**:
  1. **Kundenrechnung** im Nummernkreis der Creatorin (`DR-2026-NNN`), Empfänger = Kunde.
     Ausgestellt „im Namen von und auf Rechnung für" die Creatorin über L&L.
  2. **Management-Fee-Rechnung** `LL-2026-NNN`, Empfänger = Creatorin (bzw. deren UG).
     Geht **nie** an den Kunden. Wird mit der Kundenzahlung verrechnet, keine separate Zahlung.
- Das Finanzsheet wird **nur gelesen**, nie beschrieben.
- Nummern werden ausschließlich über das Rechnungsregister vergeben (siehe Abschnitt 8).

## 2. Datenquellen und Spalten (Tab „Finance | Kampagnen")

| Feld | Spalte | Verwendung |
|---|---|---|
| Nummer | A | Schlüssel, steht in der Kalender-Event-Beschreibung |
| Kunde | D | Kundenname, Kampagnenzeile |
| Creator:in | E | Schlüssel in `creators.yaml` und Tab „Creator-Adressen" |
| Monat | G | Leistungszeitraum (`<Monat> <Jahr>`); Jahr = Jahr des Abschnitts im Sheet |
| Go Live | H | Go-Live-Datum/-Daten in der Leistungsbeschreibung |
| Leistungen | I | Grundlage der Leistungsbeschreibung |
| Vergütung Gesamt | J | Netto-Gesamthonorar (Creator + Fee) |
| Vergütung Creator | K | Netto-Honorar Creatorin = Position 1 |
| Zusatzkosten | L | Fremdkosten/Auslagen **netto** (Sheet-Wert ist oft brutto – siehe Regel 6!) |
| MwSt 19% (Spalte O, 15. Spalte) | O | 0,00 € ⇒ keine deutsche USt auf der Rechnung. **Nur Indiz**, Steuerfall wird aus dem Land bestimmt (Regel 4) |
| Vergütung L&L | Q | Management Fee netto = Position 2 |
| Rechnungsempfänger | AB | Adressblock, zeilenweise (Regel 3) |
| Ansprechpartner / Kontakt | AC / AD | Mail-Entwurf an den Kunden |
| Sprache | AE | `Deutsch` / `Englisch` ⇒ Vorlage DE/EN |
| Zahlungsfrist | AF | „14 Tage" ⇒ Fälligkeit = Rechnungsdatum + 14 |
| Rechnung Creator:in / Rechnung L&L | AH / AI | bereits vergebene Nummern (Dublettencheck, Zählerabgleich) |

Tab „Finance I Creator-Adressen": Adresse (zeilenweise) = Kopfblock „Leistendes Unternehmen“; **Beschreibung
(DE)/(EN)** = Quelle für Steuernummer und USt-IdNr. (werden herausgelesen, der Text selbst steht seit Regel 16 nicht
mehr auf der Rechnung); Creator Handle (für die Leistungsbeschreibung).

## 3. Adressblock des Kunden

- Zeilen des Sheet-Felds „Rechnungsempfänger" werden 1:1 übernommen (Name, Straße, PLZ Ort, Land).
- Zeilen mit Kennungen werden erkannt und separat gesetzt:
  - **Steuer-ID**: `USt-ID`, `USt-IdNr`, `VAT`, `VAT ID`, `VAT-ID`, `VAT Number`, `UID` ⇒ Zeile `VAT: …` / `USt-IdNr.: …`
  - **Referenzen**: `Bestellnummer`, `PO`, `PO number`, `ANID`, `WBS-Code`, `Registration number`, `KVK`, `#OP-…`,
    `Company number`, `Vorgangsnummer`, `Auftragsnummer`, `Referenz`, `Kundennummer`, `Lieferantennummer`, `CVR`, `CIF` …
    ⇒ eigene Zeilen unter der Adresse (werden auf der Rechnung angezeigt, Kunde braucht sie zur Zuordnung).
  - **Grundsatz (16.11.2026):** Jede nachvollziehbare Nummer, die im Sheet beim Rechnungsempfänger steht, kommt mit
    auf die Rechnung – auch mit unbekannter Bezeichnung (`<Bezeichnung>: <Nummer>` oder `#<Kennung>`). Solche Zeilen
    zählen nie als Adress- oder Landzeile.
  - **Nummern ohne Bezeichnung am Ende (27.11.2026):** Unbezeichnete Zeilen mit Ziffern am Ende des Felds (z. B.
    `CHE-106.838.812`, `ATU12345678`, `FN525900h`) sind fast immer Steuer-, Register- oder Vorgangsnummern – nie
    Adress- oder Landzeile. Schweizer UID (`CHE-…`, ggf. mit MWST/TVA/IVA) und EU-USt-IdNr. (Länderkürzel + Ziffern)
    ⇒ Steuer-ID; alles andere ⇒ Referenzzeile ohne Bezeichnung. Die Landzeile davor wird normal erkannt. Je Fall ein
    Hinweis (`info`) in der Zusammenfassung. PLZ-Ort-Zeilen („3013 Bern“) und Straßen zählen nicht dazu.
  - **Britische Postleitzahlen (01.12.2026):** Zeilen im Format einer UK-Postleitzahl (`SE1 9GL`, `EC1A 1BB`, `M1 1AE`)
    sind PLZ-/Adresszeilen, nie Referenz- oder Steuernummer. Anlass: Sheet 342 Rituals/Goat Solutions Ltd.
- **Land fehlt (01.12.2026):** Ist das Land aus dem Feld **eindeutig** erkennbar, wird die Landzeile ergänzt und nicht
  gestoppt (Hinweis `info` „Land ergänzt … – bitte im Sheet nachtragen“). Eindeutig heißt: ein Landname irgendwo im Feld
  (auch „London, UK“), eine britische PLZ, eine PLZ mit Länderkennung (`CH-6331`, `A-5020`), eine niederländische PLZ
  (`1012 AB`), oder eine 4-/5-stellige PLZ zusammen mit einer passenden USt-ID (`1010 Wien` + `ATU…`). 5-stellige PLZ
  ohne ausländische USt-ID ⇒ Deutschland (wie bisher, ohne Hinweis). Sonst `customers.yaml`.
  **Nur wenn unklar oder widersprüchlich** (z. B. nur USt-ID ohne PLZ, britische PLZ + deutsche USt-ID) ⇒ Stopp.
- Steht im Feld `pending` ⇒ **keine Rechnung**, Rückfrage.

## 4. Steuerfall (entscheidet Summenblock + Hinweistexte)

Bestimmung: Land des Kunden (Adresse/`customers.yaml`) × Sitzland der Creatorin (`creators.yaml`).

| Fall | Bedingung | Summenblock | Hinweistexte |
|---|---|---|---|
| **DE** | Kunde DE, Creatorin DE | Netto · zzgl. MwSt. 19 % · Brutto | Creator-Hinweis (DE) + KSK-Hinweis „vom Verwerter … direkt abzuführen" |
| **EU** | Kunde EU (nicht DE), Creatorin DE | net amount · KSK (4,9 %) · total amount | Creator-Hinweis (EN) + „Reverse Charge Procedure applies. The customer is required to account for the VAT." · USt-ID des Kunden im Adressblock **Pflicht** |
| **DRITTLAND** | Kunde CH/GB/US/…, Creatorin DE | wie EU | wie EU, zusätzlich „Not subject to German VAT – the place of supply is <Land> (Sec. 3a (2) German VAT Act)." |
| **CREATOR-AT** | Creatorin AT (Selina) | NETTOSUMME · UMSATZSTEUER (0 %)* · RECHNUNGSBETRAG | österreichischer Text: „Die Leistung ist in Österreich nicht steuerbar; Leistungsort ist <Land> (§ 3a Abs. 6 UStG AT). Die Steuerschuld geht auf den Leistungsempfänger über …" + englische Kurzfassung. **Keine KSK.** Fee ist in Position 1 enthalten („inkl. Management Fee"), keine eigene Fee-Position |
| **UG/GmbH** | Creatorin arbeitet über eine Gesellschaft (Julie Lepique, Sophia Tran) | wie DE/EU je nach Kunde, zusätzlich Position „Kostenumlage Künstlersozialabgabe“ | siehe Regel 16 Punkt 1; **kein** „vom Verwerter abzuführen“-Hinweis |

Konsistenzprüfung (Vorprüfung): Sheet-Spalte „MwSt 19%" = 0 muss zum Fall EU/DRITTLAND/CREATOR-AT passen,
> 0 zum Fall DE. Passt es nicht ⇒ **keine Rechnung, Rückfrage** mit beiden Befunden.

Sprache: Fall DE/CREATOR-AT ⇒ Deutsch, EU/DRITTLAND ⇒ Englisch, es sei denn Sheet-Spalte „Sprache"
sagt explizit etwas anderes (dann Sheet).

## 4a. Sonderfall: MwSt und KSK im Sheet leer/0 (Regel vom 16.11.2026)

- Sind im Finanzsheet für die Zeile **sowohl** die MwSt-Spalten (`MwSt 19%` nach Belege, `Mwst Gesamt`) **als auch** die
  KSK-Spalten (`KSK-Einnahme`, `KSK-Abgabe`) leer, `-` oder 0,00 €, wird **weder MwSt noch KSK** berechnet – auch keine
  KSK-Umlage für ausländische Kunden (Regel 5) und kein KSK-Durchreichen auf der Fee-Rechnung (Regel 10).
- Das ist ein seltener, bewusster Sonderfall (derzeit nur Chat GPT / Benchmark Media). Josh wird bei jedem Auftreten
  informiert (Befund in Zusammenfassung/Chat), die Rechnung wird trotzdem erzeugt.
- Kunde in Deutschland mit diesem Muster ⇒ kein Entwurf, Rückfrage (Rechnung ohne MwSt nur nach Rücksprache).

## 5. KSK-Umlage (Regel vom 26.10.2026)

- **Ausländischer Kunde** (EU + Drittland, Creatorin DE), außer Sonderfall Regel 4a: KSK 4,9 % wird auf der Kundenrechnung als eigene
  Zeile im Summenblock berechnet. Bemessung = Creator-Honorar + Management Fee (**nicht** auf Auslagen).
- **Deutscher Kunde**: keine Umlage, nur der Hinweistext.
- Creatorin AT: keine KSK.
- Rechnung im Namen einer UG/GmbH (`entity: ug|gmbh`): abweichend Regel 16 Punkt 1 – Kostenumlage als eigene
  Position für **alle** Kunden (auch deutsche), Teil des Entgelts, mit USt.
- Ob auf den KSK-Anteil USt anfällt, prüft die Steuerberatung (offen seit 21.10.2026). Bis zur Antwort:
  KSK ohne USt, wie bisher.

## 6. Fremdkosten / Auslagen

- **Netto oder brutto je Beleg (02.12.2026):** Für jeden Beleg wird geprüft, ob sich die Creatorin die enthaltene
  Vorsteuer vom Finanzamt zurückholen kann. Ja ⇒ **Nettobetrag** weiterberechnen, nein ⇒ **Bruttobetrag**. Belege ohne
  USt in voller Höhe. Faustregel: USt des eigenen Sitzlands ist bei umsatzsteuerpflichtigen Creator:innen abziehbar
  (DE-Creatorin + deutsche USt, AT-Creatorin + österreichische USt); ausländische USt (z. B. deutsche Bahn-USt bei
  Selina/AT) nur über das Vorsteuervergütungsverfahren (Mindestbetrag 50 € je Jahr) ⇒ im Regelfall brutto.
  Kleinunternehmer:innen ohne Vorsteuerabzug ⇒ alles brutto. In der Belegliste (`--expenses`) je Beleg
  `"vorsteuerabzug": true|false`; Anlage zeigt dann Spalte „Berechnet“. Gilt für alle Steuerfälle inkl. CREATOR-AT.
  Unklarer Fall ⇒ Rückfrage. (Früher: „immer netto“.) Der Sheet-Wert
  „Zusatzkosten" ist nicht verlässlich (teils brutto, teils Belegsumme) ⇒ **jede Rechnung mit
  Zusatzkosten > 0 wird nur als Entwurf mit Rückfrage erstellt**, bis Josh die Netto-Belegliste bestätigt
  (per Chat: `rechnung sonderfall <Nr> "..."`).
- Darstellung auf der Rechnung:
  - Fall DE: Block „Weiterberechnete Auslagen (netto, Belege im Anhang)" mit **einer Unterzeile je Beleg**
    (Bezeichnung, Belegnummer, Datum), 19 % USt auf alles.
  - Fall EU/DRITTLAND (Variante DR-2026-033, bestätigt 02.11.2026): Belege als Netto-Positionen,
    Summenblock: subtotal (Honorar + Fee) · KSK (4,9 % of subtotal) · travel expenses (net) · net amount ·
    VAT (reverse charge) 0,00 · total amount. Zusatztext: „Travel expenses are charged at net cost as part
    of the consideration for the service; receipts attached. Reverse Charge Procedure applies to the full amount."
  - Belege ohne USt (Kilometerpauschale, § 19 UStG) in voller Höhe.
  - **Ab 4 Belegen**: zusätzliche Anlage-Seite „Aufstellung der weiterberechneten Auslagen" (Tabelle
    Nr · Beleg · Anhang-Seite · Brutto · Netto, Summenzeile) wie KML-2026-015. Die einzelnen Belege stehen dann
    **nur in der Anlage**; auf der Rechnung selbst steht eine Sammelposition „Weiterberechnete Auslagen (netto)“ mit
    Unterzeile „<n> Belege · Aufstellung siehe Anlage, Belege im Anhang“ und der Netto-Summe (gilt für alle
    Steuerfälle; Regel vom 16.11.2026). Unter 4 Belegen weiter eine Unterzeile je Beleg auf der Rechnung.
- Belege werden als Anhang hinter die Rechnung gehängt (PDF-Merge), wenn sie im Kampagnenordner liegen.
- Kooperationsverträge mit Fremdkostenbudget (TK Mental Matters/Kira: 12.905 € netto): Anlage zusätzlich mit
  Budgetabgleich (Budget · bereits abgerechnet · verbleibend · mit dieser Rechnung berechnet). Alles über
  dem Budget zahlt die Creatorin – L&L stellt ihr den Eigenanteil mit einer LL-Rechnung in Rechnung.

## 6a. Ablage der Fremdkostenbelege (Regel vom 17.12.2026)

- Alle Belege, die an eine Kundenrechnung angehängt werden, kommen zusätzlich als **ein Belegbündel je Rechnung**
  (`Rechnung-<Nr>_Belege.pdf`) nach Drive `Locker & Lauter Finanzen/Fremdkostenbelege/<Jahr>/<Monat>` (Monat des
  Rechnungsdatums) – in beiden Betriebsmodi. Der Link steht im Register in der Spalte `drive_belege`.
- Werkzeug: `python3 -m invoice.belege` (anhaengen / ablegen / herausloesen). Wird eine Rechnung korrigiert, wird das
  Bündel mit ersetzt (gleicher Dateiname).
- Das Bündel geht im Monatsversand zusammen mit den Rechnungen ans Steuerbüro (Regel 17). Anlass: Bitte von Frau Bersch.

## 7. Leistungsbeschreibung (neues Format, bestätigt 02.11.2026)

Ziel: lesbar statt Textklumpen. Nur aus Sheet-Daten (Leistungen, Go Live, Kunde, Handles).

```
<Leistung – fett>                                     1   <Preis>   <Summe>
  Kampagne: <Kunde> · Go Live: <Datum/Daten>
  <Handles der Creatorin>
  <ggf. weitere Zeile: Teilrechnung/Abschlag/Nachberechnung>

Management Fee                                        1   <Fee>     <Fee>
```

Ab 10.000 € Netto-Gesamthonorar entfällt die Zeile „Management Fee“ (Regel 16 Punkt 2).

Regeln:
- „Leistungen" wird in einzelne Deliverables zerlegt (Trenner `;`, Zeilenumbruch, „1 x / 1 ×"). Mehrere
  Deliverables ⇒ Leistungszeile = kurze Zusammenfassung („4 × LinkedIn-Beiträge als Co-Author"), die
  einzelnen Deliverables als Unterzeilen mit `·`. Beträge stehen nur auf der Leistungszeile (ein Preis,
  wie im Sheet), **keine** erfundene Aufteilung je Deliverable.
- Teilrechnungs-Hinweise aus „Leistungen" („1. Teilrechnung", „2. Partial Invoice") werden zur Unterzeile
  „1. Teilrechnung" / „1st partial invoice" und zählen nicht als Deliverable.
- „Go Live:"-Präfix aus dem Sheet entfernen, Datumsangaben normalisieren (`30.10. & 02.11.2026` bleibt).
  Steht nur ein Monat („September") ⇒ `Go Live: September 2026`.
- Handles aus Tab Creator-Adressen, in einer Zeile. **Nur die Handles der Kampagnen-Plattform**, wenn das aus
  „Leistungen“ vollkommen eindeutig ist (mindestens eine Plattform erkannt und für jede erkannte Plattform ein Handle
  vorhanden; z. B. LinkedIn-Beiträge ⇒ nur LinkedIn, Reel/Story ⇒ nur Instagram). Sonst wie bisher **alle** Handles.
  Gleiche Logik wie im Mail-Text (Regel 13a). `customers.yaml` `handles: alle` schaltet die Auswahl für einen Kunden ab;
  `handles_hinweis: true` (derzeit Scalable Capital) ⇒ verwendetes Handle als Hinweis in Zusammenfassung/Chat.
- Markdown-Sternchen (`*Scalable Capital*`) entfernen.
- Englische Vorlage: `Campaign:` / `Go live:` / `Management fee`.
- Fee-Rechnung: Position „Management Fee" mit Unterzeilen `für Kunde: <Kunde>` ·
  `Leistungszeitraum: <Monat Jahr>` · `Rechnung: <Kundenrechnungsnummer>` (unverändert zum bisherigen Format).

## 7a. Abgleich mit Vertrag/Angebot (Regel vom 04.11.2026)

Jede Leistungsbeschreibung wird vor dem Rendern einmal mit dem Vertrag oder Angebot des Vorgangs abgeglichen,
in beiden Betriebsmodi.

- **Suche:** Ordner `01_Vertrag` im Kampagnenordner (Match über Creator + Kunde + Monat wie in Regel 13), danach
  der übrige Kampagnenordner, zuletzt Drive-weit nach Dateien mit Kunde und Creatorin im Titel (Angebote liegen
  teils außerhalb, z. B. in `00_KONZEPTE`). Mehrere Fassungen: unterschriebene vor der neuesten.
- **Abgleich:** Kunde/Kampagne, Art und Anzahl der Deliverables, Plattform, Go Live. Bei Teilrechnungen zählt, ob
  der berechnete Teil vom Vertrag gedeckt ist; dass nicht alles auf einmal berechnet wird, ist keine Abweichung.
- **Rechnungsvorgaben (27.11.2026):** Zusätzlich wird geprüft, was der Vertrag (inkl. AGB, „Sonstiges“,
  „Rechnungsstellung“, Fußzeile) für die Rechnung selbst verlangt, und mit dem Entwurf verglichen:
  **Zahlungsziel** (Tage/Fälligkeit), **Rechnungsempfänger und -adresse**, **Vergütung** (Betrag, netto/brutto,
  inkl. Agenturprovision), **Leistungsbezeichnung** (z. B. „Testimonial-Tätigkeit“), **Leistungszeitraum**,
  **Pflichtangaben/Referenzen** (Job-/Bestell-/PO-Nummer, Kostenstelle, Ansprechpartner), **Rechnungsversand**
  (Adresse/Portal), **Teilzahlungen/Abrechnungszeitpunkt** und **Steuer/KSK**-Vorgaben. Jede Abweichung ist ein
  Befund mit Fundstelle (Vertragsabschnitt) und beiden Werten, z. B. „Zahlungsziel: Rechnung 30 Tage, Vertrag 60
  Tage (BV ‚Sonstiges‘)“. Anlass: DR-2026-038 Intermate – Vertrag 60 Tage, Rechnung 30 Tage; Kunde musste nachfragen.
- **Stopp bei fehlender Pflichtreferenz (01.12.2026):** Verlangt der Vertrag für die Rechnung eine Referenz – PO-/
  Purchase-Order-, Bestell-, Vorgangs-, Job- oder Auftragsnummer, Kostenstelle – oder macht die Bearbeitung der Rechnung
  davon abhängig, und steht diese Nummer nicht im Sheet beim Rechnungsempfänger ⇒ **Stopp**: kein Rendern, keine
  Reservierung (Laufvormerkung mit `python3 -m invoice.cli freigeben --nummer <N>` zurücknehmen), kein Mail-Entwurf;
  Befund + Push an Josh. Deshalb wird der Vertrag **vor** der Reservierung gelesen. Kein Stopp, wenn der Vertrag die
  Referenz ausdrücklich nicht verlangt („PO/Bestellnummer entfällt“) oder nur „sofern mitgeteilt“ und keine mitgeteilt
  wurde. Anlass: Sheet 342 Rituals/Goat – Rechnung wird ohne Purchase Order nicht bearbeitet.
- **Sonst nur Hinweis, kein Stopp:** Der Entwurf wird trotzdem erzeugt. Die Leistungsbeschreibung kommt weiter aus den
  Sheet-Daten (Regel 7) und wird nicht automatisch an den Vertrag angepasst; ebenso werden Zahlungsziel, Adresse usw.
  nicht automatisch geändert – Josh entscheidet (Korrektur per `rechnung korrigieren`). Jede Abweichung bei den
  Rechnungsvorgaben zählt in der Chat-Zusammenfassung als Rückfrage und löst eine Push-Nachricht aus.
- **Kurze Info an Josh** in genau diesen Fällen, jeweils mit Sheet-Nummer und Dateilink, falls vorhanden:
  1. Unstimmigkeit: was steht im Sheet, was im Dokument
  2. Kein Vertrag und kein Angebot gefunden
  3. Mehr als ein passender Kampagnenordner, kein eindeutiger Treffer
  4. Dokument nicht lesbar (z. B. Scan) oder nur als unterschriebener Entwurf/ohne Unterschrift vorhanden
- Stimmt alles überein, genügt in der Zusammenfassung „Vertragsabgleich ok“ mit Dokumentname.

## 8. Rechnungsnummern und Register

- Register = Google Sheet „Rechnungsregister L&L" (Ordner „Locker & Lauter Finanzen"). Eine Zeile je Dokument.
- Nächste Nummer je Kreis und Jahr = max(Register, Finanzsheet-Spalten AH/AI) + 1. Weichen Register und
  Finanzsheet voneinander ab ⇒ **Stopp und Rückfrage**.
- Eine Nummer wird beim Anlegen des Entwurfs sofort reserviert (Status `entwurf`, `python3 -m invoice.register
  reserve out/<N>`), committet und gepusht – **in beiden Betriebsmodi**. Damit sieht jede spätere Session (Routine,
  manuelles `rechnung erstellen`, Folgetag) die Nummer, auch wenn sie noch nicht im Finanzsheet steht.
  Fortlaufende Nummern hängen also nicht davon ab, wann Josh die Rechnung im Finanzsheet einträgt.
- Hat das Register für eine Sheet-Nummer schon eine aktive Reservierung, bekommt ein erneuter Lauf dieselbe Nummer
  (keine Doppelvergabe). Nennt das Finanzsheet für die Zeile eine andere Nummer als das Register, oder ist die
  Sheet-Nummer im Register einem anderen Vorgang zugeordnet ⇒ **Stopp und Rückfrage**.
- Eine Nummer wird erst beim Anlegen des Entwurfs reserviert, nicht schon bei einem Stopp-Befund. **Bei einem Stopp wird
  auch keine Nummer vorgemerkt** (01.12.2026): `build` nimmt die Laufvormerkung in `out/_vergeben.json` zurück, damit
  folgende Events am selben Tag keine Lücke bekommen. Wird der Entwurf verworfen,
  bleibt die Zeile mit Status `verworfen` + Grund (Lücke erklärbar). Nächster Entwurf nimmt die nächste freie
  Nummer – eine verworfene Nummer wird **nicht** wiederverwendet.
- Ausnahme (17.11.2026): Verworfene Nummern, die **nie verschickt** wurden (weder an Kunde noch Creator:in), gibt Josh
  ausdrücklich frei ⇒ Registerzeile wird entfernt und die Nummer neu vergeben (keine Lücke). Nur auf Joshs Anweisung.
- Ab Status `gesendet` ist die Rechnung unveränderlich: Änderung nur per Storno + Neuausstellung (Regel 9). Gilt nur für
  Kundenrechnungen; LL-Fee-Rechnungen werden immer korrigiert (Regel 9).
- Idempotenz: Kalender-Event-ID und Sheet-Nummer werden im Register gespeichert. Gibt es für die
  Sheet-Nummer bereits eine Kundenrechnung mit Status ≠ `verworfen`/`storniert` ⇒ keine neue, nur Hinweis.
- Marina Ziblis: max. eine Rechnung à 5.000 € netto pro Tag ⇒ weitere auf Folgetage verteilen (Rechnungsdatum).

## 9. Storno und Korrektur

- Stornorechnung = eigene Nummer im selben Kreis, Titel „STORNORECHNUNG", Kopfzeile „Storno zu Rechnung
  <Nr> vom <Datum>", alle Beträge negativ, gleiche Positionen und gleicher Steuerfall wie das Original,
  Text: „Diese Stornorechnung hebt die Rechnung <Nr> vom <Datum> vollständig auf. Grund der Stornierung: …".
  Wird eine Ersatzrechnung gestellt: Verweis darauf im Stornotext.
- Ersatzrechnung = neue Nummer, Kopfzeile „Ersetzt Rechnung: <alt>" / „Replaces invoice: <alt>", bei bereits
  geleisteter Zahlung Verrechnungstext: „Your payment of X has been offset against the total amount of this
  invoice (Y). No payment required – the difference of Z will be refunded to you." (bzw. Restbetrag fällig).
- Fee-Rechnung folgt immer der Kundenrechnung, wird aber **nie storniert, sondern korrigiert** (Regel vom 16.11.2026):
  Wird die Kundenrechnung storniert/ersetzt, bekommt die bestehende LL-Rechnung dieselbe Nummer, angepasste
  Beträge/Positionen und den Verweis auf die neue Kundenrechnungsnummer; PDF wird ersetzt (alte Datei in den
  Papierkorb), Registerzeile aktualisiert. Grund: Fee-Rechnungen werden den Creator:innen erst deutlich später
  zugänglich gemacht. (Früher Storno + Neu, z. B. LL-103 → LL-150/151.)
- Register: Original bekommt Status `storniert` + Referenz auf Storno; Storno und Ersatz referenzieren das Original.

## 10. Fee-Rechnung (LL-)

- Empfänger: Creatorin (Adresse aus Tab Creator-Adressen) bzw. ihre UG. Immer Deutsch.
- Betrag: Spalte „Vergütung L&L" netto.
- Steuer (Regel vom 18.12.2026, Josh): USt auf der Fee-Rechnung nur, wenn auch die Kundenrechnung USt ausweist.
  - Kunde DE ⇒ 19 % USt (wie bisher).
  - Kunde im EU-Ausland (Kundenrechnung Reverse Charge, ohne USt) ⇒ **ohne USt**; die KSK-Position der Kundenrechnung
    wird als eigene Position durchgereicht (wie Drittland, aber ohne Hinweis auf § 4 Nr. 5 UStG). Gilt auch für
    Creator:innen mit UG/GmbH (`entity: ug|gmbh`) – dort ohne KSK-Position (Kostenumlage ist Erlös der Gesellschaft).
  - (Vom 17.11. bis 17.12.2026 wurden EU-Fälle mit 19 % USt auf Fee + KSK abgerechnet – korrigiert: LL-2026-185, 186,
    190, 191, 173.)
  Kunde im Drittland (CH, GB, US …) ⇒ steuerfrei „gemäß § 4 Nr. 5 Buchst. c UStG" (Vermittlungsleistung zu
  einem im Drittland ausgeführten Umsatz) und KSK-Anteil der Kundenrechnung als eigene Position durchreichen
  (Beispiel LL-2026-151). Creatorin AT ⇒ ohne USt, Reverse Charge.
- Rechnung im Namen einer UG/GmbH: kein KSK-Durchreichen auf der Fee-Rechnung (die Kostenumlage ist Erlös der
  Gesellschaft, L&L schuldet dafür keine KSA – Regel 16).
- Zahlungshinweis: „Der Rechnungsbetrag wird mit eingehenden Kundenzahlungen verrechnet. Eine gesonderte
  Zahlung ist nicht erforderlich."
- USD-Deals (Whalar): Fee-Rechnung ebenfalls in USD, Verrechnung in EUR zum Kurs am Zahlungseingang (Hinweistext).

## 11. Daten, Fälligkeit, Zeitraum

- Rechnungsdatum = Tag der Erstellung (Lauf). Für Marina ggf. verschoben (Regel 8).
- Fälligkeit = Rechnungsdatum + Zahlungsfrist aus Sheet (Zahl in „Zahlungsfrist"), Default 14 Tage.
- Leistungszeitraum = „<Monat> <Jahr>" aus Spalte Monat; Zeitraum über mehrere Monate nur, wenn „Leistungen"
  oder Go Live das hergeben (dann „Juli – August 2026").

## 12. Vorprüfung – wann KEINE Rechnung erzeugt wird (Rückfrage statt Best Guess)

1. Pflichtfeld leer oder `pending`: Kunde, Creator:in, Vergütung Creator, Vergütung L&L, Rechnungsempfänger.
2. Creatorin unbekannt (nicht in `creators.yaml` oder nicht im Adress-Tab).
3. Vergütung Gesamt ≠ Creator + L&L (Rundungstoleranz 0,02 €).
4. Fee-Prozent nicht in `fee_default` der Creatorin.
5. Steuerfall-Konflikt (Regel 4) oder Auslandskunde (EU **und** Drittland) ohne USt-ID/VAT ID/UID – ohne ID wird keine
   ausländische Rechnung gestellt, der Vorgang wird verschoben, bis die ID vorliegt (Regel vom 25.11.2026).
6. Zusatzkosten > 0 (Regel 6) – Entwurf ja, aber mit Rückfrage zur Belegliste.
7. Sheet-Nummer bereits fakturiert (Spalte AH/AI gefüllt oder Register) – Hinweis, keine Dublette.
8. Creatorin mit markierter Sonderregel (`SONDERREGEL` in `creators.yaml`) – manuelle Freigabe. UG/GmbH allein ist
   seit Regel 16 kein Stopp mehr. Stopp aber, wenn `entity: ug|gmbh` und die Adresse im Tab Creator-Adressen nicht auf
   die Gesellschaft lautet, oder wenn die USt-IdNr. im deutschen und englischen Text voneinander abweicht.
9. Währung ≠ EUR.
10. Mehr als ein Kalender-Event am Tag mit derselben Sheet-Nummer.
11. Vertrag verlangt eine Pflichtreferenz (PO-, Bestell-, Vorgangsnummer …), die im Sheet fehlt (Regel 7a).

## 13. Ablage und Versand

- PDFs: Drive `Locker & Lauter Finanzen/Rechnungskopien/<Jahr>/<Monat>` (Monat deutsch ausgeschrieben,
  fehlende Ordner werden angelegt) **und** im Kampagnenordner der Creatorin
  `<CREATOR> (L&L)/02_Partners/01_Bezahlte Partnerschaften/<Jahr>/<NN_Kunde_MM/JJJJ>/06_Rechnung(en)`
  (Match über Creator + Kunde + Monat; 0 oder >1 Treffer ⇒ nur Rechnungskopien + Hinweis).
- **Kampagnenordner in beiden Modi (18.12.2026, Josh):** Kunden- und Fee-Rechnung kommen immer zusätzlich in den
  Rechnungsordner des Kampagnenordners (Unterordner mit „Rechnung“ im Namen, z. B. `06_Rechnung`, `04_Rechnung`). Es
  wird nichts neu angelegt; gibt es keinen eindeutigen Kampagnen- oder Rechnungsordner, bleibt es beim Sammelordner und
  im Chat steht „kein Kampagnenordner“. Bei Korrekturen wird die Datei in beiden Ordnern ersetzt.
- **Sammelordner `_Rechnungsbot/<JJJJ-MM-TT>`** (bis 17.12.2026 „_parallelbetrieb“): enthält alle an einem Tag erstellten
  Rechnungen und ist die Quelle für den Monatsupload bei Simba Direkt (Regel 17) sowie die Ablage, wenn kein
  Kampagnenordner existiert.
- Dateinamen: `Rechnung-<Nr>.pdf`, `Stornorechnung-<Nr>.pdf`, `Rechnung-<Nr>_Belege.pdf` (Belegbündel).
  **Doppelt vergebene Nummer (07.12.2026):** Nie zwei Dateien mit gleichem Namen – die zuerst ausgestellte Rechnung
  behält `Rechnung-<Nr>.pdf`, jede weitere bekommt `-B`, `-C` … (`Rechnung-<Nr>-B.pdf`, Storno analog
  `Stornorechnung-<Nr>-B.pdf`). Gilt für Drive-Ablage und Anhänge (Steuerbüro, Regel 17).
- Gmail-Entwürfe (finance@): (a) an den Kunden mit Kundenrechnung, immer (Regel 13a); (b) an die Creatorin mit
  Fee-Rechnung nur im Modus `produktiv`. Nichts wird automatisch gesendet.
- Ans Steuerbüro (simbadirekt) gehen Rechnungen **nicht einzeln** nach Versand, sondern gesammelt einmal im Monat
  (Regel 17).

## 13a. Mail-Entwurf zur Kundenrechnung (Regel vom 10.11.2026)

- Zu **jeder** erzeugten Kundenrechnung wird ein Gmail-Entwurf in finance@ angelegt – in **beiden** Betriebsmodi,
  im Schattenmodus ohne Zusatz im Betreff (Josh entscheidet beim Senden). Keine Fee-Mail im Schattenmodus.
- Werkzeug: `python3 -m invoice.mail out/<N> --draft` (Anhang `Rechnung-<Nr>.pdf`; ein zweiter Aufruf legt keinen
  zweiten Entwurf an).
- **Empfänger** aus Sheet-Spalte „Kontakt“: die **erste** Adresse = An, **alle weiteren** = CC (egal ob im Sheet mit
  „CC:“ markiert). Keine Adresse ⇒ Entwurf ohne Empfänger + Befund.
- **Betreff**: `Rechnung <Nr>` (Deutsch) / `Invoice <Nr>` (Englisch).
- **Text**: Standardvorlage von Josh (DE: „Hallo <Name>, ich hoffe, es geht dir gut! Hier ist Josh aus dem
  Finance-Team von Locker & Lauter. 🪩 Anbei sende ich dir die Rechnung (<Nr>) zur gemeinsamen Aktivierung mit
  <Creator> (<Handles>). …“; EN: „Hi <Name>, … Please find attached the invoice (<Nr>) for our collaboration with
  <Creator> (<Handles>). We kindly ask for payment by <Fälligkeit> …“), endet mit dem Gruß.
- **Signatur (Regel vom 19.11.2026):** keine eigene Signatur im Text. Entwurf per Gmail-Connector `create_draft` mit
  `includeSignature: true` (voreingestellte Gmail-Signatur von finance@). Geht das nicht (z. B. nur Brücke), Entwurf
  **ohne** Signatur – Josh fügt sie beim Senden ein. Gilt auch für Zahlungserinnerungen (Regel 15).
  Name = Sheet „Ansprechpartner“ (leer/`pending` ⇒ Anrede ohne Namen). Sprache wie die Rechnung.
  `customers.yaml` `contact.du_sie: sie` ⇒ Sie-Fassung.
- **Aufbau fest, Wortlaut flexibel:** immer Anrede · Einstieg (Josh, Finance-Team) · Rechnung mit Nummer und
  Creator · Bitte um Zahlung/Eingangsbestätigung · Dank und Gruß (Signatur aus Gmail, s. o.). Die Formulierung darf sich je Mail
  leicht ändern (Varianten im Code, stabil je Rechnungsnummer).
- **Mehrere Mails am selben Tag an dieselbe Person** (gleiche An-Adresse, andere Rechnungsnummer – im selben Lauf
  oder heute schon gesendet/als Entwurf in Gmail): ab der zweiten Mail Folgetext, ohne erneute Vorstellung
  („ich melde mich heute direkt noch einmal – es gibt eine weitere Rechnung“), kürzerer Gruß.
- **Creator-Handles:** nur die Handles der Plattform, um die es in der Kampagne geht (aus Sheet „Leistungen“:
  LinkedIn-Kampagne ⇒ nur LinkedIn-Handle, Reel/Story/IG ⇒ nur Instagram). Ist das nicht eindeutig (keine Plattform
  erkennbar oder kein passender Handle), alle Handles aus Tab „Creator-Adressen“.
- Ist die Rechnung laut Gmail schon versendet (gesendete Mail mit der Nummer im Betreff), keinen Entwurf anlegen,
  nur Hinweis.

## 15. Zahlungserinnerungen (Regel vom 11.11.2026)

Läuft bei **jedem** Tageslauf, auch ohne Kalender-Event und in beiden Betriebsmodi. Es werden nur Gmail-Entwürfe
angelegt, nie gesendet. Werkzeug: `python3 -m invoice.erinnerung` (pruefen / text / log), Ablauf im Skill.

- **Wann:** Kundenrechnung im Finanzsheet mit Status `RE gestellt` oder `ZA überfällig`, deren Datum in „Rechnung
  fällig am“ **mehr als 3 Kalendertage** zurückliegt (Schwelle in `config/betrieb.yaml`). Fee-Rechnungen (LL-) werden
  nie angemahnt. Das Finanzsheet wird dabei nicht verändert – den Status `RE Erinnerung gesendet` setzt Josh selbst,
  wenn er den Entwurf abschickt.
- **Nie doppelt** – ein Entwurf entsteht nur, wenn ALLE Prüfungen leer sind:
  1. Sheet-Status ist nicht `RE Erinnerung gesendet`.
  2. Protokoll `register/zahlungserinnerungen.csv` hat für die Nummer kein `entwurf_angelegt`/`manuell_erinnert`.
  3. Gmail „Gesendet“ enthält keine Erinnerung zu der Nummer (Betreff/Text mit Nummer + Zahlungserinnerung, Payment
     reminder, Mahnung, überfällig …), auch nicht als Sammelmail mit mehreren Nummern.
  4. Unter den Gmail-Entwürfen liegt keiner zu der Nummer.
  Trifft 3 oder 4 zu: als `manuell_erinnert` protokollieren, kein neuer Entwurf. Je Rechnung gibt es automatisch
  **genau eine** Erinnerung; eine zweite Stufe/Mahnung schreibt Josh selbst (Hinweis in der Zusammenfassung, wenn eine
  erinnerte Rechnung nach 14 Tagen noch offen ist).
- **Rückmeldung des Kunden zählt vor dem Entwurf.** Gelesen werden alle Mails seit Rechnungsversand, die von der
  Kontaktadresse, den CC-Adressen oder derselben Domain kommen oder die Rechnungsnummer nennen – auch in anderen
  Threads (z. B. einer älteren Erinnerung zum selben Kunden) und auch, wenn finance@ nur in CC steht:
  - Verzögerung angekündigt, Zahlung „in Bearbeitung/im Zahllauf/freigegeben“, konkretes Zahldatum, längeres
    Zahlungsziel genannt ⇒ **kein Entwurf**, `zurueckgestellt` mit Wiedervorlage: genanntes Datum + 3 Tage, sonst
    Datum der Rückmeldung + 7 Tage. Liegt die Wiedervorlage schon in der Vergangenheit, gilt die Rückmeldung als
    verbraucht ⇒ Entwurf mit Nachfrage-Text (`text --nachfrage`), der sich für die Rückmeldung bedankt.
  - Kunde meldet Zahlung als erfolgt, Zahlung an falsches Konto, bestreitet die Rechnung, verlangt Korrektur,
    neue Rechnungsadresse/Bestellnummer, oder die Lage ist unklar ⇒ **kein Entwurf**, `rueckfrage` (bzw. `erledigt`)
    mit einem Satz Begründung; Josh entscheidet. Erst `rechnung erinnerung <Nr> freigeben` hebt das auf.
  - Zählt NICHT als Rückmeldung: automatische Eingangsbestätigungen/Abwesenheitsnotizen, reine „Rechnung
    erhalten“-Bestätigungen vor Fälligkeit, Mails zu anderen Rechnungen ohne Bezug zur Zahlung dieser Rechnung.
  Ebenso zählt eine eigene, nach Fälligkeit gesendete Mail von finance@ an den Kunden zum Zahlungsstand als
  Erinnerung (Prüfung 3).
- **Entwurf:** eine Mail je An-Adresse; mehrere überfällige Rechnungen desselben Kontakts kommen in EINE Mail.
  Empfänger wie Regel 13a (erste Adresse aus „Kontakt“ = An, weitere = CC). Der Entwurf wird als **Antwort im Thread
  der ursprünglichen Rechnungsmail** angelegt (bei mehreren: Thread der ersten Rechnung), damit der Kunde die Rechnung
  vor sich hat; findet sich keine Rechnungsmail, als neue Mail. Betreff `Zahlungserinnerung <Nr>[ / <Nr>]` bzw.
  `Payment reminder <Nr>`. Text = Joshs bisherige Erinnerung (Rechnung, Creator × Kunde, Bruttobetrag laut Sheet,
  Fälligkeit, Bitte um Prüfung, „falls schon unterwegs, gegenstandslos“), Sprache/Du-Sie wie die Rechnungsmail,
  Sammelpostfach ohne Ansprechpartner ⇒ „ihr“. Ton freundlich, keine Mahngebühren, keine Fristsetzung.
- **Keine Mailadresse** im Sheet („Sonderfall“, Portal) ⇒ kein Entwurf, Hinweis „manuell erinnern“.
- **Information an Josh:** jeder angelegte Entwurf, jede Zurückstellung und jede Rückfrage steht im Chat-Protokoll des
  Laufs (Chat-Zusammenfassung, Abschnitt „Zahlungserinnerungen“), bei neuem Entwurf oder neuer Rückfrage
  zusätzlich Push. Das Protokoll wird committet und gepusht.

## 16. Rechnungsdesign Kundenrechnung (Regel vom 17.11.2026)

Grundlage: Musterrechnung „Muster JL-2026-001“ (StB Buhl), abgestimmt mit StBin Bersch, Vorgaben Josh. Gilt für
alle ab dem 17.11.2026 erzeugten **Kundenrechnungen**. Fee-Rechnungen (LL-) bleiben unverändert (dort ist L&L selbst
leistendes Unternehmen). Stornos und Neudrucke älterer Rechnungen behalten das Layout des Originals.

1. **KSK-Kostenumlage – nur Rechnungen im Namen einer UG/GmbH** (`entity: ug|gmbh`; derzeit Julie Lepique = JL Studio
   Compound UG, Sophia Tran = Spotlight! GmbH): eigene Position „Kostenumlage Künstlersozialabgabe (4,9 % auf <Honorar>)“,
   Bemessung = Creator-Honorar + Management Fee (nicht auf Auslagen). Die Umlage ist Teil des Entgelts: bei deutschen
   Kunden liegen die 19 % USt auch darauf; bei Auslandskunden steht sie als Position im Nettobetrag (kein eigener
   KSK-Summenblock). Hinweis: „Hinweis zur Künstlersozialabgabe: Die Kostenumlage ist Teil des Entgelts und unterliegt
   der Umsatzsteuer.“ Der Hinweis „vom Verwerter direkt an die KSK abzuführen“ entfällt bei UG/GmbH. Regel 4a
   (Sheet ohne MwSt und KSK) geht vor: dann keine Umlage. Für alle anderen Creator:innen bleibt es bei Regel 5.
2. **Management Fee**: ab **10.000 € Netto-Gesamthonorar** (Vergütung Gesamt = Creator + Fee, ohne Auslagen und
   KSK; Schwelle `gesamthonorar_ab_netto` in `company.yaml`, je Creator:in überschreibbar) steht auf der Kundenrechnung
   nur **eine Zeile** mit dem Gesamthonorar und der Unterzeile „Gesamthonorar inkl. Kampagnenmanagement“. Darunter
   wie bisher zwei Zeilen (Honorar + Management Fee). Beträge und LL-Rechnung ändern sich nie; die Aufteilung steht
   weiter im Befund (`meta.fee_net`), im Register und auf der LL-Rechnung (für die Buchhaltung).
3. **Leistendes Unternehmen im Kopf** (alle Creator:innen): links oben „Leistendes Unternehmen“ mit Name, Anschrift
   (Tab Creator-Adressen) und Steuernummer/USt-IdNr. (aus dem Hinweistext des Tabs gelesen); darunter klein
   „Ausgestellt durch (Abrechnungsstelle): Locker & Lauter UG (haftungsbeschränkt), Eschenholt 22a, 22525 Hamburg“.
   Der bisherige Sheet-Hinweistext wird ersetzt durch: „Diese Rechnung wird im Namen und für Rechnung von/der <Name>
   durch die Locker & Lauter UG (haftungsbeschränkt) als Abrechnungsstelle ausgestellt. Leistendes Unternehmen im
   Sinne des § 14 UStG ist <Name>.“ (UG/GmbH: „Leistende Unternehmerin … ist die <Gesellschaft>“; englische Fassung
   analog). Steuernummer nicht lesbar ⇒ Warnung, alter Sheet-Hinweis bleibt zusätzlich stehen.
4. **Zahlstellen-Klausel** (alle Creator:innen): unter der Zahlungsfrist „Zahlbar mit schuldbefreiender Wirkung an die
   Locker & Lauter UG (haftungsbeschränkt) als Zahlstelle von/der <Name> – Kontoverbindung siehe unten.“; Fußzeile
   „Abrechnungsstelle“ (links) und „Zahlstelle / Kontoverbindung“ (rechts). Wortlaut steht in `company.yaml`
   (`zahlstelle`), **anwaltliche Prüfung vor Serienanwendung von StBin Bersch empfohlen – Stand 17.11.2026 offen**.

## 17. Monatsversand Ausgangsrechnungen an das Steuerbüro (Regel vom 27.11.2026)

- Am **5. jedes Monats** gehen **alle** Kundenrechnungen (alle Creator-Nummernkreise, inkl. Stornorechnungen) und alle
  Management-Fee-Rechnungen (LL-) **des Vormonats** gesammelt in **einer** Mail an simbadirekt, Postfach A
  (Ausgangsrechnungen): `rzmd-iyyam-a@belege.simbadirekt.de`. Keine Einzelmails nach Versand.
- Vormonat = Rechnungsdatum im Vormonat (Register). Rechnungen aus dem Altsystem ohne Datum im Register: Datum aus dem
  Finanzsheet geschätzt (Fälligkeit − Zahlungsfrist), in der Zusammenfassung als „geschätzt“ markiert. Verworfene
  Nummern gehen nicht mit.
- PDFs: Register-Link (`drive_kopie`), sonst Drive-Suche nach `Rechnung-<Nr>.pdf` (Kampagnenordner vor
  `_Rechnungsbot`). Mehrdeutig/nicht gefunden ⇒ nicht anhängen, in der Zusammenfassung mit Kandidaten nennen.
- **Anhangnamen (07.12.2026):** werden aus dem Register vergeben, nicht vom Drive-Namen übernommen: Storno ⇒
  `Stornorechnung-<Nr>.pdf`, sonst `Rechnung-<Nr>.pdf`; doppelt vergebene Nummer ⇒ ab der zweiten (nach Rechnungsdatum)
  `Rechnung-<Nr>-B.pdf`, `-C` … (Regel 13). In der Liste im Mailtext steht dann `<Nr>-B` mit „(Nummer doppelt vergeben)“.
- **Fremdkostenbelege (17.12.2026):** Zu jeder Rechnung mit Belegbündel (Register `drive_belege`, Regel 6a) hängt
  `Rechnung-<Nr>_Belege.pdf` in derselben Mail direkt hinter der Rechnung; im Mailtext steht „+ Fremdkostenbelege“. Steht
  im Finanzsheet bei einer Rechnung etwas unter „Zusatzkosten“, aber kein Bündel liegt vor ⇒ Befund (`belege_fehlen`) in
  der Zusammenfassung, der Entwurf wird trotzdem angelegt.
- Es wird nur ein **Gmail-Entwurf** angelegt (Betreff `Ausgangsrechnungen <Monat> <Jahr>`, Liste der Nummern im Text,
  PDFs als Anhang, über die Brücke `draftDrive`); Josh prüft und sendet. Ein Entwurf je Monat (Protokoll
  `register/steuerbuero.csv`); > 20 MB ⇒ mehrere Teile.
- Zusammenfassung an finance@: Anzahl, Lücken in den Nummernkreisen, Rechnungen ohne PDF, geschätzte Daten,
  Dubletten. Werkzeug: `python3 -m invoice.steuerbuero`, Ablauf im Skill.

## 18. Zuständigkeit im Team – wen fragen? (Regel vom 01.12.2026)

- Wer welche Creator:innen betreut, steht in `config/team.yaml` (Angabe Josh):
  Caro – Marco, Daniel · Alice – Katrin, Kira, Julie · Laura – Emma, Marina, Annahita ·
  Wendy – Jan, Selina, Amelie & Leena · **Nicole – alles rund um Speaking und Events** (geht vor der Creator-Zuordnung;
  erkannt an Stichwörtern wie Speaking, Keynote, Panel, Event, Summit, Workshop in Kunde/Leistungen).
- Fehlt zum Erstellen einer Rechnung etwas oder ist etwas unklar (Stopp, Warnung, Vertragsabweichung, fehlende
  Vorgangs-/PO-Nummer, fehlende VAT-ID, Land unklar, Betrag weicht vom Vertrag ab …), steht in Zusammenfassung und Chat
  direkt dabei, wen Josh fragen kann: **„Bei <Name> nach <was fehlt> fragen“** (z. B. „Bei Caro nach der PO-Nummer von
  Goat fragen“). `build` schreibt die Person in `meta.betreuung` und bei Stopps/Warnungen in `nachfragen_bei`.
- Keine Zuständigkeit hinterlegt ⇒ „Zuständigkeit offen“ und Josh fragen, wer es ist; danach `config/team.yaml` ergänzen.
- Fragen, die nur Josh/Finance klären kann (Steuerfall, Regelfrage, Code-Fehler), bekommen keinen Namen.

## 19. Posteingang finance@ (Regel vom 01.12.2026)

Jeder Tageslauf liest die **neuen** Mails im Posteingang von finance@ einmal und ordnet sie ein. Werkzeug:
`python3 -m invoice.posteingang` (seit / bekannt / log), Protokoll `register/posteingang.csv` (committen + pushen).

- **Welche Mails:** `in:inbox` seit dem letzten Lauf (`posteingang seit`), ohne Werbung/Social
  (`-category:promotions -category:social`). Threads, deren neueste Nachricht schon im Protokoll steht, werden
  übersprungen. Thread immer mit `get_thread` ganz lesen; zählt die neueste Nachricht.
- **Keine Antwort nötig** (`keine_antwort`): Newsletter, automatische Mails (noreply, Bank, Tools, Kalender,
  Drive-Freigaben, Zustellbenachrichtigungen, Abwesenheitsnotizen), reine Info/Dank („Rechnung erhalten“, „danke“),
  letzte Nachricht im Thread ist schon von finance@, oder es liegt bereits ein Entwurf im Thread.
- **Gehört zum Rechnungslauf** (`rechnung`): Rückmeldungen zu überfälligen Rechnungen (Regel 15), Mails mit PO-/
  Vorgangsnummern, Adress- oder Rechnungskorrekturen – im jeweiligen Abschnitt behandeln und dort nennen.
- **Entwurf** (`entwurf`) nur, wenn (1) die Mail wirklich eine Antwort braucht **und** (2) die Antwort sicher aus
  belegbaren Fakten folgt (Register, Finanzsheet, Rechnungs-PDFs, frühere Mails, `company.yaml`): z. B. Rechnung erneut
  schicken/PDF anhängen, Rechnungsnummer/Betrag/Fälligkeit nennen, Bankverbindung, Bestätigung eines Eingangs,
  Weiterleitungsbitte an die richtige Adresse. Antwort im Thread (`replyToMessageId`), `includeSignature: true`, keine
  eigene Signatur, Sprache und Du/Sie wie die Mail, kurz und freundlich. Nie senden.
- **Braucht Josh** (`josh`): alles, was eine Entscheidung oder Fachwissen braucht – Zahlungszusagen oder -termine von
  L&L, Änderungen an Beträgen, Konditionen oder Verträgen, Steuer-/Rechtsfragen, Reklamationen, Mahnungen an L&L,
  Bewerbungen/Angebote, Unklares. Kein Entwurf; im Chat ein Satz, worum es geht, was zu entscheiden ist und – wenn
  möglich – ein Antwortvorschlag; Zuständigkeit nach Regel 18 („Bei <Name> nachfragen“), wenn eine Creator-Betreuerin
  die Info hat.
- Im Zweifel `josh` statt Entwurf. Im Chat ein eigener Block **Posteingang**; Push, wenn Entwürfe angelegt wurden oder
  etwas Josh braucht.

## 20. Ausgabe des Tageslaufs (Regel vom 01.12.2026)

- **Keine Zusammenfassungsmail mehr** an finance@ – der Tageslauf sendet überhaupt keine Mail. Die Zusammenfassung steht
  nur im Chat (gleicher Inhalt wie bisher: Events, Befunde, Vorschläge, Zahlungserinnerungen, Posteingang).
- Im Chat steht immer **einmal der Link zum Sammelordner des Tages** (`_Rechnungsbot/<JJJJ-MM-TT>`, `folderId` aus der
  Upload-Antwort der Brücke ⇒ `https://drive.google.com/drive/folders/<folderId>`; produktiv zusätzlich der Monatsordner
  der Rechnungskopien) **und je erstellter Rechnung der Link zum Rechnungsordner im Kampagnenordner** (oder „kein
  Kampagnenordner“). Ohne neue PDFs: „heute keine neuen Rechnungen“ (18.12.2026, Josh).
- Push wie bisher bei Rückfragen, neuen Erinnerungsentwürfen und (Regel 19) Posteingang.

## 14. Betriebsmodus

- **Rechnungsnummern laufen in beiden Modi wie produktiv** (Regel 8): Vergabe aus Finanzsheet/Register,
  sofortige Reservierung im Register, Commit + Push + Spiegel, Widerspruch Register ↔ Finanzsheet = Stopp.
  Josh verwendet die Claude-Rechnungen; n8n läuft nur noch zum Abgleich.
- `modus: schatten` – PDFs nach `Locker & Lauter Finanzen/_Rechnungsbot/<Datum>/` **und** in den Kampagnenordner
  (Regel 13), Gmail-Entwurf an den Kunden laut Regel 13a (keiner an die Creatorin), keine Ablage in Rechnungskopien. Abweichungen zur
  n8n-Rechnung (Betrag, Steuerfall, Texte; vergibt n8n eine andere Nummer, ist das ein Befund – maßgeblich ist die
  Register-Nummer) stehen in der Chat-Zusammenfassung (Regel 20).
- `modus: produktiv` – voller Ablauf nach Abschnitt 8 und 13.

---

## Änderungsprotokoll

- 2026-12-18 · Regel 10: auch bei Creator:innen mit UG/GmbH keine USt auf der Fee-Rechnung, wenn der Kunde im Ausland
  sitzt (Josh). LL-2026-173 (Sophia Tran / Kolsquare, AT) unter gleicher Nummer auf 487,50 € ohne USt korrigiert.

- 2026-12-18 · Regel 13/14/20: Rechnungen (Kunde + Fee) in beiden Modi zusätzlich im Rechnungsordner des
  Kampagnenordners ablegen; Ordner „_parallelbetrieb“ heißt jetzt „_Rechnungsbot“ (Sammelordner je Tag für den
  Simba-Upload und Fälle ohne Kampagnenordner); Chat nennt je Rechnung den Kampagnenordner-Link plus einmal den
  Sammelordner des Tages (Josh).

- 2026-12-18 · Regel 10: Fee-Rechnung bei EU-Auslandskunden ohne USt, nur KSK durchreichen; USt nur bei Creator:innen mit
  UG/GmbH (altes Prinzip, Josh). LL-2026-185, 186, 190, 191 ohne Storno unter gleicher Nummer korrigiert (je 0 € USt
  statt 281,21 / 213,04 / 568,10 / 170,43 €), PDFs in _parallelbetrieb und Kampagnenordnern ersetzt. LL-2026-173 (Sophia
  Tran, Spotlight! GmbH) bleibt mit 19 % USt.

- 2026-12-17 · Neu Regel 6a, Regel 17 erweitert: Fremdkostenbelege zu Rechnungen zentral unter
  `Fremdkostenbelege/<Jahr>/<Monat>` ablegen und im Monatsversand mit ans Steuerbüro geben (Wunsch Frau Bersch, Josh).
  Dezember 2026 nachgezogen: SH-2026-002, SH-2026-003, VE-2026-010, KML-2026-029. KML-2026-029 (Sheet 360, OpenUp) vor
  Versand korrigiert: Auslagen 355,23 € netto laut Sheet ergänzt, gleiche Nummer.

- 2026-12-10 · Regel 13b (befristeter Direktversand 07.–11.12.2026, Sheet 339/346/191/316) aufgehoben, `config/versand.yaml`
  entfernt – wieder ausnahmslos nur Entwürfe (Josh).

- 2026-12-07 · Regel 3 (Code): „USt IdNr.“ mit Leerzeichen wird als Steuer-ID erkannt (vorher Adresszeile + doppeltes
  „Deutschland“, Sheet 316/359), Leerzeichen in USt-IDs werden entfernt; „Projektname:“ und Kennungen mit „#“
  (`AT#: 632605422`) sind Referenzzeilen und behalten ihr `#`; unsichtbare Zeichen (Word Joiner u. ä.) aus dem Sheet
  werden beim Einlesen entfernt (Sheet 339). Anlass: Wochenvorschau 07.12. (Josh).

- 2026-12-07 · Regel 13/17: Dateinamen eindeutig – Storno immer `Stornorechnung-<Nr>.pdf`, doppelt vergebene Nummer ab der
  zweiten Rechnung `Rechnung-<Nr>-B.pdf` (`-C` …). Steuerbüro-Anhänge bekommen ihre Namen aus dem Register (Brücke
  `draftDrive` mit `names`, Apps Script neu bereitstellen). Anlass: Monatsversand November mit zwei Anhängen
  `Rechnung-KML-2026-024.pdf` (MDCT 09.11. / Scalable 24.11.) (Josh).

- 2026-12-02 · Regel 6: Reisekosten je Beleg netto, wenn die Creatorin die Vorsteuer zurückholen kann, sonst brutto
  (statt „immer netto“). Auslagen-Position und Reisekosten-Hinweis jetzt auch im Steuerfall CREATOR-AT (Code-Lücke).
  Angewendet: SH-2026-002 (Sheet 331 Team Beverage) korrigiert – DB-Tickets brutto, Taxi Wien netto, Auslagen
  858,07 €; SH-2026-003 (Sheet 277 Open-i) – Uber Wien netto 66,72 €. 277 freigegeben, Rechnung im Namen von Selina
  als Person, nicht über ihre GmbH (Josh).

- 2026-12-01 · Neu Regel 19 Posteingang: neue Mails an finance@ einmal lesen; Antwortentwurf nur, wenn eine Antwort
  nötig und sicher ist, sonst „braucht Josh“. Neu Regel 20: keine Zusammenfassungsmail mehr, nur Chat; Drive-Ordner-Link
  immer im Chat (Josh).

- 2026-12-01 · Neu Regel 18: Zuständigkeiten im Team (`config/team.yaml`); bei fehlenden/unklaren Angaben steht in
  Zusammenfassung und Chat „Bei <Name> nach … fragen“ (Josh).

- 2026-12-01 · Regel 3: Fehlt das Land, wird es aus eindeutigen Indizien ergänzt (Landname im Feld, UK-/Präfix-/NL-PLZ,
  PLZ + passende USt-ID), Stopp nur noch bei unklarem/widersprüchlichem Land. Regel 7a/12.11: Fehlende Pflichtreferenz
  aus dem Vertrag (PO/Bestell-/Vorgangsnummer) ist ein Stopp mit Hinweis; Vertrag wird dafür vor der Reservierung
  gelesen. Sheet 342 Rituals verschoben bis PO vorliegt, MH-2026-013/LL-2026-177 freigegeben (Josh).

- 2026-12-01 · Regel 3: Britische Postleitzahlen gelten als PLZ, nicht als Referenznummer (Anlass Sheet 342 Rituals,
  „SE1 9GL“). Regel 8: Bei einem Stopp wird keine Nummer vorgemerkt (Anlass Lauf 01.12.: Stopps 340/341/342 hatten
  Nummern in `out/_vergeben.json` belegt). Sheet 340 Salamander/Daniel Reith nach Sheet-Korrektur freigegeben (Josh).

- 2026-11-28 · Regel 7a erweitert: Vertragsabgleich prüft auch die Rechnungsvorgaben des Vertrags (Zahlungsziel,
  Rechnungsadresse, Leistungsbezeichnung, Leistungszeitraum, Referenzen, Versandweg, Vergütung, Steuer/KSK) und meldet
  jede Abweichung. Anlass: DR-2026-038 Intermate (60 statt 30 Tage) – ohne Storno korrigiert, Rechnungsdatum gleich (Josh).

- 2026-11-27 · Neu Regel 17: Ausgangsrechnungen gehen am 5. des Monats gesammelt (alle Creator- und LL-Rechnungen des
  Vormonats) als ein Entwurf an simbadirekt A; die Einzel-Mail an simbadirekt nach Versand (`rechnung gesendet`)
  entfällt (Josh).

- 2026-11-27 · Regel 13a/15: Im Mail-HTML hat der letzte Absatz (Gruß) keinen Abstand nach unten – die Gmail-Signatur
  folgt direkt, ohne Leerzeile (Josh). Sheet 277 Open-i aufgeschoben bis Ansprechpartner vorliegt und alles geklärt ist
  (`cases/277.md`, Josh).

- 2026-11-27 · Regel 3: Nummern ohne Bezeichnung am Ende des Felds „Rechnungsempfänger“ sind Steuer-ID (Schweizer
  UID `CHE-…`, EU-USt-IdNr.) bzw. Referenz, nie Land-/Adresszeile. Anlass: Sheet 277 Open-i/NZZ Connect (Land CH wegen
  `CHE-106.838.812` nicht erkannt) (Josh).

- 2026-11-26 · Regel 7 (übergreifend): Auf der Kundenrechnung nur die Handles der Kampagnen-Plattform, wenn eindeutig;
  sonst alle wie bisher. Scalable Capital: zusätzlich in jeder Zusammenfassung ein Hinweis, welches Handle verwendet
  wurde (`handles_hinweis`). Angewendet: KML-2026-026 (Sheet 319) ohne Storno
  korrigiert – nur LinkedIn-Handle, gleiche Nummer, PDF in Drive ersetzt (Josh, Wunsch Keti/Scalable).

- 2026-11-25 · Regel 12.5: Ausländische Rechnungen (EU und Drittland) nur mit USt-ID/VAT ID des Kunden; fehlt sie ⇒
  Stopp, Rechnung verschieben bis die ID vorliegt. Angewendet: Sheet 340/341 Salamander (AstorMueller AG, CH) bis auf
  Weiteres verschoben (Josh).

- 2026-11-24 · Regel 9 angewendet: KML-2026-024 doppelt vergeben – manuell gestellte Rechnung an MDCT/Amex (09.11.,
  nicht in Register/Finanzsheet) und Lauf-Rechnung Sheet 319 Scalable (am 24.11. versendet). Scalable-024 storniert mit
  KML-2026-025, Ersatz KML-2026-026; LL-2026-167 auf KML-2026-026 korrigiert; MDCT-024 im Register nachgetragen (Josh).

- 2026-11-19 · Regel 8 (Ausnahme nie verschickt) angewendet: SH-2026-002 / LL-2026-167 (Sheet 331 Team Beverage, Selina
  Hehl) nicht versendet, freigegeben – Rechnung wird später gestellt; Mail-Entwurf gelöscht, PDFs im Papierkorb (Josh).

- 2026-11-19 · Regel 13a/15: Mail-Entwürfe ohne eigene Signatur; Gmail-Signatur per `includeSignature`, sonst ohne
  Signatur (Josh). Regel 8 angewendet auf Sheet 331: Creatorin im Sheet korrigiert („Dr.“ entfernt), SH-2026-002 /
  LL-2026-167 vergeben.

- 2026-11-19 · Regel 8 (Ausnahme nie verschickt) angewendet: Kalender-Event „PALU“ trug irrtümlich Sheet 338 statt 229 ⇒
  DR-2026-041/LL-2026-166 (nie verschickt) von 338 gelöst und für Sheet 229 (PALU, 6. Teilrechnung Oktober) vergeben;
  338 nicht abzurechnen (entspricht 327 / DR-2026-035) (Josh).

- 2026-11-18 · Regel 8 (Ausnahme nie verschickt) angewendet: Lauf 18.11. verschoben, Rechnungen nicht versendet ⇒
  DR-2026-040/041 und LL-2026-165/166 (Sheet 333 Geely, 338 PALU) aus dem Register entfernt, kein Storno; Vergabe neu
  im Lauf 19.11. (Josh).

- 2026-11-17 · Neu Regel 16 Rechnungsdesign: (1) KSK-Kostenumlage als Position mit USt nur bei UG/GmbH (Julie Lepique,
  Sophia Tran), (2) eine Zeile Gesamthonorar ab 10.000 € netto, sonst wie bisher, (3) leistendes Unternehmen im Kopf,
  L&L als Abrechnungsstelle, (4) Zahlstellen-Klausel + Fußzeile. UG/GmbH kein Stopp mehr (Regel 12.8). Muster
  JL-2026-001, Freigabe StBin Bersch, Vorgaben Josh.

- 2026-11-17 · Regel 8: Nie verschickte, verworfene Nummern dürfen auf Joshs Anweisung neu vergeben werden. Angewendet:
  LL-2026-164/165 (verworfen 16.11.) freigegeben, Fee zu ST-2026-001 von LL-2026-166 auf LL-2026-164 umnummeriert;
  nächste Fee-Nummer LL-2026-165 (Josh).
- 2026-11-16 · Regel 9: LL-Fee-Rechnungen werden nie storniert, sondern unter derselben Nummer korrigiert (Creator:innen
  erhalten sie erst deutlich später). Angewendet auf LL-2026-162; LL-2026-164/165 verworfen (Josh).
- 2026-11-16 · Neu Regel 4a: MwSt- und KSK-Spalten im Sheet beide leer/0 ⇒ weder MwSt noch KSK berechnen (auch keine
  KSK-Umlage im Ausland, kein KSK auf der Fee-Rechnung), Josh informieren. Anlass: KS-2026-018 Chat GPT mit KSK
  verschickt, Storno KS-2026-020 + Ersatz KS-2026-021 (Josh).
- 2026-11-16 · Regel 6: Ab 4 Belegen (Anlage-Seite) keine Einzelbelege mehr in den Rechnungspositionen, nur eine
  Sammelposition „Weiterberechnete Auslagen (netto)“ mit Verweis auf die Anlage – spart Platz, keine Doppelung (Josh).
- 2026-11-16 · Regel 3: Alle nachvollziehbaren Nummern aus dem Feld „Rechnungsempfänger“ (Company number, VAT ID,
  Vorgangs-/Bestell-/Referenznummern usw.) kommen als eigene Zeile zum Rechnungsempfänger auf die Rechnung; sie werden
  nicht mehr als Landzeile gelesen (Anlass: Sheet 324 Benchmark Media, „Company number“). Angabe Josh.

- 2026-11-11 · Regel 15 Zahlungserinnerungen: Entwurf ab mehr als 3 Tagen Überfälligkeit, nie doppelt (Sheet-Status,
  Protokoll, Gmail gesendet + Entwürfe), Rückmeldungen des Kunden werden vorher gelesen, Info im Lauf-Protokoll.
  Angabe Josh.

- 2026-11-11 · Regel 8/14: Rechnungsnummern auch im Schattenmodus wie produktiv – jede Nummer wird beim Anlegen des
  Entwurfs im Register reserviert, committet und gepusht; Widerspruch Register ↔ Finanzsheet ist in beiden Modi ein
  Stopp; bestehende Reservierung einer Sheet-Nummer wird wiederverwendet. Hintergrund: Josh nutzt die
  Claude-Rechnungen, n8n nur noch zum Abgleich; Sheet-Einträge erfolgen teils erst abends/am Folgetag (Josh).
- 2026-11-10 · Neu Regel 13a: zu jeder Kundenrechnung ein Gmail-Entwurf (auch im Schattenmodus, ohne Zusatz im
  Betreff); erste Kontaktadresse = An, alle weiteren = CC; Betreff „Rechnung <Nr>“/„Invoice <Nr>“; Standardvorlage
  DE/EN. Fee-Mail an die Creatorin weiterhin nur produktiv (Josh).
- 2026-11-10 · Regel 13a ergänzt: Folgetext bei mehreren Mails am selben Tag an dieselbe Person; nur die Handles der
  Kampagnen-Plattform (unklar ⇒ alle); Wortlaut darf leicht variieren, Aufbau bleibt gleich (Josh).

- 2026-11-06 · Summenblock: Bezeichnungen (Netto/zzgl./Brutto) linksbündig untereinander, Beträge rechtsbündig – gilt
  für Kunden- und Fee-Rechnung. Schattenmodus vergibt echte Rechnungsnummern statt `ENTWURF` (ohne Reservierung im
  Register). Angabe Josh.

- 2026-11-02 · Initialfassung aus Rechnungen 2026, n8n-Workflow und Memory. Entscheidungen Josh:
  Fremdkosten-Ausland nach Variante DR-2026-033; neues Format Leistungsbeschreibung; Rechnungskopien in
  Jahr/Monat-Ordnern; Firmensitz bleibt Eschenholt 22a; Julie-Sonderregel folgt später.
- 2026-11-04 · Neu Regel 7a: Leistungsbeschreibung immer mit Vertrag/Angebot abgleichen; bei Unstimmigkeit oder
  fehlendem Dokument kurze Info an Josh, kein Stopp (Josh).
