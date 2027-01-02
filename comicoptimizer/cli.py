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
  CBZ, CBR, ZIP, RAR, CB7, 7Z, CBT, PDF and EPUB files, and folders of images
  (a folder that contains only images is one comic). Folders are read with
  all their subfolders.

What it does:
  without --webp  repairs the comics that need it and turns every format into
                  a clean CBZ (pages renumbered, ComicInfo.xml kept). Comics that
                  are already a good CBZ are left alone.
  with --webp     also converts the pages to WebP, much lighter. Comics already
                  in WebP are not compressed again.
  with --jpg      converts the pages to JPG instead, for readers that can't open
                  WebP. Pages already in JPG are copied as they are.
  Files that can't be read are reported as errors, and the original is not
  touched. A damaged archive that gives back only some of its pages is saved
  as a new CBZ with what could be read (NAME_1.cbz if the name is taken), the
  original stays where it is, and the run ends with exit code 3.

Safety:
  The new CBZ is written next to the original and checked (it opens, and it has
  every page) before anything else happens. Only then the original goes to the
  trash. Where there is no trash, as often on servers, the original is kept as
  NAME.bak, unless you use --delete-originals. A file is never overwritten: if
  the name is taken, the new one gets _1, _2...
  With --output-dir the new CBZ files go to another folder (with the same
  subfolders) and the originals are not touched at all: no trash, no .bak. A
  comic already done there with the same options is not done again.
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

  Every night at 3, from an AppImage: new files in another folder, originals
  untouched, a JSON report for your scripts:
    0 3 * * * /opt/ComicOptimizer-x86_64.AppImage --convert /comics/incoming --webp --output-dir /comics/ready --manifest /comics/ready/report.json

  On a server without trash, replacing the originals:
    ComicOptimizer --convert /comics/incoming --webp --delete-originals

  Lighter black-and-white pages (manga scans saved in color):
    ComicOptimizer --convert /comics/manga --grayscale

screen sizes for --side (long side of the screen, in pixels):
  1448 Kobo Clara, Kindle (2022 and later)   1680 Kobo Libra and Sage, Kindle Paperwhite (2024)
  1872 Kobo Elipsa      1920 phone, Full HD   2048 iPad 9.7", 10" tablets
  2480 Kindle Scribe    2732 iPad Pro 12.9", 4K monitor

exit codes:
  0  everything done         1  some comics failed, or can't be read (see the output)
  2  nothing to do, or wrong arguments
  3  no errors, but some damaged archives lost pages (originals kept, see the output)

the --manifest report (JSON):
  programma, data, totali (fumetti, ok, recuperati, errori, saltati, gia_a_posto),
  codice_uscita, and for every comic: originale, nuovo, esito (ok, recuperato,
  errore, saltato, gia_a_posto), pagine_attese, pagine_scritte, byte, sha256.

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
    p.add_argument("--jpg", action="store_true",
                   help="convert the pages to JPG instead of WebP (bigger files, for readers that can't open WebP)")
    p.add_argument("--side", "--lato", dest="lato", type=int, metavar="PX",
                   help="with --webp or --jpg: scale down pages bigger than PX pixels on their long side, keeping the "
                        "proportions (see the sizes below); 0 = never. Default: the one chosen in Options")
    p.add_argument("--quality", "--qualita", dest="qualita", type=int, choices=range(1, 101), metavar="1-100",
                   help="with --webp or --jpg: quality, 75 = small files, 85 = medium, 90+ = best for manga. "
                        "Default: the one chosen in Options")
    p.add_argument("--delete-originals", "--cancella-originali", dest="cancella", action="store_true",
                   help="delete the originals for good after the new comic is checked, instead of moving "
                        "them to the trash or keeping them as .bak")
    p.add_argument("--output-dir", dest="cartella", metavar="FOLDER",
                   help="write the new CBZ files here, with the same subfolders, and leave the originals "
                        "untouched (no trash, no .bak)")
    p.add_argument("--manifest", metavar="FILE.json",
                   help="write a JSON report of the run (see below); written to FILE.json.part first, then "
                        "renamed, so it is never half written")
    p.add_argument("--grayscale", "--grigi", dest="grigi", action="store_true",
                   help="save black-and-white pages stored in color in grayscale: lighter, same quality "
                        "(color pages stay in color)")
    a = p.parse_args(argv)
    if a.webp and a.jpg:
        p.error("--webp and --jpg don't go together: choose one")
    if a.cancella and a.cartella:
        p.error("--delete-originals and --output-dir don't go together: with --output-dir the originals stay")
    return a


def _dentro(p, cartella):
    return os.path.normcase(p).startswith(os.path.join(os.path.normcase(cartella), ""))


def _gia_in_uscita(p, percorsi, cartella):
    """--output-dir dentro una cartella di partenza: i CBZ già messi lì non sono fumetti da convertire."""
    return _dentro(p, cartella) and not any(
        p == a or (_dentro(p, a) and not _dentro(cartella, a)) for a in percorsi)


