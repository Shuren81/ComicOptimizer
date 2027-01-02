"""Finestra principale."""

import faulthandler
import html
import logging
import os
import random
import shutil
import subprocess
import sys
import threading
import time
from collections import deque
from ctypes import wintypes

from PyQt6.QtCore import QEvent, QObject, QRect, QSettings, QStandardPaths, Qt, QTimer, QUrl
from PyQt6.QtGui import QCursor, QDesktopServices, QKeySequence, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QProgressDialog,
    QMenu,
    QPushButton,
    QRubberBand,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QStyle,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from . import config
from .archives import get_archive_file_list
from .card import ComicCard
from .cbz import file_status
from .config import APP_VERSION, CARD_H, CARD_MARGIN, CARD_SPACING, CARD_W, COLS_MAX
from . import aggiorna, doppioni, history, segnalazione
from .dialogs import GITHUB, Benvenuto, HistoryDialog, LogWindow, MergeDialog, StopDialog
from .metadata_dialog import ConfermaRinomina, MetadataDialog, in_background, info_per_conversione
from .editor import AdvancedEditor
from .comicinfo import dalla_cartella
from .library import (CBR, LibraryView, cartelle_vuote, in_libreria, info_libreria, libreria_suwayomi, librerie,
                      pulisci_miniature, salva_info)
from .logsetup import LOG_PATH, _qt_log_handler, log
from . import utils
from .style import _VisibilityWatcher, disegno, set_variant, tinta
from .utils import (
    _trash_file_cross_platform,
    avviso,
    dialogo_file,
    elenco,
    find_comicinfo,
    fmt_duration,
    fmt_size,
    folder_has_loose_and_subs,
    folder_subdirs,
    list_folder_pages,
    get_natural_sort_key,
    in_trash,
    percorso_in_trash,
)
from .workers import (
    AnalysisWorker,
    BatchPrepWorker,
    CancellaDoppioni,
    ImportWorker,
    LoadingWorker,
    ProcessingWorker,
    ThumbWorker,
    tieni_fino_alla_fine,
)
from .lingua import tr

# --- SELEZIONE CON IL MOUSE ---

def elenco_cartelle(cartelle, radici):
    """Dove sono finiti i fumetti, in HTML: una parte per libreria, con le sue cartelle da lì in giù (8 in tutto)."""
    cartelle, dove = list(dict.fromkeys(cartelle)), {}
    for c in cartelle[:8]:
        radice = max((r for r in radici if r and in_libreria(os.path.join(c, "x"), r)), key=len, default=c)
        dentro = os.path.relpath(c, radice)
        dove.setdefault(radice, []).extend([dentro] if dentro != "." else [])
    righe = ["<br>".join([html.escape(radice)] + [f"- <b>{html.escape(d)}</b>" for d in dentro])
             for radice, dentro in dove.items()]
    if len(cartelle) > 8:
        righe[-1] += "<br>" + html.escape(tr("… e altre {n} cartelle", n=len(cartelle) - 8))
    return "<br><br>".join(righe)


