"""Foglio di stile (QSS), temi e piccoli aiuti grafici."""

import os
import re
from datetime import date

from PyQt6.QtCore import QEvent, QObject, QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox

from . import config
from .config import opzione

# --- STILE ---
# Un solo foglio di stile per tutta l'app. I pulsanti colorati usano la proprietà
# "variant" (vedi set_variant): niente più stili scritti a mano su ogni pulsante.
STYLESHEET = """
QToolTip { background: #263238; color: #eceff1; border: 1px solid #00e5ff;
           border-radius: 6px; padding: 4px 8px; }

QPushButton { background: #333; color: #f0f0f0; border: 1px solid #4a4a4a;
              border-radius: 10px; padding: 8px 16px; font-weight: 600; }
QPushButton:hover    { background: #404040; border-color: #666; }
QPushButton:pressed  { background: #262626; }
QPushButton:disabled { background: #2a2a2a; color: #777; border-color: #333; }
QPushButton:checked  { background: #00838f; color: white; border-color: #00e5ff; }
QPushButton:focus    { border-color: #00e5ff; }

QPushButton[variant="primary"]        { background: #e65100; border-color: #e65100; color: white; font-weight: 800; }
QPushButton[variant="primary"]:hover  { background: #f4600c; border-color: #f4600c; }
QPushButton[variant="primary"]:pressed{ background: #bf4400; }
QPushButton[variant="accent"]        { background: #00bcd4; border-color: #00bcd4; color: #002b33; }
QPushButton[variant="accent"]:hover  { background: #26d0e6; border-color: #26d0e6; }
QPushButton[variant="accent"]:pressed{ background: #0097a7; }
QPushButton[variant="info"]          { background: #0277bd; border-color: #0277bd; color: white; font-weight: 800; }
QPushButton[variant="info"]:hover    { background: #0288d1; border-color: #0288d1; }
QPushButton[variant="info"]:pressed  { background: #01579b; }
QPushButton[variant="danger"]        { background: #b71c1c; border-color: #b71c1c; color: white; }
QPushButton[variant="danger"]:hover  { background: #d32f2f; border-color: #d32f2f; }
QPushButton[variant="danger"]:pressed{ background: #8e1515; }
QPushButton[variant="success"]       { background: #2e7d32; border-color: #2e7d32; color: white; font-weight: 800; }
QPushButton[variant="success"]:hover { background: #388e3c; border-color: #388e3c; }
QPushButton[variant="success"]:pressed{ background: #1b5e20; }
QPushButton[variant="muted"]         { background: #546e7a; border-color: #546e7a; color: white; }
QPushButton[variant="muted"]:hover   { background: #64808d; border-color: #64808d; }
QPushButton[variant="muted"]:pressed { background: #455a64; }
QPushButton:disabled[variant] { background: #2a2a2a; border-color: #333; color: #777; }

/* piccoli pulsanti dentro le card e nell'editor */
QPushButton[sz="small"] { padding: 4px 6px; border-radius: 8px; font-size: 12px; }
QPushButton[sz="tiny"]  { padding: 0px; border-radius: 10px; font-size: 10px; }

/* link nel piè di pagina */
QPushButton[variant="link"]        { background: transparent; border: none; color: #FFB300;
                                     padding: 4px 8px; font-size: 13px; font-weight: 700; }
QPushButton[variant="link"]:hover  { color: #ffd54f; text-decoration: underline; }
QPushButton[variant="linklog"]     { background: transparent; border: none; color: #90caf9;
                                     padding: 4px 8px; font-size: 13px; font-weight: 700; }
QPushButton[variant="linklog"]:hover { color: #bbdefb; }

QCheckBox { color: #999; font-size: 11px; spacing: 6px; }
QCheckBox::indicator { width: 15px; height: 15px; border-radius: 4px;
                       border: 1px solid #666; background: #1e1e1e; }
QCheckBox::indicator:hover   { border-color: #00e5ff; }
QCheckBox::indicator:checked { background: #00e5ff; border-color: #00e5ff; }

QProgressBar { border: 1px solid #00e5ff; border-radius: 8px; background: #1a1a1a;
               text-align: center; color: white; font-weight: bold; }
QProgressBar::chunk { background: #00e5ff; border-radius: 7px; }

QScrollArea { border: none; background: transparent; }
QScrollBar:vertical   { background: transparent; width: 12px; margin: 2px; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 2px; }
QScrollBar::handle:vertical   { background: #4a4a4a; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:horizontal { background: #4a4a4a; border-radius: 4px; min-width: 30px; }
QScrollBar::handle:hover { background: #00bcd4; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

QMessageBox, QDialog { background: #1e1e1e; }
QMessageBox { background: #1a2a3a; border: 2px solid #00bcd4; }
"""

