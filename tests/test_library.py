"""Test della scheda Libreria (headless, su una libreria finta in una cartella temporanea). Uso:

    venv/bin/python tests/test_library.py
"""
import os
import shutil
import sys
import tempfile
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def attendi(app, condizione, secondi=20):
    fine = time.time() + secondi
    while time.time() < fine:
        app.processEvents()
        if condizione():
            return True
        time.sleep(0.01)
    return False


def cbz(path, colors):
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        for i, c in enumerate(colors):
            tmp = path + f".{i}.png"
            Image.new("RGB", (60, 90), c).save(tmp)
            z.write(tmp, f"{i + 1:03d}.png")
            os.remove(tmp)
    return path


def test_vista(app, lib):
    from comicoptimizer import library
    from comicoptimizer.main_window import MainWindow
    a = cbz(os.path.join(lib, "Batman", "Batman 01.cbz"), [(250, 0, 0)])
    b = cbz(os.path.join(lib, "Batman", "Batman 02.cbz"), [(0, 250, 0)])
    c = cbz(os.path.join(lib, "Robin", "Robin 01.cbz"), [(0, 0, 250)])
    open(os.path.join(lib, "Batman", "note.txt"), "w").write("non è un fumetto")

    win = MainWindow()
    v = win.library
    assert win.views.currentWidget() is v and v.root == "", "si parte dalla Libreria (vuota)"
    v.set_root(lib)
    assert v.paths == [], "nella cartella principale non ci sono fumetti sciolti"
    assert v.griglia.currentWidget() is v.vuota and "SCAFFALE VUOTO" in v.vuota.label.text()
    v.chk_sub.setChecked(True)
    assert v.paths == [a, b, c], v.paths
    assert v.griglia.currentWidget() is v.list
    v.chk_sub.setChecked(False)
    # «Solo CBR»: dalla cartella aperta in giù, senza bisogno del controllo della libreria
    cbr = [os.path.join(lib, "Batman", "Extra", "Batman 03.CBR"), os.path.join(lib, "Robin", "Robin 02.cbr")]
    for p in cbr:
        cbz(p, [(9, 9, 9)])
    v.filtro.setCurrentIndex([t for t, _s in library.FILTRI].index("Solo CBR"))
    assert v.paths == cbr, v.paths
    v.show_folder(os.path.join(lib, "Robin"))
    assert v.paths == cbr[1:], v.paths
    for p in cbr:
        for _ in range(100):                          # Windows: la miniatura può star ancora leggendo il file
            try:
                os.remove(p)
                break
            except PermissionError:
                app.processEvents()
                time.sleep(0.1)
    os.rmdir(os.path.dirname(cbr[0]))
    v.filtro.setCurrentIndex(0)
    v.show_folder(os.path.join(lib, "Batman"))
    assert v.paths == [a, b] and v.list.count() == 2
    # cestinata un'altra cartella (anche col nome che comincia uguale) si resta qui; questa, si torna alla radice
    from unittest import mock
    with mock.patch.object(library, "_trash_file_cross_platform", return_value=True), \
            mock.patch.object(library.QMessageBox, "question", return_value=library.QMessageBox.StandardButton.Yes):
        v._trash_folder(os.path.join(lib, "Bat"))
        assert v.folder == os.path.join(lib, "Batman"), v.folder
        v._trash_folder(os.path.join(lib, "Batman"))
        assert v.folder == lib, v.folder
    v.show_folder(os.path.join(lib, "Batman"))
    from PyQt6.QtCore import QBuffer
    from PyQt6.QtGui import QImage
    img, buf = QImage(40, 60, QImage.Format.Format_RGB32), QBuffer()
    img.fill(0xff0000)
    buf.open(QBuffer.OpenModeFlag.WriteOnly)
    img.save(buf, "PNG")
    prima = [v.list.item(i).icon().cacheKey() for i in range(2)]
    v._thumb_done(b, bytes(buf.data()))
    v._thumb_done(os.path.join(lib, "Altro.cbz"), bytes(buf.data()))   # non in griglia: niente
    dopo = [v.list.item(i).icon().cacheKey() for i in range(2)]
    assert dopo[0] == prima[0] and dopo[1] != prima[1], "la miniatura va solo sul suo fumetto"
    # pagine contate in un thread, una volta per file, poi salvate (non si riaprono gli archivi)
    from comicoptimizer import workers
    fine = time.monotonic() + 10
    while workers.pagine_note(b) is None and time.monotonic() < fine:
        app.processEvents()
        time.sleep(0.02)
    assert workers.pagine_note(a) == 1 and workers.pagine_note(b) == 1
    v._contatore.wait(5000)
    app.processEvents()
    assert os.path.exists(workers._pagine_path())
    workers.PAGINE.clear()
    workers._pagine_lette.clear()
    assert workers.pagine_note(b) == 1, "riletto dal file salvato"
    v.go_root()
    assert v.folder == lib and v.paths == [], "⌂ torna alla cartella principale"
    from PyQt6.QtCore import Qt
    indice = v.model.index(os.path.join(lib, "Batman"))
    assert v.model.data(indice, Qt.ItemDataRole.ToolTipRole) == "Batman", "nome intero della cartella"
    v.show_folder(os.path.join(lib, "Batman"))

    # colonne intere di copertine: lo spazio che avanza lo prende l'albero delle cartelle
    win.show()
    win.show_view(v)
    assert attendi(app, lambda: v.list.viewport().width() % v.list.gridSize().width() <= 8)
    assert v.griglia.minimumSizeHint().width() < 2 * v.list.gridSize().width(), "il testo della Libreria vuota va a capo"
    assert attendi(app, lambda: (v.list.viewport().height() - 8) % v.list.gridSize().height() == 0), \
        "in altezza righe intere di copertine"
    assert win.title_lbl.pixmap().width() < win.width(), "il banner sta nella finestra stretta"
    alta = win.height()
    v.go_root()                                        # niente fumetti sciolti: il disegno al posto della griglia
    assert v.griglia.currentWidget() is v.vuota
    win.refresh_grid()
    assert attendi(app, lambda: win.height() == alta), "anche col disegno la finestra è alta come con le copertine"
    v.show_folder(os.path.join(lib, "Batman"))
    win.move(0, -120)                                  # barra del titolo sopra lo schermo
    win._dentro_schermo()
    assert win.frameGeometry().top() < win._avail().top(), "all'apertura decide il sistema, non noi"
    win._posizionata = True                            # dopo il primo secondo
    win._dentro_schermo()
    assert attendi(app, lambda: win.frameGeometry().top() >= win._avail().top()), "torna dentro lo schermo"
    assert win.frameGeometry().height() <= win._avail().height() + 1
    win.hide()

    # file trascinati da fuori sull'albero: nella lista di lavoro, non spostati nella libreria
    from PyQt6.QtCore import QMimeData, QPointF, QUrl, Qt as _Qt
    from PyQt6.QtGui import QDropEvent
    md = QMimeData()
    md.setUrls([QUrl.fromLocalFile(c)])
    ev = QDropEvent(QPointF(5, 5), _Qt.DropAction.MoveAction, md, _Qt.MouseButton.LeftButton,
                    _Qt.KeyboardModifier.NoModifier)
    importati = []
    vero_import, win.import_paths = win.import_paths, importati.append
    v.eventFilter(v.tree.viewport(), ev)
    win.import_paths = vero_import
    assert importati == [[c]] and os.path.exists(c), importati
    from PyQt6.QtCore import QEvent

    class Interno:                                     # trascinato dentro il programma: si sposta, non si importa
        type = staticmethod(lambda: QEvent.Type.Drop)
        source = staticmethod(lambda: v.tree)
        mimeData = staticmethod(lambda: md)
        position = staticmethod(lambda: QPointF(5, 5))
        setDropAction = accept = staticmethod(lambda *a: None)
    spostati = []
    vero_sposta, v.sposta_in = v.sposta_in, lambda paths, d: spostati.append(paths)
    assert v.eventFilter(v.tree.viewport(), Interno()) is True
    assert attendi(app, lambda: spostati == [[c]]) and importati == [[c]], "non è un file nuovo"
    v.sposta_in = vero_sposta
    assert v.list.dragEnabled(), "i fumetti della griglia si trascinano (setMovement(Static) lo spegneva)"

    # spostamento vero: un fumetto e una cartella in un'altra cartella, con conferma e annullabile
    from PyQt6.QtWidgets import QDialog
    from comicoptimizer import history, metadata_dialog
    vera_conferma = metadata_dialog.ConfermaRinomina.exec
    metadata_dialog.ConfermaRinomina.exec = lambda self: QDialog.DialogCode.Accepted
    from PyQt6.QtWidgets import QMessageBox as _Box
    vero_info, _Box.information = _Box.information, staticmethod(lambda *a, **k: None)
    dest, cartella = os.path.join(lib, "Destinazione"), os.path.join(lib, "Da spostare")
    os.makedirs(dest)
    os.makedirs(cartella)
    fumetto = shutil.copy(c, os.path.join(lib, "Sciolto.cbz"))
    v.sposta_in([fumetto, cartella, dest], dest)        # dest dentro sé stessa: resta dov'è
    assert os.path.exists(os.path.join(dest, "Sciolto.cbz")) and os.path.isdir(os.path.join(dest, "Da spostare"))
    assert not os.path.exists(fumetto) and not os.path.exists(cartella) and os.path.isdir(dest)
    v.sposta_in([os.path.join(dest, "Da spostare")], os.path.join(dest, "Da spostare"))   # in sé stessa: niente
    win.undo_batch(history.batches()[0])
    assert os.path.exists(fumetto) and os.path.isdir(cartella), "si annulla dalla Cronologia"
    metadata_dialog.ConfermaRinomina.exec, _Box.information = vera_conferma, vero_info
    assert not os.path.exists(dest), "rimasta vuota dopo l'annullamento: nel cestino, come negli altri spostamenti"
    shutil.rmtree(cartella)
    os.remove(fumetto)

    # SELEZIONA TUTTO / DESELEZIONA, e AZIONI: con N selezionati "AZIONI (N)", senza selezione tutti i mostrati
    azioni, tutti = v.pulsanti["AZIONI"], v.pulsanti["SELEZIONA TUTTO"]
    v.list.clearSelection()
    assert azioni.text() == "AZIONI" and tutti.text() == "SELEZIONA TUTTO"
    tutti.click()
    assert len(v.selected()) == v.list.count() == 2 and azioni.text() == "AZIONI (2)"
    assert tutti.text() == "DESELEZIONA TUTTO"
    tutti.click()
    assert v.selected() == [] and azioni.text() == "AZIONI"

    menu_vivi = []

    def voci_azioni():
        m = QMenu()
        menu_vivi.append(m)                            # altrimenti Qt cancella le voci
        v._riempi_azioni(m)
        return {a.text(): a for a in m.actions() if a.text()}
    from PyQt6.QtWidgets import QMenu
    lavori = []
    vero_process = win.process_paths
    win.process_paths = lambda paths, webp, extra=None: lavori.append((paths, webp)) or extra and tenere.append(extra("x"))
    tenere = []
    voci_azioni()["Converti WebP (2)"].trigger()
    assert tenere == [{"tieni_jpg": True}], "senza selezione i JPG scelti apposta restano"
    assert lavori == [(v.paths, True)] and len(v.paths) == 2, lavori
    v.list.item(0).setSelected(True)
    voci_azioni()["Ripara/Converti CBZ (1)"].trigger()
    assert lavori[-1] == ([v.paths[0]], False)
    voci_azioni()["Converti WebP (1)"].trigger()
    assert lavori[-1] == ([v.paths[0]], True) and len(tenere) == 1, "selezionato: torna in WebP"
    testi = list(voci_azioni())
    assert testi.index("Converti in JPG (1)") == testi.index("Converti WebP (1)") + 1, testi
    assert not any(t.startswith("Cestina doppioni") for t in voci_azioni()), "niente doppioni qui"
    win.process_paths = vero_process

    # selezione classica: il click sceglie solo quello, Ctrl+click aggiunge o toglie
    from PyQt6.QtTest import QTest
    from PyQt6.QtCore import Qt as _Qt2
    win.show()
    attendi(app, lambda: False, 0.2)
    clicca = lambda i, m=_Qt2.KeyboardModifier.NoModifier: QTest.mouseClick(
        v.list.viewport(), _Qt2.MouseButton.LeftButton, m, v.list.visualItemRect(v.list.item(i)).center())
    assert v.selected() == [v.paths[0]]
    clicca(1)
    assert v.selected() == [v.paths[1]], "il click sceglie solo il secondo"
    clicca(0, _Qt2.KeyboardModifier.ControlModifier)
    assert sorted(v.selected()) == sorted(v.paths), "Ctrl+click aggiunge"
    clicca(1, _Qt2.KeyboardModifier.ControlModifier)
    assert v.selected() == [v.paths[0]], "Ctrl+click di nuovo: lo toglie"
    win.hide()

    # apri cartella: pulsante e tasto destro aprono la cartella giusta nel gestore file
    from comicoptimizer import library as _lib
    aperte = []
    vero_apri = _lib.QDesktopServices.openUrl
    _lib.QDesktopServices.openUrl = lambda url: aperte.append(os.path.normpath(url.toLocalFile()))
    v.b_apri.click()
    next(a for a in v.list_menu().actions() if a.text() == "Apri la cartella del fumetto").trigger()
    _lib.QDesktopServices.openUrl = vero_apri
    assert aperte == [v.folder, os.path.dirname(v.paths[1])], aperte
    v.list.clearSelection()

    # menu col tasto destro: Unisci solo con 2 o più fumetti
    voci = lambda: [x.text() for x in v.list_menu().actions() if x.text()]
    v.list.item(0).setSelected(True)
    assert "Pagine" in voci() and "Unisci" not in voci(), voci()
    v.list.item(1).setSelected(True)
    assert "Unisci" in voci() and "Pagine" not in voci(), voci()
    v.list.clearSelection()

    # file trascinati: compare la lista di lavoro; svuotata, si torna alla Libreria
    info_aperta = []
    win.info_dopo_import = info_aperta.append          # la vera apre Info e rinomina (modale)
    win.import_paths([c])
    assert win.views.currentWidget() is win.work_tab
    assert attendi(app, lambda: c in win.cards)
    assert attendi(app, lambda: info_aperta == [[c]]), "dopo l'importazione: Info e rinomina dei nuovi"
    win.show_view(v)                                   # ← LIBRERIA: la lista resta, e si vede
    assert v.b_lavoro.isVisibleTo(v) and v.b_lavoro.text() == "OFFICINA (1) ▸"
    win.import_paths([c])                              # reimportato: già nella lista, ma Info e rinomina si riapre
    assert attendi(app, lambda: info_aperta == [[c], [c]]), info_aperta
    win.import_paths([b])                              # importato dopo, da solo: Info e rinomina con tutta la lista
    assert attendi(app, lambda: len(info_aperta) == 3), info_aperta
    assert info_aperta[-1] == [c, b], info_aperta
    win.rem(b)
    win.show_view(v)
    v.b_lavoro.click()
    assert win.views.currentWidget() is win.work_tab
    class XdelSistema:                                 # la X vera: chiusura chiesta dal sistema
        accettata = True
        spontaneous = staticmethod(lambda: True)
        def ignore(self): self.accettata = False
    x = XdelSistema()
    win.closeEvent(x)
    assert not x.accettata and win.views.currentWidget() is v and not win._closing, "X nel Lavoro → Libreria"
    win.show_view(win.work_tab)
    assert win.views.currentWidget() is win.work_tab and "Torna alla lista di lavoro" in voci()
    # tasto destro su una card non selezionata: la seleziona e mostra il menu
    from PyQt6.QtCore import QPoint
    from PyQt6.QtGui import QContextMenuEvent
    menu_aperti = []
    vero_exec, QMenu.exec = QMenu.__dict__["exec"], lambda self, *a: menu_aperti.append([x.text() for x in self.actions()])
    try:
        win.refresh_grid()
        app.sendEvent(win.cards[c], QContextMenuEvent(QContextMenuEvent.Reason.Mouse, QPoint(5, 5)))
    finally:
        QMenu.exec = vero_exec
    assert win.cards[c].selected and menu_aperti and "Sposta in libreria" in menu_aperti[0], menu_aperti
    assert win.btn_move.isVisibleTo(win)
    win.show_view(v)
    assert win.views.currentWidget() is v and c in win.cards, "← LIBRERIA non svuota la lista"
    # «Salva dati, converti e sposta»: un CBZ già a posto esce subito dalla lista, senza conversione
    win.sistema([c], {}, False)
    assert c not in win.cards and win.current_worker is None and not win._fuori_dopo
    # fuori dalla libreria e senza dove spostarlo (Mac nuovo, nessuna libreria): lo dice e il fumetto resta nella lista
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer import config
    solo = shutil.copy(c, os.path.join(os.path.dirname(lib), "Solo 01.cbz"))
    win.import_files([(solo, 1)])
    detti, radice, v.root = [], v.root, ""
    QMessageBox.exec = lambda self: detti.append(self.text() + self.informativeText()) or 0
    try:
        win.sistema([solo], {}, False)
        assert solo in win.cards and len(detti) == 1 and "Niente da convertire" in detti[0] \
            and "non hai ancora una libreria" in detti[0], detti
        v.root = radice                                # libreria aperta, ma spostamento spento
        win.sistema([solo], {}, False)
        assert solo in win.cards and "è spento" in detti[1], detti
        # «Apri le Opzioni»: accesa la libreria, il fumetto si sposta subito
        def apri(self):
            next(b for b in self.buttons() if b.text() == "Apri le Opzioni").click()
        QMessageBox.exec = apri
        mossi, vere_opzioni, vero_move = [], v.options, v.auto_move
        v.options = lambda: config.SOSTITUZIONI.update({"libreria/auto": True})
        v.auto_move = mossi.append
        win.sistema([solo], {}, False)
        assert solo not in win.cards and mossi[-1] == [solo], mossi
        v.options, v.auto_move = vere_opzioni, vero_move
    finally:
        del QMessageBox.exec
        config.SOSTITUZIONI.pop("libreria/auto", None)
        v.root = radice
    os.remove(solo)
    # con WebP acceso, un fumetto già in WebP non si riconverte: esce dalla lista e basta
    gia_webp = os.path.join(lib, "Robin", "Robin 02.cbz")
    shutil.copy(c, gia_webp)
    with zipfile.ZipFile(gia_webp, "a") as z:
        z.comment = b"ComicOptimizer 3.13.3 webp"
    win.import_files([(gia_webp, 1)])
    win.sistema([gia_webp], {}, True)
    assert gia_webp not in win.cards and win.current_worker is None and not win._fuori_dopo
    os.remove(gia_webp)
    # a fine lavoro i fumetti riusciti escono dalla lista (gli altri restano)
    from PyQt6.QtWidgets import QMessageBox
    win.show()                                         # solo con la finestra visibile Qt rimostra le card
    win.import_files([(c, 1), (b, 1)])
    assert c in win.cards and b in win.cards
    app.processEvents()
    win.chk_notify.setChecked(False)
    win._fuori_dopo, win._job_outputs = True, [c, b]
    riepilogo = {'mode': 'repair', 'total': 1, 'done': 1, 'skipped': 0, 'errors': [], 'pages_kept': 0,
                 'recuperati': [], 'size_before': 0, 'size_after': 0, 'page_size': None, 'aborted': False,
                 'start': 0, 'elapsed': 0}
    QMessageBox.exec = lambda self: 0               # tolto con del: rimettere QMessageBox.exec lo romperebbe
    try:
        win._on_job_done(riepilogo)
    finally:
        del QMessageBox.exec
    assert c not in win.cards and b not in win.cards and not win._fuori_dopo
    # «Converti WebP» o «Ripara» dal menu: convertono e basta, anche con lo spostamento acceso
    from comicoptimizer import config
    fuori = shutil.copy(c, os.path.join(os.path.dirname(lib), "Fuori 01.cbz"))   # fuori dalla libreria
    config.SOSTITUZIONI["libreria/auto"] = True
    testi = []
    QMessageBox.exec = lambda self: testi.append(self.text()) or 0
    try:
        win._job_outputs = [fuori]
        win._on_job_done(riepilogo)
    finally:
        del QMessageBox.exec
        config.SOSTITUZIONI.pop("libreria/auto")
    assert os.path.exists(fuori), "niente spostamento fuori da «Salva dati, converti e sposta»"
    assert any("solo con «Salva dati, converti e sposta»" in t for t in testi), testi
    os.remove(fuori)
    app.processEvents()
    from comicoptimizer.card import ComicCard
    sole = [w for w in app.topLevelWidgets() if isinstance(w, ComicCard) and w.isVisible()]
    assert not sole, "le card tolte non diventano finestre a sé"
    win.hide()
    win.clear_all()
    assert win.views.currentWidget() is v

    # miniature: create in background e salvate in cache
    assert attendi(app, lambda: all(os.path.exists(library.thumb_path(p)) for p in (a, b)))
    assert attendi(app, lambda: not v._running)
    v.show_folder(os.path.join(lib, "Batman"))
    assert not v._queue, "alla seconda apertura le miniature vengono dalla cache"

    # refresh senza cambiamenti non ricostruisce la griglia (selezione e scorrimento restano)
    v.list.item(1).setSelected(True)
    v.refresh()
    assert v.selected() == [b]
    os.remove(b)
    v.refresh()
    assert v.paths == [a] and v.selected() == []

    # i dati che trascinando arrivano all'albero sono i percorsi dei fumetti
    v.list.item(0).setSelected(True)
    urls = v.list.mimeData(v.list.selectedItems()).urls()
    assert [os.path.normpath(u.toLocalFile()) for u in urls] == [a]

    # la X della finestra principale chiude anche Info e rinomina; con modifiche non salvate chiede
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer.metadata_dialog import MetadataDialog
    d = MetadataDialog([a], win)
    d.setModal(True)
    d.show()
    d.pending = {a: {"Series": "x"}}                   # una modifica non salvata
    risposte, vera_domanda = ["No"], QMessageBox.question
    QMessageBox.question = staticmethod(lambda *x, **k: getattr(QMessageBox.StandardButton, risposte[0]))
    win.show()
    assert attendi(app, lambda: app.activeModalWidget() is d)
    win.close()
    assert d.isVisible() and win.isVisible() and not win._closing, "No: resta tutto aperto"
    risposte[0] = "Yes"
    v.stop()
    win.close()
    QMessageBox.question = vera_domanda
    assert not d.isVisible() and not win.isVisible() and win._closing, "Sì: si chiude tutto"


