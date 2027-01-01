"""Test delle colonne della griglia rispetto alla larghezza dello schermo (headless). Uso:

    venv/bin/python tests/test_layout.py
"""
import os
import sys
import tempfile
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QRect
from PyQt6.QtWidgets import QApplication


def fake_screen(width, height=None):
    """Sostituisce la larghezza (e l'altezza) disponibile dello schermo vista dalla finestra."""
    import comicoptimizer.main_window as mw
    real = QApplication.primaryScreen()

    class Screen:
        def availableGeometry(self):
            g = real.availableGeometry()
            return QRect(0, 0, width, height or g.height())

    class App:
        def __getattr__(self, name):
            return getattr(QApplication, name)

        @staticmethod
        def primaryScreen():
            return Screen()

    mw.QApplication = App()


def gira(secondi):
    fine = time.monotonic() + secondi
    while time.monotonic() < fine:
        QApplication.processEvents()
        time.sleep(0.005)


def window_with(n, work):
    import comicoptimizer.main_window as mw
    w = mw.MainWindow()
    w.show()
    paths = []
    for i in range(n):
        p = os.path.join(work, f"F {i}.cbz")
        if not os.path.exists(p):
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("1.png", b"x")
        paths.append(p)
    w.import_files([(p, 1) for p in paths])
    for _ in range(3):
        QApplication.processEvents()
    return w


def main(work):
    # schermo stretto (800 px): 3 colonne, tutte le card dentro l'area visibile
    fake_screen(800)
    w = window_with(30, work)
    assert w.grid_l.columnCount() == 3, w.grid_l.columnCount()
    assert w.width() <= 800
    vp = w.scroll.viewport().width()
    assert w.grid_w.width() <= vp, (w.grid_w.width(), vp)
    assert all(c.geometry().right() < vp for c in w.cards.values())
    w._closing = True
    w.close()

    # schermo largo (1920 px): 8 colonne, larga uguale con 30 fumetti, con 2 e in Libreria
    fake_screen(1920)
    w = window_with(30, work)
    assert w.grid_l.columnCount() == 8, w.grid_l.columnCount()
    larghe = [w.width()]
    w.show_view(w.library)
    gira(0.3)
    larghe.append(w.width())
    assert w.minimumHeight() < w.maximumHeight(), "tutto bloccato: sparisce il pulsante per ingrandire"
    w._closing = True
    w.close()
    w = window_with(2, work)
    larghe.append(w.width())
    assert len(set(larghe)) == 1, larghe
    w._closing = True
    w.close()

    # schermo minuscolo: almeno una colonna
    fake_screen(150)
    assert w._view_cols() == 1
    fake_screen(1920, 2000)   # alto: tre righe della Libreria senza abbassare il banner
    banner_and_empty_grid(work)
    libreria_ferma(work)
    print("TUTTO OK")


def libreria_ferma(work):
    """Aggiornando la Libreria la finestra resta della sua misura: allargarla e rifilarla ogni volta si vedeva."""
    fake_screen(1920, 2000)
    w = window_with(0, work)

    w.show_view(w.library)
    gira(0.6)
    misure = []
    vero = w.resizeEvent

    def segna(e):
        misure.append((e.size().width(), e.size().height()))
        vero(e)
    w.resizeEvent = segna
    prima = (w.width(), w.height())
    for aggiorna in (w.refresh_grid, w._refit_width, w.refresh_grid):
        aggiorna()
        gira(0.2)
    assert (w.width(), w.height()) == prima and not [m for m in misure if m != prima], (prima, misure)
    # ma se cambia la grandezza delle copertine si rifila di nuovo
    fake_screen(700, 900)
    w.refresh_grid()
    gira(0.3)
    assert w.width() <= 700, w.width()
    w._closing = True
    w.close()


