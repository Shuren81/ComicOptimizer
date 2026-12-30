"""Test del comportamento su macOS, simulato (headless, gira su Linux). Uso:

    venv/bin/python tests/test_platform.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication


def touch_exe(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").close()
    os.chmod(path, 0o755)
    return path


def test_find_tool(work):
    from comicoptimizer import utils
    utils.IS_WIN, utils.IS_MAC, utils.RES_DIR = False, True, work
    brew_7zz = touch_exe(os.path.join(work, "brew", "7zz"))
    utils.shutil.which = lambda n: brew_7zz if n == "7zz" else None   # niente "7z" nel PATH

    utils._TOOL_CACHE.clear()
    assert utils.find_tool("7z") == brew_7zz          # 7-Zip di Homebrew/ufficiale: "7zz"
    assert utils.find_tool("unrar") is None
    bundled = touch_exe(os.path.join(work, "bin", "7z"))
    utils._TOOL_CACHE.clear()
    assert utils.find_tool("7z") == bundled            # quello incluso nell'app ha la precedenza
    os.remove(bundled)
    utils.IS_MAC = False
    utils._TOOL_CACHE.clear()
    assert utils.find_tool("7z") == brew_7zz, "Linux col 7-Zip ufficiale (Fedora «7zip»): solo 7zz"
    utils._TOOL_CACHE.clear()


def test_log_path(work):
    from comicoptimizer import logsetup
    logsetup.IS_FROZEN, logsetup.IS_WIN, logsetup.IS_MAC = True, False, True
    os.environ["HOME"] = os.environ["USERPROFILE"] = work
    path = os.path.normpath(logsetup._log_file_path())
    assert path == os.path.join(work, "Library", "Logs", "ComicOptimizer", "comicoptimizer.log"), path


def test_check_deps():
    """All'avvio: niente se c'è tutto; con un gestore pacchetti propone «Installa ora», sul Mac il sito."""
    import comicoptimizer.main_window as mw
    from comicoptimizer import utils
    mostrati, vero_exec, vera_dip, veri_cmd = [], mw.QMessageBox.exec, utils.dipendenze_mancanti, utils.comandi_installazione
    mw.QMessageBox.exec = lambda box: mostrati.append((box.text(), box.informativeText(),
                                                       [b.text() for b in box.buttons()])) or 0
    try:
        w = mw.MainWindow()
        utils.dipendenze_mancanti = lambda: ([], [])
        w.check_deps()
        assert mostrati == [], mostrati
        utils.IS_MAC = utils.IS_WIN = False
        utils.dipendenze_mancanti = lambda: (["unrar"], [])
        utils.comandi_installazione = lambda p, l: veri_cmd(p, l, lambda g: g == "apt")
        w.check_deps()
        testo, info, pulsanti = mostrati.pop()
        assert "unrar" in testo and "Installa ora" in pulsanti and "Più tardi" in pulsanti, pulsanti
        utils.IS_MAC = True
        utils.dipendenze_mancanti = lambda: (["7z"], [])
        w.check_deps()
        testo, info, pulsanti = mostrati.pop()
        assert "brew install sevenzip" in info and "Apri il sito" in pulsanti, (info, pulsanti)
        w._closing = True
    finally:
        mw.QMessageBox.exec, utils.dipendenze_mancanti = vero_exec, vera_dip
        utils.comandi_installazione = veri_cmd
        utils.IS_MAC = utils.IS_WIN = False


def test_installa_mancanti():
    from comicoptimizer import utils
    from comicoptimizer import main_window as mw
    from comicoptimizer.opzioni import Opzioni
    utils.IS_MAC = utils.IS_WIN = False
    c = lambda *gestori: (lambda n: n in gestori)
    assert utils.comandi_installazione(["7z", "unrar"], [], c("apt", "dnf"), lambda n: True) == \
        [["pkexec", "apt", "install", "-y", "p7zip-full", "unrar"]], "il primo gestore presente"
    # Debian: unrar sta in non-free (spento): si installa unar, libero, che legge anche i RAR5
    assert utils.comandi_installazione(["unrar"], [], c("apt"), lambda n: False) == [["pkexec", "apt", "install", "-y", "unar"]]
    assert utils.comandi_installazione(["unrar"], [], c("dnf")) == [["pkexec", "dnf", "install", "-y", "unar"]]
    assert utils.comandi_installazione(["7z"], [], c("dnf")) == [["pkexec", "dnf", "install", "-y", "7zip"]], "Fedora 44"
    assert utils.comandi_installazione(["unrar"], [], c("pacman")) == [["pkexec", "pacman", "-S", "--noconfirm", "unrar"]]
    assert utils.comandi_installazione(["7z"], [], c()) is None, "gestore sconosciuto: a mano"
    assert utils.comandi_installazione([], ["send2trash"], c()) == [[sys.executable, "-m", "pip", "install", "send2trash"]]
    utils.IS_MAC = True
    assert utils.comandi_installazione(["7z"], [], c("apt")) is None, "sul Mac niente apt"
    utils.IS_MAC = False

    mancano = [(["unrar"], [])]
    utils.dipendenze_mancanti = lambda: mancano[0]
    w = mw.MainWindow()
    o = Opzioni(w.library)
    assert o.dipendenze.text() == "7z ✓ · unrar ✗ · librerie ✓" and o.installa.isVisibleTo(o)
    mancano[0] = ([], [])
    o._mostra_dipendenze()
    assert not o.installa.isVisibleTo(o), "niente da installare: niente pulsante"

    # scheda «Ricerca online»: le chiavi delle fonti, salvate dove le legge la finestra di ricerca
    from PyQt6.QtCore import QSettings
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.ricerca import FONTI_RICERCA
    assert [o.schede.tabText(i) for i in range(o.schede.count())] == ["Generali", "Ricerca online"]
    assert set(o.chiavi) == {f["chiave_config"] for f in FONTI_RICERCA.values() if f["chiave_config"]}
    assert len(o.chiavi["comicvine_api_key"]) == 1 and len(o.chiavi["gcd_accesso"]) == 2
    # utente e password in due campi, salvati come "utente:password"; senza utente è un token
    for scritti, salvato in ((("  io ", " segre:ta "), "io:segre:ta"), (("", "un-token"), "un-token"), (("", ""), "")):
        o = Opzioni(w.library)
        for campo, testo in zip(o.chiavi["metron_accesso"], scritti):
            campo.setText(testo)
        o.accept()
        assert (QSettings(*SETTINGS).value("ricerca/metron_accesso") or "") == salvato
        campi = Opzioni(w.library).chiavi["metron_accesso"]
        assert [c.text() for c in campi] == [t.strip() for t in scritti]
        assert campi[1].echoMode() == campi[1].EchoMode.Password

    # sezione EPUB: spenta di partenza; accesa, la cartella si salva e deve esistere
    prima = {k: QSettings(*SETTINGS).value(k) for k in ("epub/cartella", "epub/cartella_fissa")}
    QSettings(*SETTINGS).remove("epub/cartella_fissa")
    o = Opzioni(w.library)
    assert not o.epub_fissa.isChecked() and not o.epub_cartella.isEnabled()
    o.epub_fissa.setChecked(True)
    assert o.epub_cartella.isEnabled()
    import tempfile
    from PyQt6.QtWidgets import QMessageBox
    work = tempfile.gettempdir()
    avvisi = []
    vero_avviso = QMessageBox.warning
    QMessageBox.warning = lambda *a: avvisi.append(a[2])
    o.epub_cartella.setText(os.path.join(work, "non-esiste"))
    o.accept()
    assert avvisi and QSettings(*SETTINGS).value("epub/cartella_fissa", False, type=bool) is False, "cartella che non c'è"
    o.epub_cartella.setText(work)
    o.accept()
    QMessageBox.warning = vero_avviso
    assert QSettings(*SETTINGS).value("epub/cartella_fissa", False, type=bool) and QSettings(*SETTINGS).value("epub/cartella") == work
    for k, v in prima.items():
        QSettings(*SETTINGS).remove(k) if v is None else QSettings(*SETTINGS).setValue(k, v)

    # schermo basso (offscreen: 800×600, come un secondo monitor piccolo): le Opzioni ci stanno, e scorrono
    o = Opzioni(w.library)
    o.show()
    schermo = o.screen().availableGeometry()
    assert o.frameGeometry().height() <= schermo.height() and o.y() >= schermo.top(), (o.frameGeometry(), schermo)
    assert o._scorri.verticalScrollBar().maximum() > 0, "il resto si raggiunge scorrendo"
    o.reject()

    # dalla Ricerca online: ✘ e «Inserisci la chiave…» aprono le Opzioni sulla scheda giusta
    from comicoptimizer import metadata_dialog as md
    QSettings(*SETTINGS).setValue("ricerca/fonte", "ComicVine")
    s = md.SearchDialog("Batman 1", {}, w)
    assert s.icona_chiave.text() == "✘" and not s.b_chiave.isHidden()
    aperte = []
    Opzioni.exec = lambda self: aperte.append(self.schede.tabText(self.schede.currentIndex())) or \
        md.salva_chiave("comicvine_api_key", "k") or 0
    s.b_chiave.click()
    assert aperte == ["Ricerca online"] and s.icona_chiave.text() == "✔" and s.b_chiave.isHidden()
    s.combo_fonte.setCurrentText("ComicsBox")
    assert s.icona_chiave.text() == "✔", "fonte senza chiave: pronta"
    w._closing = True


def test_popup_evidenziati(app):
    from PyQt6.QtCore import QPropertyAnimation
    from PyQt6.QtWidgets import QDialog, QMessageBox
    from comicoptimizer.style import STYLESHEET, EvidenziaFinestre
    filtro = EvidenziaFinestre(app)
    app.installEventFilter(filtro)
    app.setStyleSheet(STYLESHEET)
    d, f = QMessageBox(), QDialog()
    d.show()
    f.show()
    app.processEvents()
    assert not d.findChildren(QPropertyAnimation), "niente lampeggi"
    sfondo = lambda w: w.grab().toImage().pixelColor(w.width() // 2, 5).name()
    assert sfondo(d) == "#1a2a3a" and sfondo(f) == "#1e1e1e", (sfondo(d), sfondo(f))
    app.setStyleSheet("")
    app.removeEventFilter(filtro)


def test_log_dettagliato(app):
    import logging
    from PyQt6.QtCore import QSettings, Qt
    from PyQt6.QtWidgets import QDialog, QPushButton, QVBoxLayout
    from PyQt6.QtTest import QTest
    from comicoptimizer.app import TracciaAzioni, _messaggio_qt
    from comicoptimizer.logsetup import log
    from comicoptimizer.metadata_dialog import SETTINGS
    righe = []
    h = logging.Handler()
    h.emit = lambda r: righe.append(r.getMessage())
    log.addHandler(h)
    filtro = TracciaAzioni(app)
    app.installEventFilter(filtro)
    d = QDialog()
    d.setWindowTitle("Prova")
    b = QPushButton("Salva", d)
    QVBoxLayout(d).addWidget(b)
    d.show()
    QTest.mouseClick(b, Qt.MouseButton.LeftButton)
    assert not righe, "spento di serie: niente righe in più"
    QSettings(*SETTINGS).setValue("log/dettagliato", True)
    QTest.mouseClick(b, Qt.MouseButton.LeftButton)
    d.hide()
    _messaggio_qt(None, None, "QObject: oggetto distrutto")
    _messaggio_qt(None, None, "virtual void QtWaylandClient::QWaylandTextInputv3::disableSurface(wl_surface*) Trying")
    assert not any("TextInputv3" in r for r in righe), righe
    assert "Pulsante: «Salva»" in righe, righe
    assert "Finestra chiusa: QDialog «Prova»" in righe, righe
    assert "Qt: QObject: oggetto distrutto" in righe, righe
    QSettings(*SETTINGS).remove("log/dettagliato")
    app.removeEventFilter(filtro)
    log.removeHandler(h)


def test_raccolta_nel_thread_principale(app):
    import gc
    import weakref
    from PyQt6.QtCore import QEventLoop, QTimer
    from comicoptimizer.app import raccolta_nel_thread_principale

    class Ciclo:
        pass
    timer = raccolta_nel_thread_principale(app)
    try:
        assert not gc.isenabled(), "nessuna raccolta automatica nei thread"
        c = Ciclo()
        c.io = c
        morto = weakref.ref(c)
        del c
        for _ in range(gc.get_threshold()[0] + 10):   # abbastanza oggetti da far scattare la raccolta
            x = Ciclo()
            x.io = x
        del x
        loop = QEventLoop()
        QTimer.singleShot(700, loop.quit)
        loop.exec()
        assert morto() is None, "il timer raccoglie nel thread dell'interfaccia"
    finally:
        timer.stop()
        gc.enable()


def test_chiusura_senza_crash(work):
    """Il programma vero: due importazioni (Info e rinomina aperta e chiusa due volte), poi la X.
    Col GC spento in chiusura restavano oggetti Qt, e Python li eliminava a Qt già spento: segfault."""
    import io
    import subprocess
    import zipfile
    from PIL import Image
    from comicoptimizer import lingua
    fumetti = []
    for n in (1, 2):
        fumetti.append(os.path.join(work, f"chiusura {n}.cbz"))
        with zipfile.ZipFile(fumetti[-1], "w") as z:
            b = io.BytesIO()
            Image.new("RGB", (60, 90), "red").save(b, "PNG")
            z.writestr("01.png", b.getvalue())
    script = os.path.join(work, "chiusura.py")
    with open(script, "w") as f:
        f.write(f"""import sys
