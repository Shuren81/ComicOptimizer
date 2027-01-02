"""Test dello Stop (importazione, analisi, estrazione) e del log nei processi di lavoro. Uso:

    venv/bin/python tests/test_stop.py
"""
import glob
import multiprocessing
import os
import sys
import tempfile
import threading
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()     # chiudendo, la finestra scrive nelle impostazioni

from PyQt6.QtWidgets import QApplication

from _finti import programma_finto


def slow_tool(work):
    """Finto 7z che ci mette 30 secondi: lo Stop deve fermarlo subito."""
    return programma_finto(work, "lento", "sleep 30\n", "time.sleep(30)")


def wait(thread, seconds=10):
    end = time.time() + seconds
    while thread.isRunning() and time.time() < end:
        QApplication.processEvents()
        time.sleep(0.02)
    QApplication.processEvents()


def test_kill_tools(work):
    from comicoptimizer import utils
    utils.find_tool = lambda name: slow_tool(work)
    done = []
    t = threading.Thread(target=lambda: done.append(utils.run_tool(["7z", "x", "a.cb7"]).returncode))
    t0 = time.time()
    t.start()
    time.sleep(0.3)
    utils.kill_tools(t.ident)
    t.join(5)
    assert done and done[0] != 0 and time.time() - t0 < 5        # fermato, non dopo 30 secondi


def test_prep_stop(work):
    """Stop durante l'estrazione: si ferma subito, niente temporanei, nessun lavoro dopo."""
    from comicoptimizer import utils, workers
    from comicoptimizer.config import TMP_PREFIX
    utils.find_tool = lambda name: slow_tool(work)
    paths = []
    for i in range(3):
        p = os.path.join(work, f"Fumetto {i}.cbr")
        open(p, "wb").write(b"Rar!\x1a\x07\x00 non vero")          # "RAR": si estrae con il finto 7z
        paths.append(p)
    before = set(glob.glob(os.path.join(tempfile.gettempdir(), TMP_PREFIX + "*")))
    bw = workers.BatchPrepWorker(paths, False)
    ready, cancelled = [], []
    bw.ready.connect(lambda t, m: ready.append(t))
    bw.cancelled.connect(lambda: cancelled.append(1))
    t0 = time.time()
    bw.start()
    time.sleep(0.5)
    bw.abort()
    wait(bw)
    assert cancelled == [1] and ready == [] and time.time() - t0 < 6, (cancelled, ready)
    after = set(glob.glob(os.path.join(tempfile.gettempdir(), TMP_PREFIX + "*")))
    assert after == before, after - before                         # temporanei cancellati
    assert all(os.path.exists(p) for p in paths)                   # originali intatti


def test_lazy_processing(work):
    """Sistema/Converti: ogni fumetto si estrae subito prima di convertirlo; i temporanei non si
    accumulano; il CBZ creato non viene ricontrollato da capo dall'analisi."""
    import shutil
    from comicoptimizer import workers
    from comicoptimizer.config import TMP_PREFIX
    from PIL import Image
    trash = os.path.join(work, "_cestino_lazy")
    os.makedirs(trash)
    workers._trash_file_cross_platform = lambda p: (shutil.move(p, trash), True)[1]
    paths = []
    for i in range(5):
        p = os.path.join(work, f"Lazy {i}.zip")
        with zipfile.ZipFile(p, "w") as z:
            for k in range(3):
                img = os.path.join(work, "_p.png")
                Image.new("RGB", (20, 30), (k * 80, i * 40, 0)).save(img)
                z.write(img, f"{k + 1}.png")
        paths.append(p)
    tmp_root = tempfile.gettempdir()
    peak = []
    real_prepare = workers.prepare_comic

    def counting(*a, **k):                                         # quante cartelle temporanee insieme
        peak.append(len(glob.glob(os.path.join(tmp_root, TMP_PREFIX + "*"))))
        return real_prepare(*a, **k)
    workers.prepare_comic = counting
    before = len(glob.glob(os.path.join(tmp_root, TMP_PREFIX + "*")))
    tasks = [{"src": p, "lazy": True, "pages": 3} for p in paths]
    done, stati = [], []
    pw = workers.ProcessingWorker(tasks)
    pw.job_done.connect(done.append)
    pw.status_msg.connect(stati.append)
    pw.run()
    workers.prepare_comic = real_prepare
    assert done[0]["done"] == 5 and not done[0]["errors"], done
    assert list(dict.fromkeys(s.split()[0] for s in stati)) == [f"[{i}/5]" for i in range(1, 6)], stati
    assert max(peak) - before <= workers.ProcessingWorker.PREFETCH + 1, peak   # mai tutti insieme
    assert len(glob.glob(os.path.join(tmp_root, TMP_PREFIX + "*"))) == before
    out = os.path.join(work, "Lazy 0.cbz")
    with zipfile.ZipFile(out) as z:
        assert sorted(z.namelist()) == ["0001.png", "0002.png", "0003.png"]
    assert workers._ANALYSIS_CACHE[out][1] is True                 # già verificato: niente secondo controllo
    calls = []
    real_check = workers.check_integrity
    workers.check_integrity = lambda p: (calls.append(p), real_check(p))[1]
    aw = workers.AnalysisWorker([out])
    aw.run()
    workers.check_integrity = real_check
    assert calls == []
    # un file che non si estrae: errore nel riepilogo, gli altri vanno avanti
    bad = os.path.join(work, "Rotto.cbz")
    open(bad, "wb").write(b"PK\x03\x04 rotto")
    ok = os.path.join(work, "Lazy 9.zip")
    shutil.copy(os.path.join(trash, "Lazy 1.zip"), ok)
    done = []
    pw = workers.ProcessingWorker([{"src": bad, "lazy": True}, {"src": ok, "lazy": True}])
    pw.job_done.connect(done.append)
    pw.run()
    assert done[0]["done"] == 1 and done[0]["errors"] == [("Rotto.cbz", "estrazione non riuscita")], done


