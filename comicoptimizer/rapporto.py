"""Rapporto JSON di un lavoro: riga di comando (--manifest) e finestra («Salva rapporto…»)."""

import datetime
import hashlib
import json
import os

from .config import APP_VERSION


def _sha256(percorso):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def crea_rapporto(summary, gia_a_posto=(), codice=None):
    """Dal riepilogo di ProcessingWorker: totali in cima, poi una riga per fumetto (con lo SHA-256 del nuovo)."""
    fumetti = [dict(r) for r in summary.get("fumetti", [])]
    fumetti += [{"originale": p, "esito": "gia_a_posto"} for p in gia_a_posto]
    for r in fumetti:
        if r.get("nuovo") and os.path.exists(r["nuovo"]):
            r["sha256"] = _sha256(r["nuovo"])
    conta = lambda esito: sum(r["esito"] == esito for r in fumetti)
    dati = {"programma": f"ComicOptimizer {APP_VERSION}",
            "data": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "totali": {"fumetti": len(fumetti), "ok": conta("ok"), "recuperati": conta("recuperato"),
                       "errori": conta("errore"), "saltati": conta("saltato"), "gia_a_posto": conta("gia_a_posto")}}
    if codice is not None:
        dati["codice_uscita"] = codice
    dati["fumetti"] = fumetti
    return dati


def scrivi_rapporto(percorso, dati):
    """Prima in un .part, poi al suo posto: chi lo legge (cron, script) non trova mai un file a metà."""
    parte = percorso + ".part"
    with open(parte, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
    os.replace(parte, percorso)