def test_controllo(app, lib):
    from comicoptimizer import library, workers
    a = cbz(os.path.join(lib, "Batman", "Batman 01.cbz"), [(250, 0, 0), (0, 250, 0)])
    b = os.path.join(lib, "Copie", "Batman 01 (1).cbz")
    os.makedirs(os.path.dirname(b))
    shutil.copy(a, b)                                 # stesso contenuto in un'altra cartella
    c = os.path.join(lib, "Rotto.cbz")
    open(c, "wb").write(b"PK\x03\x04 non uno zip vero")
    d = cbz(os.path.join(lib, "Robin 01.cbz"), [(0, 0, 250)])

    letture = []
    vero = workers.check_integrity
    workers.check_integrity = lambda p: (letture.append(p), vero(p))[1]
    try:
        def controlla():
            out = []
            w = library.LibraryScanWorker(lib, completo=True)   # conta le letture complete
            w.finished.connect(lambda res, fresh: out.append((res, fresh)))
            w.run()
            controlla.dupe_of = w.dupe_of
            return out[0]

        res, fresh = controlla()
        assert res == {a: 1, b: 4, c: 5, d: 1}, res
        assert sorted(fresh) == sorted([a, b, c, d]) and len(letture) == 4

        # seconda volta: niente da rileggere, anche dopo aver chiuso il programma (indice su disco)
        workers._ANALYSIS_CACHE.clear()
        workers.load_index()
        letture.clear()
        res, fresh = controlla()
        assert res == {a: 1, b: 4, c: 5, d: 1} and fresh == [] and letture == [], (res, fresh, letture)

        # un fumetto spostato (o rinominato) fuori dall'app non viene riletto
        e = os.path.join(lib, "Robin", "Robin 01 - Nuovo nome.cbz")
        os.makedirs(os.path.dirname(e))
        os.rename(d, e)
        res, fresh = controlla()
        assert res[e] == 1 and d not in res and fresh == [] and letture == [], (res, fresh, letture)

        # cambiato: si rilegge solo lui
        cbz(e, [(1, 2, 3)])
        res, fresh = controlla()
        assert fresh == [e] and letture == [e], (fresh, letture)
    finally:
        workers.check_integrity = vero

    # filtro della scheda: i doppioni di tutta la libreria, letti dal controllo
    from comicoptimizer.main_window import MainWindow
    win = MainWindow()
    v = win.library
    v.set_root(lib)
    v.results = res
    v.dupe_of = controlla.dupe_of
    assert v.dupe_of == {b: a}, v.dupe_of
    v.filtro.setCurrentIndex(2)
    assert v.paths == [a, b], "il doppione accanto al file che si tiene"
    assert "doppione di «Batman 01.cbz»" in v.list.item(1).toolTip()
    # AZIONI ▾ → Cestina doppioni: solo i doppioni (non la copia che si tiene), dopo la conferma
    from PyQt6.QtWidgets import QMenu, QMessageBox
    m = QMenu()
    v._riempi_azioni(m)
    voce = next(a for a in m.actions() if a.text().startswith("Cestina doppioni"))
    assert voce.text() == "Cestina doppioni (1)"
    import logging
    cestinati, vero_exec, vero_click, vero_cestino = [], QMessageBox.exec, QMessageBox.clickedButton, win.trash_files
    vero_info, avvisi, righe = QMessageBox.information, [], []
    QMessageBox.exec = lambda self: 0
    QMessageBox.clickedButton = lambda self: next(b for b in self.buttons() if b.text() == "Nel cestino")
    QMessageBox.information = staticmethod(lambda *a, **k: avvisi.append(a[2]))
    win.trash_files = lambda ps, avvisa=True: cestinati.extend(ps) or list(ps)
    presa = logging.Handler()
    presa.emit = lambda r: righe.append(r.getMessage())
    logging.getLogger().addHandler(presa)
    try:
        voce.trigger()
    finally:
        logging.getLogger().removeHandler(presa)
        QMessageBox.exec, QMessageBox.clickedButton = vero_exec, vero_click
        win.trash_files, QMessageBox.information = vero_cestino, vero_info
    assert cestinati == [b], cestinati
    # log e avviso: quale file è andato nel cestino e quale resta
    assert any("Doppione nel cestino" in r and b in r and a in r for r in righe), righe
    assert avvisi and "1 doppioni spostati nel cestino" in avvisi[0] and os.path.basename(b) in avvisi[0].replace("</b>", ""), avvisi
    # catena: d è doppione di b, che è doppione di a. b compare una volta sola (si cestinava due volte)
    d = shutil.copy(a, os.path.join(os.path.dirname(a), "Batman 01 (Digital).cbz"))
    v.results, v.dupe_of = {**res, d: 4}, {b: a, d: b}
    v.refresh(force=True)
    assert sorted(v.paths) == sorted([a, b, d]), v.paths
    os.remove(d)
    v.results, v.dupe_of = res, {b: a}
    v.cerca.setText("(1)")
    v.refresh(force=True)
    assert v.paths == [a, b], "la ricerca tiene tutto il gruppo"
    v.cerca.setText("robin")
    v.refresh(force=True)
    assert v.paths == []
    v.filtro.setCurrentIndex(3)
    v.cerca.clear()
    v.refresh(force=True)
    assert v.paths == [c] and "danneggiato" in v.list.item(0).toolTip()
    v.filtro.setCurrentIndex(4)                        # sani e senza ComicInfo (doppioni e rotti a parte)
    assert v.paths == [a, e], v.paths
    assert "senza info (ComicInfo)" in v.list.item(0).toolTip()
    assert v._ha_info(a) is False and v._ha_info(c) is None and v._ha_info("/non/controllato.cbz") is None

    # ricerca per nome: dalla cartella principale in tutta la libreria, altrimenti nella cartella aperta
    v.filtro.setCurrentIndex(0)
    v.go_root()
    v.cerca.setText("BATMAN 01")
    v.refresh(force=True)
    assert v.paths == [a, b], v.paths
    v.cerca.setText("robin nuovo")
    v.refresh(force=True)
    assert v.paths == [e], v.paths
    v.show_folder(os.path.join(lib, "Batman"))
    assert v.paths == [], "in una sottocartella cerca solo lì"
    v.cerca.clear()
    v.refresh(force=True)
    assert v.paths == [a]
    v.stop()
    win.close()