def test_lazy_stop(work):
    """Stop durante la conversione con estrazioni in anticipo: si ferma subito, niente temporanei."""
    from comicoptimizer import utils, workers
    from comicoptimizer.config import TMP_PREFIX
    utils.find_tool = lambda name: slow_tool(work)
    paths = []
    for i in range(4):
        p = os.path.join(work, f"Lento {i}.cbr")
        open(p, "wb").write(b"Rar!\x1a\x07\x00 non vero")
        paths.append(p)
    before = set(glob.glob(os.path.join(tempfile.gettempdir(), TMP_PREFIX + "*")))
    pw = workers.ProcessingWorker([{"src": p, "lazy": True} for p in paths])
    done = []
    pw.job_done.connect(done.append)
    t0 = time.time()
    pw.start()
    time.sleep(0.5)
    pw.abort_now()
    wait(pw)
    assert done and done[0]["aborted"] and done[0]["done"] == 0 and time.time() - t0 < 6, done
    after = set(glob.glob(os.path.join(tempfile.gettempdir(), TMP_PREFIX + "*")))
    assert after == before, after - before
    assert all(os.path.exists(p) for p in paths)


def test_import_and_analysis_stop(work):
    from comicoptimizer import workers
    a = os.path.join(work, "A.cbz")
    with zipfile.ZipFile(a, "w") as z:
        z.writestr("1.png", b"x")
    # Stop prima ancora di cominciare: annullato, nessun risultato
    iw = workers.ImportWorker([a])
    got, cancelled = [], []
    iw.finished.connect(lambda ok, sk: got.append(ok))
    iw.cancelled.connect(lambda: cancelled.append(1))
    iw.abort()
    iw.run()
    assert cancelled == [1] and got == []
    # analisi fermata: il file controllato a metà non resta segnato come "danneggiato"
    aw = workers.AnalysisWorker([a])
    aw.cancelled.connect(lambda: cancelled.append(2))
    aw.abort()
    aw.run()
    assert cancelled == [1, 2] and a not in workers._ANALYSIS_CACHE


def test_window_stop(work):
    import comicoptimizer.main_window as mw
    infos = []
    mw.QMessageBox.information = lambda *x: infos.append(x[-1])
    w = mw.MainWindow()
    calls = []

    class FakePrep(mw.BatchPrepWorker):
        def start(self):                                            # "in corso": lo Stop lo trova
            pass

        def abort(self):
            calls.append("abort")
            self.cancelled.emit()
    mw.BatchPrepWorker = FakePrep
    w._run_prep([os.path.join(work, "x.cbr")], False, lambda t, m: calls.append("ready"))
    assert w._busy() and w.status_stack.currentIndex() == 1
    w.request_stop()
    assert calls == ["abort"] and not w._busy() and w.status_stack.currentIndex() == 0
    assert infos and "nessun fumetto è stato modificato" in infos[-1]
    w._closing = True


