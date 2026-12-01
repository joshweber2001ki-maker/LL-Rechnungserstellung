"""Zuständigkeit im Team (Regel 18, config/team.yaml): wer ist bei Rückfragen zu einem Vorgang anzusprechen?"""
import re
from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parent.parent / "config" / "team.yaml"
TITLES = {"dr", "dr.", "prof", "prof."}


def _cfg():
    try:
        return yaml.safe_load(CONFIG.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return {}


def zustaendig(row):
    """-> (Name | None, Grund). Speaking/Events vor Creator-Zuordnung."""
    cfg = _cfg()
    text = " ".join(str(row.get(k) or "") for k in ("kunde", "leistungen", "art")).lower()
    for thema in (cfg.get("themen") or {}).values():
        for w in thema.get("stichwoerter") or []:
            if re.search(rf"\b{re.escape(w.lower())}", text):
                return thema["person"], f"Speaking/Event („{w}“)"
    tokens = {t for t in re.split(r"[\s\-&/,]+", str(row.get("creator") or "").lower()) if t and t not in TITLES}
    for vorname, person in (cfg.get("creators") or {}).items():
        if vorname.lower() in tokens:
            return person, f"betreut {row.get('creator', '').strip()}"
    return None, f"keine Zuständigkeit für {str(row.get('creator') or '').strip()} hinterlegt"
