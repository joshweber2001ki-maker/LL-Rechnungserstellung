"""Rechnungsregister: eine Zeile je Dokument, als CSV im Repo (register/rechnungsregister.csv).

Status-Lebenszyklus: entwurf -> gesendet -> bezahlt | storniert ; entwurf -> verworfen.
Zeilen aus dem Altsystem (n8n) werden beim Import mit status=altsystem übernommen.

Nummernvergabe: nächste Nummer je (kreis, jahr) = max(Register, Finanzsheet) + 1.
Weichen Register und Finanzsheet voneinander ab (Register kennt eine Nummer nicht, die im Sheet steht,
oder umgekehrt), liefert next_number() einen Konflikt – dann Rückfrage statt Vergabe.
"""
import csv
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "register" / "rechnungsregister.csv"

FIELDS = ["nummer", "typ", "kreis", "jahr", "lfd", "sheet_nummer", "kunde", "creator", "datum", "netto", "steuer",
          "brutto", "waehrung", "steuerfall", "status", "referenz", "drive_kopie", "drive_kampagne", "gmail_draft",
          "event_id", "erstellt_am", "gesendet_am", "modus", "notiz", "drive_belege"]

NUM = re.compile(r"^([A-Z]{1,4})-(\d{4})-(\d{3})$")


def load(path=REGISTER):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def save(rows, path=REGISTER):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r.get("kreis", ""), int(r.get("jahr") or 0), int(r.get("lfd") or 0)))
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


def split_number(number):
    m = NUM.match(number.strip())
    if not m:
        raise ValueError(f"Ungültige Rechnungsnummer: {number}")
    return m.group(1), int(m.group(2)), int(m.group(3))


def max_in_register(rows, prefix, year):
    nums = [int(r["lfd"]) for r in rows if r.get("kreis") == prefix and str(r.get("jahr")) == str(year)]
    return max(nums) if nums else 0


def next_number(rows, prefix, year, sheet_max=None, digits=3):
    """Gibt (nummer, konflikt). konflikt=None wenn Register und Sheet übereinstimmen."""
    reg_max = max_in_register(rows, prefix, year)
    conflict = None
    if sheet_max is not None and sheet_max > reg_max:
        conflict = f"Finanzsheet kennt {prefix}-{year}-{sheet_max:0{digits}d}, Register nur bis {reg_max:0{digits}d} – Register nachziehen (import) oder prüfen."
    n = max(reg_max, sheet_max or 0) + 1
    return f"{prefix}-{year}-{n:0{digits}d}", conflict


def exists(rows, number):
    return any(r["nummer"] == number for r in rows)


def find_by_sheet(rows, sheet_nummer, typ="kunde"):
    return [r for r in rows if r.get("sheet_nummer") == str(sheet_nummer) and r.get("typ") == typ
            and r.get("status") not in ("verworfen", "storniert")]


def reserve(rows, number, typ, meta, doc, status="entwurf", modus="produktiv", event_id="", notiz=""):
    """Legt eine Registerzeile an (idempotent über die Nummer)."""
    if exists(rows, number):
        raise ValueError(f"{number} ist bereits im Register.")
    prefix, year, lfd = split_number(number)
    tax = next((t["value"] for t in doc["totals"] if t["label"].lower().startswith(("zzgl", "vat", "umsatzsteuer", "ksk"))), 0)
    rows.append({
        "nummer": number, "typ": typ, "kreis": prefix, "jahr": year, "lfd": lfd,
        "sheet_nummer": meta.get("nummer", ""), "kunde": meta.get("kunde", ""), "creator": meta.get("creator", ""),
        "datum": doc["date"], "netto": doc["totals"][0]["value"] if doc["totals"] else "",
        "steuer": tax, "brutto": doc["totals"][-1]["value"] if doc["totals"] else "",
        "waehrung": doc.get("currency", "EUR"), "steuerfall": meta.get("tax_case", ""), "status": status,
        "referenz": doc.get("cancels", {}).get("number") if doc.get("cancels") else (doc.get("replaces", {}) or {}).get("number", ""),
        "drive_kopie": "", "drive_kampagne": "", "gmail_draft": "", "event_id": event_id,
        "erstellt_am": datetime.now().strftime("%Y-%m-%d %H:%M"), "gesendet_am": "", "modus": modus, "notiz": notiz,
    })
    return rows


def set_status(rows, number, status, **fields):
    for r in rows:
        if r["nummer"] == number:
            r["status"] = status
            if status == "gesendet" and not r.get("gesendet_am"):
                r["gesendet_am"] = datetime.now().strftime("%Y-%m-%d")
            for k, v in fields.items():
                if k in FIELDS:
                    r[k] = v
            return r
    raise ValueError(f"{number} nicht im Register.")


def import_from_sheet(rows, sheet_rows, year):
    """Übernimmt alle im Finanzsheet eingetragenen Nummern eines Jahres als Altsystem-Zeilen."""
    pat = re.compile(r"([A-Z]{1,4})-(\d{4})-(\d{3})")
    added = 0
    for r in sheet_rows:
        for field, typ in (("rechnung_creator", "kunde"), ("rechnung_ll", "fee")):
            for prefix, y, n in pat.findall(r.get(field, "")):
                if int(y) != year:
                    continue
                number = f"{prefix}-{y}-{n}"
                if exists(rows, number):
                    continue
                storniert = "storno" in r.get(field, "").lower()
                rows.append({
                    "nummer": number, "typ": typ, "kreis": prefix, "jahr": int(y), "lfd": int(n),
                    "sheet_nummer": r.get("nummer", ""), "kunde": r.get("kunde", ""), "creator": r.get("creator", ""),
                    "datum": "", "netto": "", "steuer": "", "brutto": "", "waehrung": "EUR", "steuerfall": "",
                    "status": "storniert" if storniert else "altsystem", "referenz": "", "drive_kopie": "", "drive_kampagne": "", "gmail_draft": "",
                    "event_id": "", "erstellt_am": datetime.now().strftime("%Y-%m-%d"), "gesendet_am": "",
                    "modus": "n8n", "notiz": f"Import aus Finanzsheet ({field})",
                })
                added += 1
    return added