class _DragSelector(QObject):
    """
    Filtro sulla griglia delle card, selezione classica. Click: solo quella card (sul vuoto: nessuna);
    Ctrl+click: la aggiunge o la toglie; Shift+click: intervallo. Trascinamento: riquadro che seleziona
    le card toccate (con Ctrl le aggiunge alla selezione); vicino al bordo la griglia scorre da sola.
    """
    EDGE = 30   # px dal bordo della griglia visibile in cui parte lo scorrimento

    def __init__(self, win):
        super().__init__(win)
        self.win    = win
        self.band   = QRubberBand(QRubberBand.Shape.Rectangle, win.grid_w)
        self.origin = None
        self.drag   = False
        self.timer  = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._autoscroll)
        win.grid_w.installEventFilter(self)

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == QEvent.Type.MouseButtonPress and ev.button() == Qt.MouseButton.LeftButton:
            self.origin = ev.position().toPoint()
            self.drag   = False
            self.mods   = ev.modifiers()
            return True
        if t == QEvent.Type.MouseMove and self.origin is not None:
            pos = ev.position().toPoint()
            if not self.drag and (pos - self.origin).manhattanLength() >= QApplication.startDragDistance():
                self.drag    = True
                self.initial = {c: c.selected for c in self.win.cards.values()}
                self.band.show()
                self.timer.start()
            if self.drag:
                self._update(pos)
            return True
        if t == QEvent.Type.MouseButtonRelease and self.origin is not None:
            if self.drag:
                self.band.hide()
                self.timer.stop()
            else:
                card = self._card_at(self.origin)
                ctrl = bool(self.mods & Qt.KeyboardModifier.ControlModifier)
                if not ctrl:                          # click semplice: resta solo quella cliccata
                    for c in self.win.cards.values():
                        if c.selected:
                            c.selected = False
                            c.update_style()
                if card:
                    card.selected = not card.selected if ctrl else True
                    card.update_style()
                    self.win.handle_selection(card, self.mods)
                else:
                    self.win._update_sel_buttons()
            self.origin = None
            return True
        return False

    def _card_at(self, pos):
        w = self.win.grid_w.childAt(pos)
        while w is not None and not isinstance(w, ComicCard):
            w = w.parentWidget()
        return w

    def _update(self, pos):
        rect = QRect(self.origin, pos).normalized()
        self.band.setGeometry(rect)
        aggiungi = bool(self.mods & Qt.KeyboardModifier.ControlModifier)
        for c, was in self.initial.items():
            hit = c.parent() is self.win.grid_w and c.geometry().intersects(rect)
            sel = hit or (was and aggiungi)
            if sel != c.selected:
                c.selected = sel
                c.update_style()
        self.win._update_sel_buttons()

    def _autoscroll(self):
        vp  = self.win.scroll.viewport()
        y   = vp.mapFromGlobal(QCursor.pos()).y()
        bar = self.win.scroll.verticalScrollBar()
        if y < self.EDGE:
            bar.setValue(bar.value() - max(4, (self.EDGE - y) // 2))
        elif y > vp.height() - self.EDGE:
            bar.setValue(bar.value() + max(4, (y - vp.height() + self.EDGE) // 2))
        else:
            return
        self._update(self.win.grid_w.mapFromGlobal(QCursor.pos()))

# --- LISTA VUOTA ---

_HINT_CARDS = "Clicca sulle card o trascina il mouse per selezionarle"
_HINT_CARDS_TIP = ("Ctrl+click: aggiunge o toglie · Shift+click: seleziona un intervallo\n"
                   "Ctrl+trascina: aggiunge alla selezione\n"
                   "Ctrl+A: seleziona tutto · Esc: deseleziona")
_EMPTY_HINTS = [
    "Nessun fumetto all'orizzonte: trascinali nella finestra e cominciamo.",
    "Griglia vuota, processore annoiato. Dammi qualche fumetto.",
    "Lancia qui i tuoi fumetti (con delicatezza): al resto penso io.",
    "Qui c'è un silenzio da biblioteca. Trascina dentro un po' di fumetti.",
    "Pronto quando vuoi: trascina file o cartelle in un punto qualsiasi.",
]

class _EmptyArea(QWidget):
    """Lista vuota: disegno al neon adattato allo spazio, con la scritta sopra."""
    def __init__(self, text, art_path):
        super().__init__()
        self.art = QPixmap(art_path)   # se manca resta solo la scritta
        self.label = QLabel(text)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        QVBoxLayout(self).addWidget(self.label)

    def paintEvent(self, e):
        if self.art.isNull():
            return
        art = self.art.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
        QPainter(self).drawPixmap((self.width() - art.width()) // 2,
                                  (self.height() - art.height()) // 2, art)

# --- MAIN WINDOW ---

LIBRARY_ROWS = 3   # righe di copertine visibili nella Libreria


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"ComicOptimizer v{APP_VERSION}")
        self.setAcceptDrops(True)
        if sys.platform == "win32":   # con larghezza fissa Qt spegne «Massimizza» se non lo si chiede
            self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.CustomizeWindowHint
                                | Qt.WindowType.WindowTitleHint | Qt.WindowType.WindowSystemMenuHint
                                | Qt.WindowType.WindowMinMaxButtonsHint | Qt.WindowType.WindowCloseButtonHint)
        self.cards           = {}
        self.last_clicked    = None
        self._threads_lock   = threading.Lock()
        self._active_threads = set()
        self.current_worker  = None
        self.skip_trash_confirm = False
        self._closing        = False
        self._tray           = None    # icona di sistema, creata alla prima notifica
        self._loose_last     = set()   # cartelle con le immagini sciolte dopo le sottocartelle
        self._spostando      = False   # _do_renames al lavoro (lascia girare la finestra fra un file e l'altro)
        self.dupe_of = {}   # lista di lavoro: doppione → copia che resta
        self._rifilata       = None    # misure della Libreria già rifilata (vedi _trim_library)
        self._esportando     = False   # «Esporta EPUB» in corso
        self._ferma_epub     = threading.Event()   # alla chiusura: si interrompe…
        self._epub_finito    = threading.Event()   # …e ha già tolto il file a metà
        self._undo_batch     = None    # ultima rinomina ancora annullabile (dalla cronologia su disco)
        self._thumb_queue    = deque() # miniature in attesa: ne girano poche alla volta
        self._thumbs_running = 0
        self._grid_cols      = 0       # colonne attuali della griglia
        self._job_outputs    = []      # CBZ prodotti dal lavoro in corso
        self._fuori_dopo     = False   # lavoro di «Salva dati, converti e sposta»: alla fine i fumetti escono dalla lista
        self._log_window = LogWindow(self)
        self._proposta_log   = False   # l'invio del log si propone al primo errore, una volta per sessione
        self._solo_lavoro    = False   # lista di lavoro aperta con OFFICINA (vedi show_view)
        _qt_log_handler.new_record.connect(self._errore_registrato)
        self.init_ui()

        # Dimensione iniziale (4 card di larghezza, meno se lo schermo è stretto)
        # e schermata vuota: niente pulsanti, frase d'invito
        self._was_empty = None
        self.refresh_grid()

        frasi = [
            "Il mio processore scalpita...",
            "Pronto a triturare PDF e immagini.",
            "Caffè caricato, iniziamo?",
            "I tuoi fumetti sono in buone mani.",
            "Ottimizzazione? È il mio secondo nome.",
            "Nessun supereroe è stato maltrattato durante la conversione.",
            "Più leggeri di un balloon, promesso.",
            "Pagine in fila per due, col resto di WebP.",
            "Prometto di non leggere gli spoiler.",
            "Riordino fumetti meglio di quanto tu riordini la camera.",
            "Il disordine ha i minuti contati.",
            "CBR, CBZ, CB7, PDF, EPUB... per me pari sono.",
            "Ho visto librerie peggiori. Poche, ma le ho viste.",
            "Pronto a fare spazio sul disco (e nel cuore).",
            "Anche Batman aveva bisogno di un Alfred. Eccomi.",
            "Le pagine perse non sono mai state un'opzione.",
            "Rinomino, unisco, comprimo. Tu rilassati.",
        ]
        self.ironic_lbl.setText(tr(random.choice(frasi)))
        history.prune()
        threading.Thread(target=pulisci_miniature, daemon=True).start()
        self._refresh_undo()                          # l'ultima rinomina si annulla anche dopo un riavvio
        if config.opzione("libreria/controllo_avvio", True):
            QTimer.singleShot(1500, self.library.scan)    # controllo della libreria (solo i file cambiati)
        log.info(f"ComicOptimizer v{APP_VERSION} avviato.")

    # --- Helpers thread-safe per active_threads ---
    @property
    def active_threads(self):
        return self._active_threads

    def _add_thread(self, t):
        with self._threads_lock:
            self._active_threads.add(t)

    def _discard_thread(self, t):
        with self._threads_lock:
            self._active_threads.discard(t)
        tieni_fino_alla_fine(t)                       # l'ultimo segnale arriva prima della fine di run()

    def _busy(self):
        """True se c'è un lavoro sui file in corso (preparazione, elaborazione, apertura editor)."""
        if self.current_worker or self._spostando or self._esportando:
            return True
        with self._threads_lock:
            return any(isinstance(t, (BatchPrepWorker, LoadingWorker, CancellaDoppioni)) for t in self._active_threads)

    def _free(self):
        """Un lavoro alla volta: con uno già in corso avvisa e restituisce False."""
        if self._busy():
            QMessageBox.information(self, tr("Lavoro in corso"), tr("Attendi la fine del lavoro in corso."))
            return False
        return True

    # closeEvent per terminare i thread prima di chiudere
    def closeEvent(self, event):
        if self._spostando:                           # _do_renames è a metà: finisce, poi si può chiudere
            event.ignore()
            return
        # la Libreria è il programma: chiuderla chiude anche Info e rinomina, la ricerca, le Opzioni…
        # (ognuna chiede delle sue modifiche non salvate; se resta aperta, il programma non si chiude)
        while (aperta := QApplication.activeModalWidget()) not in (None, self):
            aperta.reject()
            if aperta.isVisible():
                event.ignore()
                return
        if event.spontaneous() and self.views.currentWidget() is self.work_tab:
            self.show_view(self.library)              # la X nel Lavoro torna alla Libreria (la lista resta)
            event.ignore()
            return
        if self._busy() and QMessageBox.question(
                self, tr("Chiudere?"), tr("C'è un lavoro in corso: interromperlo e chiudere?\n"
                                         "(gli originali non vengono toccati)")) != QMessageBox.StandardButton.Yes:
            event.ignore()
            return
        self._closing = True
        if self._esportando:
            self._ferma_epub.set()
            self._epub_finito.wait(15)
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.abort_now()
            # lascia al worker il tempo di cancellare le cartelle temporanee
            if not self.current_worker.wait(15000):   # uscire adesso lo ucciderebbe mentre tocca gli originali
                self._closing = False
                event.ignore()
                QMessageBox.information(self, tr("Lavoro in corso"),
                                        tr("Sto finendo di salvare un fumetto: riprova a chiudere fra poco."))
                return
        QSettings(*config.SETTINGS).setValue("finestra/massimizzata", self.isMaximized())   # app.py la riapre così
        self.library.stop()
        if self._tray:
            self._tray.hide()
        with self._threads_lock:
            threads = list(self._active_threads)
        for t in threads:
            if isinstance(t, CancellaDoppioni):       # non comincia a cancellarne un altro
                t.abort()
            t.quit()
            t.wait(2000)

        # Gestione file di log alla chiusura
        _log_path = LOG_PATH
        log.info("ComicOptimizer chiuso.")

        # Rimuovi l'handler Qt dal logger PRIMA che Qt distrugga l'oggetto C++.
        # Senza questo, logging.shutdown() (chiamato da atexit) prova ad accedere
        # all'handler dopo la distruzione e genera RuntimeError.
        try:
            log.removeHandler(_qt_log_handler)
            logging.getLogger().removeHandler(_qt_log_handler)
        except Exception:
            pass

        # Cancella il file di log se l'utente non vuole mantenerlo
        if not self.chk_keep_log.isChecked():
            if config.CRASH_LOG:                      # su Windows un file aperto non si cancella
                faulthandler.disable()
                config.CRASH_LOG.close()
            try:
                # Chiudi prima il FileHandler per rilasciare il file
                for h in logging.getLogger().handlers[:] + log.handlers[:]:
                    if isinstance(h, logging.FileHandler):
                        h.close()
                        logging.getLogger().removeHandler(h)
                        log.removeHandler(h)
                for f in [_log_path] + [f"{_log_path}.{i}" for i in (1, 2, 3)]:
                    if os.path.exists(f):
                        os.remove(f)
            except Exception:
                pass

        event.accept()

    def keyPressEvent(self, e):
        """L: finestra di log · F2: rinomina · Ctrl+A: seleziona tutto · Esc: deseleziona."""
        if e.key() == Qt.Key.Key_L and not e.modifiers():
            self._toggle_log()
        elif e.key() == Qt.Key.Key_F2:
            self.rename_selected()
        elif e.matches(QKeySequence.StandardKey.SelectAll):
            self.select_all(True)
        elif e.key() == Qt.Key.Key_Escape:
            self.select_all(False)
        else:
            super().keyPressEvent(e)

    def _errore_registrato(self, riga):
        """Un errore nel log (anche da un thread: il segnale arriva qui): propone di mandare il log."""
        if self._proposta_log or self._closing or not ("[ERROR]" in riga or "[CRITICAL]" in riga):
            return
        if not segnalazione.puo_inviare() or not config.opzione("log/proponi_invio", True):
            return
        self._proposta_log = True
        segnalazione.InviaLog(self, riga.split("] ", 1)[-1]).show()

    def _toggle_log(self):
        if self._log_window.isVisible():
            self._log_window.hide()
        else:
            self._log_window.show()
            self._log_window.raise_()

    # --- Larghezza adattiva ---

    def _win_width_for_cols(self, cols):
        """Calcola la larghezza della finestra per esattamente `cols` colonne di card."""
        return (cols * CARD_W
                + (cols + 1) * CARD_SPACING
                + 2 * CARD_MARGIN
                + 2)   # bordi finestra

    def _view_cols(self):
        """Colonne di card, e quindi larghezza della finestra: la stessa per Libreria e Officina, con pochi
        fumetti o con tanti. Massimizzata: tutte quelle che ci stanno."""
        if self.isMaximized():
            return self._cols_fit(self.width(), 50)
        return self._cols_fit(self._avail().width(), COLS_MAX)

    def _cols_fit(self, avail, most):
        """Quante colonne di card (al massimo `most`, almeno 1) entrano in `avail` pixel."""
        cols = most
        # + 12: la barra di scorrimento verticale della griglia (vedi STYLESHEET)
        while cols > 1 and self._win_width_for_cols(cols) + 12 > avail:
            cols -= 1
        return cols

    def _avail(self):
        """Spazio libero del monitor in cui sta la finestra (con più monitor non è per forza il principale)."""
        h = self.windowHandle()
        screen = h.screen() if h and len(QApplication.screens()) > 1 else QApplication.primaryScreen()
        return screen.availableGeometry()

    def showEvent(self, e):
        super().showEvent(e)
        if not getattr(self, "_screen_hooked", False):   # spostata su un altro monitor: misure nuove
            self._screen_hooked = True
            self.windowHandle().screenChanged.connect(lambda _s: QTimer.singleShot(0, self.refresh_grid))
            QTimer.singleShot(0, self.refresh_grid)   # prima misura fatta col monitor principale
            # all'apertura la posizione è ancora (0, 0): se la spostassimo noi, il sistema non sceglierebbe
            # più il monitor. shortcut: 1 s di attesa, se un sistema la posizionasse più tardi andrebbe allungato
            QTimer.singleShot(1000, lambda: setattr(self, "_posizionata", True))

    def _riapri(self):
        """Dalla barra delle applicazioni o dalla notifica: massimizzata, se lo era."""
        self.showMaximized() if self.isMaximized() else self.showNormal()

    def _togli_limiti(self):
        """Massimizzata: niente larghezza fissa né altezza massima, la griglia usa tutto lo spazio."""
        self.setMinimumWidth(0)
        self.setMaximumSize(16777215, 16777215)

    def nativeEvent(self, tipo, messaggio):
        # Windows ingrandisce rispettando i limiti in vigore: vanno tolti prima che lo faccia
        if tipo == b"windows_generic_MSG":
            msg = wintypes.MSG.from_address(int(messaggio))
            if msg.message == 0x0112 and (msg.wParam or 0) & 0xFFF0 == 0xF030:   # WM_SYSCOMMAND, SC_MAXIMIZE
                self._togli_limiti()
        return False, 0

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.Type.WindowStateChange:
            if self.isMaximized():
                self._togli_limiti()
            QTimer.singleShot(0, self.refresh_grid)   # ripristinata: torna la larghezza calcolata

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.isMaximized():
            if self.cards and self._view_cols() != self._grid_cols:
                self.refresh_grid()
            else:
                self._apply_window_width(self._grid_cols)   # solo il banner

    def _refit_width(self):
        """Riadatta la larghezza quando compaiono/spariscono i pulsanti della barra."""
        self._apply_window_width(self._view_cols())

    def _apply_window_width(self, cols):
        """Ridimensiona la finestra alla larghezza giusta per `cols` colonne.
        Massimizzata: la finestra non si tocca, si adatta solo il banner."""
        m = self.centralWidget().layout().contentsMargins()
        if self.isMaximized():
            if not self._banner.isNull():
                self.title_lbl.setPixmap(self._banner.scaledToWidth(
                    min(self.width() - m.left() - m.right(), self._banner.width()),
                    Qt.TransformationMode.SmoothTransformation))
            return
        screen = self._avail()
        # La larghezza deve bastare anche per le barre dei pulsanti sopra e sotto
        # alla griglia (altrimenti su schermi stretti alcuni pulsanti finiscono
        # fuori dalla finestra, senza modo di raggiungerli).
        min_bars_w = max(self.top_bar_w.minimumSizeHint().width(),
                         self.footer_w.minimumSizeHint().width())
        w = min(max(self._win_width_for_cols(cols), min_bars_w + 30), screen.width())
        if self._rifilata and self._rifilata == self._misure_libreria(w):
            QTimer.singleShot(0, self._trim_library)      # già alla misura giusta: allargarla e rifilarla si vedrebbe
            return
        self._rifilata = None
        h = self.height() if self.isVisible() else min(800, screen.height())
        self.setFixedWidth(w)
        if not self._banner.isNull():
            # largo quanto la griglia, non quanto la finestra: se si allarga per i pulsanti
            # il banner non cambia altezza e le card non si spostano sotto il mouse
            self.title_lbl.setPixmap(self._banner.scaledToWidth(
                min(self._win_width_for_cols(cols), w) - m.left() - m.right(),
                Qt.TransformationMode.SmoothTransformation))
        alto = screen.height() - self._cornice()      # lo schermo meno la barra del titolo
        self.setMinimumHeight(min(600, alto))
        self.setMaximumHeight(alto)
        if not self.isVisible():
            self.resize(w, min(h, alto))
        self._fit_height()
        self._dentro_schermo()
        if self.views.currentWidget() is self.library:
            QTimer.singleShot(0, lambda: self._trim_library(w))   # dopo il ridimensionamento

    def _cornice(self):
        """Altezza di barra del titolo e bordi (se il sistema non l'ha ancora detta, quella tipica)."""
        return (self.frameGeometry().height() - self.height()
                or self.style().pixelMetric(QStyle.PixelMetric.PM_TitleBarHeight))

    def _dentro_schermo(self):
        """Riporta la finestra, barra del titolo compresa, dentro il monitor (es. spostata su uno più piccolo)."""
        if not self.isVisible() or self.isMaximized() or not getattr(self, "_posizionata", False):
            return
        a, f = self._avail(), self.frameGeometry()
        x = min(max(f.left(), a.left()), a.right() - f.width() + 1)
        y = min(max(f.top(), a.top()), a.bottom() - f.height() + 1)
        if (x, y) != (f.left(), f.top()):
            self.move(x, y)                           # move() sposta la finestra con la sua cornice

    def _area_copertine(self):
        """(larghezza, altezza) per le copertine: dal contenitore della griglia, che ha le misure giuste
        anche quando al posto della griglia c'è il disegno della Libreria vuota."""
        lst, g = self.library.list, self.library.griglia
        bordo = 2 * lst.frameWidth()
        return g.width() - bordo - lst.verticalScrollBar().sizeHint().width(), g.height() - bordo

    def _misure_libreria(self, piena):
        """Da cosa dipende la misura rifilata della Libreria: se niente è cambiato la finestra resta com'è."""
        return (self.views.currentWidget() is self.library, piena, self.size(), self._avail(),
                self._area_copertine(), self.library.list.gridSize())

    def _trim_library(self, piena=0):
        """Righe e colonne intere di copertine: lo spazio che avanza ai lati va all'albero delle cartelle, che
        invece ne cede un po' se così ci sta una copertina in più. La larghezza della finestra non cambia."""
        lst = self.library.list
        if self.isMaximized() or self.views.currentWidget() is not self.library or not self.library.isVisible():
            return
        passo = lst.gridSize().width()
        extra = self._area_copertine()[0] % passo
        albero, griglia = self.library.split.sizes()
        if passo - extra + 8 <= 24 and albero > 180:
            extra -= passo                            # manca poco a una colonna in più
        if not 0 <= extra <= 8 and albero:            # 0: albero chiuso da te, resta chiuso
            self.library.split.setSizes([albero + extra - 8, griglia - extra + 8])
        # in altezza: LIBRARY_ROWS righe intere (meno se lo schermo è basso), mai copertine tagliate
        self.centralWidget().layout().activate()
        gh = lst.gridSize().height()
        other = self.height() - self._area_copertine()[1]
        free = self._avail().height() - self._cornice()
        need = other + LIBRARY_ROWS * gh + 8 - free
        pix = self.title_lbl.pixmap()
        if need > 0 and not self._banner.isNull():   # come con le card: prima si abbassa il banner
            self.title_lbl.setPixmap(self._banner.scaledToHeight(
                max(40, pix.height() - need), Qt.TransformationMode.SmoothTransformation))
            self.centralWidget().layout().activate()
            other = self.height() - self._area_copertine()[1]
        rows = LIBRARY_ROWS
        while rows > 1 and other + rows * gh + 8 > free:
            rows -= 1
        # non setFixedHeight: con larghezza e altezza bloccate il sistema toglie il pulsante per ingrandire
        alta = other + rows * gh + 8
        self.setMinimumHeight(min(self.minimumHeight(), alta))
        self.resize(self.width(), alta)
        self._dentro_schermo()
        if piena:
            self.centralWidget().layout().activate()
            self._rifilata = self._misure_libreria(piena)

    def _fit_height(self):
        """Con dei fumetti, una fila intera di card deve stare senza barra di scorrimento:
        la finestra si allunga (fin dove arriva lo schermo), poi se serve il banner si abbassa."""
        if not self.cards or self.isMaximized() or self.views.currentWidget() is self.library:   # lì: _trim_library
            return
        self.centralWidget().layout().activate()
        m = self.grid_l.contentsMargins()
        missing = CARD_H + m.top() + m.bottom() - self.grid_stack.height()
        if missing <= 0:
            return
        screen_h = self._avail().height() - self._cornice()
        grow = max(0, min(missing, screen_h - self.height()))
        if grow:
            self.resize(self.width(), self.height() + grow)
            missing -= grow
        pix = self.title_lbl.pixmap()
        if missing > 0 and not pix.isNull():
            self.title_lbl.setPixmap(self._banner.scaledToHeight(
                max(40, pix.height() - missing), Qt.TransformationMode.SmoothTransformation))

    def check_deps(self):
        """All'avvio: se mancano programmi o librerie, propone di installarli (o spiega come)."""
        from .opzioni import come_installare, installa_mancanti   # qui: opzioni.py importa la Libreria
        programmi, librerie = utils.dipendenze_mancanti()
        if not (programmi or librerie):
            return
        box = QMessageBox(QMessageBox.Icon.Warning, tr("Programmi mancanti"),
                          tr("Per aprire tutti i formati servono anche: {elenco}.",
                             elenco=", ".join(programmi + librerie)), parent=self)
        if utils.comandi_installazione(programmi, librerie) is None:
            testo, sito = come_installare()
            box.setInformativeText(testo)
            b_ok = box.addButton(tr("Apri il sito"), QMessageBox.ButtonRole.AcceptRole) if sito else None
        else:
            sito = ""
            box.setInformativeText(tr("Li installo adesso? Il sistema può chiederti la password."))
            b_ok = box.addButton(tr("Installa ora"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("Più tardi"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if b_ok is None or box.clickedButton() is not b_ok:
            return
        if sito:
            QDesktopServices.openUrl(QUrl(sito))
        else:
            installa_mancanti(self, lambda: None)

    def proponi_trash(self):
        """La prima volta: la cartella TRASH per chi non ha il cestino (NAS). Poi si cambia nelle Opzioni."""
        cfg = QSettings(*config.SETTINGS)
        if cfg.contains("lavoro/trash"):
            return
        box = QMessageBox(QMessageBox.Icon.Question, tr("Cartella TRASH"), tr(
            "Se il tuo sistema non usa il cestino (per esempio un NAS o un disco di rete) e non vuoi cancellare subito i file "
            "per sempre, abilita la cartella TRASH: quello che togli finisce lì, dentro la libreria."), parent=self)
        box.setInformativeText(tr("<b>RICORDATI DI SVUOTARLA DOPO AVERLA CONTROLLATA:</b> il programma non la svuota da solo."
                                  "<br><br>Dove il cestino c'è, si usa sempre quello. Si cambia nelle Opzioni."))
        b_si = box.addButton(tr("Abilita la cartella TRASH"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("No, grazie"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton():                       # programma chiuso senza rispondere: si richiede la prossima volta
            cfg.setValue("lavoro/trash", box.clickedButton() is b_si)

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.title_lbl = QLabel()
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._banner = QPixmap(disegno("banner"))
        if self._banner.isNull():
            # banner mancante: la vecchia scritta
            self.title_lbl.setText("ComicOptimizer, by Shuren")
            self.title_lbl.setStyleSheet(
                tinta("font-size: 34px; font-weight: 900; color: #00e5ff; "
                "padding: 10px; background: #1a1a1a; border-bottom: 2px solid #00d4ff; "
                "border-top-left-radius: 14px; border-top-right-radius: 14px;")
            )
        layout.addWidget(self.title_lbl)

        top_bar = QHBoxLayout()
        self.btn_clear = QPushButton(tr("PULISCI LISTA"))
        self.btn_clear.setMinimumHeight(42)
        self.btn_clear.clicked.connect(self.clear_all)

        self.btn_all = QPushButton(tr("AZIONI"))
        self.btn_all.setMinimumHeight(42)
        set_variant(self.btn_all, "primary")
        self.btn_all.setToolTip(tr("Ripara, converti in WebP o JPG, cestina i doppioni:\n"
                                   "sui selezionati, o su tutti i fumetti della lista"))
        azioni = QMenu(self)
        azioni.aboutToShow.connect(lambda: (azioni.clear(), self._riempi_azioni(azioni)))
        self.btn_all.setMenu(azioni)

        self.btn_sel_all = QPushButton(tr("SELEZIONA TUTTO"))
        self.btn_sel_all.setMinimumHeight(42)
        self.btn_sel_all.setToolTip(tr("Ctrl+A seleziona tutto, Esc toglie la selezione"))
        self.btn_sel_all.setVisible(False)
        # con almeno un fumetto selezionato toglie la selezione, altrimenti seleziona tutto
        self.btn_sel_all.clicked.connect(
            lambda: self.select_all(not any(c.selected for c in self.cards.values())))

        self.btn_sel_cbr = QPushButton(tr("SELEZIONA CBR"))
        self.btn_sel_cbr.setMinimumHeight(42)
        self.btn_sel_cbr.setToolTip(tr("Seleziona solo i CBR e i RAR: le Azioni valgono per i selezionati"))
        self.btn_sel_cbr.setVisible(False)
        self.btn_sel_cbr.clicked.connect(lambda: self.select_all(solo=CBR))

        self.btn_trash_sel = QPushButton(tr("CESTINA"))
        self.btn_trash_sel.setMinimumHeight(42)
        set_variant(self.btn_trash_sel, "danger")
        self.btn_trash_sel.setToolTip(tr("Sposta nel cestino i fumetti selezionati"))
        self.btn_trash_sel.setVisible(False)
        self.btn_trash_sel.clicked.connect(self.trash_selected)

        self.btn_merge = QPushButton(tr("UNISCI"))
        self.btn_merge.setMinimumHeight(42)
        set_variant(self.btn_merge, "accent")
        self.btn_merge.setToolTip(tr("Unisce i fumetti selezionati in un unico CBZ"))
        self.btn_merge.setVisible(False)
        self.btn_merge.clicked.connect(self.merge_selected)

        self.btn_rename = QPushButton(tr("INFO E RINOMINA"))
        self.btn_rename.setMinimumHeight(42)
        self.btn_rename.setToolTip(tr("Metadati (ComicInfo.xml), ricerca online e rinomina dei fumetti selezionati (F2)"))
        self.btn_rename.setVisible(False)
        self.btn_rename.clicked.connect(self.rename_selected)

        self.btn_undo_rename = QPushButton(tr("ANNULLA RINOMINA"))
        self.btn_undo_rename.setMinimumHeight(42)
        set_variant(self.btn_undo_rename, "muted")
        self.btn_undo_rename.setToolTip(tr("Rimette i nomi di prima ai fumetti dell'ultima rinomina\n"
                                           "(anche dopo aver chiuso il programma; le altre nella Cronologia)"))
        self.btn_undo_rename.setVisible(False)
        self.btn_undo_rename.clicked.connect(self.undo_rename)

        self.btn_move = QPushButton(tr("SPOSTA IN LIBRERIA"))
        self.btn_move.setMinimumHeight(42)
        self.btn_move.setToolTip(tr("Sposta i selezionati nella libreria, nelle cartelle dello schema "
                                    "(es. Editore/Serie) lette dalle info; si annulla dalla Cronologia"))
        self.btn_move.setVisible(False)
        self.btn_move.clicked.connect(lambda: self.library.ordina_da_pulsante(self.btn_move, self._selected()))


        top_bar.setSpacing(8)
        self.btn_lib = QPushButton(tr("← LIBRERIA"))
        self.btn_lib.setMinimumHeight(42)
        self.btn_lib.setToolTip(tr("Torna alla Libreria (la lista di lavoro resta)"))
        self.btn_lib.clicked.connect(lambda: self.show_view(self.library))
        top_bar.addWidget(self.btn_lib)
        top_bar.addWidget(self.btn_clear)
        top_bar.addWidget(self.btn_all)
        top_bar.addWidget(self.btn_sel_all)
        top_bar.addWidget(self.btn_sel_cbr)
        top_bar.addWidget(self.btn_merge)
        top_bar.addWidget(self.btn_rename)
        top_bar.addWidget(self.btn_move)
        top_bar.addWidget(self.btn_undo_rename)
        top_bar.addWidget(self.btn_trash_sel)
        top_bar.addStretch()

        self.status_stack = QStackedWidget()
        self.status_stack.setFixedHeight(50)
        self.status_stack.setMinimumWidth(230)
        idle_w = QWidget()
        idle_l = QVBoxLayout(idle_w)
        idle_l.setContentsMargins(0, 0, 0, 0)
        idle_l.setSpacing(2)
        self.hint_lbl = QLabel(tr(_HINT_CARDS))
        self.hint_lbl.setToolTip(tr(_HINT_CARDS_TIP))
        self.hint_lbl.setStyleSheet(tinta("color: #00e5ff; font-size: 11px; font-weight: bold"))
        self.hint_lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.ironic_lbl = QLabel(tr("Pronto ad operare."))
        self.ironic_lbl.setStyleSheet("color: #aaa; font-style: italic")
        self.ironic_lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        idle_l.addWidget(self.hint_lbl)
        idle_l.addWidget(self.ironic_lbl)
        self.status_stack.addWidget(idle_w)

        work_w = QWidget()
        work_l = QHBoxLayout(work_w)
        work_l.setContentsMargins(0, 0, 0, 0)
        work_l.setSpacing(10)
        vl = QVBoxLayout()
        vl.setSpacing(2)
        self.pbar = QProgressBar()
        self.pbar.setFixedHeight(18)
        self.status_msg = QLabel(tr("Lavorando..."))
        self.status_msg.setStyleSheet(tinta("color: #00e5ff; font-weight: bold; font-size: 12px"))
        vl.addWidget(self.status_msg)
        vl.addWidget(self.pbar)
        work_l.addLayout(vl, 1)
        self.btn_stop = QPushButton("STOP")
        self.btn_stop.setMinimumHeight(40)
        set_variant(self.btn_stop, "danger")
        self.btn_stop.clicked.connect(self.request_stop)
        work_l.addWidget(self.btn_stop)
        self.status_stack.addWidget(work_w)

        self._vis_watcher = _VisibilityWatcher(self._refit_width, self)
        for _b in (self.btn_sel_all, self.btn_sel_cbr, self.btn_merge, self.btn_rename, self.btn_move, self.btn_undo_rename,
                   self.btn_trash_sel):
            _b.installEventFilter(self._vis_watcher)
        self.top_bar_w = QWidget()
        self.top_bar_w.setLayout(top_bar)
        self.top_bar_scroll = QScrollArea()
        self.top_bar_scroll.setWidgetResizable(True)
        self.top_bar_scroll.setFixedHeight(74)
        self.top_bar_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.top_bar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.top_bar_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.top_bar_scroll.setWidget(self.top_bar_w)
        # riga tutta sua: aiuto e frase (a riposo), avanzamento e STOP (al lavoro), per tutte e due le schede
        layout.addWidget(self.status_stack)
        work_tab = QWidget()
        work_l = QVBoxLayout(work_tab)
        work_l.setContentsMargins(0, 0, 0, 0)
        work_l.addWidget(self.top_bar_scroll)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)   # niente bordo: tutta l'altezza è per le card
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.grid_w = QWidget()
        self.grid_l = QGridLayout(self.grid_w)
        self.grid_l.setSpacing(15)
        self.grid_l.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.scroll.setWidget(self.grid_w)

        # Griglia vuota: al posto delle card la scritta "trascina qui" (niente riquadri)
        self.empty_lbl = _EmptyArea(
            "<div style='font-size: 26px; font-weight: 800;'>" + tr("TRASCINA QUI I FILE") + "</div>"
            "<div style='font-size: 14px; margin-top: 8px;'>"
            "CBZ · CBR · CB7 · ZIP · RAR · 7Z · CBT<br>" + tr("PDF · EPUB · cartelle di immagini") + "</div>",
            disegno("drop"))
        self.grid_stack = QStackedWidget()
        self.grid_stack.setObjectName("grid_stack")
        self.grid_stack.addWidget(self.empty_lbl)
        self.grid_stack.addWidget(self.scroll)
        self.set_drop_style(False)
        work_l.addWidget(self.grid_stack)
        self.library = LibraryView(self)
        # schermata unica: la Libreria; il Lavoro la sostituisce finché la lista non è vuota
        self.work_tab = work_tab
        self.views = QStackedWidget()
        self.views.addWidget(self.library)
        self.views.addWidget(work_tab)
        layout.addWidget(self.views)
        self._drag_selector = _DragSelector(self)
        self.grid_w.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.grid_w.customContextMenuRequested.connect(
            lambda pos: self._card_menu(self._drag_selector._card_at(pos), self.grid_w.mapToGlobal(pos)))

        footer = QHBoxLayout()
        self.n_btn = QPushButton(tr("Novità v{versione}", versione=APP_VERSION))
        set_variant(self.n_btn, "link")
        self.n_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.n_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB + "/blob/main/CHANGELOG.md")))
        self.i_btn = QPushButton(tr("Info e donazioni"))
        set_variant(self.i_btn, "link")
        self.i_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.i_btn.clicked.connect(self.show_benvenuto)
        self.c_btn = QPushButton("Credits")
        set_variant(self.c_btn, "link")
        self.c_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.c_btn.clicked.connect(self.show_credits)
        self.p_btn = QPushButton("Privacy")
        set_variant(self.p_btn, "link")
        self.p_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.p_btn.clicked.connect(self.show_privacy)
        self.upd_btn = QPushButton(tr("Aggiorna app"))
        set_variant(self.upd_btn, "link")
        self.upd_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upd_btn.clicked.connect(self.show_update)
        self.hist_btn = QPushButton(tr("🕘 Rinomine"))
        set_variant(self.hist_btn, "linklog")
        self.hist_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hist_btn.setToolTip(tr("Cronologia delle rinomine: ognuna si può annullare, anche dopo un riavvio"))
        self.hist_btn.clicked.connect(self.show_history)
        self.log_btn = QPushButton("📋 Log  [L]")
        set_variant(self.log_btn, "linklog")
        self.log_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.log_btn.clicked.connect(self._toggle_log)

        self.chk_keep_log = QCheckBox(tr("Mantieni log"))
        self.chk_keep_log.setChecked(True)          # dopo un crash il log serve ancora, anche da mandare
        self.chk_keep_log.setToolTip(
            tr("Se spuntato, il file di log viene conservato alla chiusura:\n{percorso}\n"
               "Se non spuntato, viene eliminato automaticamente.", percorso=LOG_PATH)
        )

        footer.addWidget(self.n_btn)
        footer.addStretch()
        footer.addWidget(self.i_btn)
        footer.addStretch()
        footer.addWidget(self.c_btn)
        footer.addStretch()
        footer.addWidget(self.p_btn)
        footer.addStretch()
        footer.addWidget(self.upd_btn)
        footer.addStretch()
        self.chk_notify = QCheckBox(tr("🔔 Avvisi"))
        self.chk_notify.setChecked(True)
        self.chk_notify.setToolTip(
            tr("A fine lavoro mostra una notifica di sistema e riproduce un suono.\n"
               "Il riepilogo a fine lavoro viene mostrato comunque.")
        )

        footer.addWidget(self.hist_btn)
        footer.addSpacing(8)
        footer.addWidget(self.log_btn)
        footer.addSpacing(8)
        footer.addWidget(self.chk_notify)
        footer.addSpacing(8)
        footer.addWidget(self.chk_keep_log)
        self.footer_w = QWidget()
        self.footer_w.setLayout(footer)
        footer_scroll = QScrollArea()
        footer_scroll.setWidgetResizable(True)
        footer_scroll.setFixedHeight(46)
        footer_scroll.setFrameShape(QFrame.Shape.NoFrame)
        footer_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        footer_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        footer_scroll.setWidget(self.footer_w)
        layout.addWidget(footer_scroll)

    def set_working(self, working, msg="In corso...", val=0, total=0):
        self.status_stack.setCurrentIndex(1 if working else 0)
        self.status_msg.setText(tr(msg))
        if total > 0:
            self.pbar.setRange(0, total)
            self.pbar.setValue(val)
        else:
            self.pbar.setRange(0, 0)
        self.btn_all.setEnabled(not working)
        self.btn_clear.setEnabled(not working)

    def _on_prep_pages(self, name, v, t, n_files):
        """Avanzamento pagina per pagina durante l'estrazione di un PDF."""
        if n_files == 1:
            self.set_working(True, tr("Estrazione: {nome} ({v}/{t} pagine)", nome=name, v=v, t=t), v, t)
        else:
            self.status_msg.setText(tr("Estrazione: {nome} ({v}/{t} pagine)", nome=name, v=v, t=t))

    def handle_conflict(self, old_p, final_p, p_new, p_old):
        msg = QMessageBox(self)
        msg.setWindowTitle(tr("Conflitto Rilevato"))
        msg.setText(tr("Il file <b>{nome}</b> esiste già.<br><br>Disco: {vecchie} pag. | Nuovo: {nuove} pag.",
                       nome=os.path.basename(final_p), vecchie=p_old, nuove=p_new))
        b_o = msg.addButton(tr("Sovrascrivi"), QMessageBox.ButtonRole.AcceptRole)
        b_r = msg.addButton(tr("Rinomina"),    QMessageBox.ButtonRole.ActionRole)
        msg.addButton(tr("Salta"),             QMessageBox.ButtonRole.RejectRole)
        msg.exec()
        res = "skip"
        if msg.clickedButton() == b_o:
            res = "overwrite"
        elif msg.clickedButton() == b_r:
            res = "rename"
        if self.current_worker:
            self.current_worker.set_permission(res)

    def confirm_and_trash(self, path):
        if not self._free():
            return
        if self.skip_trash_confirm:
            self.trash_files([path])
            return
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(tr("Rilevato Duplicato"))
        msg.setText(tr("Vuoi spostare questo duplicato nel cestino?\n\nFile: {nome}", nome=os.path.basename(path)))
        cb    = QCheckBox(tr("Non mostrare più questo avviso"))
        msg.setCheckBox(cb)
        b_yes = msg.addButton(tr("Sposta nel Cestino"), QMessageBox.ButtonRole.AcceptRole)
        msg.addButton(tr("Annulla"), QMessageBox.ButtonRole.RejectRole)
        msg.exec()
        if msg.clickedButton() == b_yes:
            if cb.isChecked():
                self.skip_trash_confirm = True
            self.trash_files([path])

    def run_analysis(self, auto=True):
        if not self.cards:
            return
        self.set_working(True, "Analisi...")
        aw = AnalysisWorker(list(self.cards.keys()))
        aw.progress.connect(lambda v, t: self.set_working(True, tr("Analisi: {v}/{t}", v=v, t=t), v, t))
        self._watch_stop(aw)

        def done(res, d):
            self._discard_thread(aw)
            self.dupe_of = aw.dupe_of
            self.set_working(False)
            damaged = sum(1 for s in res.values() if s == 5)
            to_fix  = sum(1 for s in res.values() if s == 0)
            log.info(f"Analisi completata: {len(res)} file analizzati — "
                     f"{d} duplicati, {damaged} danneggiati, {to_fix} da sistemare.")
            for p, s in res.items():
                status_names = {0:"DA SISTEMARE", 4:"DUPLICATO", 5:"DANNEGGIATO"}
                if s in status_names:
                    log.debug(f"  [{status_names[s]}] {os.path.basename(p)}")
                if p in self.cards:
                    self.cards[p].set_status(s)
            if not auto and d == 0 and not any(s == 5 for s in res.values()):
                QMessageBox.information(self, tr("Analisi"), tr("Tutto in ordine!"))
            self.refresh_grid()

        aw.finished.connect(done)
        aw.start()
        self._add_thread(aw)

    def start_processing(self, tasks, to_webp=False):
        self.set_working(True, "Ottimizzazione...")
        self.current_worker = ProcessingWorker(tasks, to_webp=to_webp)
        self.current_worker.status_msg.connect(self.status_msg.setText)
        self.current_worker.progress_max.connect(self.pbar.setMaximum)
        self.current_worker.progress_val.connect(self.pbar.setValue)
        self.current_worker.ask_permission.connect(self.handle_conflict)
        self.current_worker.file_finished.connect(self.on_file_done)
        self.current_worker.job_done.connect(self._on_job_done)
        self._add_thread(self.current_worker)
        self.current_worker.start()

    # --- Fine lavoro: riepilogo, notifica di sistema e suono ---

    def _on_job_done(self, s):
        worker = self.sender()
        if worker:
            self._discard_thread(worker)
        if worker is self.current_worker:
            self.current_worker = None
        if self._closing:
            return
        outputs, self._job_outputs = self._job_outputs, []
        # nella libreria solo dopo «Salva dati, converti e sposta»: «Ripara» e «Converti WebP» convertono e basta
        sposta = self._sposta_in_libreria()
        dopo_info, self._fuori_dopo = self._fuori_dopo, False
        if dopo_info:                                 # «Salva dati, converti e sposta»: quelli riusciti escono dalla lista
            self.togli(outputs)
            spostati = self.library.auto_move(outputs)
            for riga in s.get('fumetti', []):         # il rapporto indica dove sono finiti
                riga['nuovo'] = spostati.get(riga.get('nuovo'), riga.get('nuovo'))
        self.reset_ui()
        self._refresh_undo()                          # file convertiti: quei nomi non ci sono più
        self.run_analysis(True)

        n_err = len(s['errors'])
        if s['aborted']:
            icon, title = QMessageBox.Icon.Warning, tr("Lavoro interrotto")
        elif n_err:
            icon, title = QMessageBox.Icon.Warning, tr("Lavoro completato con errori")
        else:
            icon, title = QMessageBox.Icon.Information, tr("Lavoro completato")

        verb = tr({"webp": "convertiti in WebP", "jpg": "convertiti in JPG", "info": "salvati con le info",
                   "grigi": "convertiti in scala di grigi", "pagine": "salvati con le pagine modificate"}.get(s['mode'], "riparati"))
        short = tr("{fatti} di {totale} fumetti {verbo}", fatti=s['done'], totale=s['total'], verbo=verb)
        if n_err:
            short += tr(", {n} con errori", n=n_err)

        lines = [f"<b>{title}</b><br>",
                 tr("Fumetti {verbo}: <b>{fatti}</b> su {totale}", verbo=verb, fatti=s['done'], totale=s['total'])]
        if s['skipped']:
            lines.append(tr("Saltati: {n}", n=s['skipped']))
        if s.get('gia_fatti'):
            lines.append(tr("Già fatti con questi parametri, lasciati com'erano: {n}", n=s['gia_fatti']))
        if s['done'] and dopo_info and not sposta:
            lines.append(self._perche_restano())
        elif s['done'] and not dopo_info and sposta and any(
                not any(in_libreria(p, r) for r in librerie()) for p in outputs):
            lines.append(tr("I fumetti sono rimasti nelle loro cartelle: si spostano nella libreria solo con "
                            "«Salva dati, converti e sposta»."))
        if s['size_before']:
            diff = s['size_before'] - s['size_after']
            perc = diff * 100 / s['size_before']
            if diff >= 0:
                lines.append(tr("Spazio: {prima} → {dopo} (<b>risparmiati {diff}</b>, −{perc}%)",
                                prima=fmt_size(s['size_before']), dopo=fmt_size(s['size_after']),
                                diff=fmt_size(diff), perc=f"{perc:.0f}"))
                short += tr(" — risparmiati {diff}", diff=fmt_size(diff))
            else:
                lines.append(tr("Spazio: {prima} → {dopo}", prima=fmt_size(s['size_before']),
                                dopo=fmt_size(s['size_after'])))
        if s.get('page_size'):
            (w0, h0), (w1, h1) = s['page_size']
            if (w0, h0) == (w1, h1):
                lines.append(tr("Pagine: {w}×{h} px (la più grande), dimensione non modificata", w=w0, h=h0))
            else:
                lines.append(tr("Pagine: {w0}×{h0} → <b>{w1}×{h1} px</b> (la più grande)", w0=w0, h0=h0, w1=w1, h1=h1))
        if s['pages_kept']:
            lines.append(tr("Pagine lasciate nel formato originale: {n} (dettagli nel log)", n=s['pages_kept']))
        if s.get('rimasti'):
            lines.append(tr("Originali rimasti sul disco, perché non si possono cestinare o cancellare: {n} "
                            "(dettagli nel log)", n=s['rimasti']))
        lines.append(tr("Tempo: {t}", t=fmt_duration(s['elapsed'])))
        if s.get('recuperati'):
            lines.append("<br>" + tr("<b>Recuperati da file rovinati</b> (pagine mancanti o troncate, "
                                     "l'originale è nel cestino):"))
            lines += [f"• {n}: {quante}".replace("<", "&lt;") for n, quante in s['recuperati'][:8]]
        if n_err:
            lines.append("<br>" + (tr("<b>Errori</b>:") if s.get('tolti') else
                                    tr("<b>Errori</b> (gli originali non sono stati toccati):")))
            for name, err in s['errors'][:8]:
                lines.append(f"• {name}: {err}".replace("<", "&lt;"))
            if n_err > 8:
                lines.append(tr("… e altri {n} (vedi log)", n=n_err - 8))

        if self.chk_notify.isChecked():
            self._notify_system(title, short, ok=not (n_err or s['aborted']))

        box = QMessageBox(self)
        box.setIcon(icon)
        box.setWindowTitle(title)
        box.setText("<br>".join(lines))
        box.addButton(QMessageBox.StandardButton.Ok)
        rapporto = box.addButton(tr("Salva rapporto…"), QMessageBox.ButtonRole.ActionRole) if s.get('fumetti') else None
        box.exec()
        if rapporto and box.clickedButton() is rapporto:
            self.salva_rapporto(s)

    def salva_rapporto(self, s):
        """«Salva rapporto…»: lo stesso JSON di --manifest, dove sceglie l'utente (SHA-256 in un thread:
        con centinaia di fumetti grossi ci vuole un po')."""
        from .metadata_dialog import in_background
        from .rapporto import crea_rapporto, scrivi_rapporto
        nome = f"ComicOptimizer-{time.strftime('%Y-%m-%d-%H%M')}.json"
        percorso, _ = dialogo_file(QFileDialog.getSaveFileName, self, tr("Salva rapporto…"),
                                                  os.path.join(QStandardPaths.writableLocation(
                                                      QStandardPaths.StandardLocation.DocumentsLocation), nome),
                                                  "JSON (*.json)")
        if not percorso:
            return
        self.status_msg.setText(tr("Scrivo il rapporto…"))

        def fatto(_esito, errore):
            if errore:
                log.error(f"Rapporto non scritto: {errore}")
                QMessageBox.warning(self, tr("Salva rapporto…"), tr("Rapporto non scritto: {errore}", errore=errore))
            else:
                log.info(f"Rapporto scritto: '{percorso}'")
                self.status_msg.setText(tr("Rapporto scritto: {nome}", nome=os.path.basename(percorso)))
        in_background(self, lambda: scrivi_rapporto(percorso, crea_rapporto(s)), fatto)

    def _notify_system(self, title, body, ok=True):
        """Notifica del sistema operativo + suono (non blocca l'interfaccia)."""
        shown = False
        quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if sys.platform.startswith("linux") and shutil.which("notify-send"):
                icon = config.APP_ICON_PATH if config.APP_ICON_PATH else "dialog-information"
                subprocess.Popen(["notify-send", "-a", "ComicOptimizer", "-i", icon,
                                  f"ComicOptimizer — {title}", body], **quiet)
                shown = True
        except Exception as e:
            log.debug(f"notify-send non riuscito: {e}")
        if not shown and QSystemTrayIcon.isSystemTrayAvailable():
            if self._tray is None:
                ic = self.windowIcon()
                if ic.isNull():
                    ic = self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton)
                self._tray = QSystemTrayIcon(ic, self)
                self._tray.setToolTip("ComicOptimizer")
                self._tray.activated.connect(lambda *_: (self._riapri(), self.raise_(),
                                                         self.activateWindow()))
                self._tray.messageClicked.connect(lambda: (self._riapri(), self.raise_(),
                                                           self.activateWindow()))
            self._tray.show()
            mi = (QSystemTrayIcon.MessageIcon.Information if ok
                  else QSystemTrayIcon.MessageIcon.Warning)
            self._tray.showMessage(f"ComicOptimizer — {title}", body, mi, 8000)
            shown = True
        self._play_sound(ok, notification_shown=shown)
        QApplication.alert(self, 0)   # evidenzia l'app nella barra delle applicazioni

    def _play_sound(self, ok=True, notification_shown=False):
        quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if sys.platform == "win32":
                # la notifica di Windows ha già il suo suono
                if not notification_shown:
                    import winsound
                    winsound.MessageBeep(winsound.MB_ICONASTERISK if ok else winsound.MB_ICONHAND)
                return
            if sys.platform == "darwin":
                snd = "/System/Library/Sounds/" + ("Glass.aiff" if ok else "Basso.aiff")
                subprocess.Popen(["afplay", snd], **quiet)
                return
            if shutil.which("canberra-gtk-play"):
                subprocess.Popen(["canberra-gtk-play", "-i",
                                  "complete" if ok else "dialog-warning"], **quiet)
                return
            for f in ("/usr/share/sounds/freedesktop/stereo/complete.oga",
                      "/usr/share/sounds/freedesktop/stereo/bell.oga"):
                if os.path.exists(f):
                    for player in ("paplay", "pw-play"):
                        if shutil.which(player):
                            subprocess.Popen([player, f], **quiet)
                            return
        except Exception as e:
            log.debug(f"Suono di fine lavoro non riprodotto: {e}")
        QApplication.beep()

    def reset_ui(self):
        for p in list(self.cards.keys()):
            self.cards[p].selected = False
            self.cards[p].update_style()
        self._update_sel_buttons()
        self.last_clicked = None
        self.set_working(False)
        self.library.refresh()                        # file convertiti, rinominati o cestinati

    def show_update(self):
        box = QMessageBox(self)
        box.setWindowTitle(tr("Aggiorna app"))
        box.setText(tr("Versione in uso: <b>{versione}</b>", versione=APP_VERSION))
        controlla = box.addButton(tr("Controlla aggiornamenti"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr("Chiudi"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is not controlla:
            return
        self.upd_btn.setEnabled(False)
        self.upd_btn.setText(tr("Controllo…"))
        in_background(self, aggiorna.ultima_release, self._update_checked)

    def _update_checked(self, release, errore):
        self.upd_btn.setEnabled(True)
        self.upd_btn.setText(tr("Aggiorna app"))
        if errore:
            QMessageBox.warning(self, tr("Aggiorna app"), tr("Controllo non riuscito:\n{errore}", errore=errore))
            return
        tag = release.get("tag_name", "")
        if not aggiorna.piu_nuova(tag, APP_VERSION):
            QMessageBox.information(self, tr("Aggiorna app"), tr("Hai già l'ultima versione ({versione}).", versione=APP_VERSION))
            return
        exe = aggiorna.exe_in_uso()                   # solo su Windows
        in_uso = exe or aggiorna.appimage_in_uso()
        asset = aggiorna.asset_per(release, in_uso) if in_uso else None
        if not asset:            # macOS, programma avviato dai sorgenti, o cartella di Windows non scrivibile
            if QMessageBox.question(self, tr("Aggiorna app"), tr("È disponibile la versione {versione}.\n"
                                    "Apro la pagina per scaricarla?", versione=tag)) == QMessageBox.StandardButton.Yes:
                QDesktopServices.openUrl(QUrl(release["html_url"]))
            return
        domanda = tr("È disponibile la versione {versione}.\nScarico e sostituisco ora il programma?\n{percorso}",
                     versione=tag, percorso=os.path.dirname(exe)) if exe else \
            tr("È disponibile la versione {versione}.\nScarico e sostituisco ora l'AppImage?\n{percorso}",
               versione=tag, percorso=in_uso)
        if QMessageBox.question(self, tr("Aggiorna app"), domanda) != QMessageBox.StandardButton.Yes:
            return
        # spento fino alla fine: premuto di nuovo durante il download partiva un secondo download
        # sullo stesso file temporaneo (visto: «Errno 2 … AppImage.nuova» dopo l'aggiornamento riuscito)
        self.upd_btn.setEnabled(False)
        self.upd_btn.setText(tr("Scarico…"))
        totale = max(asset.get("size") or 0, 1)
        stato = {"fatti": 0}                          # lo aggiorna il download, lo legge il timer qui sotto
        attesa = QProgressDialog(tr("Scarico {nome}…", nome=asset['name']), tr("Annulla"), 0, 1000, self)
        attesa.setWindowTitle(tr("Aggiorna app"))
        attesa.setWindowModality(Qt.WindowModality.WindowModal)
        attesa.setMinimumDuration(0)
        attesa.setAutoClose(False)
        attesa.setAutoReset(False)
        attesa.canceled.connect(lambda: stato.update(annulla=True))
        avanzamento = QTimer(attesa)

        def avanza():
            fatti = stato["fatti"]
            attesa.setValue(fatti * 1000 // totale)
            attesa.setLabelText(tr("Scarico {nome}…\n{fatti} di {totale} ({perc}%)", nome=asset['name'],
                                   fatti=fmt_size(fatti), totale=fmt_size(totale), perc=fatti * 100 // totale))
        avanzamento.timeout.connect(avanza)
        avanzamento.start(250)
        attesa.show()

        def fine(nuova, errore):
            avanzamento.stop()
            attesa.close()
            self.upd_btn.setEnabled(True)
            self.upd_btn.setText(tr("Aggiorna app"))
            if isinstance(errore, aggiorna.Annullato):
                log.info("Aggiornamento annullato durante il download")
                QMessageBox.information(self, tr("Aggiorna app"), tr("Aggiornamento annullato: la versione attuale "
                                                                  "non è stata toccata."))
                return
            if errore:
                log.error(f"Aggiornamento non riuscito: {errore}")
                QMessageBox.warning(self, tr("Aggiorna app"), tr("Aggiornamento non riuscito:\n{errore}\n\n"
                                    "La versione attuale non è stata toccata.", errore=errore))
                return
            # scaricata e verificata, ma la versione in uso è ancora al suo posto: si può ancora tornare indietro
            box = QMessageBox(QMessageBox.Icon.Question, tr("Aggiorna app"), tr("Scaricata la versione {versione}.", versione=tag),
                              parent=self)
            riavvia = box.addButton(tr("Aggiorna e riavvia"), QMessageBox.ButtonRole.AcceptRole)
            # su Windows si sostituisce solo a programma chiuso
            dopo = None if exe else box.addButton(tr("Aggiorna, riavvio dopo"), QMessageBox.ButtonRole.ActionRole)
            box.addButton(tr("Annulla aggiornamento"), QMessageBox.ButtonRole.RejectRole)   # anche Esc e la X
            box.exec()
            scelto = box.clickedButton()
            if exe and scelto is riavvia and self.close():
                aggiorna.avvia(os.path.join(nuova, aggiorna.ESEGUIBILE), "--sostituisci")
                return
            if exe or scelto not in (riavvia, dopo):  # annullato, o la finestra è rimasta aperta (lavoro in corso)
                aggiorna.scarta(nuova)
                log.info("Aggiornamento annullato dopo il download")
                QMessageBox.information(self, tr("Aggiorna app"), tr("Aggiornamento annullato: il file scaricato è "
                                        "stato tolto, la versione attuale non è stata toccata."))
                return
            try:
                nuova = aggiorna.installa_appimage(nuova, in_uso)
            except OSError as e:
                log.error(f"Aggiornamento non installato: {e}")
                QMessageBox.warning(self, tr("Aggiorna app"), tr("Aggiornamento non installato:\n{errore}", errore=e))
                return
            log.info(f"AppImage aggiornata a {tag}")
            if scelto is riavvia:
                subprocess.Popen([nuova], start_new_session=True)
                self.close()

        def lavoro():
            scaricata = aggiorna.scarica(asset, in_uso, stato)
            return aggiorna.estrai_zip(scaricata, in_uso) if exe else scaricata

        in_background(self, lavoro, fine)

    def show_benvenuto(self):
        Benvenuto(self).show()

    def show_credits(self):
        msg = tr("<b>Creatore, Designer e Beta Tester (mio malgrado):</b> Michele Shuren Bancheri<br><br>"
               "Ho sviluppato ComicOptimizer perché la mia collezione di fumetti era un disastro e la mia pazienza era finita.<br><br>"
               "<b>Ringraziamenti Speciali:</b><br>&nbsp;&nbsp;• <b>A mia moglie Keyla Damaer</b>.<br>"
               "&nbsp;&nbsp;• <b>A me stesso:</b> Per non aver mollato al decimo errore di PyQt6.<br>"
               "&nbsp;&nbsp;• <b>A Gemini 3 Flash Preview:</b> Per aver risposto alle mie domande esistenziali sul codice alle tre di notte.<br>"
               "&nbsp;&nbsp;• <b>Al mio PC:</b> Per non essere esploso mentre compilavo e testavo centinaia di versioni.<br>"
               "&nbsp;&nbsp;• <b>A Claude:</b> Per aver scritto, riscritto e poi gentilmente cancellato più codice di quanto ne sia rimasto, "
               "senza mai lamentarsi (almeno a voce alta). Se ComicOptimizer funziona, il merito è anche suo; se ha un bug, "
               "è sicuramente colpa di un fumetto scritto in modo strano.")
        QMessageBox.information(self, "Credits", msg)

    def show_privacy(self):
        msg = tr("<b>Informativa sulla Privacy (100% Locale)</b><br><br><b>Sicurezza Integrale: I tuoi file non lasciano mai il PC.</b><br><br>"
               "La riservatezza dei tuoi dati e della tua collezione è la nostra priorità assoluta. ComicOptimizer è progettato secondo il principio della privacy-by-design.<br><br>"
               "<b>Ricerca online, solo se la usi tu:</b> la <i>Ricerca online</i>, nella finestra Info e rinomina, "
               "invia alla fonte scelta (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex, Manga Passion) <b>il testo che vedi e "
               "confermi</b>, con la tua chiave API se la fonte ne chiede una, e ne scarica schede e copertine. "
               "Se cerchi per ISBN, solo l'ISBN va a SBN, il catalogo delle biblioteche italiane. "
               "Mai i file o il percorso.<br><br>"
               "<b>Invio del log, solo se lo scegli tu:</b> dopo un errore il programma può proporti di mandare "
               "il log allo sviluppatore (con i nomi di fumetti e cartelle, mai i fumetti). Parte solo se premi "
               "Invia, e prima puoi vedere cosa contiene.<br><br>"
               "<b>Aggiornamenti e installazioni, solo se lo scegli tu:</b> Aggiorna app chiede a GitHub qual è l'ultima "
               "versione, e ciò che manca al programma si scarica solo se accetti di installarlo. A parte questi casi, "
               "l'app non usa Internet.<br><br>"
               "La tua libreria rimane sotto il tuo controllo.")
        QMessageBox.information(self, "Privacy", msg)

    def handle_selection(self, card, mod):
        cards = [
            self.grid_l.itemAt(i).widget()
            for i in range(self.grid_l.count())
            if self.grid_l.itemAt(i).widget()
        ]
        if mod & Qt.KeyboardModifier.ShiftModifier and self.last_clicked:
            idx1 = cards.index(self.last_clicked)
            idx2 = cards.index(card)
            for i in range(min(idx1, idx2), max(idx1, idx2) + 1):
                cards[i].selected = True
                cards[i].update_style()
        self.last_clicked = card
        self._update_sel_buttons()

    def _update_sel_buttons(self):
        """Mostra i pulsanti che dipendono da quanti fumetti sono selezionati."""
        sel_n = sum(1 for c in self.cards.values() if c.selected)
        self.btn_merge.setVisible(sel_n > 1)
        self.btn_rename.setVisible(sel_n > 0)
        self.btn_trash_sel.setVisible(sel_n > 0)
        self.btn_move.setVisible(sel_n > 0 and bool(self.library.root))
        self.btn_sel_all.setVisible(bool(self.cards))
        # solo con la lista mista e niente di scelto: a selezione fatta la barra serve agli altri pulsanti
        self.btn_sel_cbr.setVisible(not sel_n and len({p.lower().endswith(CBR) for p in self.cards}) == 2)
        self.btn_sel_all.setText(tr("DESELEZIONA TUTTO") if sel_n else tr("SELEZIONA TUTTO"))
        self.btn_all.setText(tr("AZIONI ({n})", n=sel_n) if sel_n else tr("AZIONI"))   # la freccia la mette Qt (menu)

    def select_all(self, on=True, solo=""):
        """`solo`: le estensioni da selezionare (le altre no); vuoto: tutte."""
        for p, c in self.cards.items():
            c.selected = on and p.lower().endswith(solo)
            c.update_style()
        self.last_clicked = None
        self._update_sel_buttons()

    def on_file_done(self, o, n, s):
        status_names = {0:"DA SISTEMARE", 1:"OK", 2:"RIPARATO", 3:"CONVERTITO", 4:"SALTATO", 5:"DANNEGGIATO"}
        label = status_names.get(s, str(s))
        if o == n and s not in (2, 3):              # stesso nome ma riparato/convertito: è completato
            log.info(f"File saltato: '{os.path.basename(o)}' → {label}")
        else:
            log.info(f"File completato: '{os.path.basename(o)}' → '{os.path.basename(n)}' [{label}]")
        if s in (2, 3):
            self._job_outputs.append(n)               # a fine lavoro, eventualmente nella libreria
        if o in self.cards:
            if n != o and n in self.cards:
                self.rem(n)   # card già presente per il file finale (unione o "Sovrascrivi")
            c = self.cards.pop(o)
            c.file_path = n
            c.name.setText(os.path.basename(n))
            c.set_status(s)
            self.cards[n] = c
            if not (self._fuori_dopo and s in (2, 3)):    # quelli che escono dalla lista non si rileggono
                c.set_pages(len(get_archive_file_list(n)))
                self.load_t(n)

    def import_files(self, paths):
        self.set_working(False)
        self.views.setCurrentWidget(self.work_tab)       # lista vuota alla fine: refresh_grid torna alla Libreria
        added = 0
        for p, count in paths:
            if p not in self.cards:
                if os.path.isdir(p) and not self._confirm_folder(p):
                    continue
                if os.path.isdir(p) and folder_has_loose_and_subs(p):
                    self._ask_loose_order(p)
                c = ComicCard(p)
                c.set_pages(count)
                c.edit_requested.connect(self.open_editor)
                c.repair_requested.connect(self._menu_azioni_card)
                c.remove_requested.connect(self.rem)
                c.trash_requested.connect(self.confirm_and_trash)
                c.rename_requested.connect(lambda path: self.rename_cards([path]))
                self.cards[p] = c
                self.load_t(p)
                c.set_status(file_status(p))
                added += 1
        log.info(f"Importati {added} file ({len(paths)} totali scansionati).")
        self.refresh_grid()

    def _show_skipped(self, skipped):
        """Un solo messaggio con i file non importati e il motivo."""
        if not skipped:
            return
        QMessageBox.warning(self, tr("Importazione"), avviso(
            tr("{n} file non importati:", n=len(skipped)),
            [(os.path.basename(p), f": {why}") for p, why in skipped], altri="… e altri {n} (vedi log)"))

    def _confirm_folder(self, folder):
        """Cartella con più sottocartelle: diventa davvero UN fumetto? (una libreria trascinata
        per sbaglio diventerebbe un unico CBZ enorme)"""
        pages = list_folder_pages(folder)
        subs = folder_subdirs(folder, pages)
        if len(subs) < 2:
            return True
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(tr("Cartella di immagini"))
        msg.setText(tr("La cartella <b>{nome}</b> contiene {sotto} sottocartelle e {immagini} immagini.<br><br>"
                       "Diventeranno <b>un solo fumetto</b>, con le sottocartelle una dopo l'altra in ordine naturale.<br>"
                       "Se invece è una raccolta di fumetti diversi, trascina le singole cartelle.",
                       nome=os.path.basename(folder), sotto=len(subs), immagini=len(pages)))
        b_yes = msg.addButton(tr("Sì, un solo fumetto"), QMessageBox.ButtonRole.AcceptRole)
        msg.addButton(tr("No, salta questa cartella"), QMessageBox.ButtonRole.RejectRole)
        msg.exec()
        ok = msg.clickedButton() == b_yes
        if not ok:
            log.info(f"Cartella '{os.path.basename(folder)}' saltata ({len(subs)} sottocartelle)")
        return ok

    def _ask_loose_order(self, folder):
        """Cartella con immagini sciolte e sottocartelle: dove vanno le sciolte?"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(tr("Ordine delle pagine"))
        msg.setText(tr("La cartella <b>{nome}</b> contiene sia immagini sciolte sia sottocartelle.<br><br>"
                       "Le immagini sciolte vanno messe:", nome=os.path.basename(folder)))
        msg.addButton(tr("Prima delle sottocartelle"), QMessageBox.ButtonRole.AcceptRole)
        b_after = msg.addButton(tr("Dopo le sottocartelle"), QMessageBox.ButtonRole.ActionRole)
        msg.exec()
        after = msg.clickedButton() == b_after
        (self._loose_last.add if after else self._loose_last.discard)(folder)
        log.info(f"Cartella '{os.path.basename(folder)}': immagini sciolte "
                 f"{'dopo' if after else 'prima del'}le sottocartelle")

    def _selected(self):
        return [p for p, c in self.cards.items() if c.selected]

    def card_menu(self):
        """Le azioni possibili sulle card selezionate (tasto destro), come nella Libreria."""
        sel = self._selected()
        menu = QMenu(self)
        if not sel:
            return menu
        if len(sel) == 1:
            menu.addAction(tr("Pagine"), lambda: self.open_editor(sel[0]))
        menu.addAction(tr("Info e rinomina"), lambda: self.rename_cards(sel))
        self._riempi_azioni(menu)
        menu.addSeparator()
        if len(sel) > 1:
            menu.addAction(tr("Unisci"), lambda: self.merge_paths(sel))
        if self.library.root:
            menu.addAction(tr("Sposta in libreria"), lambda: self.library.reorder(sel))
        menu.addSeparator()
        menu.addAction(tr("Togli dalla lista"), lambda: self.togli(sel))
        menu.addAction(tr("Cestina"), self.trash_selected)
        return menu

    def _menu_azioni_card(self, path):
        """Pulsante «Azioni» della card: il menu del tasto destro, solo per lei (anche se ne erano selezionate altre)."""
        card = self.cards.get(path)
        if card:
            card.selected = False
            self._card_menu(card, card.btn_r.mapToGlobal(card.btn_r.rect().bottomLeft()))

    def _card_menu(self, card, pos):
        if card and not card.selected:               # tasto destro su una card non selezionata: solo lei
            self.select_all(False)
            card.selected = True
            card.update_style()
            self.last_clicked = card
            self._update_sel_buttons()
        menu = self.card_menu()
        if not menu.isEmpty():
            menu.exec(pos)

    def merge_selected(self):
        self.merge_paths([p for p, c in self.cards.items() if c.selected])

    def merge_paths(self, paths):
        """Unisce i fumetti in un unico CBZ: si parte dall'ordine naturale del nome, la finestra lo cambia."""
        if not self._free():
            return
        sel = sorted(paths, key=lambda p: get_natural_sort_key(os.path.basename(p)))
        if len(sel) < 2:
            return
        dlg = MergeDialog(sel, self)
        if not dlg.exec():
            return
        name, dest = dlg.values()
        sel, fonte = dlg.ordine(), dlg.info_da()
        final_p = os.path.join(dest, name + ".cbz")
        log.info(f"Unione di {len(sel)} fumetti in '{final_p}': "
                 + ", ".join(os.path.basename(p) for p in sel))

        def ready(tasks, to_webp):
            if len(tasks) != len(sel):
                for t in tasks:
                    if t['tmp']:
                        shutil.rmtree(t['tmp'], ignore_errors=True)
                self.set_working(False)
                QMessageBox.warning(self, tr("Unisci"),
                                    tr("Non è stato possibile leggere tutti i fumetti: unione annullata, "
                                       "originali intatti (dettagli nel log)."))
                return
            self.start_processing([{
                'src': sel[0], 'extra_srcs': sel[1:], 'dest': final_p,
                'images': [img for t in tasks for img in t['images']],
                'tmp': tasks[0]['tmp'], 'extra_tmps': [t['tmp'] for t in tasks[1:]],
                'comicinfo': tasks[sel.index(fonte)]['comicinfo'],   # solo quello scelto con la spunta
                'edited': True, 'title': name,
            }], to_webp)

        self._run_prep(sel, dlg.to_webp, ready)

    def rename_selected(self):
        sel = [p for p, c in self.cards.items() if c.selected]
        if sel:
            self.rename_cards(sel)

    def info_dopo_import(self, nuovi):
        """Dopo un'importazione: info e nome di tutta la lista di lavoro (servono a spostarli nella libreria
        dopo la conversione), poi "Avanti" porta alla lista di lavoro."""
        if nuovi:
            capitoli = self._suwayomi(nuovi)
            if capitoli is not None:                  # None: aperte le Opzioni, si è già ripartiti da capo
                self.rename_cards(nuovi, chiudi="Avanti ▸ Lista di lavoro", dalla_cartella=capitoli)

    def _chiedi(self, testo, si, no, scelte=None, casella=None):
        """Domanda con due pulsanti, un menu di librerie (`scelte`: [(nome, cartella)]) e una casella.
        (sì?, cartella scelta, casella spuntata?). A parte, perché i test la sostituiscono."""
        box = QMessageBox(QMessageBox.Icon.Question, tr("Suwayomi"), testo, parent=self)
        menu = None
        if scelte:
            menu = QComboBox()
            for nome, cartella in scelte:
                menu.addItem(nome, cartella)
            box.layout().addWidget(menu, box.layout().rowCount(), 0, 1, box.layout().columnCount())
        if casella:
            box.setCheckBox(QCheckBox(casella))
        b_si = box.addButton(si, QMessageBox.ButtonRole.AcceptRole)
        box.addButton(no, QMessageBox.ButtonRole.RejectRole)
        box.exec()
        return (box.clickedButton() is b_si, menu.currentData() if menu else None,
                bool(box.checkBox() and box.checkBox().isChecked()))

    def _apri_libreria(self, cartella):
        self.library.scelta.setCurrentIndex(self.library.scelta.findData(cartella))

    def _suwayomi(self, paths):
        """Quali fumetti importati sono capitoli di Suwayomi (la serie dalla cartella sopra): dipende dalla
        libreria aperta, dove finiranno, e dai nomi («Chapter 12»). None se si aprono le Opzioni."""
        capitoli = {p for p in paths if dalla_cartella(p)}
        normali = [p for p in paths if p not in capitoli]
        esempio = next(iter(sorted(capitoli)), "")
        serie = os.path.basename(os.path.dirname(esempio))
        domanda = tr("Sembrano capitoli scaricati da Suwayomi ({nome}). Prendo la serie dalla cartella sopra "
                     "(«{serie}»)?", nome=os.path.basename(esempio), serie=serie)
        si, no = tr("Sì, da Suwayomi"), tr("No, sono fumetti normali")
        aperta = self.library.root
        if not (aperta and config.opzione("libreria/auto", False)):    # non finiscono in una libreria
            return capitoli if capitoli and self._chiedi(domanda, si, no)[0] else set()
        info = info_libreria(aperta)
        suwa = [c for c in librerie() if info_libreria(c).get("suwayomi")]
        if info.get("suwayomi"):
            altre = [(info_libreria(c)["nome"], c) for c in librerie() if c not in suwa]
            if normali and altre and not info.get("normali_ok"):
                cambia, cartella, basta = self._chiedi(
                    tr("{n} fumetti non sembrano di Suwayomi ({nome}) e finirebbero nella libreria Suwayomi "
                       "«{libreria}». In quale libreria li metto?", n=len(normali),
                       nome=os.path.basename(normali[0]), libreria=info["nome"]),
                    tr("Usa questa libreria"), tr("Tieni «{libreria}»", libreria=info["nome"]), altre,
                    tr("Non chiedere più per questa libreria"))
                if cambia:
                    self._apri_libreria(cartella)
                elif basta:
                    salva_info(aperta, normali_ok=True)
            return capitoli
        if not capitoli or not self._chiedi(domanda, si, no)[0]:
            return set()
        if suwa:
            passa, cartella, _b = self._chiedi(
                tr("La libreria aperta «{libreria}» non è una libreria Suwayomi. Passo a:", libreria=info["nome"]),
                tr("Cambia libreria"), tr("Tieni «{libreria}»", libreria=info["nome"]),
                [(info_libreria(c)["nome"], c) for c in suwa])
            if passa:
                self._apri_libreria(cartella)
        elif self._chiedi(tr("Non hai librerie Suwayomi: i capitoli finiranno in «{libreria}». Ne crei una? "
                             "(Opzioni → Librerie, casella «Suwayomi»; i fumetti restano nella lista di lavoro)",
                             libreria=info["nome"]), tr("Apri le Opzioni"), tr("Continua così"))[0]:
            self.library.options()
            self.info_dopo_import(paths)              # da capo, con le librerie nuove
            return None
        return capitoli

    def rename_cards(self, paths, chiudi="Chiudi", dalla_cartella=()):
        """Finestra Info e rinomina. I CBZ si salvano da lì; gli altri formati si convertono dopo la
        chiusura, con la catena di "Ripara/Converti CBZ", per scrivere le info."""
        if not self._free():
            return
        batch = history.new_batch()          # tutti i passaggi della finestra sono un'operazione
        # capitoli di Suwayomi: scelti all'importazione, o già in una libreria Suwayomi
        cartella = set(dalla_cartella) | {p for p in paths if libreria_suwayomi(p)}
        dlg = MetadataDialog(paths, self, on_rename=lambda pairs: self._do_renames(pairs, batch), chiudi=chiudi,
                             dalla_cartella=cartella)
        dlg.exec()   # resta aperta per più passaggi: ogni "Rinomina" chiama _do_renames
        if self._closing:                             # chiusa insieme al programma: niente conversioni
            return
        self._refresh_undo()
        if dlg.alla_libreria:
            self.show_view(self.library)
        if dlg.da_sistemare:
            self.sistema(dlg.paths, dlg.conversioni, dlg.converti_webp, dlg.copertine_nuove)
        return dlg

    def sistema(self, paths, info, webp, copertine={}):
        """«Salva dati, converti e sposta»: una conversione sola per fumetto (CBZ o WebP, con le info dei file non CBZ
        e il nome già scelto), poi nella libreria e fuori dalla lista. Un CBZ già a posto (o già in WebP) si
        sposta e basta; se non c'è neanche dove spostarlo resta nella lista, e lo si dice."""
        paths = [p for p in paths if os.path.exists(p)]
        stati = {p: file_status(p) for p in paths}
        # come «Converti WebP» senza selezione: un fumetto già in WebP (3) non si ricomprime
        lavoro = [p for p in paths if p in info or stati[p] not in (1, 3) or (webp and stati[p] != 3)]
        pronti = [p for p in paths if p not in lavoro]
        fermi = [] if lavoro or self._sposta_in_libreria() else [
            p for p in pronti if not any(r and in_libreria(p, r) for r in librerie() + [self.library.root])]
        self.togli([p for p in pronti if p not in fermi])
        self.library.auto_move(pronti)
        if fermi:
            log.info(f"Salva dati, converti e sposta: {len(fermi)} fumetti già a posto, niente da convertire né dove spostarli")
            box = QMessageBox(QMessageBox.Icon.Information, tr("Info e rinomina"),
                              tr("Niente da convertire: i fumetti sono già CBZ a posto e le modifiche sono salvate."),
                              parent=self)
            box.setInformativeText(self._perche_restano())
            opzioni = box.addButton(tr("Apri le Opzioni"), QMessageBox.ButtonRole.ActionRole)
            box.setDefaultButton(box.addButton(QMessageBox.StandardButton.Ok))
            box.exec()
            if box.clickedButton() is opzioni:
                self.library.options()
                if self._sposta_in_libreria():        # libreria appena creata: ora si possono spostare
                    self.togli(fermi)
                    self.library.auto_move(fermi)
        if lavoro:
            log.info(f"Salva dati, converti e sposta: {len(lavoro)} fumetti, {len(info)} con le info, webp={webp}")
            self._fuori_dopo = True
            self.process_paths(lavoro, webp, lambda p: {'info': info_per_conversione(info[p]), 'info_job': True,
                                                        'copertine': copertine.get(p)} if p in info else {})

    def _sposta_in_libreria(self):
        return config.opzione("libreria/auto", False) and bool(self.library.root)

    def _perche_restano(self):
        if not self.library.root:
            return tr("I fumetti sono rimasti nelle loro cartelle: non hai ancora una libreria dove metterli "
                      "(Opzioni → Librerie).")
        return tr("I fumetti sono rimasti nelle loro cartelle: lo spostamento nella libreria è spento "
                  "(Opzioni → Librerie).")

    def undo_rename(self):
        """Rimette i nomi di prima ai fumetti dell'ultima rinomina (mai sovrascrivendo)."""
        if self._undo_batch:
            self.undo_batch(self._undo_batch)

    def undo_batch(self, batch):
        """Annulla un'operazione della cronologia, dall'ultimo file rinominato al primo.
        I file che non ci sono più (spostati, convertiti) si saltano. Restituisce quanti annullati."""
        if not self._free():
            return 0
        pairs, missing, back = [], [], set()
        for old, new in reversed(batch["pending"]):
            # con più passaggi (A→B, poi B→C) B riappare solo dopo aver annullato B→C
            if os.path.exists(new) or new in back:
                pairs.append((new, old))
                back.add(old)
            else:
                missing.append(os.path.basename(new))
        if pairs:
            # con più passaggi (C→B, B→A) si mostra solo il risultato: C→A
            piano, inizio, catena = {}, {}, {}
            for da, a in pairs:
                primo = inizio.pop(da, da)
                piano[primo] = a
                inizio[a] = primo
                catena[(da, a)] = primo
            conferma = ConfermaRinomina(list(piano.items()), self, "Annulla rinomina",
                                        tr("Ripristinare i nomi di {n} file?\n"
                                           "(spunta quelli da ripristinare; senza spunte, tutti)", n=len(piano)), "Ripristina",
                                        scegli=True)
            if not conferma.exec():
                return 0
            scelti = {primo for primo, _a in conferma.scelti()}
            pairs = [p for p in pairs if catena[p] in scelti]   # solo i passaggi dei file spuntati
        log.info(f"Annulla rinomina: {len(pairs)} file" + (f", {len(missing)} non più presenti" if missing else ""))
        done = self._do_renames(pairs)
        for _new, old in done:
            history.record_undo(batch["id"], old)
        if missing:
            QMessageBox.warning(self, tr("Annulla rinomina"),
                                avviso(tr("{n} file non ci sono più con il nome nuovo (spostati, convertiti "
                                          "o rinominati fuori dall'app) e sono stati saltati:", n=len(missing)), missing))
        self._refresh_undo()
        return len(done)

    def _refresh_undo(self):
        """"Annulla rinomina" per l'ultima operazione, se ha ancora file da riportare indietro."""
        last = next(iter(history.batches()), None)
        ok = last and [p for p in last["pending"] if os.path.exists(p[1])]
        self._undo_batch = last if ok else None
        self.btn_undo_rename.setVisible(bool(ok))

    def show_history(self):
        HistoryDialog(self, self.undo_batch).exec()

    def _do_renames(self, pairs, batch=None):
        """Rinomina sul disco (solo il nome, mai sovrascrivendo) e aggiorna le card.
        Con `batch` ogni rinomina riuscita va subito nella cronologia su disco.
        Restituisce le coppie (vecchio, nuovo) riuscite."""
        errors, done = [], []
        sposta = any(os.path.dirname(o) != os.path.dirname(n) for o, n in pairs)
        verbo = tr("Spostamento") if sposta else tr("Rinomina")
        self._spostando = True                        # intanto nessun altro lavoro sugli stessi file
        # processEvents fa girare la finestra: spente tutte, clic e file trascinati non arrivano a metà
        spente = [w for w in QApplication.topLevelWidgets() if w.isVisible() and w.isEnabled()] if len(pairs) > 1 else []
        attivo = QApplication.focusWidget()
        for w in spente:
            w.setEnabled(False)
        try:
            for i, (old, new) in enumerate(pairs, 1):
                if len(pairs) > 1:                        # fra due dischi è una copia: si vede che lavora
                    self.set_working(True, f"{verbo}: {i}/{len(pairs)} — {os.path.basename(old)}", i - 1, len(pairs))
                    QApplication.processEvents()
                c_era = os.path.exists(new)
                try:
                    # ricontrollo: su Linux os.rename sovrascriverebbe in silenzio
                    if c_era and not os.path.samefile(old, new):
                        raise FileExistsError(tr("esiste già un file con questo nome"))
                    os.makedirs(os.path.dirname(new), exist_ok=True)   # spostamento nella libreria
                    shutil.move(old, new)                 # come os.rename, ma anche verso un altro disco
                except OSError as e:
                    # fra due dischi è una copia: interrotta (disco pieno, staccato) lascia il nuovo a metà.
                    # Una cartella no: l'errore può venire dalla cancellazione dell'originale, che ha già perso
                    # dei file, e la copia è l'unica intera (restano tutte e due)
                    if not c_era and os.path.isfile(old) and os.path.lexists(new):
                        try:
                            shutil.rmtree(new) if os.path.isdir(new) else os.remove(new)
                        except OSError as e2:
                            log.warning(f"Copia a metà non tolta '{new}': {e2}")
                    log.error(f"Rinomina fallita: '{os.path.basename(old)}': {e}")
                    errors.append((os.path.basename(old), f": {e}"))
                    continue
                if os.path.basename(old) == os.path.basename(new):
                    log.info(f"Spostato in '{os.path.dirname(new)}': '{os.path.basename(new)}'")
                else:
                    log.info(f"Rinominato: '{os.path.basename(old)}' → '{os.path.basename(new)}'")
                if batch:
                    history.record(batch, old, new)
                done.append((old, new))
                if old in self.cards:
                    c = self.cards.pop(old)
                    c.file_path = new
                    c.name.setText(os.path.basename(new))
                    self.cards[new] = c
                if old in self._loose_last:
                    self._loose_last.discard(old)
                    self._loose_last.add(new)
        finally:
            self._spostando = False
            for w in spente:
                w.setEnabled(True)
            if spente and attivo:
                attivo.setFocus()
        doppioni.rinominati(done)
        # la cartella di partenza rimasta vuota va nel cestino (mai la libreria né le cartelle sopra)
        for vuota in cartelle_vuote([os.path.dirname(o) for o, n in done if os.path.dirname(o) != os.path.dirname(n)],
                                    librerie() + [self.library.root]):
            log.info(f"Cartella vuota nel cestino: '{vuota}'")
            if not _trash_file_cross_platform(vuota):
                log.warning(f"  → non spostata nel cestino: '{vuota}'")
        self.reset_ui()
        self.refresh_grid()
        if errors:
            QMessageBox.warning(self, verbo, avviso((tr("Non spostati") if sposta else tr("Non rinominati"))
                                                    + tr(" (dettagli nel log):"), errors))
        elif sposta and done:
            testo = (html.escape(tr("Spostati {n} fumetti.", n=len(done)) + "\n\n" + tr("Ora sono in:")).replace("\n", "<br>")
                     + "<br>" + elenco_cartelle([os.path.dirname(n) for _o, n in done], librerie() + [self.library.root]))
            if not set(self.library.paths).isdisjoint(n for _o, n in done):
                testo += "<br><br>" + html.escape(tr("Nella Libreria li vedi ancora perché stai guardando anche le "
                                                     "sottocartelle, o i risultati di una ricerca o di un filtro."))
            QMessageBox.information(self, tr("Spostamento"), testo)
        return done

    def trash_file(self, p, togli=True, trash=True):
        """Sposta nel cestino (o in TRASH, se abilitata); se non si può il file resta dov'è. True se spostato."""
        log.info(f"Cestino: '{os.path.basename(p)}'")
        if _trash_file_cross_platform(p):
            log.info("  → spostato nel cestino con successo.")
        elif not (trash and in_trash(p)):
            log.warning(f"  → non spostato nel cestino, resta al suo posto: '{p}'")
            return False
        if togli:
            self.rem(p)
        return True
    def trash_files(self, paths, avvisa=True):
        """Più file: un solo messaggio per quelli che non si sono potuti spostare.
        `avvisa` False (doppioni): solo il cestino, e quello che resta lo tratta chi chiama."""
        failed = [p for p in paths if not self.trash_file(p, togli=False, trash=avvisa)]
        self.togli([p for p in paths if p not in failed])
        if failed and avvisa:
            QMessageBox.warning(
                self, tr("Cestino"),
                avviso(tr("{n} file non spostati nel cestino: il disco non ne ha uno "
                   "(es. disco di rete) o il file non è accessibile.\n"
                   "Sono rimasti al loro posto, niente è stato cancellato.", n=len(failed)), [os.path.basename(p) for p in failed]))
        self.reset_ui()
        return [p for p in paths if p not in failed]

    def _scegli(self, icona, testo, paths, *scelte):
        """Una domanda sui doppioni coi suoi pulsanti; restituisce quello scelto, "" con Annulla (o Esc)."""
        box = QMessageBox(icona, tr("Cestina doppioni"), testo, parent=self)
        box.setInformativeText(elenco([(os.path.basename(p), f" — {os.path.dirname(p)}") for p in paths]))
        pulsanti = {box.addButton(s, QMessageBox.ButtonRole.ActionRole): s for s in scelte}
        annulla = box.addButton(tr("Annulla"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(annulla)
        box.setEscapeButton(annulla)
        box.exec()
        return pulsanti.get(box.clickedButton(), "")

    def cestina_doppioni(self, doppi, tenuti):
        """I doppioni nel cestino: una riga nel log per ognuno e un avviso alla fine. `tenuti`: doppione → copia che
        resta. Dove il cestino non c'è: TRASH se è abilitata, se no si chiede (TRASH, o cancellarli per sempre)."""
        if not self._free():
            return
        cestino, trash, cancella = tr("Nel cestino"), tr("Nella cartella TRASH"), tr("Cancella per sempre")
        scelta = self._scegli(QMessageBox.Icon.Question, tr(
            "Togliere {n} doppioni?\nDi ogni gruppo resta la copia con le info (ComicInfo), poi quella col nome più corto.",
            n=len(doppi)), doppi, cestino)
        if scelta == cestino:
            spostati = self.trash_files(doppi, avvisa=False)
            for p in spostati:
                log.info(f"Doppione nel cestino: '{p}'" + (f" (resta '{tenuti[p]}')" if p in tenuti else ""))
            if spostati:
                QMessageBox.information(self, tr("Cestina doppioni"), avviso(
                    tr("{n} doppioni spostati nel cestino: se serve si recuperano da lì.", n=len(spostati)),
                    [os.path.basename(p) for p in spostati]))
            fatti = set(spostati)
            doppi = [p for p in doppi if p not in fatti]
            scelta = doppi and trash if config.opzione("lavoro/trash", False) else doppi and self._scegli(QMessageBox.Icon.Warning, tr(
                "{n} doppioni non si possono mettere nel cestino: il disco non ne ha uno (es. disco di rete) o il file non è "
                "accessibile.\n\nPuoi metterli nella cartella TRASH, o cancellarli per sempre: in quel caso non si potranno "
                "recuperare.\nPrima di cancellare ogni doppione si controlla che la copia che resta sia integra e non abbia "
                "meno pagine: nel dubbio il doppione resta.", n=len(doppi)), doppi, trash, cancella)
        if scelta == trash:
            self._doppioni_in_trash(doppi)
        elif scelta == cancella:
            self._cancella_doppioni(doppi, tenuti)

    def _doppioni_in_trash(self, doppi):
        """Nella cartella TRASH della loro libreria, con le stesse sottocartelle (fuori da una libreria: accanto).
        È uno spostamento come gli altri: mai sovrascrivendo, e la Cronologia lo annulla."""
        piano, presi = [], set()
        for p in doppi:
            dest = percorso_in_trash(p, presi)
            presi.add(os.path.normcase(dest))
            piano.append((p, dest))
        fatti = self._do_renames(piano, history.new_batch())
        self.togli([nuovo for _p, nuovo in fatti])    # dalla lista di lavoro escono, come col cestino
        self._refresh_undo()

    def _cancella_doppioni(self, doppi, tenuti):
        """Doppioni su un disco senza cestino: per sempre (già confermato)."""
        w = CancellaDoppioni(doppi, tenuti)
        testo = lambda v, t: self.set_working(True, tr("Cancello i doppioni: {v}/{t}", v=v, t=t), v, t)
        testo(0, len(doppi))
        w.progress.connect(testo)

        def fine(cancellati, lasciati):
            self._discard_thread(w)
            self.togli(cancellati)
            self.reset_ui()
            esito = tr("{n} doppioni cancellati per sempre.", n=len(cancellati))
            if lasciati:
                esito = avviso(esito + "\n\n" + tr("{n} lasciati al loro posto (tutti nel log):", n=len(lasciati)),
                               [(os.path.basename(p), f": {motivo}") for p, motivo in lasciati])
            QMessageBox.information(self, tr("Cestina doppioni"), esito)
        w.finished.connect(fine)
        w.cancelled.connect(lambda: (self._discard_thread(w), self.reset_ui()))   # errore imprevisto
        self._add_thread(w)
        w.start()

    def trash_selected(self):
        if not self._free():
            return
        sel = [p for p, c in self.cards.items() if c.selected]
        if sel and QMessageBox.question(
            self, tr("Cestina"), tr("Spostare {n} file nel cestino?", n=len(sel))
        ) == QMessageBox.StandardButton.Yes:
            self.trash_files(sel)

    def _riempi_azioni(self, menu):
        """Voci di AZIONI (come nella Libreria): sui selezionati, o su tutti i fumetti idonei della lista."""
        sel = self._selected()
        cards = {p: self.cards[p] for p in sel} if sel else self.cards
        # senza selezione: niente doppioni né danneggiati, e i già convertiti non si ricomprimono
        ripara = list(cards) if sel else [p for p, c in cards.items() if c.status_code in (0, 1)]
        converti = list(cards) if sel else [p for p, c in cards.items() if c.status_code not in (3, 4, 5)]
        for testo, paths, webp in (("Ripara/Converti CBZ", ripara, False), ("Converti WebP", converti, True)):
            menu.addAction(f"{tr(testo)} ({len(paths)})",
                           lambda p=paths, w=webp: self._free() and self.process_paths(p, w)).setEnabled(bool(paths))
        grigi = list(cards) if sel else [p for p, c in cards.items() if c.status_code not in (4, 5)]
        menu.addAction(tr("Converti in JPG ({n})", n=len(grigi)),
                       lambda: self.converti_jpg(grigi)).setEnabled(bool(grigi))
        menu.addAction(tr("Converti in scala di grigi ({n})", n=len(grigi)),
                       lambda: self.converti_grigi(grigi)).setEnabled(bool(grigi))
        cbz = [p for p, c in cards.items() if p.lower().endswith(".cbz") and c.status_code != 5]   # 5: danneggiato
        menu.addAction(tr("Esporta EPUB ({n})", n=len(cbz)), lambda: self.esporta_epub(cbz)).setEnabled(bool(cbz))
        tutti = list(cards)
        self.library.voci_librerie(menu, tr("Sistema tutti in libreria ({n})", n=len(tutti)), tutti)
        doppi = [p for p, c in cards.items() if c.status_code == 4]
        if doppi:
            menu.addSeparator()
            menu.addAction(tr("Cestina doppioni ({n})", n=len(doppi)), lambda: self.cestina_doppioni(doppi, self.dupe_of))

    def converti_jpg(self, paths):
        """«Converti in JPG»: un formato solo, per i lettori che non aprono il WebP; qualità e misura delle
        Opzioni come per il WebP. Poi il fumetto conta come convertito: non torna in WebP da solo."""
        if paths and self._free() and QMessageBox.question(
                self, tr("Converti in JPG"), tr("Tutte le pagine di {n} fumetti diventano JPG; quelle già in JPG restano "
                                                "come sono. Il JPG pesa di più del WebP: conviene se il tuo lettore "
                                                "non apre il WebP. Continuare?", n=len(paths))
                ) == QMessageBox.StandardButton.Yes:
            self.process_paths(paths, "jpg")

    def converti_grigi(self, paths):
        """«Converti in scala di grigi»: tutte le pagine in grigio (lettori e-ink), nel loro formato,
        con le solite garanzie (CBZ verificato, poi l'originale nel cestino). Non sposta nella libreria."""
        if paths and self._free() and QMessageBox.question(
                self, tr("Scala di grigi"), tr("Tutte le pagine di {n} fumetti diventano in bianco e nero, "
                                               "anche quelle a colori. Continuare?", n=len(paths))
                ) == QMessageBox.StandardButton.Yes:
            self.process_paths(paths, False, extra=lambda p: {'grigi': True})

    def esporta_epub(self, paths):
        """«Esporta EPUB»: un EPUB di ogni CBZ nella cartella scelta (per Kobo, Kindle, Komga). I CBZ restano."""
        from .cbz import read_comicinfo
        from .epub_export import crea_epub, titolo_epub
        if not paths or not self._free():
            return
        senza = [p for p in paths if not titolo_epub(read_comicinfo(p))]
        if senza:
            # senza info il titolo sul lettore sarebbe il nome del file: meglio chiedere
            box = QMessageBox(QMessageBox.Icon.Question, tr("Esporta EPUB"),
                              tr("{n} fumetti non hanno serie, volume o titolo: sul lettore il titolo "
                                 "sarà il nome del file.", n=len(senza)), parent=self)
            box.setInformativeText(elenco([os.path.basename(p) for p in senza]))
            b_info = box.addButton(tr("Scrivi le info…"), QMessageBox.ButtonRole.AcceptRole)
            b_nome = box.addButton(tr("Usa il nome del file"), QMessageBox.ButtonRole.ActionRole)
            box.addButton(tr("Annulla"), QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() is b_info:
                dlg = self.rename_cards(senza)
                if dlg is None or dlg.da_sistemare:    # «Salva dati, converti e sposta»: prima finisce quel lavoro
                    return
                # da capo: chi ha ancora le info vuote (finestra chiusa senza scriverle) si richiede
                return self.esporta_epub([p for p in paths if p not in senza]
                                         + [p for p in dlg.paths if os.path.exists(p)])
            elif box.clickedButton() is not b_nome:
                return
        cfg = QSettings(*config.SETTINGS)
        cartella = cfg.value("epub/cartella", "") or ""
        # cartella fissa delle Opzioni; se non c'è (es. il Kobo staccato) si chiede, partendo da lì
        if not (config.opzione("epub/cartella_fissa", False) and os.path.isdir(cartella)):
            cartella = dialogo_file(QFileDialog.getExistingDirectory, self, tr("Dove salvo gli EPUB?"), cartella or
                                                        QStandardPaths.writableLocation(
                                                            QStandardPaths.StandardLocation.DocumentsLocation))
            if not cartella:
                return
            cfg.setValue("epub/cartella", cartella)
        lato, grigi, per_serie = (config.opzione("epub/lato", 0), config.opzione("epub/grigi", False),
                                  config.opzione("epub/per_serie", False))
        log.info(f"Esporta EPUB: {len(paths)} fumetti in '{cartella}', lato={lato}, grigi={grigi}, per serie={per_serie}")
        self._esportando = True
        self._ferma_epub.clear()
        self._epub_finito.clear()
        self.set_working(True, tr("Esporto in EPUB {n} fumetti…", n=len(paths)))

        def lavoro():
            fatti, errori = [], []
            for p in paths:
                if self._ferma_epub.is_set():
                    break
                try:
                    fatti.append(crea_epub(p, cartella, lato, grigi, per_serie, self._ferma_epub))
                    log.info(f"  EPUB: '{os.path.basename(fatti[-1])}'")
                except Exception as e:
                    log.warning(f"  EPUB di '{os.path.basename(p)}' non riuscito: {e}")   # nel riepilogo
                    errori.append(os.path.basename(p))
            self._epub_finito.set()
            return fatti, errori

        def fine(esito, errore):
            self._esportando = False
            if self._closing:
                return
            self.set_working(False)
            fatti, errori = esito or ([], [str(errore)])
            testo = tr("{n} EPUB salvati in:\n{cartella}", n=len(fatti), cartella=cartella)
            if errori:
                testo = avviso(testo + "\n\n" + tr("Non riusciti (dettagli nel log):"), errori)
            box = QMessageBox(QMessageBox.Icon.Information, tr("Esporta EPUB"), testo, parent=self)
            b_apri = box.addButton(tr("Apri la cartella"), QMessageBox.ButtonRole.AcceptRole)
            box.addButton(tr("Chiudi"), QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() is b_apri:
                QDesktopServices.openUrl(QUrl.fromLocalFile(cartella))
        in_background(self, lavoro, fine)

    def open_editor(self, path):
        if not self._free():
            return
        self.set_working(True, "Apertura...")
        l = LoadingWorker(path, path in self._loose_last)
        l.progress.connect(lambda v, t: self.set_working(True, tr("Apertura: Pagina {v}/{t}...", v=v, t=t), v, t))

        def done(p, t, i):
            self.set_working(False)
            self._discard_thread(l)
            dlg = AdvancedEditor(p, t, i, self)
            if dlg.exec():
                # get_paths() converte già le immagini aggiunte nel formato prevalente
                self.start_processing([{'src': p, 'images': dlg.get_paths(), 'tmp': t,
                                        'comicinfo': find_comicinfo(t), 'edited': True}],
                                      to_webp=False)
            else:
                shutil.rmtree(t, ignore_errors=True)

        l.finished.connect(done)
        l.error.connect(lambda m: (self._discard_thread(l), self.set_working(False),
                                   QMessageBox.warning(self, tr("Errore"), m)))
        self._watch_stop(l)
        l.start()
        self._add_thread(l)

    def process_paths(self, paths, to_webp, extra=None):
        """Sistema/Converti/Salva info: ogni fumetto si estrae subito prima di convertirlo (dentro
        ProcessingWorker), non tutti all'inizio. extra(percorso) → campi in più del task."""
        tasks = [{'src': p, 'lazy': True, 'loose_last': p in self._loose_last,
                  'pages': getattr(self.cards.get(p), 'page_count', 0), **(extra(p) if extra else {})}
                 for p in paths]
        log.info(f"Lavoro su {len(tasks)} fumetti (estrazione durante la conversione)")
        self.start_processing(tasks, to_webp)

    def _run_prep(self, paths, to_webp, ready):
        """Estrazione di tutti i fumetti (BatchPrepWorker), poi ready(tasks, to_webp): serve all'unione,
        che li vuole tutti pronti insieme. Stop la annulla tutta."""
        self.set_working(True, "Preparazione...")
        bw = BatchPrepWorker(paths, to_webp, self._loose_last)
        bw.progress.connect(lambda v, t: self.set_working(True, tr("Estrazione: {v}/{t}", v=v, t=t), v, t))
        bw.page_progress.connect(self._on_prep_pages)
        bw.ready.connect(lambda tasks, mv: (self._discard_thread(bw), ready(tasks, mv)))
        self._watch_stop(bw)
        bw.start()
        self._add_thread(bw)

    def _watch_stop(self, worker):
        """Lavoro fermato con Stop: si torna allo stato di prima (i temporanei li ha già tolti lui)."""
        def stopped():
            self._discard_thread(worker)
            self.set_working(False)
            log.info(f"Stop: {type(worker).__name__} annullato, nessun file modificato")
            QMessageBox.information(self, "Stop", tr("Lavoro annullato: nessun fumetto è stato modificato "
                                                    "e i file temporanei sono stati cancellati."))
        worker.cancelled.connect(stopped)

    def request_stop(self):
        if self.current_worker:                       # conversione: alcuni fumetti possono essere già finiti
            dlg = StopDialog(self)
            r   = dlg.exec()
            if r == 1:
                self.current_worker.abort_now()
                self.status_msg.setText(tr("Interruzione in corso, pulizia file temporanei..."))
            elif r == 2:
                self.current_worker.stop_later()
                self.status_msg.setText(tr("Termino il fumetto in corso, poi mi fermo..."))
            return
        # importazione, analisi, estrazione, apertura dell'editor: niente è stato ancora scritto
        # (i doppioni già cancellati li dice il riepilogo)
        with self._threads_lock:
            jobs = [t for t in self._active_threads
                    if isinstance(t, (ImportWorker, AnalysisWorker, BatchPrepWorker, LoadingWorker,
                                      CancellaDoppioni))]
        for t in jobs:
            t.abort()
        if jobs:
            self.status_msg.setText(tr("Interruzione in corso, pulizia file temporanei..."))

    THUMBS_AT_ONCE = max(2, os.cpu_count() or 2)   # miniature caricate in parallelo

    def load_t(self, p):
        """Miniatura della card: in coda, al massimo THUMBS_AT_ONCE alla volta
        (importando 1000 CBR non partono 1000 processi 7z insieme)."""
        self._thumb_queue.append(p)
        self._next_thumbs()

    def _next_thumbs(self):
        while self._thumb_queue and self._thumbs_running < self.THUMBS_AT_ONCE:
            p = self._thumb_queue.popleft()
            if p not in self.cards or self._closing:
                continue
            w = ThumbWorker(p)
            w.done.connect(self._on_thumb_done)
            # "finished" arriva sempre, anche se la miniatura non riesce
            w.finished.connect(lambda w=w: self._thumb_finished(w))
            self._thumbs_running += 1
            self._add_thread(w)
            w.start()

    def _thumb_finished(self, w):
        self._discard_thread(w)
        self._thumbs_running -= 1
        self._next_thumbs()

    def _on_thumb_done(self, path, data):
        if path not in self.cards:
            return
        # QPixmap creato nel main thread dai bytes raw (thread-safe)
        pix = QPixmap()
        if pix.loadFromData(data):
            self.cards[path].set_pixmap(pix)
        else:
            log.warning(f"load_t: QPixmap.loadFromData fallito per '{path}'")

    def clear_all(self):
        for p in list(self.cards.keys()):
            self._via(self.cards[p])
        self.cards.clear()
        self.refresh_grid()
        self.reset_ui()

    def refresh_grid(self):
        # Svuota la griglia
        for i in reversed(range(self.grid_l.count())):
            w = self.grid_l.itemAt(i).widget()
            if w:
                w.setParent(None)

        n    = len(self.cards)
        if not n and not self._solo_lavoro:
            self.views.setCurrentWidget(self.library)   # lista vuota: si torna alla Libreria
        self.library.b_lavoro.setText(tr("OFFICINA ({n}) ▸", n=n) if n else tr("OFFICINA ▸"))
        cols = self._view_cols()
        self._grid_cols = cols
        self._apply_window_width(cols)
        # la griglia al centro (lo spazio avanzato si divide ai due lati); una fila sola non piena resta a sinistra
        self.grid_l.setAlignment(Qt.AlignmentFlag.AlignTop | (
            Qt.AlignmentFlag.AlignHCenter if self.isMaximized() or n >= cols else Qt.AlignmentFlag.AlignLeft))

        for i, p in enumerate(sorted(self.cards.keys(), key=get_natural_sort_key)):
            self.grid_l.addWidget(self.cards[p], i // cols, i % cols)
        empty = not self.cards
        self.grid_stack.setCurrentWidget(self.empty_lbl if empty else self.scroll)
        self.top_bar_scroll.setVisible(not empty or self._solo_lavoro)   # vuota da OFFICINA: serve ← LIBRERIA
        if empty != self._was_empty:   # la frase cambia solo quando la lista si svuota/riempie
            self._was_empty = empty
            self.hint_lbl.setText(tr(random.choice(_EMPTY_HINTS) if empty else _HINT_CARDS))
            self.hint_lbl.setToolTip(tr("Formati: CBZ, CBR, CB7, ZIP, RAR, 7Z, CBT, PDF, EPUB a fumetti e cartelle di immagini")
                                     if empty else tr(_HINT_CARDS_TIP))
        if self.last_clicked not in self.cards.values():
            self.last_clicked = None   # card rimossa: lo Shift+click ripartirebbe da lei
        self._update_sel_buttons()
        self._fit_height()   # la riga dei pulsanti può essere appena ricomparsa

    def rem(self, p):
        self.togli([p])

    def togli(self, paths):
        """Fuori dalla lista, poi la griglia si ridisegna una volta sola: un ridisegno per card, con 300
        fumetti a fine «Salva dati, converti e sposta», fermava l'interfaccia per mezzo minuto."""
        via = [self.cards.pop(p) for p in paths if p in self.cards]
        for c in via:
            self._via(c)
        if via:
            self.refresh_grid()

    @staticmethod
    def _via(card):
        # hide() esplicito: la griglia rimette le card con un «mostra» che Qt esegue dopo; su una card
        # già tolta (senza genitore) la aprirebbe come finestra a sé (viste a fine «Salva dati, converti e sposta»)
        card.hide()
        card.deleteLater()

    def set_drop_style(self, a):
        """Mentre si trascinano file sulla finestra: scritta ciano e bordo tratteggiato."""
        self.empty_lbl.label.setStyleSheet(tinta(f"color: {'#00e5ff' if a else '#888'};"))
        self.grid_stack.setStyleSheet(
            tinta("QStackedWidget#grid_stack { border: 2px dashed #00e5ff; border-radius: 14px; }") if a else "")

    def dragEnterEvent(self, e):
        # i fumetti trascinati dalla Libreria vanno sulle cartelle dell'albero, non nella lista di lavoro
        if e.mimeData().hasUrls() and e.source() is not self.library.list:
            e.accept()
            self.set_drop_style(True)
        else:
            e.ignore()

    def dragLeaveEvent(self, e):
        self.set_drop_style(False)

    def dropEvent(self, e):
        self.set_drop_style(False)
        urls = [u.toLocalFile() for u in e.mimeData().urls()]
        if urls:
            self.import_paths(urls, info=not self._solo_lavoro)

    def show_view(self, w, solo=False):
        # solo: aperto con OFFICINA, anche vuoto; i fumetti trascinati lì non passano da Info e rinomina
        self._solo_lavoro = solo
        self.views.setCurrentWidget(w)
        self.refresh_grid()

    def _avvisa_simili(self, simili):
        """File appena aggiunti che somigliano a fumetti già in libreria (es. riscaricati dopo la conversione)."""
        if not simili:
            return
        for p, q in simili:
            log.info(f"Forse già in libreria: '{p}' somiglia a '{q}'")
        QMessageBox.information(self, tr("Possibili doppioni"), avviso(tr(
            "Questi fumetti somigliano ad altri che hai già in libreria. Restano nella lista: controllali tu."),
            [(os.path.basename(p), f"\n→ {q}") for p, q in simili]))

    def import_paths(self, urls, info=True):
        """Fumetti e cartelle nella lista di lavoro (trascinati o dalla Libreria). Con `info` False niente
        Info e rinomina dopo: solo da convertire o unire."""
        self.views.setCurrentWidget(self.work_tab)   # le card arrivano con import_files
        self.set_working(True, "Scansione...")
        iw = ImportWorker(urls, self.library.root)
        iw.progress.connect(lambda v, t: self.set_working(True, tr("Importazione: {v}/{t}", v=v, t=t), v, t))
        iw.finished.connect(lambda p, s: (self._discard_thread(iw), self._show_skipped(s), self.import_files(p),
                                          self._avvisa_simili(iw.simili),
                                          # tutta la lista, non solo gli ultimi: file trascinati uno alla volta
                                          # finiscono nello stesso giro di «Salva dati, converti e sposta»
                                          self.info_dopo_import(list(self.cards) if info and any(q in self.cards
                                                                                         for q, _n in p) else [])))
        self._watch_stop(iw)
        iw.start()
        self._add_thread(iw)
