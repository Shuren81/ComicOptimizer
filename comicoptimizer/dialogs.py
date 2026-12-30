"""Finestre di dialogo e widget generici (log, interruzione, unione)."""

import os
import random

from PyQt6.QtCore import QSettings, Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from . import config
from .logsetup import _qt_log_handler, log
from .style import capodanno, set_variant, tinta
from . import history
from .comicinfo import leggi_radice
from .utils import clean_filename, dialogo_file, split_name
from .lingua import LINGUE, tr

# NON aggiungere al root logger: causerebbe duplicati perché log è già figlio di root


class LogWindow(QDialog):
    """Finestra di log in-app, aperta con il tasto L o dal footer."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Log operazioni"))
        fit_dialog_to_screen(self, 900, 500, min_w=500, min_h=320)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Barra superiore: filtro + pulsanti
        top = QHBoxLayout()
        from PyQt6.QtWidgets import QComboBox, QLineEdit
        self._level_box = QComboBox()
        self._level_box.addItems([tr("TUTTI"), "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
        self._level_box.setFixedWidth(110)
        self._level_box.currentTextChanged.connect(self._apply_filter)

        self._search = QLineEdit()
        self._search.setPlaceholderText(tr("Cerca nel log..."))
        self._search.textChanged.connect(self._apply_filter)

        btn_clear = QPushButton(tr("Pulisci"))
        btn_clear.setFixedWidth(80)
        btn_clear.clicked.connect(self._clear)

        btn_save = QPushButton(tr("Salva"))
        btn_save.setMinimumWidth(80)
        btn_save.clicked.connect(self._save)

        from .segnalazione import InviaLog, puo_inviare   # qui: segnalazione usa i dialoghi di metadata_dialog
        btn_invia = QPushButton(tr("Invia allo sviluppatore"), self)
        btn_invia.setToolTip(tr("Manda questo log allo sviluppatore (chiede prima conferma e mostra cosa parte)"))
        btn_invia.clicked.connect(lambda: InviaLog(self.parentWidget() or self).show())
        btn_invia.setVisible(puo_inviare())

        top.addWidget(QLabel(tr("Livello:")))
        top.addWidget(self._level_box)
        top.addSpacing(10)
        top.addWidget(QLabel(tr("Filtro:")))
        top.addWidget(self._search, 1)
        top.addSpacing(10)
        top.addWidget(btn_clear)
        top.addWidget(btn_save)
        top.addWidget(btn_invia)
        layout.addLayout(top)

        from PyQt6.QtWidgets import QPlainTextEdit
        self._text = QPlainTextEdit()
        self._text.setReadOnly(True)
        self._text.setStyleSheet(
            tinta("QPlainTextEdit { background: #0d0d0d; color: #e0e0e0; "
            "font-family: monospace; font-size: 11px; border: 1px solid #333; }")
        )
        layout.addWidget(self._text)

        self._all_lines = []   # tutte le righe, per il filtro
        _qt_log_handler.new_record.connect(self._append_line)

    def _append_line(self, msg):
        self._all_lines.append(msg)
        if self._matches(msg):
            self._write(msg)

    def _matches(self, msg):
        level_filter = self._level_box.currentText()
        search_text  = self._search.text().lower()
        if self._level_box.currentIndex() and f"[{level_filter}]" not in msg:
            return False
        if search_text and search_text not in msg.lower():
            return False
        return True

    def _write(self, msg):
        # Colora le righe per livello
        if "[ERROR]" in msg or "[CRITICAL]" in msg:
            color = "#ff6b6b"
        elif "[WARNING]" in msg:
            color = "#ffd93d"
        elif "[DEBUG]" in msg:
            color = "#888"
        else:
            color = "#e0e0e0"
        self._text.appendHtml(
            f'<span style="color:{color}; white-space:pre;">{msg.replace("&","&amp;").replace("<","&lt;")}</span>'
        )
        # Auto-scroll in fondo
        sb = self._text.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _apply_filter(self):
        self._text.clear()
        for line in self._all_lines:
            if self._matches(line):
                self._write(line)

    def _clear(self):
        self._all_lines.clear()
        self._text.clear()

    def _save(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = dialogo_file(QFileDialog.getSaveFileName, self, tr("Salva log"), "comicoptimizer.log", "Log (*.log *.txt)")
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(self._all_lines))
                log.info(f"Log salvato su '{path}'")
            except Exception as e:
                log.error(f"Impossibile salvare il log: {e}")

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(e)

# --- ADATTAMENTO ALLO SCHERMO ---

def fit_dialog_to_screen(dialog, want_w, want_h, min_w=520, min_h=380, margin=60):
    """
    Apre `dialog` con la dimensione desiderata (want_w x want_h), ma senza mai
    superare lo schermo disponibile (barra delle applicazioni esclusa). Se lo
    schermo è più piccolo, la finestra si apre più piccola: il contenuto che
    non ci sta è già dentro una QScrollArea, quindi resta raggiungibile con lo
    scorrimento invece di finire fuori dalla parte visibile. `min_w`/`min_h`
    sono un limite minimo di comodità, MAI più grande dello schermo stesso.
    """
    screen = QApplication.primaryScreen().availableGeometry()
    avail_w, avail_h = max(screen.width() - margin, 200), max(screen.height() - margin, 150)
    w, h = min(want_w, avail_w), min(want_h, avail_h)
    dialog.resize(w, h)
    dialog.setMinimumSize(min(min_w, avail_w), min(min_h, avail_h))

# --- COMPONENTS ---

class StopDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Interruzione"))
        self.setFixedSize(560, 190)
        l = QVBoxLayout(self)
        lbl = QLabel(tr("<b>Fermare la conversione?</b><br>I fumetti già finiti restano convertiti; "
                        "quello in corso resta com'era."))
        lbl.setWordWrap(True)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l.addWidget(lbl)
        btns = QHBoxLayout()
        b1 = QPushButton(tr("Ferma subito"))
        set_variant(b1, "danger")
        b1.clicked.connect(lambda: self.done(1))
        b2 = QPushButton(tr("Finisci questo e fermati"))
        set_variant(b2, "primary")
        b2.clicked.connect(lambda: self.done(2))
        b3 = QPushButton(tr("Continua"))
        b3.clicked.connect(lambda: self.done(0))
        btns.addWidget(b1)
        btns.addWidget(b2)
        btns.addWidget(b3)
        l.addLayout(btns)

def info_scritte(percorso):
    """I campi riempiti del ComicInfo di un CBZ, uno per riga (mai la trama); "" se non ce n'è."""
    try:
        radice = leggi_radice(percorso)
    except Exception:                                 # CBR, PDF, cartelle: non si leggono qui
        return ""
    if radice is None:
        return ""
    return "\n".join(f"{e.tag}: {e.text.strip()}" for e in radice
                     if e.tag not in ("Summary", "Pages") and (e.text or "").strip())