def banner_and_empty_grid(work):
    import comicoptimizer.main_window as mw
    from comicoptimizer import config

    # banner: largo quanto la griglia (meno i margini), proporzioni 2000×260
    w = window_with(0, work)
    assert not hasattr(w, "drop_zone")
    pix = w.title_lbl.pixmap()
    m = w.centralWidget().layout().contentsMargins()
    grid_w = min(w._win_width_for_cols(w._view_cols()), w.width())   # vuota: la Libreria, larga
    assert pix.width() == grid_w - m.left() - m.right(), (pix.width(), w.width())
    assert abs(pix.height() - pix.width() * 260 / 2000) <= 1
    # lista vuota: scritta con disegno, niente pulsanti, frase d'invito;
    # con fumetti: griglia, pulsanti e suggerimento di sempre; "Pulisci lista" → di nuovo vuota
    def is_empty_screen():
        return (w.grid_stack.currentWidget() is w.empty_lbl and not w.top_bar_scroll.isVisible()
                and w.hint_lbl.text() in mw._EMPTY_HINTS)
    assert is_empty_screen() and not w.empty_lbl.art.isNull()
    w.import_files([(os.path.join(work, "F 0.cbz"), 1)])
    assert w.grid_stack.currentWidget() is w.scroll and w.top_bar_scroll.isVisible()
    assert w.hint_lbl.text() == mw._HINT_CARDS and "Shift" in w.hint_lbl.toolTip()
    w.clear_all()
    assert is_empty_screen()
    # riscontro durante il trascinamento dei file
    w.set_drop_style(True)
    assert "dashed" in w.grid_stack.styleSheet() and "#00e5ff" in w.empty_lbl.label.styleSheet()
    w.set_drop_style(False)
    assert w.grid_stack.styleSheet() == ""

    # fine lavoro: la lista resta, anche con tutti i fumetti CONVERTITI (si possono ancora rinominare)
    mw.QMessageBox.exec = lambda self: 0          # niente popup bloccante nel test
    w.chk_notify.setChecked(False)
    summary = {'aborted': False, 'errors': [], 'mode': 'webp', 'done': 2, 'total': 2,
               'skipped': 0, 'size_before': 0, 'size_after': 0, 'pages_kept': 0, 'elapsed': 1}
    two = [(os.path.join(work, f"F {i}.cbz"), 1) for i in range(2)]
    w.import_files(two)
    for c in w.cards.values():
        c.set_status(3)
    w._on_job_done(summary)
    assert len(w.cards) == 2 and w.grid_stack.currentWidget() is w.scroll
    testi = []
    mw.QMessageBox.exec = lambda self: testi.append(self.text()) or 0
    w._on_job_done({**summary, 'mode': 'pagine'})
    assert "salvati con le pagine modificate" in testi[-1], "«Salva» in Pagine non dice «riparati»"
    assert "Originali rimasti" not in testi[-1]
    w._on_job_done({**summary, 'rimasti': 3})
    assert "Originali rimasti sul disco" in testi[-1] and ": 3 " in testi[-1], testi[-1]
    for t in list(w.active_threads):
        t.wait(5000)
    w._closing = True
    w.close()

    # pochi fumetti: selezionando una card compaiono i pulsanti e la finestra si allarga,
    # ma banner e card non si spostano (il doppio click sul nome resta sulla stessa card)
    from PyQt6.QtCore import QPoint, Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtCore import QSize
    w = window_with(2, work)
    card = list(w.cards.values())[0]
    before = (w.title_lbl.pixmap().height(), card.mapTo(w, QPoint(0, 0)), w.width())
    w.top_bar_w.minimumSizeHint = lambda: QSize(1800, 50)   # pulsanti larghi come su uno schermo vero
    card.selected = True
    w.handle_selection(card, Qt.KeyboardModifier.NoModifier)
    QTest.qWait(QApplication.doubleClickInterval() // 2)
    assert w.width() == before[2]                 # nessun cambio di larghezza a metà doppio click
    QTest.qWait(QApplication.doubleClickInterval() + 200)
    assert w.btn_rename.isVisible() and w.width() > before[2]
    assert (w.title_lbl.pixmap().height(), card.mapTo(w, QPoint(0, 0))) == before[:2]
    w._closing = True
    w.close()

    # una sola fila di card: nessuna barra di scorrimento. Su uno schermo alto la finestra
    # si allunga, su uno basso il banner si abbassa; con più file la prima resta intera
    m = None
    for screen_h, n in ((1080, 7), (800, 7), (800, 10)):
        fake_screen(1920, screen_h)
        w = window_with(n, work)
        QTest.qWait(QApplication.doubleClickInterval() + 300)   # anche dopo il ricalcolo della larghezza
        m = w.grid_l.contentsMargins()
        assert w.grid_stack.height() >= mw.CARD_H + m.top() + m.bottom(), (screen_h, n, w.grid_stack.height())
        assert w.height() <= screen_h
        if n <= 7:
            assert not w.scroll.verticalScrollBar().isVisible(), (screen_h, n)
        w._closing = True
        w.close()
    fake_screen(1920)

    # banner mancante: torna la scritta
    real = config.RES_DIR
    config.RES_DIR = work
    w = window_with(0, work)
    assert w.title_lbl.pixmap().isNull() and "ComicOptimizer" in w.title_lbl.text()
    assert w.empty_lbl.art.isNull() and "TRASCINA" in w.empty_lbl.label.text()
    w.empty_lbl.repaint()                         # senza disegno: nessun errore
    config.RES_DIR = real
    w._closing = True
    w.close()

    # benvenuto: con la casella accesa a ogni avvio; spenta, dopo un aggiornamento e ogni 6-12 avvii
    from unittest import mock
    from comicoptimizer.dialogs import tocca_al_benvenuto
    assert all(tocca_al_benvenuto() for _ in range(20))
    config.SOSTITUZIONI["avvio/benvenuto"] = False
    avvii = [-1] + [i for i in range(2000) if tocca_al_benvenuto()]     # -1: l'ultimo con la casella accesa
    assert {b - a for a, b in zip(avvii, avvii[1:])} == set(range(6, 13)), "mai meno di 6, mai più di 12, a caso"
    with mock.patch.object(config, "APP_VERSION", "99.0.0"):
        assert tocca_al_benvenuto(), "dopo un aggiornamento"
        assert not any(tocca_al_benvenuto() for _ in range(5)), "poi si ricomincia a contare"
    del config.SOSTITUZIONI["avvio/benvenuto"]

    # Info e donazioni: immagine, link, donazioni; «Mostra a ogni avvio» si ricorda
    from comicoptimizer.dialogs import Benvenuto
    from PyQt6.QtWidgets import QLabel, QPushButton
    b = Benvenuto()
    testi = " ".join(x.text() for x in b.findChildren(QLabel))
    assert any(not x.pixmap().isNull() for x in b.findChildren(QLabel)), "manca comicoptimizer_avvio.png"
    assert "github.com/Shuren81/ComicOptimizer" in testi and "GPL" in testi
    from comicoptimizer import dialogs
    with mock.patch.object(dialogs, "capodanno", lambda: True):
        festa = Benvenuto()
    assert any(not x.pixmap().isNull() for x in festa.findChildren(QLabel)), "manca comicoptimizer_avvio_capodanno.png"
    festa.close()
    assert {"PayPal", "☕ Ko-fi", "❤ GitHub Sponsors"} <= {x.text() for x in b.findChildren(QPushButton)}
    assert b.mostra.isChecked() and config.opzione("avvio/benvenuto", True)
    assert b.mostra.isHidden(), "le prime 5 aperture senza la casella"
    b.close()
    for _ in range(2):                                # con quella di Capodanno, quattro aperture
        Benvenuto().close()
    b = Benvenuto()
    assert b.mostra.isHidden(), "quinta apertura: ancora senza"
    b.close()
    # niente finestrelle vuote che si aprono per un attimo (pulsanti mostrati prima di avere una finestra)
    from PyQt6.QtCore import QEvent, QObject
    from comicoptimizer import dialogs, segnalazione
    aperte = []
    spia = type("Spia", (QObject,), {"eventFilter": lambda s, o, e: bool(
        e.type() == QEvent.Type.Show and o.isWidgetType() and o.isWindow() and aperte.append(o))})()
    QApplication.instance().installEventFilter(spia)
    with mock.patch.object(segnalazione, "puo_inviare", return_value=True):
        dialogs.LogWindow()
    b = Benvenuto()
    QApplication.instance().removeEventFilter(spia)
    assert not aperte, aperte
    assert not b.mostra.isHidden(), "dalla sesta c'è «Mostra a ogni avvio»"
    b.mostra.setChecked(False)
    assert not config.opzione("avvio/benvenuto", True)
    b.close()


def test_tema():
    """Tema invernale: acceso dalle Opzioni o dalla data; il classico non cambia di un carattere."""
    from datetime import date
    from PyQt6.QtCore import QSettings
    from PyQt6.QtGui import QPixmap
    from PyQt6.QtWidgets import QMessageBox
    from comicoptimizer import opzioni, style
    from comicoptimizer.app import tema
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.main_window import MainWindow
    cfg = QSettings(*SETTINGS)
    natale, epifania, gennaio, luglio = date(2026, 12, 1), date(2027, 1, 6), date(2027, 1, 7), date(2027, 7, 1)
    for scelta, attesi in (("classico", [(False, False)] * 4),
                           ("inverno", [(True, True), (True, True), (True, False), (True, False)]),
                           ("auto", [(True, True), (True, True), (True, False), (False, False)])):
        cfg.setValue("aspetto/tema", scelta)
        assert [style.capodanno(g) for g in (date(2026, 12, 27), date(2026, 12, 28), date(2027, 1, 6), date(2027, 1, 7),
                                             date(2027, 12, 31))] == [False, True, True, False, False], scelta
        assert [style.tema_scelto(g) for g in (natale, epifania, gennaio, luglio)] == attesi, scelta
    assert style.tema_scelto(date(2027, 2, 28))[0] and not style.tema_scelto(date(2027, 3, 1))[0]
    cfg.remove("aspetto/tema")                        # mai scelto: automatico
    assert style.tema_scelto(natale) == (True, True) and style.tema_scelto(luglio) == (False, False)
    app, domande, vero_exec = QApplication.instance(), [], QMessageBox.exec
    QMessageBox.exec = lambda box: domande.append(box.text()) or 0
    try:
        cfg.setValue("aspetto/tema", "classico")
        tema(app)
        assert style.foglio() == style.STYLESHEET and style.disegno("banner").endswith("comicoptimizer_banner.png")
        w = MainWindow()
        o = opzioni.Opzioni(w.library)                # scelto nelle Opzioni: si propone il riavvio, una volta sola
        o.accept()
        assert domande == []
        o = opzioni.Opzioni(w.library)
        o.tema.setCurrentIndex(o.tema.findData("inverno"))
        o.accept()
        assert len(domande) == 1 and "nuovo tema" in domande[0], domande
        w._closing = True
        w.close()
        tema(app)
        assert "#00e5ff" not in style.foglio() and "#b71c1c" in style.foglio(), "il rosso di Cestina resta"
        assert style.tinta("rgba(0, 229, 255, 180) #3333aa") == "rgba(168, 220, 255, 180) #3333aa"
        for style._natale in (False, True):
            assert all(os.path.exists(style.disegno(n)) for n in ("banner", "drop"))
        w = MainWindow()
        assert not w._banner.isNull() and not w.empty_lbl.art.isNull()
        neve = QPixmap(style.disegno("drop")).toImage()
        assert w.empty_lbl.art.toImage() == neve == w.library.vuota.art.toImage(), "anche la Libreria vuota"
        w._closing = True
        w.close()
    finally:
        QMessageBox.exec = vero_exec
        cfg.remove("aspetto/tema")
        tema(app)


if __name__ == "__main__":
    app = QApplication([])
    with tempfile.TemporaryDirectory() as work:
        from PyQt6.QtCore import QSettings      # niente libreria vera (né il suo controllo all'avvio)
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
        main(work)
        test_tema()