# --- TEMA INVERNALE ---
TEMI = (("Classico", "classico"), ("Invernale", "inverno"),
        ("Automatico (invernale da dicembre a febbraio)", "auto"))
TEMA_PREDEFINITO = "auto"
# colore classico → invernale. Rosso, verde e colori di stato restano: hanno un significato
_INVERNO = {
    "#333": "#24344a", "#404040": "#2e4260", "#262626": "#1b2738", "#2a2a2a": "#1c293b", "#1e1e1e": "#111b2a",
    "#1a1a1a": "#0e1724", "#191919": "#0c1520", "#0d0d0d": "#0a111c", "#2d2d2d": "#223147", "#4a4a4a": "#3b5270",
    "#3a3a3a": "#2c4160", "#666": "#5b789c", "#444": "#33486a", "#00e5ff": "#a8dcff", "#00d4ff": "#a8dcff",
    "#00bcd4": "#7cc0ec", "#26d0e6": "#98d0f4", "#0097a7": "#5ba3d0", "#00838f": "#2f6f9f", "#263238": "#1f3350",
    "#1a2a3a": "#1d3a5c", "#002b33": "#0b2238", "#e65100": "#e0a63a", "#f4600c": "#edba58", "#bf4400": "#b98420",
}
_inverno = _natale = False                            # decisi all'avvio (imposta_tema): il tema cambia al riavvio


def tema_scelto(oggi=None):
    """(invernale, natalizio) secondo le Opzioni e la data. Natale: dal 1° dicembre al 6 gennaio."""
    oggi = oggi or date.today()
    scelta = opzione("aspetto/tema", TEMA_PREDEFINITO)
    inverno = scelta == "inverno" or (scelta == "auto" and oggi.month in (12, 1, 2))
    return inverno, inverno and (oggi.month == 12 or (oggi.month == 1 and oggi.day <= 6))


def capodanno(oggi=None):
    """L'immagine di Capodanno nel benvenuto: dal 28 dicembre al 6 gennaio, se il tema non è quello classico.
    Solo quest'anno: sull'immagine c'è scritto 2027 (tools/make_avvio.py)."""
    oggi = oggi or date.today()
    return tema_scelto(oggi)[1] and date(2026, 12, 28) <= oggi <= date(2027, 1, 6)


def imposta_tema():
    global _inverno, _natale
    _inverno, _natale = tema_scelto()


def tema_da_riavviare():
    """Nelle Opzioni è stato scelto un tema diverso da quello che si vede?"""
    return tema_scelto()[0] != _inverno


def tinta(css):
    """Un colore classico (o un foglio di stile intero) nei colori del tema in uso."""
    if not _inverno:
        return css
    css = css.replace("rgba(0, 229, 255,", "rgba(168, 220, 255,")
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", lambda m: _INVERNO.get(m[0].lower(), m[0]), css)


def foglio():
    """Il foglio di stile dell'app. D'inverno il pulsante principale è oro: scritta scura, si legge meglio."""
    return tinta(STYLESHEET) + ('QPushButton[variant="primary"] { color: #2b1d02; }\n' if _inverno else "")


def disegno(nome):
    """Il percorso di «banner» o «drop» nel tema in uso (li genera tools/make_inverno.py)."""
    variante = "_natale" if _natale else "_inverno" if _inverno else ""
    return os.path.join(config.RES_DIR, f"comicoptimizer_{nome}{variante}.png")


def set_variant(widget, variant):
    """Assegna la variante di colore a un pulsante e ricarica lo stile."""
    widget.setProperty("variant", variant)
    widget.style().unpolish(widget)
    widget.style().polish(widget)

class _VisibilityWatcher(QObject):
    """Chiama `callback` (con un piccolo ritardo, una volta sola) quando uno dei
    widget osservati viene mostrato o nascosto. Il ritardo è quello di un doppio click:
    la finestra non cambia larghezza in mezzo a un doppio click su una card."""
    def __init__(self, callback, parent=None):
        super().__init__(parent)
        self._cb = callback
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(QApplication.doubleClickInterval())
        self._timer.timeout.connect(self._cb)

    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.Show, QEvent.Type.Hide):
            self._timer.start()
        return False


class EvidenziaFinestre(QObject):
    """Le finestre di avviso (QMessageBox) hanno sfondo blu notte e bordo colorato (foglio di stile):
    non si confondono con le altre. Quando compaiono, la barra delle applicazioni lampeggia (alert)
    se il popup arriva da dietro. Niente lampeggi sulla finestra: con timer Python crashava, e
    la sfumatura era brutta."""

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Show and isinstance(obj, QMessageBox) and obj.isWindow():
            QApplication.alert(obj, 1500)
        return False
