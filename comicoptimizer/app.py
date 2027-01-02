"""Avvio dell'applicazione."""

import faulthandler
import gc
import logging
import os
import platform
import sys
import threading

from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR, QEvent, QObject, QThread, Qt, QTimer, qInstallMessageHandler
from PyQt6.QtGui import QColor, QIcon, QPalette
from PyQt6.QtWidgets import QAbstractButton, QApplication, QMenu, QMessageBox

from . import aggiorna, config
from .config import APP_VERSION, RES_DIR, opzione
from .logsetup import LOG_PATH, log
from .main_window import MainWindow
from .style import EvidenziaFinestre, foglio, imposta_tema, tinta
from .utils import cleanup_stale_temp
from . import lingua
from .dialogs import ScegliLingua, tocca_al_benvenuto
from .lingua import tr


_showing_error = False


def _on_unexpected_error(etype, value, tb):
    """Errore non previsto in un comando: nel log e in un messaggio, e l'app resta aperta
    (senza questo, PyQt6 chiude tutto di colpo con "core dump")."""
    global _showing_error
    if issubclass(etype, KeyboardInterrupt):
        sys.__excepthook__(etype, value, tb)
        return
    log.critical(f"Errore non previsto: {value}", exc_info=(etype, value, tb))
    app = QApplication.instance()
    # il messaggio solo dal thread dell'interfaccia, e uno alla volta
    if app is None or QThread.currentThread() is not app.thread() or _showing_error:
        return
    _showing_error = True
    try:
        QMessageBox.critical(QApplication.activeWindow(), tr("ComicOptimizer — errore"),
                             tr("Errore non previsto: il comando è stato interrotto.\n\n{tipo}: {valore}"
                                "\n\nDettagli nel log:\n{log}", tipo=etype.__name__, valore=value, log=LOG_PATH))
    finally:
        _showing_error = False


def _messaggio_qt(tipo, _contesto, testo):
    """Gli avvisi di Qt (oggetti distrutti, stili, finestre…) nel log: spesso precedono un crash."""
    # rumore innocuo di Wayland (TextInputv3: a ogni finestra, metà del log)
    if "propagateSizeHints" not in testo and "QWaylandTextInputv3" not in testo:
        log.warning(f"Qt: {testo}")


class TracciaAzioni(QObject):
    """Con «Log dettagliato» (Opzioni) scrive nel log finestre aperte/chiuse, pulsanti e voci di menu:
    se il programma crasha, il log dice cosa si stava facendo."""

    def eventFilter(self, obj, ev):
        tipo = ev.type()
        if tipo in (QEvent.Type.Show, QEvent.Type.Hide) and obj.isWidgetType() and obj.isWindow() \
                and not isinstance(obj, QMenu) and opzione("log/dettagliato", False):
            log.debug(f"Finestra {'aperta' if tipo == QEvent.Type.Show else 'chiusa'}: "
                      f"{type(obj).__name__} «{obj.windowTitle()}»")
        elif tipo == QEvent.Type.MouseButtonRelease and opzione("log/dettagliato", False):
            if isinstance(obj, QMenu) and obj.activeAction():
                log.debug(f"Menu: «{obj.activeAction().text()}»")
            elif isinstance(obj, QAbstractButton) and obj.text():
                log.debug(f"Pulsante: «{obj.text()}»")
        return False


def raccolta_nel_thread_principale(app):
    """Il garbage collector di Python parte nel thread che sta allocando: se è quello della Libreria,
    distrugge lì oggetti Qt (finestre, timer, thread) mentre l'interfaccia li usa, e la memoria si
    corrompe (crash dopo spostamenti e lavori). Si raccoglie solo qui, nel thread dell'interfaccia."""
    gc.disable()

    def raccogli():
        (c0, c1, c2), (t0, t1, t2) = gc.get_count(), gc.get_threshold()
        if c0 > t0:
            gc.collect(2 if c2 > t2 else 1 if c1 > t1 else 0)
    timer = QTimer(app)
    timer.timeout.connect(raccogli)
    timer.start(500)
    return timer


def tema(app):
    """Stile e colori scuri del programma (anche per tools/schermate.py)."""
    app.setStyle("Fusion")
    imposta_tema()
    app.setStyleSheet(foglio())
    dark_palette = QPalette()
    dark_palette.setColor(QPalette.ColorRole.Window,          QColor(tinta("#1e1e1e")))
    dark_palette.setColor(QPalette.ColorRole.WindowText,      Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Base,            QColor(tinta("#191919")))
    dark_palette.setColor(QPalette.ColorRole.AlternateBase,   QColor(tinta("#1e1e1e")))
    dark_palette.setColor(QPalette.ColorRole.ToolTipBase,     Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.ToolTipText,     Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Text,            Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(150, 150, 150))   # se manca, nero su nero
    dark_palette.setColor(QPalette.ColorRole.Button,          QColor(tinta("#2d2d2d")))
    dark_palette.setColor(QPalette.ColorRole.ButtonText,      Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.BrightText,      Qt.GlobalColor.red)
    dark_palette.setColor(QPalette.ColorRole.Link,            QColor(tinta("#00e5ff")))
    dark_palette.setColor(QPalette.ColorRole.Highlight,       QColor(tinta("#00e5ff")))
    dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
    app.setPalette(dark_palette)


