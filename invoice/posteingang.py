#!/usr/bin/env python3
"""Posteingang finance@ (Regel 19): Protokoll, damit jede neue Mail genau einmal eingeordnet wird.

    python3 -m invoice.posteingang seit
        -> Gmail-Suchzeitraum: after:<JJJJ/MM/TT> (letzter Lauf − 1 Tag Überlappung; erster Lauf: vor 3 Tagen)
    python3 -m invoice.posteingang bekannt
        -> JSON {thread_id: letzte_message_id} – Threads, deren neueste Nachricht schon eingeordnet ist
    python3 -m invoice.posteingang log <thread_id> <message_id> --aktion <aktion> --von "<Absender>"
                                      --betreff "<Betreff>" [--grund "…"] [--draft-id X] [--frage-an Name]
        -> hängt an register/posteingang.csv an (danach committen + pushen)

Aktionen: keine_antwort (Info, automatisch, Newsletter, schon beantwortet) · entwurf (Antwortentwurf angelegt) ·
josh (Antwort braucht Joshs Entscheidung/Expertise) · rechnung (gehört zu Rechnungslauf/Regel 15, dort behandelt)
"""
import argparse
import csv
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "register" / "posteingang.csv"
FIELDS = ["datum", "thread_id", "message_id", "von", "betreff", "aktion", "draft_id", "frage_an", "grund"]
AKTIONEN = {"keine_antwort", "entwurf", "josh", "rechnung"}


def rows():
    if not LOG.exists():
        return []
    with LOG.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seit")
    sub.add_parser("bekannt")
    lg = sub.add_parser("log")
    lg.add_argument("thread_id")
    lg.add_argument("message_id")
    lg.add_argument("--aktion", required=True, choices=sorted(AKTIONEN))
    lg.add_argument("--von", default="")
    lg.add_argument("--betreff", default="")
    lg.add_argument("--grund", default="")
    lg.add_argument("--draft-id", default="")
    lg.add_argument("--frage-an", default="")
    a = ap.parse_args(argv)
    data = rows()
    if a.cmd == "seit":
        tage = [datetime.fromisoformat(r["datum"]).date() for r in data if r.get("datum")]
        start = (max(tage) - timedelta(days=1)) if tage else date.today() - timedelta(days=3)
        print(f"after:{start:%Y/%m/%d}")
    elif a.cmd == "bekannt":
        print(json.dumps({r["thread_id"]: r["message_id"] for r in data}, indent=1))
    else:
        new = not LOG.exists()
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow({"datum": datetime.now().isoformat(timespec="minutes"), "thread_id": a.thread_id,
                        "message_id": a.message_id, "von": a.von, "betreff": a.betreff, "aktion": a.aktion,
                        "draft_id": a.draft_id, "frage_an": a.frage_an, "grund": a.grund})
        print(f"protokolliert: {a.thread_id} {a.aktion}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
