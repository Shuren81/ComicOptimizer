"""Finestra Opzioni: librerie, conversione in WebP, Info e rinomina, programmi esterni."""
import os
import subprocess

from PyQt6.QtCore import QSettings, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .comicinfo import togli_tag_schema
from .config import MINIATURE, WEBP_LATI, WEBP_LIVELLI, WEBP_MAX_SIDE, WEBP_QUALITY, opzione
from .lingua import LINGUE, attiva, tr
from .library import (CAMPI_CARTELLE, MAX_LIBRERIE, SCHEMA_PREDEFINITO, info_libreria, librerie,
                      salva_info)
from . import segnalazione, utils
from .logsetup import log
from .metadata_dialog import CAMPI_TESTO, SETTINGS, in_background, salva_chiave
from .ricerca import FONTI_RICERCA
from .style import TEMA_PREDEFINITO, TEMI, set_variant, tema_da_riavviare
from .utils import dialogo_file


class Opzioni(QDialog):
    """Le Opzioni del programma: libreria, conversione, rinomina."""

    def __init__(self, view):
        super().__init__(view)
        self.setWindowTitle(tr("Opzioni"))
        self.setMinimumWidth(680)
        principale = QVBoxLayout(self)
        self.schede = QTabWidget()
        principale.addWidget(self.schede)
        generali = self._generali = QWidget()
        # dentro uno scorrimento: su uno schermo basso (secondo monitor) la finestra non esce dallo schermo
        self._scorri = QScrollArea()
        self._scorri.setWidget(generali)
        self._scorri.setWidgetResizable(True)
        self._scorri.setFrameShape(QScrollArea.Shape.NoFrame)
        self._scorri.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.schede.addTab(self._scorri, tr("Generali"))
        l = QVBoxLayout(generali)
        self.liberi = {}                              # lista a discesa → casella del valore a scelta
        self.bottoni = {}                             # (campo di schema) → tasto: verde se c'è

        f = self._gruppo(l, "Lingua / Language")      # in tutte e due le lingue: si trova anche sbagliando
        self.lingua = QComboBox()
        for codice, nome_lingua in LINGUE.items():
            self.lingua.addItem(nome_lingua, codice)
        self.lingua.setCurrentIndex(self.lingua.findData(attiva()))
        self.lingua.setProperty("chiave", "lingua")   # si salva con le altre scelte (accept)
        f.addRow(tr("Lingua:"), self.lingua)

        f = self._gruppo(l, "Aspetto")
        self.tema = self._scelta(f, "Tema:", TEMI, "aspetto/tema", TEMA_PREDEFINITO)
        self._tema_prima = self.tema.currentData()

        f = self._gruppo(l, "Librerie")
        cartelle = librerie()
        self.quante = QSpinBox()
        self.quante.setRange(1, MAX_LIBRERIE)
        self.quante.setValue(max(1, len(cartelle)))
        self.quante.setFixedWidth(70)                 # una cifra: non serve tutta la riga
        self.quante.setToolTip(tr("Es. una per i fumetti italiani, una per i manga, una per gli americani"))
        f.addRow(tr("Quante:"), self.quante)
        self.righe = []                               # (riga, nome, cartella, schema) di ogni libreria
        self.unici = []                               # lo schema dei volumi unici di ogni libreria
        self.suwayomi = []                            # la casella Suwayomi di ogni libreria
        for i in range(MAX_LIBRERIE):
            cartella = cartelle[i] if i < len(cartelle) else ""
            info = info_libreria(cartella) if cartella else {"nome": "", "schema": SCHEMA_PREDEFINITO, "unici": ""}
            riga = QWidget()
            g = QGridLayout(riga)
            g.setContentsMargins(0, 4, 0, 4)
            nome = QLineEdit(info["nome"])
            nome.setPlaceholderText(tr("Nome (es. {esempio})", esempio=tr(('Manga', 'Fumetti italiani', 'Comics USA')[i % 3])))
            dove = QLineEdit(cartella)
            dove.setPlaceholderText(tr("Cartella dove sono i fumetti"))
            b = QPushButton(tr("Scegli…"))
            b.setProperty("sz", "small")              # alto come i campi accanto, se no il testo si taglia
            set_variant(b, "")
            b.clicked.connect(lambda _on, d=dove, n=nome: self._scegli(d, n))
            schema = QLineEdit(info["schema"])
            schema.setToolTip(tr("Cartelle per Ordina in cartelle e lo spostamento automatico: campi del "
                                 "ComicInfo.xml tra < >, sottocartelle separate da /.\n"
                                 "I campi vuoti spariscono; un fumetto senza nessuno di quei campi resta dov'è."))
            schema.cursorPositionChanged.connect(lambda *_a, e=schema: self._attiva(e))
            g.addWidget(QLabel(f"{i + 1}."), 0, 0)
            g.addWidget(nome, 0, 1)
            g.addWidget(dove, 0, 2)
            g.addWidget(b, 0, 3)
            g.addWidget(QLabel(tr("Cartelle:")), 1, 1, Qt.AlignmentFlag.AlignRight)
            g.addWidget(schema, 1, 2, 1, 2)
            unici = QLineEdit(info["unici"])
            unici.setPlaceholderText(tr("Facoltativo, es. {esempio}", esempio=tr("Volumi unici") + " (<Publisher>)"))
            unici.setToolTip(tr("Una cartella per i fumetti senza numero e soli nella loro serie, così non ne "
                                "nasce una per ognuno.\nVuoto: vanno nelle cartelle come gli altri."))
            unici.cursorPositionChanged.connect(lambda *_a, e=unici: self._attiva(e))
            g.addWidget(QLabel(tr("Volumi unici:")), 2, 1, Qt.AlignmentFlag.AlignRight)
            g.addWidget(unici, 2, 2, 1, 2)
            self.unici.append(unici)
            suwa = QCheckBox(tr("Suwayomi: la serie è la cartella sopra il capitolo"))
            suwa.setChecked(bool(info.get("suwayomi")))
            suwa.setToolTip(tr("Per la cartella dei download di Suwayomi (<sorgente>/<serie>/Chapter 12.cbz): "
                               "i capitoli prendono la serie dal nome della cartella"))
            g.addWidget(suwa, 3, 2, 1, 2)
            self.suwayomi.append(suwa)
            g.setColumnStretch(2, 1)
            f.addRow(riga)
            self.righe.append((riga, nome, dove, schema))
        self._schema_attivo = self.righe[0][3]
        f.addRow("", self._tasti(lambda: self._schema_attivo, CAMPI_CARTELLE, sottocartella=True))
        self.quante.valueChanged.connect(self._mostra_righe)
        self._mostra_righe()
        self.auto = self._casella(f, "«Salva dati, converti e sposta» mette i fumetti nella libreria aperta",
                                  "libreria/auto")
        self.avvio = self._casella(f, "Controlla la libreria all'avvio (solo i file cambiati)",
                                   "libreria/controllo_avvio", True)
        self.controllo = None                         # None, o il controllo da avviare chiudendo (completo?)
        riga = QHBoxLayout()
        for testo, completo, aiuto in (
                ("Controlla ora", False, "Controllo rapido di tutte le librerie: file interi, doppioni, WebP,\n"
                                         "ComicInfo (non legge le pagine; rilegge solo i file cambiati)"),
                ("Controllo completo…", True, "Legge ogni pagina di ogni fumetto (trova anche le pagine rovinate).\n"
                                              "Lento: con migliaia di fumetti, ore. Si ferma e riprende.")):
            b = QPushButton(tr(testo))
            b.setToolTip(tr(aiuto))
            b.setAutoDefault(False)
            b.clicked.connect(lambda _on, c=completo: self._controlla(c))
            riga.addWidget(b)
        riga.addStretch()
        f.addRow(tr("Controllo:"), riga)
        self.miniature = self._scelta(f, "Miniature:", MINIATURE, "libreria/miniature", 140)

        f = self._gruppo(l, "Conversione in WebP e JPG")
        self.qualita = self._scelta(f, "Qualità:", [(tr("{livello} — qualità {q}", livello=tr(t), q=q), q) for t, q in WEBP_LIVELLI],
                                    "webp/qualita", WEBP_QUALITY, libero=(1, 100, ""))
        self.lato = self._scelta(f, "Leggi su:", WEBP_LATI, "webp/lato", 0, libero=(100, WEBP_MAX_SIDE, " px"))
        aiuto = QLabel(tr("Le pagine più grandi dello schermo su cui leggi vengono rimpicciolite (proporzioni "
                          "intatte): stessa nitidezza a schermo intero, file molto più leggeri. Scegli il "
                          "dispositivo più grande che usi; se ingrandisci spesso le pagine, quello sopra. "
                          "Per un iPad del 2018 (9,7″, 2048×1536): 2048 px."))
        aiuto.setWordWrap(True)
        aiuto.setStyleSheet("color: #aaa; font-size: 11px")
        f.addRow("", aiuto)
        self.ricomprimi = self._casella(f, "Ricomprimi anche le pagine già in WebP", "webp/ricomprimi")
        self.grigi = self._casella(f, "Salva in scala di grigi le pagine in bianco e nero (più leggere), "
                                      "anche riparando", "lavoro/grigi")
        self.processi = QSpinBox()
        self.processi.setRange(0, os.cpu_count() or 1)
        self.processi.setSpecialValueText(tr("Tutti meno uno"))
        self.processi.setValue(opzione("lavoro/processi", 0))
        self.processi.setToolTip(tr("Meno processi: conversione più lenta, ma il PC resta più usabile"))
        f.addRow(tr("Processi:"), self.processi)

        f = self._gruppo(l, "Cestino")
        self.cancella = self._casella(f, "Cancella gli originali invece di spostarli nel cestino "
                                         "(definitivo, dopo la verifica del CBZ)", "lavoro/cancella_originali")
        self.trash = self._casella(f, "Dove il cestino non c'è (NAS, dischi di rete) usa una cartella TRASH nella libreria: "
                                      "ricordati di svuotarla", "lavoro/trash")

        f = self._gruppo(l, "EPUB per i lettori")
        self.epub_fissa = self._casella(f, "Salva gli EPUB sempre in questa cartella, senza chiedere",
                                        "epub/cartella_fissa")
        riga = QHBoxLayout()
        self.epub_cartella = QLineEdit(opzione("epub/cartella", ""))
        self.epub_cartella.setPlaceholderText(tr("Es. la cartella che legge Komga, o il Kobo collegato"))
        b_epub = QPushButton(tr("Scegli…"))
        b_epub.setProperty("sz", "small")
        set_variant(b_epub, "")
        b_epub.clicked.connect(self._scegli_epub)
        riga.addWidget(self.epub_cartella, 1)
        riga.addWidget(b_epub)
        f.addRow(tr("Cartella:"), riga)
        # spenta: «Esporta EPUB» chiede ogni volta dove salvare (la cartella qui è l'ultima usata)
        self.epub_fissa.toggled.connect(lambda acceso: (self.epub_cartella.setEnabled(acceso), b_epub.setEnabled(acceso)))
        self.epub_fissa.toggled.emit(self.epub_fissa.isChecked())
        self._scelta(f, "Riduci le pagine:", WEBP_LATI, "epub/lato", 0, libero=(100, WEBP_MAX_SIDE, " px"))
        self._casella(f, "Pagine in scala di grigi (lettori in bianco e nero: file più leggeri)", "epub/grigi")
        self._casella(f, "Una sottocartella per serie (Komga raggruppa le serie per cartella)", "epub/per_serie")

        f = self._gruppo(l, "Info e rinomina")
        self.rinomina = QLineEdit(opzione("metadati/schema_predefinito", ""))
        self.rinomina.setPlaceholderText(tr("Vuoto: l'ultimo usato"))
        self.rinomina.setToolTip(tr("Lo schema proposto aprendo Info e rinomina"))
        f.addRow(tr("Schema:"), self.rinomina)
        f.addRow("", self._tasti(lambda: self.rinomina, [c for c in CAMPI_TESTO if c != "Summary"]))

        self._casella(f, "Ricerca online: «Mettila come copertina principale» parte sempre accesa",
                      "ricerca/copertina_principale")

        f = self._gruppo(l, "Log")
        self.dettagliato = self._casella(f, "Log dettagliato: registra finestre, pulsanti e menu usati "
                                            "(per capire cosa succedeva prima di un crash)", "log/dettagliato")
        if segnalazione.puo_inviare():
            self._casella(f, "Quando c'è un errore, proponi di mandare il log allo sviluppatore",
                          "log/proponi_invio", True)
        f = self._gruppo(l, "Programmi esterni")
        riga = QHBoxLayout()
        self.dipendenze = QLabel()
        self.installa = QPushButton(tr("Installa mancanti"))
        self.installa.setAutoDefault(False)
        self.installa.clicked.connect(self._installa)
        riga.addWidget(self.dipendenze)
        riga.addStretch()
        riga.addWidget(self.installa)
        f.addRow(riga)
        self._mostra_dipendenze()

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        self._scheda_ricerca()
        principale.addWidget(bb)

    def _scheda_ricerca(self):
        """Scheda «Ricerca online»: per ogni fonte la chiave (se serve), cosa trova e il link al sito."""
        scheda = QWidget()
        self.schede.addTab(scheda, tr("Ricerca online"))
        g = QGridLayout(scheda)
        self.chiavi = {}                              # chiave_config → campi: [chiave] oppure [utente, password]
        cfg = QSettings(*SETTINGS)
        for riga, (nome, f) in enumerate(FONTI_RICERCA.items()):
            titolo = QLabel(f"<b>{nome}</b>")
            aiuto = QLabel(tr(f["aiuto"]))
            aiuto.setWordWrap(True)
            aiuto.setStyleSheet("color: #aaa; font-size: 11px")
            colonna = QVBoxLayout()
            colonna.addWidget(titolo)
            colonna.addWidget(aiuto)
            g.addLayout(colonna, riga, 0)
            if f["chiave_config"]:
                valore = cfg.value(f"ricerca/{f['chiave_config']}", "") or ""
                if f.get("account"):                  # salvato come "utente:password"; senza utente è un token
                    utente, due_punti, password = valore.partition(":")
                    campi = [QLineEdit(utente if due_punti else ""), QLineEdit(password if due_punti else valore)]
                    campi[0].setPlaceholderText(tr("Utente (facoltativo)") if f.get("chiave_facoltativa") else tr("Utente"))
                    campi[1].setPlaceholderText(tr("Password"))
                    campi[1].setEchoMode(QLineEdit.EchoMode.Password)
                else:
                    campi = [QLineEdit(valore)]
                    campi[0].setPlaceholderText(tr(f["etichetta_chiave"]).rstrip(":"))
                self.chiavi[f["chiave_config"]] = campi
                colonna = QVBoxLayout()
                for campo in campi:
                    campo.setAccessibleName(f"{nome}: {campo.placeholderText()}")
                    campo.setMinimumWidth(260)
                    colonna.addWidget(campo)
                g.addLayout(colonna, riga, 1)
            else:
                g.addWidget(QLabel(tr("Nessuna chiave da inserire")), riga, 1)
            sito = QPushButton(tr("Apri il sito"))
            sito.setAutoDefault(False)
            sito.setToolTip(f["url_aiuto"])
            sito.clicked.connect(lambda _on, u=f["url_aiuto"]: QDesktopServices.openUrl(QUrl(u)))
            g.addWidget(sito, riga, 2)
        g.setColumnStretch(0, 1)
        g.setRowStretch(len(FONTI_RICERCA), 1)

    def _mostra_dipendenze(self):
        programmi, librerie = utils.dipendenze_mancanti()
        voci = [f"{p} {'✗' if p in programmi else '✓'}" for p in (("7z",) if utils.IS_WIN or utils.IS_MAC
                                                                   else ("7z", "unrar"))]
        voci.append(tr("librerie") + " " + ("✗ " + ", ".join(librerie) if librerie else "✓"))
        self.dipendenze.setText(" · ".join(voci))
        self.installa.setVisible(bool(programmi or librerie))

    def _installa(self):
        def dopo():
            self.installa.setEnabled(True)
            self.installa.setText(tr("Installa mancanti"))
            self._mostra_dipendenze()
        if installa_mancanti(self, dopo):
            self.installa.setEnabled(False)
            self.installa.setText(tr("Installo…"))

    def _gruppo(self, l, titolo):
        g = QGroupBox(tr(titolo))
        l.addWidget(g)
        return QFormLayout(g)

    def _casella(self, f, testo, chiave, predefinito=False):
        c = QCheckBox(tr(testo))
        c.setChecked(opzione(chiave, predefinito))
        c.setProperty("chiave", chiave)
        f.addRow(c)
        return c

    def _scelta(self, f, etichetta, voci, chiave, predefinito, libero=None):
        """`libero` (minimo, massimo, unità): in fondo alla lista c'è anche un valore da scrivere."""
        c = QComboBox()
        for testo, valore in voci:
            c.addItem(tr(testo), valore)
        scelto = opzione(chiave, predefinito)
        c.setCurrentIndex(max(0, c.findData(scelto)))
        c.setProperty("chiave", chiave)
        riga = c
        if libero:
            numero = self.liberi[c] = QSpinBox()
            numero.setRange(*libero[:2])
            numero.setSuffix(libero[2])
            c.addItem(tr("Valore a scelta"), None)
            if c.findData(scelto) < 0:
                c.setCurrentIndex(c.count() - 1)
            numero.setValue(scelto or WEBP_LATI[1][1])
            # si parte dall'ultima voce scelta, e si ritocca quella
            c.currentIndexChanged.connect(lambda _i: c.currentData() and numero.setValue(c.currentData()))
            c.currentIndexChanged.connect(lambda _i: numero.setVisible(c.currentData() is None))
            numero.setVisible(c.currentData() is None)
            riga = QHBoxLayout()
            riga.addWidget(c, 1)
            riga.addWidget(numero)
        f.addRow(tr(etichetta), riga)
        return c

    def showEvent(self, e):
        super().showEvent(e)
        self._mostra_righe()                          # misura giusta solo ora, col tema applicato

    def _controlla(self, completo):
        """Salva le opzioni e chiude: il controllo parte dalla Libreria (vedi LibraryView.options)."""
        self.controllo = completo
        self.accept()
        if self.isVisible():                          # opzioni non valide: niente controllo
            self.controllo = None

    def _mostra_righe(self):
        for i, (riga, *_r) in enumerate(self.righe):
            riga.setVisible(i < self.quante.value())
        if self.isVisible():                          # all'apertura la misura Qt, col tema già applicato
            self.layout().activate()                  # la finestra cresce (o cala) con le righe
            g = self._generali.sizeHint()
            self._scorri.setMinimumWidth(g.width() + self._scorri.verticalScrollBar().sizeHint().width())
            voluta = self.sizeHint().height() - self._scorri.sizeHint().height() + g.height()
            schermo = (self.screen() or QApplication.primaryScreen()).availableGeometry()
            self.resize(self.width(), min(voluta, schermo.height() - 40))   # mai più alta dello schermo
            if self.y() < schermo.top() or self.frameGeometry().bottom() > schermo.bottom():
                self.move(self.x(), schermo.top() + max(0, (schermo.height() - self.frameGeometry().height()) // 2))

    def _attiva(self, schema):
        """I tasti dei campi delle cartelle valgono per lo schema dove si è cliccato per ultimo."""
        self._schema_attivo = schema
        self._colori()

    def _tasti(self, edit, campi, sottocartella=False):
        """Tasti +Campo che aggiungono o tolgono il campo dallo schema `edit()` (verdi se c'è)."""
        g = QGridLayout()
        tasti = [(f"+{c}", c) for c in campi] + ([("+ /", None)] if sottocartella else [])
        for n, (testo, campo) in enumerate(tasti):
            b = QPushButton(testo)
            b.setProperty("sz", "small")
            b.setAutoDefault(False)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # il cursore resta nello schema
            if campo:
                b.clicked.connect(lambda _on, c=campo: self.inverti(c, edit()))
                self.bottoni[(edit, campo)] = b
            else:
                b.setToolTip(tr("Sottocartella"))
                b.clicked.connect(lambda: edit().insert("/"))
            g.addWidget(b, n // 7, n % 7)
        for e in self.findChildren(QLineEdit):
            e.textChanged.connect(self._colori)
        self._colori()
        return g

    def _scegli(self, dove, nome):
        folder = dialogo_file(QFileDialog.getExistingDirectory, self, tr("Cartella della libreria"), dove.text())
        if folder:
            dove.setText(folder)
            if not nome.text().strip():
                nome.setText(info_libreria(folder)["nome"])

    def _scegli_epub(self):
        cartella = dialogo_file(QFileDialog.getExistingDirectory, self, tr("Dove salvo gli EPUB?"), self.epub_cartella.text())
        if cartella:
            self.epub_cartella.setText(cartella)

    def inverti(self, campo, edit):
        schema = edit.text()
        if f"<{campo}>" in schema:
            edit.setText(togli_tag_schema(schema, campo).strip("/ "))
        else:
            edit.insert(f"<{campo}>")

    def _colori(self):
        for (edit, campo), b in self.bottoni.items():
            set_variant(b, "success" if f"<{campo}>" in edit().text() else "")

    def accept(self):
        scelte = [(n.text().strip(), d.text().strip(), s.text().strip() or SCHEMA_PREDEFINITO,
                   u.text().strip(), sw.isChecked())
                  for (_r, n, d, s), u, sw in zip(self.righe[:self.quante.value()], self.unici, self.suwayomi)
                  if d.text().strip()]
        manca = [d for _n, d, *_r in scelte if not os.path.isdir(d)]
        if self.epub_fissa.isChecked() and not os.path.isdir(self.epub_cartella.text().strip()):
            manca.append(self.epub_cartella.text().strip() or tr("(cartella degli EPUB vuota)"))
        if manca:
            QMessageBox.warning(self, tr("Opzioni"), tr("Queste cartelle non esistono:") + "\n" + "\n".join(manca))
            return
        try:
            for nome, cartella, schema, unici, suwa in scelte:   # nome, schemi e Suwayomi viaggiano con la cartella
                salva_info(cartella, nome=nome or os.path.basename(os.path.normpath(cartella)), schema=schema,
                           unici=unici, suwayomi=suwa)
        except OSError as e:
            QMessageBox.warning(self, tr("Opzioni"), tr("Non riesco a scrivere nella cartella della libreria:\n{e}", e=e))
            return
        cfg = QSettings(*SETTINGS)
        cfg.setValue("librerie", [d for _n, d, *_r in scelte])
        cfg.setValue("metadati/schema_predefinito", self.rinomina.text().strip())
        cfg.setValue("lavoro/processi", self.processi.value())
        cfg.setValue("epub/cartella", self.epub_cartella.text().strip())
        for c in self.findChildren(QCheckBox):
            if c.property("chiave"):                  # le caselle Suwayomi vanno con la libreria, qui sopra
                cfg.setValue(c.property("chiave"), c.isChecked())
        for c in self.findChildren(QComboBox):
            cfg.setValue(c.property("chiave"), self.liberi[c].value() if c.currentData() is None else c.currentData())
        for nome, campi in self.chiavi.items():
            testi = [c.text().strip() for c in campi]
            valore = ":".join(testi) if testi[0] else testi[-1]
            if valore != (cfg.value(f"ricerca/{nome}", "") or ""):
                salva_chiave(nome, valore)            # file leggibile solo da te
        super().accept()
        if self.lingua.currentData() != attiva():     # salvata qui sopra con le altre scelte
            self._riavvio(tr("Lingua / Language"), tr("La nuova lingua si vede dal prossimo avvio. Riavviare ora?"))
        elif self.tema.currentData() != self._tema_prima and tema_da_riavviare():
            self._riavvio(tr("Aspetto"), tr("Il nuovo tema si vede dal prossimo avvio. Riavviare ora?"))

    def _riavvio(self, titolo, testo):
        """Lingua e tema cambiano al riavvio: si può riavviare subito (stesso eseguibile, AppImage compresa)."""
        domanda = QMessageBox(QMessageBox.Icon.Question, titolo, testo, parent=self.parent())
        ora = domanda.addButton(tr("Riavvia ora"), QMessageBox.ButtonRole.AcceptRole)
        domanda.addButton(tr("Più tardi"), QMessageBox.ButtonRole.RejectRole)
        domanda.exec()
        if domanda.clickedButton() is ora:
            subprocess.Popen(utils.comando_riavvio(), start_new_session=True)
            self.parent().window().close()


def come_installare():
    """Dove non si installa da qui: (spiegazione, sito o "")."""
    if utils.IS_WIN:
        return tr("Installa 7-Zip da https://www.7-zip.org"), "https://www.7-zip.org/download.html"
    if utils.IS_MAC:
        return tr("Installa 7-Zip da https://www.7-zip.org") + tr(" (oppure: brew install sevenzip)"), "https://www.7-zip.org/download.html"
    return tr("Non trovo apt, dnf o pacman: installa 7z (p7zip) e unrar (o unar) con il gestore pacchetti "
              "della tua distribuzione."), ""


def installa_mancanti(parent, dopo):
    """Installa in background ciò che manca (pip, e pkexec che chiede la password); poi dopo().
    False se non si può da qui: allora spiega come fare a mano."""
    comandi = utils.comandi_installazione(*utils.dipendenze_mancanti())
    if comandi is None:
        QMessageBox.information(parent, tr("Programmi esterni"), come_installare()[0])
        return False

    def lavoro():
        falliti = []
        for c in comandi:
            log.info(f"Installazione: {' '.join(c)}")
            r = subprocess.run(c, capture_output=True, timeout=900)
            if r.returncode:
                log.error(f"  rc={r.returncode}: {r.stderr.decode(errors='replace')[-300:]}")
                falliti.append(" ".join(c))
        return falliti

    def fine(falliti, errore):
        utils._TOOL_CACHE.clear()                     # 7z/unrar appena installati: ricercarli
        dopo()
        if errore or falliti:
            QMessageBox.warning(parent, tr("Programmi esterni"), tr("Installazione non riuscita (dettagli nel log):") + "\n"
                                + (str(errore) if errore else "\n".join(falliti)))
        elif any(c[1:3] == ["-m", "pip"] for c in comandi):
            QMessageBox.information(parent, tr("Programmi esterni"),
                                    tr("Installato. Riavvia il programma per usare le librerie nuove."))
        else:
            QMessageBox.information(parent, tr("Programmi esterni"), tr("Installato."))
    in_background(parent, lavoro, fine)
    return True