class MergeDialog(QDialog):
    """Unione di più fumetti: nome del CBZ finale, destinazione e modalità."""
    def __init__(self, paths, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Unisci fumetti"))
        fit_dialog_to_screen(self, 760, 520, min_w=420, min_h=320)
        self.to_webp = False
        l = QVBoxLayout(self)

        l.addWidget(QLabel(tr("<b>{n} fumetti</b> da unire, in quest'ordine (trascinali per cambiarlo).", n=len(paths))
                           + "<br>" + tr("La spunta sceglie di chi tenere le info; col mouse sopra le vedi.")))
        self.lst = QListWidget()
        for i, p in enumerate(paths):
            it = QListWidgetItem(os.path.basename(p))
            it.setData(Qt.ItemDataRole.UserRole, p)
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(Qt.CheckState.Checked if i == 0 else Qt.CheckState.Unchecked)
            it.setToolTip(info_scritte(p) or tr("Nessuna info"))
            self.lst.addItem(it)
        self.lst.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.lst.itemChanged.connect(self._una_sola)
        l.addWidget(self.lst, 1)

        l.addWidget(QLabel(tr("Nome del nuovo fumetto (senza .cbz):")))
        self.name = QLineEdit()
        self._proposto = ""
        self._nome_del_primo()
        for segnale in (self.lst.model().rowsMoved, self.lst.model().rowsInserted, self.lst.model().rowsRemoved):
            segnale.connect(self._nome_del_primo)
        l.addWidget(self.name)

        l.addWidget(QLabel(tr("Destinazione:")))
        row = QHBoxLayout()
        self.dest = QLineEdit(os.path.dirname(paths[0]))
        b_dir = QPushButton(tr("Sfoglia"))
        b_dir.clicked.connect(self._browse)
        row.addWidget(self.dest, 1)
        row.addWidget(b_dir)
        l.addLayout(row)

        btns = QHBoxLayout()
        b_can = QPushButton(tr("Annulla"))
        set_variant(b_can, "danger")
        b_can.clicked.connect(self.reject)
        b_mrg = QPushButton(tr("Unisci"))
        set_variant(b_mrg, "info")
        b_mrg.clicked.connect(lambda: self._go(False))
        b_webp = QPushButton(tr("Unisci e converti"))
        set_variant(b_webp, "primary")
        b_webp.clicked.connect(lambda: self._go(True))
        btns.addWidget(b_can)
        btns.addStretch()
        btns.addWidget(b_mrg)
        btns.addWidget(b_webp)
        l.addLayout(btns)

    def _browse(self):
        d = dialogo_file(QFileDialog.getExistingDirectory, self, tr("Destinazione"), self.dest.text())
        if d:
            self.dest.setText(d)

    def _nome_del_primo(self, *_):
        """Il nome proposto è quello del primo dell'elenco, e lo segue quando si spostano i fumetti
        (non se l'hai già cambiato a mano)."""
        if self.lst.count() and self.name.text() in ("", self._proposto):
            self._proposto = split_name(self.lst.item(0).data(Qt.ItemDataRole.UserRole))[0]
            self.name.setText(self._proposto)

    def _una_sola(self, it):
        """Una sola spunta: la nuova toglie le altre, e l'ultima non si toglie."""
        spuntati = [self.lst.item(i) for i in range(self.lst.count())
                    if self.lst.item(i).checkState() == Qt.CheckState.Checked]
        if it.checkState() == Qt.CheckState.Checked:
            for altro in spuntati:
                if altro is not it:
                    altro.setCheckState(Qt.CheckState.Unchecked)
        elif not spuntati:
            it.setCheckState(Qt.CheckState.Checked)

    def info_da(self):
        """Il fumetto di cui tenere le info (quello spuntato)."""
        return next(self.lst.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.lst.count())
                    if self.lst.item(i).checkState() == Qt.CheckState.Checked)

    def ordine(self):
        """I fumetti nell'ordine dell'elenco, anche dopo averli trascinati."""
        return [self.lst.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.lst.count())]

    def values(self):
        """(nome senza caratteri non validi nei nomi di file, cartella di destinazione)"""
        return clean_filename(self.name.text()), self.dest.text().strip()

    def _go(self, to_webp):
        name, dest = self.values()
        if not name:
            QMessageBox.warning(self, tr("Unisci"), tr("Scrivi il nome del nuovo fumetto."))
        elif not os.path.isdir(dest):
            QMessageBox.warning(self, tr("Unisci"), tr("La cartella di destinazione non esiste."))
        else:
            self.to_webp = to_webp
            self.accept()

