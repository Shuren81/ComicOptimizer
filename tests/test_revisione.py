"""Test dei difetti trovati nella revisione della 4.2.4: originali mai persi, PDF con immagini girate,
doppioni falsi, controlli fermati o troppo lunghi, nomi strani, miniature vecchie, librerie grandi.
Uso, dalla cartella del progetto:

    venv/bin/python tests/test_revisione.py
"""
import os
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image  # noqa: E402


def fumetto(p, colore=(200, 0, 0), info=""):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    pagina = p + ".png"
    Image.new("RGB", (60, 90), colore).save(pagina)
    with zipfile.ZipFile(p, "w") as z:
        z.write(pagina, "01.png")
        if info:
            z.writestr("ComicInfo.xml", f"<ComicInfo>{info}</ComicInfo>")
    os.remove(pagina)
    return p


def test_sostituzione_non_riuscita(work):
    """os.replace fallisce (su Windows: file tenuto aperto): un fumetto intero deve restare sempre."""
    from comicoptimizer import config, workers
    vero, vero_cestino = os.replace, workers._trash_file_cross_platform

    def rotto(a, b):
        if a.endswith(".tmp"):
            raise PermissionError(13, "in uso")
        return vero(a, b)

    def lavora(p):
        fatto = []
        w = workers.ProcessingWorker([{"src": p, "lazy": True}])
        w.job_done.connect(fatto.append)
        w.run()
        return fatto[0]
    try:
        for modo in ("cancella", "cestino", "bak"):
            p = fumetto(os.path.join(work, modo, "Uno.cbz"))
            prima = open(p, "rb").read()
            config.SOSTITUZIONI["lavoro/cancella_originali"] = modo == "cancella"
            workers._trash_file_cross_platform = lambda x: modo == "cestino" and not os.remove(x)
            workers.os.replace = rotto
            s = lavora(p)
            workers.os.replace = vero
            resta = sorted(os.listdir(os.path.dirname(p)))
            assert len(s["errors"]) == 1, s
            if modo == "cancella":                     # l'originale non è stato toccato
                assert resta == ["Uno.cbz"] and open(p, "rb").read() == prima and not s["tolti"], resta
            else:                                      # l'originale è già via: resta il nuovo, intero, e si dice
                assert "Uno.cbz.tmp" in resta and s["tolti"] and "Uno.cbz.tmp" in s["errors"][0][1], (resta, s)
                assert zipfile.ZipFile(p + ".tmp").testzip() is None
                assert ("Uno.cbz.bak" in resta) == (modo == "bak")
        config.SOSTITUZIONI["lavoro/cancella_originali"] = True
        assert lavora(p := fumetto(os.path.join(work, "bene", "Due.cbz")))["done"] == 1
        assert os.listdir(os.path.dirname(p)) == ["Due.cbz"]
    finally:
        workers.os.replace, workers._trash_file_cross_platform = vero, vero_cestino
        config.SOSTITUZIONI.pop("lavoro/cancella_originali", None)