def main():
    if sys.argv[1:] == ["--sostituisci"]:             # Windows: l'exe nuovo prende il posto di quello vecchio
        codice = aggiorna.sostituisci_e_riavvia()
        logging.shutdown()
        os._exit(codice)
    if len(sys.argv) > 1 and sys.argv[1].startswith("-"):   # riga di comando (--convert…): niente finestra
        from .cli import main as riga_di_comando
        if sys.stdout is None:                        # exe di Windows senza console: si legge il log
            sys.stdout = sys.stderr = open(os.devnull, "w")
        try:
            codice = riga_di_comando(sys.argv[1:])
        except SystemExit as e:                       # --help, o argomenti sbagliati (argparse)
            codice = e.code if isinstance(e.code, int) else 2
        logging.shutdown()
        sys.stdout.flush()
        os._exit(codice)                              # come alla chiusura della finestra (vedi sotto)
    sys.excepthook = _on_unexpected_error
    # errori nei thread (scansione della libreria, ricerche…): nel log invece che persi su stderr
    threading.excepthook = lambda a: log.critical(f"Errore non previsto nel thread {a.thread.name}: {a.exc_value}",
                                                  exc_info=(a.exc_type, a.exc_value, a.exc_traceback))
    qInstallMessageHandler(_messaggio_qt)
    # crash dentro Qt (non un errore Python): il punto del codice finisce comunque nel log
    # (il file resta aperto fino alla chiusura, dove MainWindow lo chiude per poter cancellare il log)
    config.CRASH_LOG = open(LOG_PATH, "a", encoding="utf-8")
    faulthandler.enable(config.CRASH_LOG)
    app = QApplication(sys.argv)
    raccolta_nel_thread_principale(app)
    app.setApplicationName("ComicOptimizer")
    app.setApplicationVersion(APP_VERSION)
    cleanup_stale_temp()

    # setDesktopFileName va chiamato solo quando si gira come AppImage
    # (o con un .desktop file effettivamente installato), altrimenti
    # causa l'errore "Could not register app ID" sul portal D-Bus di freedesktop.
    _appdir = os.environ.get('APPDIR', '')
    if _appdir:
        # Dentro AppImage: usa il nome del .desktop file incluso nel bundle
        app.setDesktopFileName('comicoptimizer')

    if sys.platform == 'win32':
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                f'Shuren.ComicOptimizer.{APP_VERSION}')
        except Exception:
            pass

    base_path = _appdir or RES_DIR
    icon_path = os.path.join(base_path, "comicoptimizer.png")
    if os.path.exists(icon_path):
        config.APP_ICON_PATH = icon_path
        app.setWindowIcon(QIcon(icon_path))
    else:
        app.setWindowIcon(QIcon.fromTheme("applications-graphics"))

    app._evidenzia = EvidenziaFinestre(app)          # tenuto in vita dall'app
    app.installEventFilter(app._evidenzia)
    app._traccia = TracciaAzioni(app)
    app.installEventFilter(app._traccia)
    log.info(f"Sistema: {platform.platform()}, Python {platform.python_version()}, "
             f"Qt {QT_VERSION_STR}, PyQt {PYQT_VERSION_STR}, {app.platformName()}")
    tema(app)

    if not lingua.carica():                           # primo avvio: prima di tutto la lingua
        scegli = ScegliLingua(lingua.lingua_di_sistema())
        scegli.exec()
        lingua.salva(scegli.scelta)
        lingua.imposta(scegli.scelta)
        log.info(f"Lingua scelta: {scegli.scelta}")
    lingua.traduci_qt(app)

    try:
        win = MainWindow()
        win.showMaximized() if config.opzione("finestra/massimizzata", False) else win.show()   # com'era alla chiusura

        def dopo_la_finestra():                       # poi i programmi mancanti, poi il benvenuto
            if os.environ.pop(aggiorna.VARIABILE_AVANZI, None):   # la finestra c'è: la versione di prima non serve più
                threading.Thread(target=aggiorna.togli_avanzi, name="avanzi", daemon=True).start()
            win.check_deps()
            win.proponi_trash()
            if tocca_al_benvenuto():
                win.show_benvenuto()
        QTimer.singleShot(400, dopo_la_finestra)
        codice = app.exec()
        # col GC spento restano oggetti Qt da eliminare: se ci pensa Python in chiusura, Qt è già spento
        # e il programma va in crash (segfault in sip dopo «ComicOptimizer chiuso»). Si eliminano ora.
        gc.collect()
        # poi si esce senza la pulizia di Python: lì sip ripassava oggetti Qt già distrutti e il programma
        # crashava dopo «ComicOptimizer chiuso» (release_QApplication; quasi sempre con «Mantieni log»).
        # Prima si chiudono log e uscite: è quello che la pulizia avrebbe ancora da fare.
        logging.shutdown()
        for f in (sys.stdout, sys.stderr):
            if f:
                f.flush()
        os._exit(codice)
    except Exception as e:
        log.critical(f"Errore critico: {e}", exc_info=True)
        if sys.stdout:
            print(f"Errore critico: {e}")
        QMessageBox.critical(None, tr("ComicOptimizer — errore critico"),
                             tr("{e}\n\nDettagli nel log:\n{log}", e=e, log=LOG_PATH))