def _destinazione(p, percorsi, cartella):
    """Con --output-dir: il CBZ nuovo nella cartella scelta, con le sottocartelle di quella di partenza."""
    from .utils import cbz_target
    for a in percorsi:
        if os.path.isdir(a) and _dentro(p, a):
            return os.path.join(cartella, os.path.relpath(cbz_target(p), a))
    return os.path.join(cartella, os.path.basename(cbz_target(p)))


def main(argv):
    """Restituisce il codice di uscita: 0 tutto bene, 1 qualche errore, 2 niente da fare, 3 pagine perse."""
    from PyQt6.QtCore import QCoreApplication
    app = QCoreApplication(sys.argv[:1])              # i worker usano segnali Qt: serve, ma senza schermo
    if not lingua.carica():
        lingua.imposta(lingua.lingua_di_sistema())
    a = _argomenti(argv)
    if a.lato is not None:
        config.SOSTITUZIONI["webp/lato"] = a.lato
    if a.qualita is not None:
        config.SOSTITUZIONI["webp/qualita"] = a.qualita
    # sempre, anche spenta: la cancellazione definitiva scelta nelle Opzioni vale solo per la finestra
    config.SOSTITUZIONI["lavoro/cancella_originali"] = a.cancella
    config.SOSTITUZIONI["lavoro/trash"] = False       # senza cestino restano come .bak, come dice --help
    if a.grigi:
        config.SOSTITUZIONI["lavoro/grigi"] = True
    for h in logging.getLogger().handlers:            # sul terminale il log senza i dettagli di debug
        if type(h) is logging.StreamHandler:
            h.setLevel(logging.INFO)

    from .workers import ImportWorker, ProcessingWorker
    a.percorsi = [os.path.abspath(p) for p in a.percorsi]
    trovati, saltati = [], [(p, tr("non trovato")) for p in a.percorsi if not os.path.exists(p)]
    iw = ImportWorker([p for p in a.percorsi if os.path.exists(p)])
    iw.finished.connect(lambda ok, no: (trovati.extend(ok), saltati.extend(no)))
    iw.run()
    if a.cartella:
        a.cartella = os.path.abspath(a.cartella)
        trovati = [t for t in trovati if not _gia_in_uscita(t[0], a.percorsi, a.cartella)]
    from .cbz import file_status, scelto_jpg
    stati = {p: file_status(p) for p, _pagine in trovati}
    # come AZIONI senza selezione: niente doppioni né danneggiati, i CBZ a posto non si rifanno
    da_fare = [p for p, s in stati.items() if s in ((0, 1) if a.webp or a.jpg else (0,))
               or (a.jpg and s == 3 and not scelto_jpg(p))]   # già in WebP
    print(tr("{n} fumetti trovati, {m} da sistemare.", n=len(stati), m=len(da_fare)))
    gia = [p for p in stati if p not in da_fare]
    riepilogo = {}
    if da_fare:
        tasks = [{'src': p, 'lazy': True, 'loose_last': False, 'pages': 0} for p in da_fare]
        if a.cartella:
            for t in tasks:
                t.update(dest=_destinazione(t['src'], a.percorsi, a.cartella), tieni_originale=True)
        pw = ProcessingWorker(tasks, "jpg" if a.jpg else a.webp)
        pw.tieni_recuperati = True                    # pagine perse: l'originale resta, codice 3
        pw.ask_permission.connect(lambda *_: pw.set_permission('rename'))   # file già esistente: mai sovrascrivere
        pw.job_done.connect(riepilogo.update)
        pw.run()                                      # qui, non in un thread: il comando aspetta la fine
    del app
    errori = riepilogo.get('errors') or []
    recuperati = riepilogo.get('recuperati') or []
    riepilogo.setdefault('fumetti', []).extend(
        {'originale': p, 'esito': 'errore', 'errore': motivo} for p, motivo in saltati)
    codice = 1 if errori or saltati else 2 if not da_fare else 3 if recuperati else 0
    if da_fare:
        print(tr("Fatti: {fatti} · saltati: {saltati} · errori: {errori}",
                 fatti=riepilogo.get('done', 0), saltati=riepilogo.get('skipped', 0), errori=len(errori)))
    if riepilogo.get('gia_fatti'):
        print(tr("Già fatti con questi parametri, lasciati com'erano: {n}", n=riepilogo['gia_fatti']))
    for e in errori:
        print(f"  ✗ {e}")
    for p, motivo in saltati:
        print(f"  ✗ {p}: {motivo}")
    for nome, pagine in recuperati:
        print(f"  ⚠ {nome}: " + tr("pagine perse, salvate {pagine}; l'originale resta", pagine=pagine))
    if a.manifest:
        from .rapporto import crea_rapporto, scrivi_rapporto
        scrivi_rapporto(a.manifest, crea_rapporto(riepilogo, gia, codice))
    return codice