def test_pdf_immagini_girate(work):
    """Un'immagine coricata o capovolta nella pagina: il CBZ deve mostrarla come il PDF."""
    import pymupdf
    from comicoptimizer import pdf
    dritta, coricata = os.path.join(work, "a.jpg"), os.path.join(work, "r.jpg")
    im = Image.new("RGB", (600, 900), "white")
    im.paste((255, 0, 0), (0, 0, 600, 100))            # banda rossa in alto
    im.save(dritta)
    im.rotate(90, expand=True).save(coricata)
    doc = pymupdf.open()
    for nome, giro in ((dritta, 0), (coricata, 270), (dritta, 180)):
        pagina = doc.new_page(width=600, height=900)
        pagina.insert_image(pagina.rect, filename=nome, rotate=giro)
    doc.save(os.path.join(work, "t.pdf"))
    fuori = os.path.join(work, "pagine")
    os.mkdir(fuori)
    pdf.extract_pdf_pages(os.path.join(work, "t.pdf"), fuori)
    viste = []
    for n in sorted(os.listdir(fuori)):
        with Image.open(os.path.join(fuori, n)) as e:
            e = e.convert("RGB")
            rossa = lambda y: e.getpixel((e.width // 2, y))[1] < 90
            viste.append((e.width < e.height, rossa(20), rossa(e.height - 20)))
    assert viste == [(True, True, False), (True, True, False), (True, False, True)], viste
    with open(dritta, "rb") as a, open(os.path.join(fuori, sorted(os.listdir(fuori))[0]), "rb") as b:
        assert a.read() == b.read(), "la pagina dritta si copia ancora senza perdite"


def test_doppioni_veri_e_falsi(work):
    from comicoptimizer import workers
    info = lambda anno: f"<Series>Batman</Series><Number>1</Number><Year>{anno}</Year>"
    vecchio = fumetto(os.path.join(work, "Batman 001.cbz"), (1, 1, 1), info(1940))
    nuovo = fumetto(os.path.join(work, "Batman 001_1.cbz"), (2, 2, 2), info(2011))
    copia = fumetto(os.path.join(work, "Batman 001_2.cbz"), (3, 3, 3), info(1940))
    controlli = {p: (True, p, 1) for p in (vecchio, nuovo, copia)}
    ris, _n, di = workers.classify([vecchio, nuovo, copia], controlli)
    assert di == {copia: vecchio} and ris[nuovo] == 1, (ris, di)


def test_controllo_non_finito(work):
    """«Ferma» o un disco lentissimo: il file resta «non controllato», non «danneggiato»."""
    from comicoptimizer import archives, library, utils, workers
    rar = os.path.join(work, "Sano.cbr")
    with open(rar, "wb") as f:
        f.write(b"Rar!\x1a\x07\x01\0" + b"x" * 5000)
    vero = archives.run_tool

    def fermato(cmd, **_k):                            # «Ferma» uccide il programma: esce con un errore
        utils.kill_tools(threading.get_ident())
        return subprocess.CompletedProcess(cmd, -9, b"", b"")

    def lento(cmd, timeout=None, **_k):
        assert timeout >= 600, timeout
        raise subprocess.TimeoutExpired(cmd, timeout)
    try:
        for finto in (fermato, lento):
            archives.run_tool = finto
            w, esiti = library.LibraryScanWorker(work, completo=True), []
            w.finished.connect(lambda ris, _f: esiti.append(ris))
            w.run()
            assert esiti == [{}] and rar not in workers._ANALYSIS_CACHE, (finto.__name__, esiti)
    finally:
        archives.run_tool = vero


def test_nomi_strani(work):
    from comicoptimizer.utils import get_natural_sort_key, run_tool
    from comicoptimizer.workers import ThumbWorker
    nomi = ["Vol 10.cbz", "Vol 1²3.cbz", "Vol ٣.cbz", "Vol 2.cbz"]
    assert sorted(nomi, key=get_natural_sort_key)[1:3] == ["Vol 2.cbz", "Vol 10.cbz"]
    for nome in ("@01.png", "-01.png"):
        cartella = os.path.join(work, nome[0] + "x")
        os.mkdir(cartella)
        Image.new("RGB", (60, 90), "red").save(os.path.join(cartella, nome))
        cb7 = cartella + ".cb7"
        assert run_tool(["7z", "a", "-t7z", cb7, "."], cwd=cartella, capture_output=True).returncode == 0
        copertine = []
        t = ThumbWorker(cb7)
        t.done.connect(lambda _p, d: copertine.append(d))
        t.run()
        assert copertine, nome


def test_jpeg2000(app, work):
    """Pagine .jp2 (e .avif), che Qt non legge: copertina, Pagine, Ripara e WebP, anche quando il WebP pesa di più."""
    import io
    from PyQt6.QtGui import QImage
    from comicoptimizer import editor, images, workers
    from comicoptimizer.utils import is_page_file

    def byte(formato, **altro):
        uscita = io.BytesIO()
        Image.effect_noise((400, 600), 80).convert("RGB").save(uscita, formato, **altro)
        return uscita.getvalue()
    leggera = byte("JPEG2000", quality_mode="rates", quality_layers=[200], irreversible=True)
    senza_ridotte = byte("JPEG2000", num_resolutions=1)
    xl = byte("JXL", quality=20)
    for dati in (leggera, senza_ridotte, xl, byte("AVIF")):
        if sys.platform != "darwin":                   # su Mac Qt le legge col sistema
            assert QImage.fromData(dati).isNull()      # se un giorno Qt le legge, per_qt non serve più
        assert QImage.fromData(images.per_qt(dati)).width() == 400
        assert QImage.fromData(images.per_qt(dati, 175)).height() in range(70, 176)
    png = byte("PNG")
    assert images.per_qt(png) is png and images.per_qt(b"rotta") == b"rotta"

    def crea(nome):
        p = os.path.join(work, nome)
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("01.jp2", leggera)
            z.writestr("02.jp2", senza_ridotte)
        return p
    copertine = []
    t = workers.ThumbWorker(crea("copertina.cbz"))
    t.done.connect(lambda _p, d: copertine.append(d))
    t.run()
    assert QImage.fromData(copertine[0]).width() == 400

    pagine = []
    for nome, dati in (("1.jp2", leggera), ("2.jp2", senza_ridotte)):
        pagine.append(os.path.join(work, nome))
        with open(pagine[-1], "wb") as f:
            f.write(dati)
    dlg = editor.AdvancedEditor("x.cbz", work, pagine)
    while dlg._da_caricare:
        dlg._carica_miniature()
    assert all(not w.img.pixmap().isNull() and w.img.pixmap().width() <= 140 for w in dlg.page_widgets)
    assert editor.PagePreview(pagine, 0)._pix.width() == 400
    dlg.deleteLater()

    vero_cestino, workers._trash_file_cross_platform = workers._trash_file_cross_platform, lambda p: False
    # gli altri nomi: le .jfif e .jpe sono JPG e Ripara le chiama così, le JPEG 2000 restano come sono
    p = os.path.join(work, "nomi.cbz")
    with zipfile.ZipFile(p, "w") as z:
        for i, est in enumerate((".jfif", ".JPE", ".j2k", ".jpx", ".jpf", ".j2c")):
            z.writestr(f"{i}{est}", byte("JPEG") if i < 2 else leggera)
    workers.ProcessingWorker(workers.prepare_comic(p), to_webp=False).run()
    with zipfile.ZipFile(p) as z:
        assert sorted(os.path.splitext(n)[1] for n in z.namelist() if is_page_file(n)) == \
            [".j2c", ".j2k", ".jpf", ".jpg", ".jpg", ".jpx"], z.namelist()

    # JPEG XL: convertita anche se il WebP pesa di più, come le JPEG 2000
    p = os.path.join(work, "xl.cbz")
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("01.jxl", xl)
        z.writestr("02.JXL", xl)
    workers.ProcessingWorker(workers.prepare_comic(p), to_webp=True).run()
    with zipfile.ZipFile(p) as z:
        nomi = [n for n in z.namelist() if is_page_file(n)]
        assert len(nomi) == 2 and all(n.endswith(".webp") for n in nomi), nomi
        assert z.getinfo(nomi[0]).file_size > len(xl)

    for webp, attesa in ((False, ".jp2"), (True, ".webp"), ("jpg", ".jpg")):
        p = crea(f"lavoro{attesa}.cbz")
        pw = workers.ProcessingWorker(workers.prepare_comic(p), to_webp=webp)
        esito = []
        pw.job_done.connect(esito.append)
        pw.run()
        assert esito[0]["done"] == 1, esito
        with zipfile.ZipFile(p) as z:
            nomi = [n for n in z.namelist() if is_page_file(n)]
            assert len(nomi) == 2 and all(n.endswith(attesa) for n in nomi), (webp, nomi)
            if webp is True:                           # il caso che conta: il WebP pesa di più, ma si tiene
                assert z.getinfo(nomi[0]).file_size > len(leggera)
    workers._trash_file_cross_platform = vero_cestino


def test_avvisi(app, work):
    """Gli elenchi negli avvisi: nome in grassetto, al massimo 8 e quanti altri, testo dell'utente mai come HTML."""
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer import main_window as mw, metadata_dialog as md
    from comicoptimizer.utils import avviso, elenco
    assert elenco(["Saga (2012) n. 1.cbz", ("(senza) <b>.cbz", ": male\npeggio")]) == (
        "- <b>Saga </b>(2012) n. 1.cbz<br>- <b>(senza) &lt;b&gt;.cbz</b>: male<br>peggio")
    testo = avviso("Manca «<Series>»:", [f"{i}.cbz" for i in range(11)])
    assert testo.startswith("Manca «&lt;Series&gt;»:<br><br>- <b>0.cbz</b>") and testo.endswith("<br>… e altri 3")
    assert testo.count("- <b>") == 8 and Qt.mightBeRichText(testo) and "altri" not in elenco(["a"] * 8)

    lib = os.path.join(work, "Comics")
    dove = lambda *c: os.path.join(lib, *c)
    assert mw.elenco_cartelle([dove("Saga"), dove("Saga"), dove("Image", "A & B"), lib, work], [lib, ""]) == (
        f"{lib}<br>- <b>Saga</b><br>- <b>{os.path.join('Image', 'A &amp; B')}</b><br><br>{work}")
    molte = mw.elenco_cartelle([dove(str(i)) for i in range(10)], [lib])
    assert molte.count("- <b>") == 8 and molte.endswith("<br>… e altre 2 cartelle")

    # Rinomina senza le info: una spiegazione sola, poi i file
    percorsi = []
    for i in range(10):
        percorsi.append(os.path.join(work, f"File {i}.cbz"))
        with zipfile.ZipFile(percorsi[-1], "w") as z:
            z.writestr("1.png", b"x")
    avvisi, vero = [], QMessageBox.warning
    QMessageBox.warning = staticmethod(lambda *a: avvisi.append(a[2]))
    d = md.MetadataDialog(percorsi)
    try:
        d.lista.selectAll()
        d.schema.setEditText("<Series>")
        d.rinomina()
    finally:
        QMessageBox.warning = vero
        d.deleteLater()
    assert len(avvisi) == 1 and avvisi[0].count("Mancano le info") == 1 and avvisi[0].endswith("… e altri 2"), avvisi


def test_pagine_in_parallelo(app, work):
    """Scala di grigi (anche come opzione, riparando) ed EPUB: più pagine insieme, ma in ordine e come una alla volta."""
    import io
    from PIL import Image
    from comicoptimizer import config, epub_export, images, workers
    from comicoptimizer.epub import epub_pages

    def crea(nome, tinta):
        p = os.path.join(work, nome)
        with zipfile.ZipFile(p, "w") as z:
            for i in range(24):                       # larghezza diversa per ogni pagina: si vede se si scambiano
                b = io.BytesIO()
                Image.new("RGB", (100 + i, 150), tinta(i)).save(b, "WEBP", quality=80)
                z.writestr(f"{i:03}.webp", b.getvalue())
        return p
    colore, neutro = (lambda i: (200, 10 * i, 30)), (lambda i: (9 * i, 9 * i, 9 * i))
    veri = workers.ProcessPoolExecutor
    creati = []
    workers.ProcessPoolExecutor = lambda *a, **k: creati.append(1) or veri(*a, **k)
    config.SOSTITUZIONI["lavoro/processi"] = 4
    try:
        for nome, tinta, grigi, opzione in (("Azione.cbz", colore, True, False), ("Opzione.cbz", neutro, False, True),
                                            ("Riparato.cbz", colore, False, False)):
            config.SOSTITUZIONI["lavoro/grigi"] = opzione
            p, creati[:] = crea(nome, tinta), []
            d = os.path.join(work, nome + "_una")
            os.makedirs(d)
            attese = []
            with zipfile.ZipFile(p) as z:
                for i, n in enumerate(sorted(z.namelist())):
                    z.extract(n, d)
                    fatta = images._prepare_page((os.path.join(d, n), os.path.join(d, f"u{i}"), False,
                                                  images.webp_quality(), 0, False, 2 if grigi else int(opzione)))[0]
                    attese.append(open(fatta, "rb").read())
            esito = []
            w = workers.ProcessingWorker([{"src": p, "lazy": True, "pages": 24, "grigi": grigi}])
            w.job_done.connect(esito.append)
            w.run()
            assert esito[0]["done"] == 1 and not esito[0]["errors"], esito
            with zipfile.ZipFile(p) as z:
                assert [z.read(n) for n in sorted(z.namelist()) if n.endswith(".webp")] == attese, nome
            assert bool(creati) == (grigi or opzione), "riparando e basta le pagine si copiano: niente processi"
        epub = epub_export.crea_epub(crea("Libro.cbz", colore), work)
        with zipfile.ZipFile(epub) as z:
            assert [Image.open(io.BytesIO(z.read(n))).width for n in epub_pages(epub)] == [100 + i for i in range(24)]
    finally:
        workers.ProcessPoolExecutor = veri
        config.SOSTITUZIONI.clear()


def test_un_solo_percorso(app, work):
    """La libreria e l'albero scrivono la stessa cartella in due modi (su Windows «C:/…» e «C:\\…»):
    nelle sottocartelle i fumetti devono avere lo stesso stato e il bollino delle info."""
    from comicoptimizer import library
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.main_window import MainWindow
    from PyQt6.QtCore import QSettings
    f = fumetto(os.path.join(work, "lib", "Batman", "Uno.cbz"), info="<Series>Batman</Series>")
    QSettings(*SETTINGS).setValue("librerie", [work.replace(os.sep, "/") + "//lib"])
    win = MainWindow()
    v = win.library
    scan = library.LibraryScanWorker(library.librerie())
    scan.finished.connect(lambda ris, _f: v.results.update(ris))
    scan.run()
    v.show_folder(os.path.dirname(f).replace(os.sep, "/"))
    QSettings(*SETTINGS).remove("librerie")
    assert v.paths == [f] and v._ha_info(f) is True, (v.paths, v.results)
    win._closing = True


def test_libreria_grande(app, work):
    """Miniature: le vecchie si tolgono, quelle in uso no; tante copertine non bloccano la finestra."""
    from comicoptimizer import library, workers
    from comicoptimizer.main_window import MainWindow
    n = library.ICONE_SUBITO + 150
    lib = os.path.join(work, "lib")
    os.mkdir(lib)
    primo = os.path.join(lib, "F 0000.cbz")
    for i in range(n):
        p = os.path.join(lib, f"F {i:04}.cbz")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("01.png", b"x")
        workers.ricorda_pagine(p, 1)
        os.makedirs(os.path.dirname(library.thumb_path(p)), exist_ok=True)
        Image.new("RGB", (280, 420), "red").save(library.thumb_path(p))
    vecchia = os.path.join(os.path.dirname(library.thumb_path(primo)), "vecchia.jpg")
    open(vecchia, "wb").close()
    fa = time.time() - 100 * library.GIORNO
    os.utime(vecchia, (fa, fa))
    win = MainWindow()
    v = win.library
    fine = time.time() + 10
    while os.path.exists(vecchia) and time.time() < fine:
        time.sleep(0.05)
    assert not os.path.exists(vecchia) and os.path.exists(library.thumb_path(primo))
    os.utime(library.thumb_path(primo), (fa, fa))
    v.show_folder(lib)                                 # mostrata adesso: torna «in uso»
    library.pulisci_miniature()
    assert os.path.exists(library.thumb_path(primo))
    rossa = lambda i: v.list.item(i).icon().pixmap(140, 210).toImage().pixelColor(70, 150).red() > 200
    assert v.list.count() == n and rossa(0) and not rossa(n - 1), "le ultime copertine arrivano dopo"
    while v._senza_icona and time.time() < fine:
        app.processEvents()
    assert rossa(n - 1) and not v._timer_icone.isActive() and not v._queue
    win._closing = True


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as cartella:
        os.environ["XDG_CACHE_HOME"] = os.path.join(cartella, "cache")   # miniature non nella cache vera
        from PyQt6.QtCore import QSettings, QStandardPaths
        from PyQt6.QtWidgets import QApplication
        QStandardPaths.setTestModeEnabled(sys.platform != "linux")
        app = QApplication([])
        app.setApplicationName("ComicOptimizer")
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(cartella, "cfg"))
        from comicoptimizer import history
        history.HISTORY_PATH = os.path.join(cartella, "rinomine.jsonl")
        for prova in (test_sostituzione_non_riuscita, test_pdf_immagini_girate, test_doppioni_veri_e_falsi,
                      test_controllo_non_finito, test_nomi_strani):
            os.mkdir(d := os.path.join(cartella, prova.__name__))
            prova(d)
            print("ok:", prova.__name__)
        os.mkdir(d := os.path.join(cartella, "jp2"))
        test_jpeg2000(app, d)
        os.mkdir(d := os.path.join(cartella, "avvisi"))
        test_avvisi(app, d)
        os.mkdir(d := os.path.join(cartella, "parallelo"))
        test_pagine_in_parallelo(app, d)
        os.mkdir(d := os.path.join(cartella, "percorsi"))
        test_un_solo_percorso(app, d)
        os.mkdir(d := os.path.join(cartella, "grande"))
        test_libreria_grande(app, d)
    print("TUTTO OK")
