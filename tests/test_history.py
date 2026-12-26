"""Test della cronologia delle rinomine (annullabili anche dopo un riavvio) e del log. Uso:

    venv/bin/python tests/test_history.py
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication


def touch(work, name):
    p = os.path.join(work, name)
    open(p, "wb").write(b"x")
    return p


def test_registry(work):
    from comicoptimizer import history
    b1, b2 = history.new_batch(), history.new_batch()
    history.record(b1, "/a", "/A")
    history.record(b1, "/b", "/B")
    history.record(b2, "/c", "/C")
    history.record_undo(b1, "/a")
    with open(history.HISTORY_PATH, "a") as f:
        f.write('{"batch": rovinata\n')                        # riga a metà (es. corrente saltata)
    ops = history.batches()
    assert [op["id"] for op in ops] == [b2, b1]                 # dalla più recente
    assert ops[1]["pairs"] == [("/a", "/A"), ("/b", "/B")] and ops[1]["pending"] == [("/b", "/B")]
    # limite: solo le ultime 50 operazioni
    for i in range(60):
        history.record(f"x{i}", f"/{i}", f"/N{i}")
    history.prune()
    ops = history.batches()
    assert len(ops) == 50 and ops[0]["id"] == "x59" and ops[-1]["id"] == "x10"
    os.remove(history.HISTORY_PATH)


def test_after_restart(work):
    """Rinomina, "chiusura", nuova finestra: l'annullamento funziona dal registro su disco."""
    import comicoptimizer.main_window as mw
    from comicoptimizer import history
    a, b = touch(work, "naruto_1.cbz"), touch(work, "naruto_2.cbz")
    w = mw.MainWindow()
    batch = history.new_batch()
    # due passaggi nella stessa finestra: a → A → AA
    A, B = os.path.join(work, "Naruto 1.cbz"), os.path.join(work, "Naruto 2.cbz")
    AA = os.path.join(work, "Naruto - 001.cbz")
    w._do_renames([(a, A), (b, B)], batch)
    w._do_renames([(A, AA)], batch)
    w._closing = True                                           # "chiusura" (senza toccare il log vero)
    lines = [json.loads(x) for x in open(history.HISTORY_PATH)]
    assert [(x["old"], x["new"]) for x in lines] == [(a, A), (b, B), (A, AA)]   # scritto subito
    # "riavvio": una finestra nuova legge il registro
    w2 = mw.MainWindow()
    assert w2._undo_batch and w2._undo_batch["id"] == batch
    w2.import_files([(AA, 1)])
    w2.show()
    QApplication.processEvents()
    assert w2.btn_undo_rename.isVisible()
    # B è stato spostato nel frattempo: si salta con un avviso, gli altri tornano indietro
    os.makedirs(os.path.join(work, "altrove"))
    os.rename(B, os.path.join(work, "altrove", "Naruto 2.cbz"))
    warns = []
    mw.QMessageBox.warning = lambda *x: warns.append(x[-1])
    # la conferma elenca i nomi; dicendo no non cambia niente
    viste = []
    testo = lambda d: "\n".join(d.elenco.item(i).text() for i in range(d.elenco.count()))
    mw.ConfermaRinomina.exec = lambda self: viste.append(testo(self)) or 0
    assert w2.undo_rename() is None and os.path.exists(AA) and not os.path.exists(a) and not warns
    assert "Naruto - 001.cbz" in viste[0] and "→ " + os.path.basename(a) in viste[0]
    assert "Naruto 1.cbz" not in viste[0], "con più passaggi si vede solo il risultato"
    mw.ConfermaRinomina.exec = lambda self: 1
    assert w2.undo_rename() is None and os.path.exists(a) and not os.path.exists(AA)
    assert len(warns) == 1 and "Naruto 2.cbz" in warns[0]
    assert a in w2.cards                                        # la card segue il nome
    op = history.batches()[0]
    assert op["pending"] == [(b, B)] and not w2.btn_undo_rename.isVisible()   # B non c'è più
    # tornato al suo posto: dalla Cronologia si annulla anche quello
    os.rename(os.path.join(work, "altrove", "Naruto 2.cbz"), B)
    assert w2.undo_batch(history.batches()[0]) == 1 and os.path.exists(b)
    assert history.batches()[0]["pending"] == []
    w2._closing = True