def test_errore_imprevisto(work):
    """Un errore nel controllo non lascia la finestra "in corso": un file strano si salta, il resto chiude il lavoro."""
    from comicoptimizer import library, workers
    a, b = (os.path.join(work, n) for n in ("Strano.cbz", "Sano.cbz"))
    for p in (a, b):
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("1.png", b"x")

    def controlla(p, completo=False):
        if p == a:
            raise ValueError("strano")
        return True, None, 1
    vera, vera_classe = workers._integrity_and_signature, workers.classify
    try:
        workers._integrity_and_signature = controlla
        for w in (workers.AnalysisWorker([a, b]), library.LibraryScanWorker(work)):
            esiti, fermati = [], []
            w.finished.connect(lambda ris, _x: esiti.append(ris))
            w.cancelled.connect(lambda: fermati.append(1))
            w.run()
            assert not fermati and b in esiti[0] and a not in esiti[0], (type(w), esiti)

        def rotta(*_a, **_k):
            raise RuntimeError("imprevisto")
        workers.classify = rotta
        for w in (workers.AnalysisWorker([b]), library.LibraryScanWorker(work)):
            fermati = []
            w.cancelled.connect(lambda: fermati.append(1))
            w.run()
            assert fermati == [1], type(w)
    finally:
        workers._integrity_and_signature, workers.classify = vera, vera_classe


def test_ferma_libreria_grande(work):
    """«Ferma» (o la chiusura) con migliaia di fumetti in attesa: finisce subito, l'indice si scrive una volta sola."""
    from comicoptimizer import library, workers
    for i in range(1000):
        open(os.path.join(work, f"{i:04d}.cbz"), "w").close()
    vera, salva, scritture, fatti, fermati = workers._integrity_and_signature, workers.save_index, [], [], []
    try:
        workers._integrity_and_signature = lambda p, completo=False: (True, None, 1)
        workers.save_index = lambda: scritture.append(1)
        w = library.LibraryScanWorker(work)

        def avanza(n, _t):
            fatti.append(n)
            if n == 1:
                time.sleep(0.5)                       # intanto gli altri finiscono: prima erano centinaia in un colpo
            elif n == 30:
                w.abort()
        w.progress.connect(avanza)
        w.cancelled.connect(lambda: fermati.append(1))
        w.run()
        assert fermati == [1] and len(fatti) <= 30 + w.THREADS * 4 and scritture == [1], (fermati, len(fatti), scritture)
    finally:
        workers._integrity_and_signature, workers.save_index = vera, salva


def test_chiusura_e_spostamenti(work):
    """Con gli originali a metà il programma non si chiude; mentre sposta, le finestre non rispondono."""
    import comicoptimizer.main_window as mw
    from PyQt6.QtCore import QTimer
    avvisi = []
    mw.QMessageBox.information = lambda *x: avvisi.append(x[-1])
    mw.QMessageBox.question = lambda *x: mw.QMessageBox.StandardButton.Yes
    w = mw.MainWindow()
    w.show()

    class Lento:
        def isRunning(self): return True
        def abort_now(self): pass
        def wait(self, _ms): return False
    w.current_worker = Lento()
    assert not w.close() and w.isVisible() and not w._closing and "riprova a chiudere" in avvisi[-1]
    w.current_worker = None

    coppie = []
    for i in range(3):
        vecchio = os.path.join(work, f"v{i}.cbz")
        open(vecchio, "wb").write(b"x")
        coppie.append((vecchio, os.path.join(work, f"n{i}.cbz")))
    visti = []
    QTimer.singleShot(0, lambda: visti.append((w.isEnabled(), w.close(), w.isVisible())))
    assert len(w._do_renames(coppie)) == 3
    assert visti == [(False, False, True)], visti
    assert w.isEnabled() and not w._spostando
    w._closing = True


def _child_handlers(q):
    import logging.handlers
    from comicoptimizer import logsetup
    q.put(sum(isinstance(h, logging.handlers.RotatingFileHandler) for h in logsetup._log_handlers))


def test_log_only_in_main():
    """I processi di lavoro non aprono il file di log (lo ruotavano cancellando quello dell'app)."""
    import logging.handlers
    from comicoptimizer import logsetup
    assert sum(isinstance(h, logging.handlers.RotatingFileHandler) for h in logsetup._log_handlers) == 1
    ctx = multiprocessing.get_context("spawn")
    q = ctx.Queue()
    p = ctx.Process(target=_child_handlers, args=(q,))
    p.start()
    n = q.get(timeout=30)
    p.join(30)
    assert n == 0, n


if __name__ == "__main__":
    app = QApplication([])
    with tempfile.TemporaryDirectory() as work:
        from comicoptimizer import history, utils
        history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")
        real_find = utils.find_tool
        test_kill_tools(work)
        test_prep_stop(work)
        test_lazy_stop(work)
        utils.find_tool = real_find
        test_lazy_processing(work)
        test_import_and_analysis_stop(work)
        for prova in (test_errore_imprevisto, test_ferma_libreria_grande, test_chiusura_e_spostamenti):
            os.makedirs(os.path.join(work, prova.__name__))
            prova(os.path.join(work, prova.__name__))
        test_window_stop(work)
        test_log_only_in_main()
    print("TUTTO OK")