class HistoryDialog(QDialog):
    """Cronologia delle rinomine (anche di sessioni precedenti): ognuna si può annullare."""

    def __init__(self, parent, on_undo):
        super().__init__(parent)
        self.setWindowTitle(tr("Cronologia rinomine"))
        fit_dialog_to_screen(self, 900, 520, min_w=560, min_h=320)
        self.on_undo = on_undo                        # on_undo(operazione) → quanti file annullati
        l = QVBoxLayout(self)
        hint = QLabel(tr("Le ultime 50 rinomine, anche di quando il programma era stato chiuso. "
                         "\"Annulla\" rimette i nomi di prima, senza mai sovrascrivere; i file spostati "
                         "o convertiti nel frattempo vengono saltati."))
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #aaa; font-size: 11px;")
        l.addWidget(hint)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([tr("Quando"), tr("File"), tr("Esempio"), tr("Stato"), ""])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        for c, w in enumerate((140, 60, 0, 170, 110)):
            self.table.setColumnWidth(c, w)
        # "Esempio" prende lo spazio libero: "Stato" e "Annulla" restano sempre in vista
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        l.addWidget(self.table, 1)
        b = QPushButton(tr("Chiudi"))
        set_variant(b, "info")
        b.clicked.connect(self.accept)
        l.addWidget(b, alignment=Qt.AlignmentFlag.AlignRight)
        self.load()

    def load(self):
        rows = history.batches()
        self.table.setRowCount(len(rows))
        for i, op in enumerate(rows):
            old, new = op["pairs"][0]
            alive = [p for p in op["pending"] if os.path.exists(p[1])]
            if not op["pending"]:
                state = tr("già annullata")
            elif alive:
                state = tr("annullabile ({n})", n=len(alive))
            else:
                state = tr("file non più presenti")
            more = f"  (+{len(op['pairs']) - 1})" if len(op["pairs"]) > 1 else ""
            for c, text in enumerate((op["time"], str(len(op["pairs"])),
                                      f"{os.path.basename(old)} → {os.path.basename(new)}{more}", state)):
                item = QTableWidgetItem(text)
                item.setToolTip("\n".join(f"{os.path.basename(o)} → {os.path.basename(n)}"
                                           for o, n in op["pairs"][:30]) if c == 2 else text)
                self.table.setItem(i, c, item)
            btn = QPushButton(tr("Annulla [rinomina]"))
            btn.setProperty("sz", "small")
            set_variant(btn, "danger")
            btn.setEnabled(bool(alive))
            btn.clicked.connect(lambda _=False, op=op: (self.on_undo(op), self.load()))
            self.table.setCellWidget(i, 4, btn)


class NoWheelSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setStyleSheet("QSpinBox { background: white; color: black; border: 2px solid #555; font-weight: bold; }")

    def wheelEvent(self, e):
        e.ignore()


GITHUB = "https://github.com/Shuren81/ComicOptimizer"
DONAZIONI = (("❤ GitHub Sponsors", "https://github.com/sponsors/Shuren81"),
             ("PayPal", "https://www.paypal.com/paypalme/michelebancheri"),
             ("☕ Ko-fi", "https://ko-fi.com/shuren81"))


class ScegliLingua(QDialog):
    """Primo avvio: la lingua, con la domanda in ognuna (non c'è ancora una lingua scelta)."""

    def __init__(self, preferita="it"):
        super().__init__()
        self.setWindowTitle("ComicOptimizer — Lingua / Language")
        self.scelta = preferita                       # chiusa con la X: quella del sistema
        l = QVBoxLayout(self)
        domanda = QLabel("<b>Scegli la lingua</b> · Choose your language<br>Escolha o idioma · Elige el idioma<br>"
                         "Choisissez la langue · Sprache wählen")
        domanda.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l.addWidget(domanda)
        griglia = QGridLayout()
        for i, (codice, nome) in enumerate(LINGUE.items()):
            b = QPushButton(nome)
            b.setMinimumSize(160, 48)
            b.setDefault(codice == preferita)
            set_variant(b, "primary" if codice == preferita else "")
            b.clicked.connect(lambda _c, c=codice: (setattr(self, "scelta", c), self.accept()))
            griglia.addWidget(b, i // 2, i % 2)
        l.addLayout(griglia)
        nota = QLabel("Si cambia poi nelle Opzioni · You can change it later in Options")
        nota.setStyleSheet("color: #aaa;")
        nota.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l.addWidget(nota)


def tocca_al_benvenuto():
    """Da chiamare una volta per avvio. Con «Mostra a ogni avvio» accesa il benvenuto c'è sempre; spenta, solo dopo
    un aggiornamento e ogni 6-12 avvii (a caso, contati dall'ultima volta)."""
    cfg = QSettings(*config.SETTINGS)
    mancano = cfg.value("avvio/mancano", 0, type=int) - 1
    mostra = (config.opzione("avvio/benvenuto", True) or mancano <= 0
              or cfg.value("avvio/versione", "") != config.APP_VERSION)
    cfg.setValue("avvio/versione", config.APP_VERSION)
    cfg.setValue("avvio/mancano", random.randint(6, 12) if mostra else mancano)
    return mostra


class Benvenuto(QDialog):
    """All'avvio (vedi tocca_al_benvenuto) e dal pulsante Info: cos'è, GitHub, licenza, donazioni.
    Non modale: il programma si usa anche con la finestra aperta."""
    APERTURE_SENZA_CASELLA = 5

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle(tr("Benvenuto in ComicOptimizer"))
        layout = QVBoxLayout(self)
        immagine = QPixmap(os.path.join(config.RES_DIR, f"comicoptimizer_avvio{'_capodanno' if capodanno() else ''}.png"))
        if not immagine.isNull():
            schermo = (parent.screen() if parent else QApplication.primaryScreen()).availableGeometry()
            figura = QLabel()
            figura.setPixmap(immagine.scaledToWidth(min(720, schermo.width() - 80),
                                                    Qt.TransformationMode.SmoothTransformation))
            layout.addWidget(figura)
        testo = QLabel(tr(
            "<b>ComicOptimizer {versione}</b>: gratis e open source, lavora tutto sul tuo computer.<br>"
            "Codice sorgente, novità e segnalazioni: <a href='{github}'>github.com/Shuren81/ComicOptimizer</a><br>"
            "Licenza <a href='https://www.gnu.org/licenses/gpl-3.0.html'>GNU GPL versione 3</a>: puoi usarlo, "
            "studiarlo, modificarlo e ridistribuirlo, con la stessa licenza. È offerto così com'è, senza garanzie."
            "<br><br><b>Se ti è utile, puoi sostenerlo con una donazione: aiuta a tenerlo vivo e aggiornato. Grazie!</b>",
            versione=config.APP_VERSION, github=GITHUB))
        testo.setWordWrap(True)
        testo.setOpenExternalLinks(True)
        layout.addWidget(testo)
        riga = QHBoxLayout()
        for nome, url in DONAZIONI:
            b = QPushButton(nome)
            b.setAutoDefault(False)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c, u=url: QDesktopServices.openUrl(QUrl(u)))
            riga.addWidget(b)
        riga.addStretch(1)
        self.mostra = QCheckBox(tr("Mostra a ogni avvio"), self)
        impostazioni = QSettings(*config.SETTINGS)
        self.mostra.setChecked(impostazioni.value("avvio/benvenuto", True, type=bool))
        self.mostra.toggled.connect(lambda on: QSettings(*config.SETTINGS).setValue("avvio/benvenuto", on))
        # la casella per spegnerlo compare solo dalla sesta apertura: le prime cinque si vede sempre
        aperture = impostazioni.value("avvio/aperture", 0, type=int) + 1
        impostazioni.setValue("avvio/aperture", aperture)
        self.mostra.setVisible(aperture > self.APERTURE_SENZA_CASELLA)
        riga.addWidget(self.mostra)
        inizia = QPushButton(tr("Inizia"))
        set_variant(inizia, "success")
        inizia.clicked.connect(self.accept)
        riga.addWidget(inizia)
        layout.addLayout(riga)
