"""Fremdkostenbelege: an die Kundenrechnung hängen und gesammelt ablegen (Regel 6a).

    python3 -m invoice.belege anhaengen out/<N> beleg1.pdf beleg2.pdf …   # rendert die Rechnung neu + hängt Belege an,
                                                                          # schreibt out/<N>/Rechnung-<Nr>_Belege.pdf
    python3 -m invoice.belege ablegen <Nr> out/<N>/Rechnung-<Nr>_Belege.pdf   # Drive + Register `drive_belege`
    python3 -m invoice.belege herausloesen <Nr> <Rechnung.pdf> <erste Belegseite> <ziel-ordner>   # Bestandsrechnungen

Ablage: Locker & Lauter Finanzen/Fremdkostenbelege/<Jahr>/<Monat> (Monat des Rechnungsdatums), je Rechnung EINE Datei
`Rechnung-<Nr>_Belege.pdf` (Regel 13). Der Monatsversand (invoice.steuerbuero) nimmt sie über `drive_belege` mit.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from invoice import register as reg

ORDNER = "Fremdkostenbelege"
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November",
          "Dezember"]


def _merge(quellen, ziel):
    w = PdfWriter()
    for q in quellen:
        w.append(str(q))
    with open(ziel, "wb") as fh:
        w.write(fh)
    return len(w.pages)


def anhaengen(out_dir, belege):
    """Rechnung frisch aus dem JSON rendern (nie auf ein schon zusammengefügtes PDF aufsetzen) und Belege anhängen."""
    from render.render import render_pdf
    out_dir = Path(out_dir)
    nr = json.loads((out_dir / "befund.json").read_text(encoding="utf-8"))["meta"]["nummern"]["kunde"]
    doc = json.loads((out_dir / f"{nr}.json").read_text(encoding="utf-8"))
    fehlend = [b for b in belege if not Path(b).exists()]
    if not belege or fehlend:
        raise SystemExit(f"Belege fehlen: {fehlend or 'keine angegeben'}")
    nackt, buendel, ziel = (out_dir / f"_{nr}.pdf"), out_dir / f"Rechnung-{nr}_Belege.pdf", out_dir / f"Rechnung-{nr}.pdf"
    render_pdf(doc, nackt)
    erste = len(PdfReader(str(nackt)).pages) + 1
    seiten = _merge(belege, buendel)
    _merge([nackt, buendel], ziel)
    nackt.unlink()
    return {"rechnung": str(ziel), "belege": str(buendel), "erste_belegseite": erste, "belegseiten": seiten}


def herausloesen(nr, pdf, erste_seite, ziel_ordner):
    r, w = PdfReader(str(pdf)), PdfWriter()
    if not 1 < erste_seite <= len(r.pages):
        raise SystemExit(f"Seite {erste_seite} ungültig ({len(r.pages)} Seiten).")
    for p in r.pages[erste_seite - 1:]:
        w.add_page(p)
    ziel = Path(ziel_ordner) / f"Rechnung-{nr}_Belege.pdf"
    with open(ziel, "wb") as fh:
        w.write(fh)
    return {"belege": str(ziel), "belegseiten": len(w.pages)}


def ablegen(nr, pdf):
    from invoice.bridge import upload
    if Path(pdf).name != f"Rechnung-{nr}_Belege.pdf":
        raise SystemExit(f"Dateiname muss Rechnung-{nr}_Belege.pdf sein.")
    rows = reg.load()
    hits = [r for r in rows if r["nummer"] == nr]
    if len(hits) != 1 or not hits[0].get("datum"):
        raise SystemExit(f"{nr}: {len(hits)} Registerzeilen bzw. kein Rechnungsdatum – Ablage manuell klären.")
    d = datetime.strptime(hits[0]["datum"], "%d.%m.%Y")
    res = upload(pdf, drive_path=f"{ORDNER}/{d.year}/{MONATE[d.month - 1]}", replace=True)
    hits[0]["drive_belege"] = f"https://drive.google.com/file/d/{res['id']}/view"
    reg.save(rows)
    return {"nummer": nr, "drive_belege": hits[0]["drive_belege"], "folderId": res["folderId"]}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "anhaengen":
        out = anhaengen(a[1], a[2:])
    elif len(a) == 3 and a[0] == "ablegen":
        out = ablegen(a[1], a[2])
    elif len(a) == 5 and a[0] == "herausloesen":
        out = herausloesen(a[1], a[2], int(a[3]), a[4])
    else:
        print(__doc__)
        sys.exit(2)
    print(json.dumps(out, ensure_ascii=False))