def test_dialog(work):
    import comicoptimizer.main_window as mw
    from comicoptimizer import history
    from comicoptimizer.dialogs import HistoryDialog
    c = touch(work, "tex.cbz")
    C = os.path.join(work, "Tex 001.cbz")
    batch = history.new_batch()
    w = mw.MainWindow()
    w._do_renames([(c, C)], batch)
    calls = []
    d = HistoryDialog(w, lambda op: (calls.append(op["id"]), w.undo_batch(op)))
    assert d.table.item(0, 3).text() == "annullabile (1)" and "tex.cbz → Tex 001.cbz" in d.table.item(0, 2).text()
    mw.ConfermaRinomina.exec = lambda self: 1
    d.table.cellWidget(0, 4).click()
    assert calls == [batch] and os.path.exists(c)
    assert d.table.item(0, 3).text() == "già annullata" and not d.table.cellWidget(0, 4).isEnabled()
    assert d.table.item(1, 3).text() == "già annullata"           # l'operazione del test precedente
    d.reject()
    # Annulla rinomina: con le caselle si ripristinano solo i file scelti (senza spunte, tutti)
    x, y = touch(work, "x.cbz"), touch(work, "y.cbz")
    X, Y = os.path.join(work, "X 1.cbz"), os.path.join(work, "Y 1.cbz")
    due = history.new_batch()
    w._do_renames([(x, X), (y, Y)], due)
    from PyQt6.QtCore import Qt

    def spunta_y(self):
        assert self.b_si.text() == "Ripristina tutti"
        riga = next(i for i in range(self.elenco.count()) if "Y 1.cbz" in self.elenco.item(i).text())
        self.elenco.item(riga).setCheckState(Qt.CheckState.Checked)
        assert self.b_si.text() == "Ripristina 1"
        return 1
    mw.ConfermaRinomina.exec = spunta_y
    assert w.undo_batch(next(op for op in history.batches() if op["id"] == due)) == 1
    assert os.path.exists(y) and os.path.exists(X) and not os.path.exists(x), "solo Y ripristinato"
    mw.ConfermaRinomina.exec = lambda self: 1          # senza spunte: tutti i rimasti
    assert w.undo_batch(next(op for op in history.batches() if op["id"] == due)) == 1 and os.path.exists(x)
    w._closing = True


def test_log_rotation():
    import logging.handlers
    from comicoptimizer import logsetup
    h = [x for x in logsetup._log_handlers if isinstance(x, logging.handlers.RotatingFileHandler)]
    assert h and h[0].maxBytes == 2_000_000 and h[0].backupCount == 3
    assert h[0].rotator is logsetup.ruota_copiando


def test_log_oltre_i_2_mb_su_windows(work):
    """Il log è aperto anche da faulthandler: Windows non lo rinomina, ma le righe dopo la rotazione ci sono."""
    import logging.handlers
    from comicoptimizer import logsetup
    file = os.path.join(work, "pieno.log")
    h = logging.handlers.RotatingFileHandler(file, maxBytes=200, backupCount=3, encoding="utf-8")
    h.rotator = logsetup.ruota_copiando
    vero = os.rename

    def windows(da, a):
        if da == file:
            raise PermissionError(13, "file aperto da un altro")
        vero(da, a)
    os.rename = windows
    try:
        with open(file, "a", encoding="utf-8") as crash:
            for i in range(12):
                h.emit(logging.LogRecord("x", logging.INFO, "", 0, f"riga {i:02d} " + "x" * 40, None, None))
            crash.write("crash\n")
    finally:
        os.rename = vero
        h.close()
    leggi = lambda f: open(f, encoding="utf-8").read()
    assert "riga 11" in leggi(file) and "\0" not in leggi(file) and leggi(file).endswith("crash\n")
    tutto = "".join(leggi(f"{file}{n}") for n in (".3", ".2", ".1", "") if os.path.exists(f"{file}{n}"))
    assert [f"riga {i:02d}" in tutto for i in range(12)] == [True] * 12, tutto


def test_spostamento_interrotto(work):
    """Copia fra due dischi interrotta (disco pieno): il file a metà si toglie, l'originale resta."""
    import shutil
    import comicoptimizer.main_window as mw
    from PyQt6.QtWidgets import QMessageBox
    old, new = touch(work, "Intero.cbz"), os.path.join(work, "altro disco", "Intero.cbz")

    def a_meta(da, a):
        open(a, "wb").write(b"mez")
        raise OSError(28, "No space left on device")
    w = mw.MainWindow()
    vero_move, shutil.move = shutil.move, a_meta
    vero_warn, QMessageBox.warning = QMessageBox.warning, staticmethod(lambda *a: None)
    try:
        assert w._do_renames([(old, new)]) == []
    finally:
        shutil.move, QMessageBox.warning = vero_move, vero_warn
    assert os.path.exists(old) and not os.path.exists(new), "niente copia a metà, originale al suo posto"
    w._closing = True


if __name__ == "__main__":
    app = QApplication([])
    with tempfile.TemporaryDirectory() as work:
        from comicoptimizer import history
        history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")
        test_registry(work)
        test_after_restart(work)
        test_dialog(work)
        test_spostamento_interrotto(work)
        test_log_rotation()
        test_log_oltre_i_2_mb_su_windows(work)
    print("TUTTO OK")