def mirror(rows=None):
    """Spiegelt das komplette Register in das Google Sheet (config/bridge.yaml: register_sheet_id)."""
    from . import bridge
    rows = rows if rows is not None else load()
    cfg = bridge.config()
    if not cfg.get("register_sheet_id"):
        return None
    table = [FIELDS] + [[r.get(k, "") for k in FIELDS] for r in sorted(
        rows, key=lambda r: (r.get("kreis", ""), int(r.get("jahr") or 0), int(r.get("lfd") or 0)))]
    return bridge.call("replace", spreadsheetId=cfg["register_sheet_id"], rows=table)


def betriebsmodus():
    import yaml
    try:
        cfg = yaml.safe_load((ROOT / "config" / "betrieb.yaml").read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        cfg = {}
    return cfg.get("modus", "schatten")


def reserve_run(out_dir, event_id="", status="entwurf"):
    """Reserviert Kunden- und Fee-Nummer eines build-Laufs (out/<N>) – in beiden Betriebsmodi (Regel 14).

    Idempotent: steht die Nummer schon für dieselbe Sheet-Nummer im Register (auch als Altsystem-Import),
    wird die Zeile mit den Rechnungsdaten aktualisiert statt doppelt angelegt. Gehört sie zu einer anderen
    Sheet-Nummer, bricht der Aufruf ab (Doppelvergabe).
    """
    import json
    out_dir = Path(out_dir)
    befund = json.loads((out_dir / "befund.json").read_text(encoding="utf-8"))
    row = befund.get("row") or {}
    meta = {"nummer": row.get("nummer", ""), "kunde": row.get("kunde", ""), "creator": row.get("creator", ""),
            **{k: v for k, v in befund.get("meta", {}).items() if v not in (None, "")}}
    if not meta.get("nummer"):
        raise SystemExit(f"Keine Sheet-Nummer in {out_dir}/befund.json.")
    nummern = meta.get("nummern") or {}
    if any(f.get("level") == "stop" for f in befund.get("findings", [])):
        raise SystemExit("Stopp-Befund – keine Reservierung.")
    rows = load()
    modus = betriebsmodus()
    done = []
    for typ in ("kunde", "fee"):
        nr = nummern.get(typ)
        if not nr:
            raise SystemExit(f"Keine {typ}-Nummer in {out_dir}/befund.json.")
        doc = json.loads((out_dir / f"{nr}.json").read_text(encoding="utf-8"))
        hit = next((r for r in rows if r["nummer"] == nr), None)
        if hit and hit.get("sheet_nummer") not in ("", str(meta.get("nummer"))):
            raise SystemExit(f"{nr} ist im Register schon für Sheet-Nummer {hit['sheet_nummer']} vergeben – Abbruch.")
        if hit:
            rows.remove(hit)
        reserve(rows, nr, typ, meta, doc, status=status if not hit or hit.get("status") in ("altsystem", "entwurf")
                else hit["status"], modus=modus, event_id=event_id or (hit or {}).get("event_id", ""),
                notiz=(hit or {}).get("notiz", "") if hit and hit.get("modus") != "n8n" else "")
        if hit:  # Felder aus der alten Zeile behalten, die reserve() leer lässt
            new = next(r for r in rows if r["nummer"] == nr)
            for k in ("drive_kopie", "drive_kampagne", "gmail_draft", "gesendet_am", "referenz", "drive_belege"):
                if hit.get(k) and not new.get(k):
                    new[k] = hit[k]
        done.append(nr)
    save(rows)
    return done


if __name__ == "__main__":
    import sys
    from . import sheet as sh
    if len(sys.argv) >= 3 and sys.argv[1] == "reserve":
        ev = sys.argv[3] if len(sys.argv) > 3 else ""
        print("reserviert:", ", ".join(reserve_run(sys.argv[2], event_id=ev)))
    elif len(sys.argv) >= 4 and sys.argv[1] == "set":
        rows = load()
        kv = dict(a.split("=", 1) for a in sys.argv[3:])
        status = kv.pop("status", None)
        r = next((x for x in rows if x["nummer"] == sys.argv[2]), None)
        if not r:
            raise SystemExit(f"{sys.argv[2]} nicht im Register.")
        set_status(rows, sys.argv[2], status or r["status"], **kv)
        save(rows)
        print("ok", sys.argv[2], status or r["status"], kv)
    elif len(sys.argv) >= 2 and sys.argv[1] == "mirror":
        print(mirror())
    elif len(sys.argv) >= 3 and sys.argv[1] == "import":
        rows = load()
        srows = sh.load_kampagnen(Path(sys.argv[2]).read_text(encoding="utf-8"))
        year = int(sys.argv[3]) if len(sys.argv) > 3 else datetime.now().year
        n = import_from_sheet(rows, srows, year)
        save(rows)
        print(f"{n} Nummern importiert, Register hat {len(rows)} Zeilen -> {REGISTER}")
    elif len(sys.argv) >= 2 and sys.argv[1] == "next":
        rows = load()
        print(next_number(rows, sys.argv[2], int(sys.argv[3])))
    else:
        print("python3 -m invoice.register import <kampagnen.csv> [jahr] | next <KREIS> <jahr> | mirror\n"
              "                          | reserve out/<N> [event_id] | set <Nr> feld=wert … [status=…]")
