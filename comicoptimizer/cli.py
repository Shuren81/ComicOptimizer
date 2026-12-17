"""Riga di comando, senza finestra (server, cron): ripara o converte i fumetti con lo stesso motore
della finestra (CBZ nuovo verificato, poi l'originale nel cestino). Le opzioni date qui valgono
solo per questo lancio: quelle scelte nella finestra Opzioni non cambiano."""

import argparse
import logging
import sys

from . import config, lingua
from .lingua import tr


def _argomenti(argv):
    p = argparse.ArgumentParser(
        prog="ComicOptimizer",
        description=tr("Ripara e converte i fumetti senza aprire la finestra (per server e cron)."))
    p.add_argument("--convert", "--converti", dest="percorsi", nargs="+", metavar="PATH", required=True,
                   help=tr("file o cartelle (le cartelle si leggono con le sottocartelle)"))
    p.add_argument("--webp", action="store_true",
                   help=tr("pagine in WebP (più leggere); senza, i fumetti si riparano in CBZ"))
    p.add_argument("--side", "--lato", dest="lato", type=int, metavar="PX",
                   help=tr("con --webp: rimpicciolisce le pagine più grandi di questo lato (es. 1448 per Kobo "
                           "Clara); 0 = mai"))
    p.add_argument("--quality", "--qualita", dest="qualita", type=int, choices=range(1, 101), metavar="1-100",
                   help=tr("con --webp: qualità delle pagine (85 = Medio)"))
    p.add_argument("--delete-originals", "--cancella-originali", dest="cancella", action="store_true",
                   help=tr("cancella gli originali dopo la verifica del fumetto nuovo, invece del cestino "
                           "(che sui server spesso non c'è: lì restano come .bak)"))
    return p.parse_args(argv)


def main(argv):
    """Restituisce il codice di uscita: 0 tutto bene, 1 qualche errore, 2 niente da fare."""
    from PyQt6.QtCore import QCoreApplication
    app = QCoreApplication(sys.argv[:1])              # i worker usano segnali Qt: serve, ma senza schermo
    if not lingua.carica():
        lingua.imposta(lingua.lingua_di_sistema())
    a = _argomenti(argv)
    if a.lato is not None:
        config.SOSTITUZIONI["webp/lato"] = a.lato
    if a.qualita is not None:
        config.SOSTITUZIONI["webp/qualita"] = a.qualita
    if a.cancella:
        config.SOSTITUZIONI["lavoro/cancella_originali"] = True
    for h in logging.getLogger().handlers:            # sul terminale il log senza i dettagli di debug
        if type(h) is logging.StreamHandler:
            h.setLevel(logging.INFO)

    from .workers import ImportWorker, ProcessingWorker
    trovati, saltati = [], []
    iw = ImportWorker(a.percorsi)
    iw.finished.connect(lambda ok, no: (trovati.extend(ok), saltati.extend(no)))
    iw.run()
    from .cbz import file_status
    stati = {p: file_status(p) for p, _pagine in trovati}
    # come AZIONI senza selezione: niente doppioni né danneggiati, i CBZ a posto non si rifanno
    da_fare = [p for p, s in stati.items() if s in ((0, 1) if a.webp else (0,))]
    print(tr("{n} fumetti trovati, {m} da sistemare.", n=len(stati), m=len(da_fare)))
    if not da_fare:
        return 2
    pw = ProcessingWorker([{'src': p, 'lazy': True, 'loose_last': False, 'pages': 0} for p in da_fare], a.webp)
    pw.ask_permission.connect(lambda *_: pw.set_permission('rename'))   # file già esistente: mai sovrascrivere
    riepilogo = {}
    pw.job_done.connect(riepilogo.update)
    pw.run()                                          # qui, non in un thread: il comando aspetta la fine
    del app
    errori = riepilogo.get('errors') or []
    print(tr("Fatti: {fatti} · saltati: {saltati} · errori: {errori}",
             fatti=riepilogo.get('done', 0), saltati=riepilogo.get('skipped', 0), errori=len(errori)))
    for e in errori:
        print(f"  ✗ {e}")
    return 1 if errori else 0