sys.path.insert(0, {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))!r})
from PyQt6.QtCore import QTimer
from comicoptimizer import app as A, metadata_dialog as md
md.MetadataDialog.exec = lambda self: (QTimer.singleShot(300, self.reject), md.QDialog.exec(self))[1]
vero = A.MainWindow.show
def show(self):
    vero(self)
    QTimer.singleShot(500, lambda: self.import_paths([{fumetti[0]!r}]))
    QTimer.singleShot(2500, lambda: self.import_paths([{fumetti[1]!r}]))
    QTimer.singleShot(5000, lambda: (self.clear_all(), self.close()))
A.MainWindow.show = show
sys.argv = ["ComicOptimizer"]
A.main()
""")
    # lingua già scelta: niente finestra della lingua al primo avvio
    os.makedirs(os.path.join(work, "cfg", "Shuren"), exist_ok=True)
    with open(os.path.join(work, "cfg", "Shuren", "ComicOptimizer.conf"), "w") as f:
        f.write("[General]\nlingua=it\n[lavoro]\ntrash=false\n")   # né l'avviso della cartella TRASH
    lingua.salva("it")                                 # su Windows le impostazioni sono nel registro
    from PyQt6.QtCore import QSettings
    from comicoptimizer.config import SETTINGS
    QSettings(*SETTINGS).setValue("lavoro/trash", False)
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME=os.path.join(work, "cfg"),
               XDG_CACHE_HOME=os.path.join(work, "cache"), XDG_STATE_HOME=os.path.join(work, "state"))
    r = subprocess.run([sys.executable, script], env=env, cwd=work, capture_output=True, timeout=90)
    assert r.returncode == 0, f"chiusura con codice {r.returncode} (-11 = segfault)"


if __name__ == "__main__":
    app = QApplication([])
    with tempfile.TemporaryDirectory() as work:
        from PyQt6.QtCore import QSettings             # mai le impostazioni vere (librerie, chiavi)
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
        test_find_tool(work)
        test_log_path(work)
        test_check_deps()
        test_installa_mancanti()
        test_popup_evidenziati(app)
        test_log_dettagliato(app)
        test_raccolta_nel_thread_principale(app)
        test_chiusura_senza_crash(work)
    print("TUTTO OK")
