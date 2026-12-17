"""Riga di comando, senza finestra (server, cron): ripara o converte i fumetti con lo stesso motore
della finestra (CBZ nuovo verificato, poi l'originale nel cestino). Le opzioni date qui valgono
solo per questo lancio: quelle scelte nella finestra Opzioni non cambiano."""

import argparse
import logging
import os
import sys

from . import config, lingua
from .lingua import tr


# l'aiuto della riga di comando è solo in inglese (scelta dell'autore: chi usa i server legge l'inglese)
_DESCRIZIONE = """\
Repair and convert comics without opening the window: for servers, NAS and cron jobs.
It uses the same engine as the window, with the same safety rules.

What it reads:
  CBZ, CBR, ZIP, RAR, CB7, 7Z, PDF and EPUB files, and folders of images
  (a folder that contains only images is one comic). Folders are read with
  all their subfolders.

What it does:
  without --webp  repairs the comics that need it and turns every format into
                  a clean CBZ (pages renumbered, ComicInfo.xml kept). Comics that
                  are already a good CBZ are left alone.
  with --webp     also converts the pages to WebP, much lighter. Comics already
                  in WebP are not compressed again.
  Files that can't be read are reported as errors, and the original is not
  touched.

Safety:
  The new CBZ is written next to the original and checked (it opens, and it has
  every page) before anything else happens. Only then the original goes to the
  trash. Where there is no trash, as often on servers, the original is kept as
  NAME.bak, unless you use --delete-originals. A file is never overwritten: if
  the name is taken, the new one gets _1, _2...
  The options given here apply only to this run: the settings chosen in the
  window (Options) are not changed."""

_ESEMPI = """\
examples:
  Repair a folder into clean CBZ files:
    ComicOptimizer --convert /comics/incoming

  Convert to WebP for a Kobo Clara (pages up to 1448 px), quality 85:
    ComicOptimizer --convert /comics/incoming --webp --side 1448 --quality 85

  Several folders and single files at once:
    ComicOptimizer --convert /comics/manga "/comics/One Shot.cbr" --webp

  Every night at 3, on a server without trash, from an AppImage:
    0 3 * * * /opt/ComicOptimizer-x86_64.AppImage --convert /comics/incoming --webp --delete-originals

screen sizes for --side (long side of the screen, in pixels):
  1448 Kobo Clara, Kindle (2022 and later)   1680 Kobo Libra and Sage, Kindle Paperwhite (2024)
  1872 Kobo Elipsa      1920 phone, Full HD   2048 iPad 9.7", 10" tablets
  2480 Kindle Scribe    2732 iPad Pro 12.9", 4K monitor

exit codes:
  0  everything done         1  some comics failed (see the output and the log)
  2  nothing to do, or wrong arguments

log file: {log}
Linux only (AppImage or from source): the Windows build has no console."""


def _argomenti(argv):
    from .logsetup import LOG_PATH
    p = argparse.ArgumentParser(prog="ComicOptimizer", description=_DESCRIZIONE,
                                epilog=_ESEMPI.format(log=os.path.abspath(LOG_PATH)),
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--convert", "--converti", dest="percorsi", nargs="+", metavar="PATH", required=True,
                   help="files or folders to work on (required)")
    p.add_argument("--webp", action="store_true",
                   help="convert the pages to WebP; without it the comics are only repaired as CBZ")
    p.add_argument("--side", "--lato", dest="lato", type=int, metavar="PX",
                   help="with --webp: scale down pages bigger than PX pixels on their long side, keeping the "
                        "proportions (see the sizes below); 0 = never. Default: the one chosen in Options")
    p.add_argument("--quality", "--qualita", dest="qualita", type=int, choices=range(1, 101), metavar="1-100",
                   help="with --webp: WebP quality, 75 = small files, 85 = medium, 90+ = best for manga. "
                        "Default: the one chosen in Options")
    p.add_argument("--delete-originals", "--cancella-originali", dest="cancella", action="store_true",
                   help="delete the originals for good after the new comic is checked, instead of moving "
                        "them to the trash or keeping them as .bak")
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