def test_icona_fissa(app, _work):
    """Copertine larghe, alte o strette: icona sempre della stessa misura, scritte allineate."""
    from PyQt6.QtCore import QSize
    from PyQt6.QtGui import QPixmap
    from comicoptimizer.library import THUMB_H, THUMB_W, icona_fissa
    # la fascia azzurra delle pagine a metà copertina
    pix = QPixmap(280, 420)
    pix.fill()
    azzurri = lambda img: sum(img.pixelColor(img.width() // 2, y).blue() > 200 and img.pixelColor(img.width() // 2, y).red() < 120
                              for y in range(img.height()))
    tela = lambda n: icona_fissa(pix, False, n).pixmap(THUMB_W * 2, THUMB_H * 2).toImage()
    assert azzurri(tela(0)) == 0 and azzurri(tela(24)) > 10
    for w, h in ((400, 300), (100, 400), (280, 420)):
        pix = QPixmap(w, h)
        pix.fill()
        icona = icona_fissa(pix)
        assert icona.availableSizes() == [QSize(THUMB_W * 2, THUMB_H * 2)], (w, h, icona.availableSizes())
    # bollino verde in alto a destra della copertina solo con le info
    pix = QPixmap(280, 420)
    pix.fill()
    angolo = lambda info: icona_fissa(pix, info).pixmap(THUMB_W * 2, THUMB_H * 2).toImage()
    verdi = lambda img: sum(img.pixelColor(x, y).name() == "#2e7d32"
                            for x in range(img.width() // 2, img.width()) for y in range(img.height() // 2))
    assert verdi(angolo(True)) > 100 and verdi(angolo(False)) == 0


def test_doppioni_e_indice(app, work):
    """Doppioni: si tiene la copia con le info. Indice: un disco staccato non perde i suoi controlli."""
    from comicoptimizer import workers
    grezzo = cbz(os.path.join(work, "Batman 01.cbz"), [(9, 9, 9)])
    sistemato = os.path.join(work, "Batman (2025) - #01 - Titolo lungo.cbz")
    shutil.copy(grezzo, sistemato)
    with zipfile.ZipFile(sistemato, "a") as z:
        z.writestr("ComicInfo.xml", "<ComicInfo><Series>Batman</Series></ComicInfo>")
    stesso = (True, "impronta", 3)
    res, n, dupe_of = workers.classify([grezzo, sistemato], {grezzo: stesso, sistemato: stesso})
    assert res[grezzo] == 4 and res[sistemato] == 3 and dupe_of == {grezzo: sistemato}, (res, dupe_of)
    # «Nome_1.cbz» (copia creata spostando) con pagine diverse è il doppione di «Nome.cbz»
    copia = os.path.join(work, "Batman (2025) - #01 - Titolo lungo_1.cbz")
    solo = os.path.join(work, "Robin_2.cbz")                     # senza «Robin.cbz»: non è un doppione
    res, n, dupe_of = workers.classify([sistemato, copia, solo], {sistemato: stesso, copia: (True, "altra", 3),
                                                                  solo: (True, "terza", 3)})
    assert dupe_of == {copia: sistemato} and res[solo] == 3, (res, dupe_of)

    staccato = os.path.join(work, "disco-staccato", "X.cbz")       # la cartella non c'è più
    cancellato = os.path.join(work, "cancellato.cbz")             # la cartella c'è, il file no
    workers._ANALYSIS_CACHE.update({staccato: ((1, 1), True, "s", 3, True, True),
                                    cancellato: ((1, 1), True, "s", 3, True, True)})
    workers.save_index()
    workers._ANALYSIS_CACHE.clear()
    workers.load_index()
    assert staccato in workers._ANALYSIS_CACHE and cancellato not in workers._ANALYSIS_CACHE
    workers._ANALYSIS_CACHE.clear()

    # indice della 3.9.0 (5 campi): vale come controllo completo, il ComicInfo si rilegge
    import json
    with open(workers._index_path(), "w") as f:
        json.dump({sistemato: [1, 2, True, "s", 3]}, f)
    workers.load_index()
    assert workers._ANALYSIS_CACHE[sistemato] == ((1, 2), True, "s", 3, None, True)
    workers._ANALYSIS_CACHE.clear()

    # controllo rapido: un download troncato si vede senza leggere le pagine
    from comicoptimizer.archives import check_quick
    troncato = os.path.join(work, "troncato.cbz")
    with open(sistemato, "rb") as f:
        dati = f.read()
    with open(troncato, "wb") as f:
        f.write(dati[:len(dati) // 2] + dati[-200:])   # metà file, ma l'indice dello ZIP c'è ancora
    assert check_quick(sistemato) and not check_quick(troncato)
    with open(troncato, "wb") as f:
        f.write(dati[:len(dati) - 300])                # download interrotto: manca la fine
    assert not check_quick(troncato)
    from comicoptimizer.library import disco_meccanico
    assert disco_meccanico(work) in (True, False)


def test_thread_finito(app, work):
    """Un thread che ha dato l'ultimo segnale ma sta ancora uscendo da run() non va eliminato: Qt chiuderebbe
    il programma ("QThread: Destroyed while thread is still running", visto alla fine di un controllo)."""
    from PyQt6.QtCore import QThread, pyqtSignal
    from comicoptimizer import workers

    class Lento(QThread):
        finished = pyqtSignal(list)

        def run(self):
            self.finished.emit([])
            time.sleep(0.5)                            # dopo l'ultimo segnale lavora ancora un po'

    t = Lento()
    t.finished.connect(lambda _x: workers.tieni_fino_alla_fine(t))
    t.start()
    assert attendi(app, lambda: t in workers._IN_CHIUSURA)
    assert not t.isFinished(), "ancora in run(): resta nella lista"
    assert t.wait(3000)
    workers.tieni_fino_alla_fine(QThread())            # al giro dopo i thread finiti escono dalla lista
    assert t not in workers._IN_CHIUSURA


def test_cartelle_vuote(app, work):
    from comicoptimizer.library import cartelle_vuote
    lib = os.path.join(work, "vuote", "lib")
    batman, dc = os.path.join(lib, "DC", "Batman"), os.path.join(lib, "DC")
    fuori = os.path.join(work, "vuote", "Download", "Fumetto")
    piena = os.path.join(lib, "Marvel", "Thor")
    for c in (batman, fuori, piena):
        os.makedirs(c)
    open(os.path.join(piena, "Thor 1.cbz"), "w").close()
    assert cartelle_vuote([batman, fuori, piena, lib], [lib]) == [dc, fuori], \
        "in libreria sale fino a DC (mai la libreria), fuori solo la cartella del fumetto, mai una piena"
    os.makedirs(os.path.join(dc, "Superman"))
    assert cartelle_vuote([batman], [lib]) == [batman], "in DC c'è altro (Superman): DC resta"
    from comicoptimizer import library
    scaricati = os.path.join(work, "vuote", "Scaricati")      # il fumetto stava da solo in Scaricati
    os.makedirs(scaricati)
    vero, library.cartelle_di_sistema = library.cartelle_di_sistema, lambda: [scaricati + os.sep]
    try:
        assert cartelle_vuote([scaricati], [lib]) == [], "le cartelle di sistema non vanno mai nel cestino"
    finally:
        library.cartelle_di_sistema = vero
    assert cartelle_vuote([os.path.abspath(os.sep)], []) == [], "mai la radice di un disco"
    assert all(vero()), "le cartelle di sistema si trovano"


def test_sposta(app, work):
    from PyQt6.QtWidgets import QDialog, QMessageBox
    from comicoptimizer import history, library, metadata_dialog
    from comicoptimizer.main_window import MainWindow
    assert library.cartella_da_schema("<Publisher>/<Series>", {"Publisher": "DC Comics", "Series": "batman"}) \
        == os.path.join("DC Comics", "Batman")
    assert library.cartella_da_schema("<Publisher>/<Series> (<Year>)", {"Series": "Robin"}) == "Robin"
    assert library.cartella_da_schema("<Publisher>/<Series>", {}) == ""

    lib, lavoro = os.path.join(work, "lib"), os.path.join(work, "da sistemare")
    os.makedirs(lib)
    ci = "<ComicInfo><Series>Batman</Series><Publisher>DC Comics</Publisher></ComicInfo>"

    def con_info(path, xml=ci):
        cbz(path, [(250, 0, 0)])
        with zipfile.ZipFile(path, "a") as z:
            z.writestr("ComicInfo.xml", xml)
        return path
    a = con_info(os.path.join(lavoro, "Batman 01.cbz"))
    gia = con_info(os.path.join(lib, "DC Comics", "Batman", "Batman 01.cbz"))   # stesso nome già in libreria
    senza = cbz(os.path.join(lavoro, "Senza info.cbz"), [(0, 0, 250)])
    dentro = con_info(os.path.join(lib, "Batman 02.cbz"))                    # già in libreria: resta

    avvisi = []
    QMessageBox.information = staticmethod(lambda *a, **k: avvisi.append(a[2]))
    win = MainWindow()
    v = win.library
    # il controllo (anche di una finestra delle prove prima) può finire adesso: il riepilogo resterebbe aperto
    type(v).report = lambda self: None
    v.set_root(lib)
    v.auto_move([a, senza, dentro])
    assert os.path.exists(a), "spostamento automatico spento: niente si muove"

    win.on_file_done(a, a, 2)                          # come a fine lavoro
    assert win._job_outputs == [a]
    # opzioni: più librerie (nome e cartella), schema di ognuna; i tasti valgono per lo schema cliccato
    from comicoptimizer import library
    from comicoptimizer.config import opzione
    from comicoptimizer.opzioni import Opzioni as OpzioniLibreria
    impostazione = lambda chiave: opzione("libreria/auto", False)
    manga = os.path.join(work, "manga")
    os.makedirs(manga)
    o = OpzioniLibreria(v)
    _r, nome, dove, schema = o.righe[0]
    assert not o.righe[1][0].isVisibleTo(o), "di serie una libreria sola"
    nome.setText("Comics")
    dove.setText(lib)
    schema.setText("<Publisher>/<Series>")
    o._attiva(schema)
    o.inverti("Publisher", schema)
    assert schema.text() == "<Series>", schema.text()
    schema.insert("/")
    o.inverti("Year", schema)
    o.inverti("Publisher", schema)
    assert schema.text() == "<Series>/<Year><Publisher>", schema.text()
    schema.setText("<Publisher>/<Series>")
    o.show()
    righe1 = o.righe[0][0].height()
    assert righe1 >= o.righe[0][0].sizeHint().height(), "aperta con una libreria: la riga non è schiacciata"
    alta = o.height()
    o.quante.setValue(2)
    assert o.righe[1][0].isVisibleTo(o) and (o.height() > alta or o._scorri.verticalScrollBar().maximum() > 0), \
        "la finestra si allunga con la riga nuova (o, già alta quanto lo schermo, scorre)"
    o.righe[1][1].setText("Manga")
    o.righe[1][2].setText(manga)
    o.righe[1][3].setText("<Writer>")
    o._attiva(o.unici[1])
    o.unici[1].setText("Unici ")
    o.inverti("Publisher", o.unici[1])
    o.auto.setChecked(True)
    from comicoptimizer.images import webp_quality
    assert o.qualita.currentData() == 85, "di serie il livello Medio, quello di prima"
    o.qualita.setCurrentIndex(0)
    o.accept()
    assert impostazione("auto") and library.librerie() == [lib, manga]
    assert library.info_libreria(manga)["nome"] == "Manga" and os.path.exists(os.path.join(manga, library.INFO_FILE))
    assert library.info_libreria(manga)["unici"] == "Unici <Publisher>" and library.info_libreria(lib)["unici"] == ""
    library.salva_info(manga, unici="")                # le prove dopo contano sullo schema normale
    assert v.schema() == "<Publisher>/<Series>"
    assert webp_quality() == 75 and OpzioniLibreria(v).qualita.currentIndex() == 0
    # valore a scelta: parte dalla voce di prima, si salva, e riaprendo si ritrova; i livelli pronti restano
    o = OpzioniLibreria(v)
    o.show()
    numero, lato = o.liberi[o.qualita], o.liberi[o.lato]
    assert not numero.isVisible() and not lato.isVisible()
    o.qualita.setCurrentIndex(o.qualita.count() - 1)
    o.lato.setCurrentIndex(o.lato.count() - 1)
    assert numero.isVisible() and numero.value() == 75 and lato.isVisible()
    numero.setValue(88)
    lato.setValue(1500)
    o.accept()
    assert webp_quality() == 88 and opzione("webp/lato", 0) == 1500
    o = OpzioniLibreria(v)
    assert o.liberi[o.qualita].value() == 88 and o.qualita.currentData() is None and o.liberi[o.lato].value() == 1500
    o.qualita.setCurrentIndex(0)
    o.lato.setCurrentIndex(0)
    o.accept()
    assert webp_quality() == 75 and opzione("webp/lato", 1) == 0
    # +Volume fra i campi delle cartelle: l'anno della serie fra parentesi, che sparisce se manca
    assert any(c == "Volume" for _e, c in OpzioniLibreria(v).bottoni)
    assert library.cartella_da_schema("<Series> (<Volume>)", {"Series": "Saga", "Volume": "2012"}) == "Saga (2012)"
    assert library.cartella_da_schema("<Series> (<Volume>)", {"Series": "Saga"}) == "Saga"
    v._riempi_scelta()
    assert [v.scelta.itemText(i) for i in range(v.scelta.count())] == ["Comics", "Manga"]
    v.scelta.setCurrentIndex(1)
    assert v.root == manga and v.schema() == "<Writer>"
    v.scelta.setCurrentIndex(0)
    assert v.root == lib

    # controllo rapido: parte senza chiedere, non legge le pagine, registra il ComicInfo.
    # Completo: avvisa che è lungo ("No" non lo avvia), rilegge anche i file già visti dal rapido
    from comicoptimizer import workers
    v.report = lambda: None                            # niente finestra di riepilogo nel test
    workers._ANALYSIS_CACHE.clear()
    m = cbz(os.path.join(manga, "M.cbz"), [(1, 1, 1)])
    domande = []
    vera_domanda = QMessageBox.question
    QMessageBox.question = staticmethod(lambda *a, **k: (domande.append(a[2]), QMessageBox.StandardButton.No)[1])
    letture = []
    vero_controllo = workers.check_integrity
    workers.check_integrity = lambda p: (letture.append(p), vero_controllo(p))[1]
    v.scan()
    assert domande == [] and v.scanner is not None
    v.scanner.wait()
    attendi(app, lambda: v.scanner is None)
    assert workers._IN_CHIUSURA, "il controllo finito resta in vita finché non esce da run()"
    assert letture == [], "il rapido non legge le pagine"
    assert workers._ANALYSIS_CACHE[m][4] is False and workers._ANALYSIS_CACHE[m][5] is False
    v.scan(completo=True)
    assert len(domande) == 1 and "molte ore" in domande[0] and v.scanner is None
    QMessageBox.question = vera_domanda
    workers.check_integrity = vero_controllo

    lento, vero_controllo = workers._integrity_and_signature, workers._integrity_and_signature
    vera_cache, library._cached = library._cached, lambda *a: False   # tutti da rileggere, anche se un altro
    #                                                    controllo ancora in corso li rimette in memoria o su disco
    workers._integrity_and_signature = lambda p, c=True: (time.sleep(3), lento(p, c))[1]   # fumetti enormi
    v.scan()
    assert v.scanner is not None and v.b_stop.isVisibleTo(v), "Ferma si vede solo durante il controllo"
    attendi(app, lambda: False, 0.3)
    inizio = time.time()
    v._stop_scan()
    library._cached = vera_cache
    assert attendi(app, lambda: v.scanner is None, 5) and time.time() - inizio < 1.5, \
        "Ferma controllo si ferma subito, senza aspettare i file in lettura"
    assert not v.b_stop.isVisibleTo(v)
    o = OpzioniLibreria(v)                             # "Controlla ora" / "Controllo completo…" dalle Opzioni
    o._controlla(True)
    assert o.controllo is True
    workers._integrity_and_signature = vero_controllo
    time.sleep(3)                                      # i controlli rimasti finiscono in background
    o = OpzioniLibreria(v)
    o.miniature.setCurrentIndex(2)
    o.inverti("Number", o.rinomina)
    o.rinomina.insert(" - ")
    o.inverti("Title", o.rinomina)
    o.accept()
    v.set_thumb_size()
    assert v.list.iconSize().width() == 180 and v.list.gridSize().width() == 204
    md = metadata_dialog.MetadataDialog([dentro], win)
    assert md.schema.currentText() == "<Number> - <Title>", md.schema.currentText()
    md.reject()
    v.auto_move([a, senza, dentro])
    nuovo = os.path.join(lib, "DC Comics", "Batman", "Batman 01_1.cbz")
    assert os.path.exists(nuovo) and not os.path.exists(a) and os.path.exists(gia), "mai sovrascrivere"
    assert os.path.exists(senza) and os.path.exists(dentro) and avvisi and "Senza info.cbz" in avvisi[-1]
    detto = next(a for a in avvisi if a.startswith("Spostati 1 fumetti."))
    assert f"{lib}<br>- <b>{os.path.join('DC Comics', 'Batman')}</b>" in detto and "li vedi ancora" not in detto, "a fine spostamento dice dove"

    # si annulla dalla cronologia come una rinomina
    metadata_dialog.ConfermaRinomina.exec = lambda self: QDialog.DialogCode.Accepted
    win.undo_batch(history.batches()[0])
    assert os.path.exists(a) and not os.path.exists(nuovo)

    # SPOSTA IN LIBRERIA dalla lista di lavoro: un fumetto già sistemato trascinato nella finestra
    win.import_files([(a, 1)])
    win.cards[a].selected = True
    win._update_sel_buttons()
    from PyQt6.QtWidgets import QMenu as _QMenu
    vero_exec = _QMenu.__dict__["exec"]
    _QMenu.exec = lambda self, *a: self.actions()[0].trigger()   # due librerie: dal menu, quella aperta
    win.btn_move.click()
    _QMenu.exec = vero_exec
    spostato = os.path.join(lib, "DC Comics", "Batman", "Batman 01_1.cbz")
    assert os.path.exists(spostato) and spostato in win.cards and a not in win.cards
    # durante uno spostamento il programma è occupato: niente altri lavori sugli stessi file
    occupato = []
    import shutil as _shutil
    vero_move = _shutil.move
    _shutil.move = lambda *x: (occupato.append(win._busy()), vero_move(*x))[1]
    da_spostare = os.path.join(work, "giro.cbz")
    vero_move(spostato, da_spostare)
    win._do_renames([(da_spostare, spostato)])
    _shutil.move = vero_move
    assert occupato == [True] and not win._busy(), occupato

    # fra due dischi: se cancellare la cartella di partenza si ferma a metà, la copia nuova resta
    QMessageBox.warning = lambda *a, **k: None
    serie, copia = os.path.join(work, "Serie"), os.path.join(lib, "Serie")
    os.makedirs(serie)
    for n in ("a.cbz", "b.cbz"):
        open(os.path.join(serie, n), "w").write("x")

    def rotto(da, a):
        _shutil.copytree(da, a)
        os.remove(os.path.join(da, "a.cbz"))          # metà originale già cancellata
        raise PermissionError("b.cbz in uso")
    _shutil.move = rotto
    win._do_renames([(serie, copia)])
    _shutil.move = vero_move
    assert sorted(os.listdir(copia)) == ["a.cbz", "b.cbz"], "la copia intera non va cancellata"
    _shutil.rmtree(serie)
    _shutil.rmtree(copia)

    # un file: copia a metà (disco pieno) tolta, l'originale resta
    def pieno(da, a):
        open(a, "w").write("mez")
        raise OSError("disco pieno")
    _shutil.move = pieno
    da_spostare = os.path.join(work, "giro.cbz")
    vero_move(spostato, da_spostare)
    win._do_renames([(da_spostare, spostato)])
    _shutil.move = vero_move
    assert os.path.exists(da_spostare) and not os.path.exists(spostato)
    vero_move(da_spostare, spostato)

    # AZIONI → Sistema tutti in libreria: tutti i fumetti della lista, nelle cartelle dello schema
    win.cards[spostato].selected = False
    from PyQt6.QtWidgets import QMenu
    m = QMenu()
    win._riempi_azioni(m)
    voce = next(x for x in m.actions() if x.text().startswith("Sistema tutti in libreria"))
    # due librerie: un sottomenu, prima quella aperta, poi le altre
    sotto = [x.text() for x in voce.menu().actions()]
    assert sotto == ["Comics (libreria aperta)", "", "Manga"], sotto
    ordinati, vero_reorder = [], v.reorder
    v.reorder = lambda *x: ordinati.append(x)
    voce.menu().actions()[0].trigger()
    voce.menu().actions()[2].trigger()
    v.reorder = vero_reorder
    assert voce.text() == f"Sistema tutti in libreria ({len(win.cards)})"
    assert ordinati == [(list(win.cards),), (list(win.cards), manga)], ordinati
    radice, v.root = v.root, ""
    m = QMenu()
    win._riempi_azioni(m)
    assert not next(x for x in m.actions() if x.text().startswith("Sistema tutti")).isEnabled(), "senza libreria"
    v.root = radice
    win.clear_all()

    # Riordina dalle info, dentro la libreria
    v.show_folder(lib)
    v.list.item(0).setSelected(True)
    assert v.selected() == [dentro]
    v.reorder()
    batman2 = os.path.join(lib, "DC Comics", "Batman", "Batman 02.cbz")
    assert os.path.exists(batman2) and not os.path.exists(dentro)
    # con le sottocartelle si vede ancora nella griglia, uguale a prima: il messaggio lo spiega
    v.chk_sub.setChecked(True)
    fuori_posto = os.path.join(lib, "Batman 02.cbz")
    os.rename(batman2, fuori_posto)
    v.show_folder(lib)
    v.reorder([fuori_posto])
    assert batman2 in v.paths and f"- <b>{os.path.join('DC Comics', 'Batman')}</b>" in avvisi[-1] and "li vedi ancora" in avvisi[-1], avvisi[-1]
    v.reorder([batman2])
    assert avvisi[-1] == "Niente da spostare: sono già nelle cartelle giuste.", avvisi[-1]
    v.chk_sub.setChecked(False)

    # Ordina in cartelle ▸ Manga: nell'altra libreria, con il suo schema (<Writer>); si annulla dalla Cronologia
    scritto = con_info(os.path.join(lib, "Akira 01.cbz"),
                       "<ComicInfo><Series>Akira</Series><Writer>Otomo</Writer></ComicInfo>")
    v.reorder([scritto, batman2], manga)
    in_manga = os.path.join(manga, "Otomo", "Akira 01.cbz")
    assert os.path.exists(in_manga) and not os.path.exists(scritto)
    assert attendi(app, lambda: scritto not in v.paths, 5), "esce dalla griglia della libreria aperta"
    assert os.path.exists(batman2) and "Batman 02.cbz" in avvisi[-1], "senza Writer resta, e lo dice"
    win.undo_batch(history.batches()[0])
    assert os.path.exists(scritto) and not os.path.exists(in_manga)
    # il pulsante ORDINA IN CARTELLE: con più librerie apre lo stesso menu, sotto il pulsante
    voci, vero_exec = [], _QMenu.__dict__["exec"]
    _QMenu.exec = lambda self, *a: voci.append([x.text() for x in self.actions()])
    v.ordina_da_pulsante(v.pulsanti["ORDINA IN CARTELLE"], [scritto])
    _QMenu.exec = vero_exec
    assert voci == [["Comics (libreria aperta)", "", "Manga"]], voci
    v.stop()
    win.close()


def test_volumi_unici(app, lib):
    """Senza numero e solo nella serie: nella cartella dei volumi unici. Una serie resta una serie."""
    from comicoptimizer.library import piano_spostamenti
    lib = os.path.join(lib, "unici")

    def f(dove, serie="", numero="", editore="Panini"):
        p = cbz(os.path.join(lib, dove), [(1, 2, 3)])
        with zipfile.ZipFile(p, "a") as z:
            z.writestr("ComicInfo.xml", f"<ComicInfo><Series>{serie}</Series><Number>{numero}</Number>"
                                        f"<Publisher>{editore}</Publisher></ComicInfo>")
        return p

    def dove(*paths, unici="Volumi unici (<Publisher>)"):
        piano, senza = piano_spostamenti(lib, "<Series> (<Publisher>)", paths, unici)
        return [os.path.relpath(os.path.dirname(n), lib) for _v, n in piano], senza
    UNICI = "Volumi unici (Panini)"
    omega = f("Omega (Panini)/Omega (2020).cbz", "Omega")
    assert dove(omega) == ([UNICI], []), "solo nella sua cartella: esce"
    assert dove(omega, unici="") == ([], []), "senza lo schema tutto come prima"
    assert dove(f("x/Horror 5.cbz", "Horror", "5"))[0] == ["Horror (Panini)"], "col numero è una serie"
    crisi = [f(f"Crisi/Crisi {n}.cbz", "Crisi") for n in "AB"]
    assert dove(*crisi)[0] == ["Crisi (Panini)"] * 2 and dove(crisi[0])[0] == ["Crisi (Panini)"], "due della stessa serie"
    f("Zero (Panini)/Altro nome.cbz")
    assert dove(f("x/Zero.cbz", "Zero"))[0] == ["Zero (Panini)"], "la cartella della serie ha già fumetti"
    blu = f(UNICI + "/Blu.cbz", "Blu")
    f(UNICI + "/Blu Notte.cbz", "Blu Notte")
    assert dove(blu) == ([], []), "già al suo posto; «Blu Notte» è un'altra serie"
    assert dove(f("x/Blu 2.cbz", "Blu"))[0] == ["Blu (Panini)"], "arriva il secondo: è una serie"
    assert dove(blu)[0] == [], "il secondo non è ancora nella cartella della serie"
    f("Blu (Panini)/Blu 2.cbz", "Blu")
    assert dove(blu)[0] == ["Blu (Panini)"], "e il primo lo segue, riordinandolo"
    vuoto = cbz(os.path.join(lib, "x", "Senza info.cbz"), [(1, 2, 3)])
    assert dove(vuoto) == ([], [vuoto]), "senza info resta dov'è"


def test_doppioni_per_libreria(app, lib):
    """Ogni libreria è indipendente: i doppioni si cercano solo al suo interno."""
    from comicoptimizer import library
    una, due = os.path.join(lib, "una"), os.path.join(lib, "due")
    a = cbz(os.path.join(una, "A.cbz"), [(1, 2, 3)])
    copia = cbz(os.path.join(una, "sotto", "Altro nome.cbz"), [(1, 2, 3)])
    cbz(os.path.join(due, "A.cbz"), [(1, 2, 3)])
    for radici, attesi in (([una, due], {copia: a}), ([due], {}), ([una, os.path.join(una, "sotto")], {copia: a})):
        esito = []
        w = library.LibraryScanWorker(radici)
        w.finished.connect(lambda res, _nuovi: esito.append(res))
        w.run()
        assert w.dupe_of == attesi, (radici, w.dupe_of)
        assert [p for p, s in esito[0].items() if s == 4] == list(attesi)


def test_doppioni_senza_cestino(app, lib):
    """Disco di rete: i doppioni si cancellano per sempre solo dopo la conferma, e solo se la copia che resta è buona."""
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer import main_window, workers
    f = lambda nome, pagine=2: cbz(os.path.join(lib, nome), [(i * 9, 0, 0) for i in range(pagine)]) or os.path.join(lib, nome)
    buono, doppio, catena = f("A.cbz"), f("A (1).cbz"), f("A (2).cbz")
    corto, lungo = f("B.cbz", 1), f("B.CBR", 3)
    rotto, sano = f("C.cbz"), f("C (1).cbz")
    with open(rotto, "r+b") as g:                     # una pagina rovinata: il controllo rapido non la vede
        g.seek(60)
        g.write(b"\xff" * 20)
    gemello = os.path.join(lib, "D (altra unità).cbz")
    os.link(f("D.cbz"), gemello)
    solo = f("E.cbz")
    tenuti = {doppio: buono, catena: doppio, lungo: corto, sano: rotto, gemello: os.path.join(lib, "D.cbz")}
    doppi = [doppio, catena, lungo, sano, gemello, solo]
    win = main_window.MainWindow()
    vero_cestino, vero_exec, vero_click = main_window._trash_file_cross_platform, QMessageBox.exec, QMessageBox.clickedButton
    vero_info, avvisi, scelta = QMessageBox.information, [], []
    main_window._trash_file_cross_platform = lambda p: False
    QMessageBox.exec = lambda self: 0
    QMessageBox.clickedButton = lambda self: (lambda t: next(b for b in self.buttons() if b.text() == t))(scelta.pop(0))
    QMessageBox.information = staticmethod(lambda *a, **k: avvisi.append(a[2]))
    try:
        scelta += ["Annulla", "Nel cestino", "Annulla"]
        win.cestina_doppioni(doppi, tenuti)           # niente; poi il cestino, che non c'è, e niente
        win.cestina_doppioni(doppi, tenuti)
        attendi(app, lambda: False, 0.3)
        assert all(map(os.path.exists, doppi)) and not avvisi, "senza conferma non si tocca niente"
        scelta += ["Nel cestino", "Cancella per sempre"]
        win.cestina_doppioni(doppi, tenuti)
        assert win._busy(), "un lavoro alla volta"
        assert attendi(app, lambda: avvisi, 20)
        assert [p for p in doppi if not os.path.exists(p)] == [doppio, catena], avvisi
        assert all(map(os.path.exists, set(tenuti.values()) - {doppio})) and not win._busy()
        assert "2 doppioni cancellati per sempre" in avvisi[0] and "4 lasciati" in avvisi[0], avvisi
        # stesso file da due unità di rete, senza che samefile se ne accorga: torna al suo posto
        x = f("F.cbz")
        vero_open = open
        w = workers.CancellaDoppioni([x], {x: buono})

        def sparito(p, *a, **k):
            if p == buono and not os.path.exists(x):
                raise FileNotFoundError(p)
            return vero_open(p, *a, **k)
        workers.open = sparito
        try:
            assert "stesso file" in w._cancella(x) and os.path.exists(x)
        finally:
            del workers.open
        # A di B e B di A: nessuna copia resterebbe
        assert workers.CancellaDoppioni([x, buono], {x: buono, buono: x})._cancella(x) and os.path.exists(x)
        assert not [n for n in os.listdir(lib) if ".doppione" in n]
    finally:
        main_window._trash_file_cross_platform, QMessageBox.exec = vero_cestino, vero_exec
        QMessageBox.clickedButton, QMessageBox.information = vero_click, vero_info
    win.library.stop()
    win.close()


def test_doppioni_in_trash(app, lib):
    """Doppioni nella cartella TRASH della libreria: stesse sottocartelle, mai sovrascrivendo, non si ricontrollano
    né si reimportano, e la Cronologia li riporta indietro."""
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer import history, library, main_window, workers
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.main_window import MainWindow
    buono = cbz(os.path.join(lib, "Serie", "A.cbz"), [(1, 2, 3)])
    doppio = cbz(os.path.join(lib, "Serie", "A (1).cbz"), [(1, 2, 3)])
    gia = cbz(os.path.join(lib, "TRASH", "Serie", "A (1).cbz"), [(9, 9, 9)])      # uno di prima, con lo stesso nome
    fuori = cbz(os.path.join(os.path.dirname(lib), "sciolti", "X.cbz"), [(1, 2, 3)])
    QSettings(*SETTINGS).setValue("librerie", [lib])
    win = MainWindow()
    vero_exec, vero_click, vero_info = QMessageBox.exec, QMessageBox.clickedButton, QMessageBox.information
    vero_cestino, domande, scelte = main_window._trash_file_cross_platform, [], ["Nel cestino", "Nella cartella TRASH"]
    main_window._trash_file_cross_platform = lambda p: False
    QMessageBox.exec = lambda self: domande.append([b.text() for b in self.buttons()]) or 0
    QMessageBox.clickedButton = lambda self: (lambda t: next(b for b in self.buttons() if b.text() == t))(scelte.pop(0))
    QMessageBox.information = staticmethod(lambda *a, **k: None)
    try:
        win.cestina_doppioni([doppio], {doppio: buono})
        assert "Nella cartella TRASH" not in domande[0] and "Nella cartella TRASH" in domande[1], \
            "TRASH si propone solo dove il cestino non c'è"
        QSettings(*SETTINGS).setValue("lavoro/trash", True)
        scelte.append("Nel cestino")
        win.cestina_doppioni([fuori], {fuori: buono})
        assert len(domande) == 3, "già abilitata: non si richiede"
    finally:
        QSettings(*SETTINGS).remove("lavoro/trash")
        main_window._trash_file_cross_platform = vero_cestino
        QMessageBox.exec, QMessageBox.clickedButton, QMessageBox.information = vero_exec, vero_click, vero_info
    messo = os.path.join(lib, "TRASH", "Serie", "A (1)_1.cbz")
    assert os.path.exists(messo) and os.path.exists(gia) and not os.path.exists(doppio) and os.path.exists(buono)
    assert os.path.exists(os.path.join(os.path.dirname(fuori), "TRASH", "X.cbz")), "fuori dalla libreria: accanto"
    assert library.list_comics(lib, True) == [buono], "TRASH non si controlla"
    assert library.list_comics(os.path.join(lib, "TRASH"), True) == [gia, messo], "aperta di proposito si vede"
    trovati = []
    w = workers.ImportWorker([lib])
    w.finished.connect(lambda validi, saltati: trovati.extend(p for p, _n in validi))
    w.run()
    assert trovati == [buono], trovati
    assert [dict(b["pending"]) for b in history.batches()[:2]] == [
        {fuori: os.path.join(os.path.dirname(fuori), "TRASH", "X.cbz")}, {doppio: messo}]

    # primo avvio: si chiede una volta sola. Abilitata, prende tutto quello che non ha un cestino
    cfg, chieste, risposta = QSettings(*SETTINGS), [], ["No, grazie"]
    QMessageBox.exec = lambda self: chieste.append(self.informativeText()) or 0
    QMessageBox.clickedButton = lambda self: next(b for b in self.buttons() if b.text() == risposta[0])
    vero_mw, vero_w = main_window._trash_file_cross_platform, workers._trash_file_cross_platform
    main_window._trash_file_cross_platform = workers._trash_file_cross_platform = lambda p: False
    try:
        win.proponi_trash()
        win.proponi_trash()
        assert len(chieste) == 1 and "RICORDATI DI SVUOTARLA" in chieste[0]
        orig = cbz(os.path.join(lib, "Serie", "B.cbr"), [(1, 2, 3)])
        assert not workers._togli_originale(orig) and os.path.exists(orig), "non abilitata: resta dov'è"
        cfg.remove("lavoro/trash")
        risposta[0] = "Abilita la cartella TRASH"
        win.proponi_trash()
        assert workers._togli_originale(orig) and not os.path.exists(orig)
        assert os.path.exists(os.path.join(lib, "TRASH", "Serie", "B.cbr"))
        altro = cbz(os.path.join(lib, "Serie", "C.v2.cbz"), [(1, 2, 3)])
        assert win.trash_files([altro]) == [altro] and os.path.exists(os.path.join(lib, "TRASH", "Serie", "C.v2.cbz"))
        cartella = os.path.join(lib, "Serie", "Vol. 1")
        os.makedirs(cartella)
        assert workers.in_trash(cartella) and os.path.isdir(os.path.join(lib, "TRASH", "Serie", "Vol. 1"))
    finally:
        QMessageBox.exec, QMessageBox.clickedButton = vero_exec, vero_click
        main_window._trash_file_cross_platform, workers._trash_file_cross_platform = vero_mw, vero_w
        cfg.remove("lavoro/trash")
    QSettings(*SETTINGS).remove("librerie")
    win.library.stop()
    win.close()


def main():
    work = tempfile.mkdtemp(prefix="comicopt_library_")
    try:
        os.environ["XDG_CACHE_HOME"] = os.path.join(work, "cache")   # miniature non nella cache vera
        from PyQt6.QtCore import QSettings
        from PyQt6.QtWidgets import QApplication
        app = QApplication([])
        app.setApplicationName("ComicOptimizer")
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
        from comicoptimizer import history
        history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")
        from comicoptimizer import main_window   # niente nel cestino vero: si cancella e basta
        main_window._trash_file_cross_platform = lambda p: (shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)) or True
        for prova in (test_vista, test_controllo, test_doppioni_e_indice, test_volumi_unici, test_doppioni_per_libreria, test_doppioni_senza_cestino, test_doppioni_in_trash, test_icona_fissa, test_thread_finito, test_cartelle_vuote,
                      test_sposta):
            cartella = os.path.join(work, prova.__name__)
            os.makedirs(cartella)
            prova(app, cartella)
            print("ok:", prova.__name__)
        print("TUTTO OK")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
