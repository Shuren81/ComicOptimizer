"""Finestra unica per metadati (ComicInfo.xml), ricerca online e rinomina."""

import concurrent.futures
import html
import os
import re
import threading
import time

from PyQt6 import sip
from PyQt6.QtCore import QEventLoop, QObject, QSettings, Qt, QTimer, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QImage, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .cbz import INFO_FIELDS, file_status, read_comicinfo
from .comicinfo import (
    CAMPI,
    dalla_cartella,
    estrai_dal_nome,
    formatta_testo_intelligente,
    nome_da_schema,
    normalizza_lingua,
    pulisci_numero,
    scrivi_cbz,
    togli_maiuscole,
    togli_tag_schema,
)
from .dialogs import fit_dialog_to_screen
from .logsetup import log
from .ricerca import (
    FONTE_PREDEFINITA,
    FONTI_RICERCA,
    ErroreRicerca,
    cb_albi_salvati,
    cb_attesa,
    cb_ferma,
    cb_insisti,
    cb_pagine_serie,
    cb_piu_simile,
    cb_scarica_schede,
    cb_schede,
    isbn_da_testo,
    isbn_sbagliato,
    numero_e_anno,
    con_spazi,
    ordina_per_parole,
    parole_utili,
    parole,
    passa_filtro,
    richiesta_bytes,
    senza_sigla,
    numero_dal_nome,
    titolo_da_nome,
    titolo_nel_nome,
    sbn_cerca,
)
from .style import set_variant, tinta
from .utils import avviso, get_natural_sort_key, split_name
from .workers import ThumbWorker

from .config import SETTINGS, opzione  # noqa: E402  (SETTINGS qui la importano gli altri moduli)
from .lingua import tr
SCHEMA_PREDEFINITO = "<Series> - <Number> - <Title>"
SCHEMI_MAX = 10
MANGA_SI = "YesAndRightToLeft"                 # i manga si leggono da destra a sinistra
COLORE_DIVERSI = "background: #6b4e00;"
ORDINE_ANTEPRIMA = ("Series", "Number", "Title", "Format", "Year", "Count", "Publisher", "Writer", "Penciller",
                    "Characters", "Teams")
CAMPI_TESTO = tuple(c for c in CAMPI if c != "Manga")
RUOLI = {tag: ruolo for ruolo, tag in INFO_FIELDS}
LIMITE_PIXEL_ZOOM = 40_000_000                 # oltre, lo zoom scende: la memoria non basterebbe


class _Segnale(QObject):
    fine = pyqtSignal(object, object)


_IN_CORSO = set()   # i segnali dei thread ancora al lavoro (senza riferimento Python sparirebbero)


def in_background(padre, lavoro, al_termine):
    """lavoro() in un thread, poi al_termine(esito, errore) nell'interfaccia, se `padre` c'è ancora.
    Thread daemon: una ricerca lenta non blocca la chiusura del programma."""
    # senza genitore: se la finestra si chiude a metà lavoro il segnale resta valido (prima il thread
    # emetteva su un oggetto distrutto, e il programma andava in crash)
    segnale = _Segnale()
    _IN_CORSO.add(segnale)

    def consegna(esito, errore):
        _IN_CORSO.discard(segnale)
        if not sip.isdeleted(padre):
            al_termine(esito, errore)
    segnale.fine.connect(consegna)

    def corpo():
        esito, errore = None, None
        try:
            esito = lavoro()
        except Exception as e:
            errore = e
        try:
            segnale.fine.emit(esito, errore)
        except RuntimeError:                          # finestra già distrutta
            pass

    threading.Thread(target=corpo, daemon=True).start()


def _settings():
    return QSettings(*SETTINGS)


def salva_chiave(nome, valore):
    """Le chiavi API restano leggibili solo dal tuo utente."""
    impostazioni = _settings()
    impostazioni.setValue(f"ricerca/{nome}", valore)
    impostazioni.sync()
    try:
        os.chmod(impostazioni.fileName(), 0o600)
    except OSError as e:
        log.warning(f"Permessi delle impostazioni non cambiati: {e}")


def leggi_dati(percorso):
    """{campo: valore} dal ComicInfo.xml. Per CBR e PDF è tutto vuoto: si parte dal nome."""
    presenti = read_comicinfo(percorso)
    dati = {tag: presenti.get(ruolo, "") for ruolo, tag in INFO_FIELDS}
    dati["Number"] = pulisci_numero(dati["Number"])
    dati["Manga"] = MANGA_SI if presenti.get("manga") else ""
    return dati


def info_per_conversione(valori):
    """Le info nel formato di build_comicinfo, per i file che la catena converte in CBZ."""
    info = {RUOLI[c]: v for c, v in valori.items() if c in RUOLI}
    info["manga"] = bool(valori.get("Manga"))
    return info


def leggi_copertina(percorso):
    """La prima pagina a piena risoluzione, in ogni formato: la lettura è quella delle miniature."""
    dati = []
    lettore = ThumbWorker(percorso)
    lettore.done.connect(lambda _percorso, byte: dati.append(byte))
    lettore.run()                                  # gira già in un thread di in_background
    return dati[0] if dati else None


class VistaCopertina(QScrollArea):
    """Copertina adattata allo spazio, oppure ingrandita e da spostare trascinandola col mouse."""

    def __init__(self):
        super().__init__()
        self.originale = None
        self.fattore = 1
        self.presa = None
        self.etichetta = QLabel()
        self.etichetta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWidget(self.etichetta)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def imposta(self, immagine, testo=""):
        self.originale = immagine
        self.etichetta.setText(tr(testo) if testo else "")
        self._disegna()

    def zoom(self, fattore):
        self.fattore = fattore
        self._disegna()

    def _disegna(self):
        if self.originale is None:
            self.etichetta.resize(self.viewport().size())
            return
        if self.fattore == 1:
            immagine = self.originale.scaled(
                self.viewport().size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
        else:
            larghezza, altezza = self.originale.width(), self.originale.height()
            fattore = self.fattore
            while fattore > 1 and larghezza * altezza * fattore * fattore > LIMITE_PIXEL_ZOOM:
                fattore -= 1
            immagine = self.originale.scaled(
                larghezza * fattore, altezza * fattore, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
        self.etichetta.setPixmap(immagine)
        self.etichetta.resize(immagine.size())

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        if self.fattore == 1 or self.originale is None:
            self._disegna()

    def mousePressEvent(self, evento):
        self.presa = evento.position().toPoint()

    def mouseMoveEvent(self, evento):
        if self.presa is not None:
            punto = evento.position().toPoint()
            spostamento = punto - self.presa
            self.presa = punto
            orizzontale, verticale = self.horizontalScrollBar(), self.verticalScrollBar()
            orizzontale.setValue(orizzontale.value() - spostamento.x())
            verticale.setValue(verticale.value() - spostamento.y())

    def mouseReleaseEvent(self, evento):
        self.presa = None


# sfondo e bordo dei riquadri delle copertine durante la ricerca: verde quella che resta (o diventa) la principale
RIQUADRI = {"verde": ("#1b5e20", "#43a047"), "giallo": ("#6b5000", "#ffca28"), "grigio": ("#263238", "#607d8b")}


def colora_riquadro(riquadro, colore):
    sfondo, bordo = RIQUADRI[colore]
    riquadro.setObjectName("riquadro")
    riquadro.setStyleSheet(f"#riquadro {{ background: {sfondo}; border: 2px solid {bordo}; border-radius: 6px; margin: 0; }}")


def senza_zeri(testo):
    """"Green Lantern 040 (2026)" → "Green Lantern 40 (2026)": gli zeri davanti al numero confondono
    la ricerca (in cima finirebbero il 4, il 5…)."""
    return re.sub(r"\b0+(?=\d)", "", testo)


class SearchDialog(QWidget):
    """Ricerca online, dentro «Info e rinomina» al posto dei campi; `riquadro` (la copertina trovata) va nella
    colonna delle copertine. Con "Applica", `scelti` contiene i campi del risultato. In una sequenza di file
    (`posizione` = "3 di 12") c'è anche "Salta": la ricerca si chiude con `saltato` = True."""
    ultimo_autore = ""                                # riproposto al fumetto dopo
    copertina_file = pyqtSignal(int)                  # la pagina dove va quella del file; 1: resta la principale

    def __init__(self, nome_file, valori, parent=None, posizione=""):
        super().__init__(parent)
        self.setWindowTitle(tr("Ricerca online — {posizione}: {nome}", posizione=posizione, nome=nome_file) if posizione
                            else tr("Ricerca online"))
        self.saltato = False
        self.giro, self.esito = None, 0               # vedi exec()
        self.scelti = None
        self.copertine_scelte = []                    # byte delle copertine prese, nell'ordine in cui vanno
        self.nome_file = nome_file
        self.serie = valori.get("Series", "")
        self.numero = valori.get("Number", "")
        dal_nome = self.dal_nome = numero_e_anno(con_spazi(nome_file))
        self.numero_campo = valori.get("Number", "")
        self.in_sequenza = bool(posizione)
        self.da_solo = None
        if self.serie and dal_nome and senza_zeri(self.numero) in ("", dal_nome[1]):
            # «Series» già scritta: numero e anno dal nome del file, così ComicVine cerca l'albo preciso
            self.numero = f"{dal_nome[1]} ({dal_nome[2]})"
        self.serie_iniziale = self.serie or " ".join(
            nome_file.replace("#", " ").replace("_", " ").replace("-", " ").replace(".", " ").split())
        # il numero del fumetto (dal nome del file, se no dal campo): fra gli albi della stessa serie va in cima.
        # Prima il nome: un numero sbagliato rimasto nel campo non deve spostare l'ordine
        self.numero_file = numero_dal_nome(nome_file, pulisci_numero(valori.get("Number", "")))
        self.testo_file = senza_zeri(" ".join((nome_file.replace("_", " "), self.serie, self.numero, valori.get("Title", ""))))
        log.debug(f"Ricerca: ordino per «{self.testo_file}», numero {self.numero_file or '-'}")
        self.risultati, self.visibili = [], []
        self.copertine = {}
        self.in_download = set()
        self.copertina_corrente = None
        self.prese = set()                            # indirizzi scelti con «Prendi tutte» e «Prendi selezionata»
        self.id_ricerca = 0
        self.chiusa = False
        self.inizio = 0
        self.nome_ricerca = ""
        self.query_proposta = ""
        self._scaricando = False                      # «Scarica le schede di tutti gli albi» in corso
        cb_ferma.clear()

        sinistra = QVBoxLayout(self)
        sinistra.setContentsMargins(0, 0, 0, 0)
        self.riquadro = QFrame(self)
        destra = QVBoxLayout(self.riquadro)
        self.titolo_copertina = QLabel(tr("Copertina trovata"))
        self.titolo_copertina.setAlignment(Qt.AlignmentFlag.AlignCenter)
        destra.addWidget(self.titolo_copertina)

        griglia = QGridLayout()
        self.combo_fonte = QComboBox()
        self.combo_fonte.addItems(FONTI_RICERCA)
        fonte = _settings().value("ricerca/fonte", FONTE_PREDEFINITA)
        self.combo_fonte.setCurrentText(fonte if fonte in FONTI_RICERCA else FONTE_PREDEFINITA)
        griglia.addWidget(QLabel(tr("Fonte:")), 0, 0)
        # le chiavi stanno nelle Opzioni (scheda Ricerca online): qui solo se c'è (✔) o manca (✘)
        self.icona_chiave = QLabel()
        self.icona_chiave.setStyleSheet("font-size: 16px; font-weight: bold;")
        riga_fonte = QHBoxLayout()
        riga_fonte.addWidget(self.icona_chiave)
        riga_fonte.addWidget(self.combo_fonte, 1)
        griglia.addLayout(riga_fonte, 0, 1)
        self.b_chiave = QPushButton(tr("Inserisci la chiave…"))
        set_variant(self.b_chiave, "danger")
        self.b_chiave.setAutoDefault(False)
        self.b_chiave.clicked.connect(self._apri_opzioni)
        griglia.addWidget(self.b_chiave, 0, 2)
        self.aiuto = QLabel()
        self.aiuto.setTextFormat(Qt.TextFormat.PlainText)
        self.aiuto.setWordWrap(True)                  # se no le righe lunghe (Metron, GCD) schiacciano la copertina
        self.b_aiuto = QPushButton(tr("Apri il sito"))
        self.b_aiuto.setProperty("sz", "small")
        self.b_aiuto.setAutoDefault(False)
        self.b_aiuto.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self.fonte()["url_aiuto"])))
        griglia.addWidget(self.aiuto, 2, 1)
        griglia.addWidget(self.b_aiuto, 2, 2)
        self.query = QLineEdit()
        self.b_cerca = QPushButton(tr("Cerca"))
        self.b_cerca.setAutoDefault(False)
        griglia.addWidget(QLabel(tr("Cerca serie, albo o ISBN:")), 3, 0)
        griglia.addWidget(self.query, 3, 1)
        griglia.addWidget(self.b_cerca, 3, 2)
        self.b_ferma = QPushButton(tr("Ferma la ricerca"))
        set_variant(self.b_ferma, "danger")
        self.b_ferma.setAutoDefault(False)
        self.b_ferma.setEnabled(False)
        self.b_ferma.clicked.connect(self._ferma_ricerca)
        griglia.addWidget(self.b_ferma, 4, 2)
        self.b_autore = QPushButton(tr("Cerca autore…"))
        self.b_autore.setToolTip(tr("Scrivi il nome di un autore e scegli fra le sue opere."))
        self.b_autore.setAutoDefault(False)
        self.b_autore.clicked.connect(self._chiedi_autore)
        griglia.addWidget(self.b_autore, 4, 1, Qt.AlignmentFlag.AlignRight)
        griglia.setColumnStretch(1, 1)
        sinistra.addLayout(griglia)

        self.stato = QLabel()
        self.stato.setWordWrap(True)
        self.stato.setStyleSheet(tinta("color: #00e5ff; font-weight: bold;"))
        self.b_sito = QPushButton(tr("Cerca sul sito"))
        self.b_sito.setProperty("sz", "small")
        self.b_sito.setToolTip(tr("I risultati vengono dalle pagine di ComicsBox già salvate sul disco.\n"
                                  "Se manca quello giusto, cerca sul sito."))
        self.b_sito.setAutoDefault(False)
        self.b_sito.hide()
        self.b_sito.clicked.connect(lambda: self.cerca(sito=True))
        riga_stato = QHBoxLayout()
        riga_stato.addWidget(self.stato, 1)
        riga_stato.addWidget(self.b_sito)
        sinistra.addLayout(riga_stato)
        # link di una serie lunga su ComicsBox: si vede che lavora (pagina 3 di 16), poi sparisce da solo
        self.banner_serie = QLabel()
        self.banner_serie.setWordWrap(True)
        self.banner_serie.setStyleSheet("background: #3a2a00; color: #ffd54f; border: 1px solid #ffb300;"
                                        " border-radius: 6px; padding: 6px;")
        self.barra_serie = QProgressBar()
        self.barra_serie.setTextVisible(False)
        self.barra_serie.setFixedHeight(8)
        self.b_stop_schede = QPushButton(tr("Stop"))
        set_variant(self.b_stop_schede, "danger")
        self.b_stop_schede.setAutoDefault(False)
        self.b_stop_schede.setToolTip(tr("Ferma il download: le schede già scaricate restano salvate"))
        self.b_stop_schede.clicked.connect(cb_ferma.set)
        for w in (self.banner_serie, self.barra_serie, self.b_stop_schede):
            w.hide()
            sinistra.addWidget(w)
        sinistra.addWidget(QLabel(tr("Filtra i risultati:")))
        self.filtro = QLineEdit()
        sinistra.addWidget(self.filtro)
        self.lista = QListWidget()
        sinistra.addWidget(self.lista, 3)
        # ComicsBox: scelta una serie, qui sotto i suoi albi già salvati sul disco
        self.serie_aperta, self.albi_serie, self.albi_visibili = None, [], []
        self.riquadro_albi = QWidget()
        colonna = QVBoxLayout(self.riquadro_albi)
        colonna.setContentsMargins(0, 0, 0, 0)
        riga_albi = QHBoxLayout()
        self.titolo_albi = QLabel()
        self.titolo_albi.setWordWrap(True)
        riga_albi.addWidget(self.titolo_albi, 1)
        self.b_altri_albi = QPushButton(tr("Leggi tutti i numeri dal sito"))
        self.b_altri_albi.setProperty("sz", "small")
        self.b_altri_albi.setAutoDefault(False)
        self.b_altri_albi.clicked.connect(lambda: self.cerca(link=self.serie_aperta["grezzo"]["url"]))
        riga_albi.addWidget(self.b_altri_albi)
        colonna.addLayout(riga_albi)
        self.albi = QListWidget()
        colonna.addWidget(self.albi, 1)
        self.riquadro_albi.hide()
        sinistra.addWidget(self.riquadro_albi, 3)
        sinistra.addWidget(QLabel(tr("Campi da importare:")))
        self.anteprima = QTextEdit()
        self.anteprima.setReadOnly(True)
        self.anteprima.setAcceptRichText(False)
        sinistra.addWidget(self.anteprima, 2)
        self.testo_applica = tr("Applica ai campi e vai al prossimo") if posizione else tr("Applica ai campi")
        self.b_applica = QPushButton(self.testo_applica)
        set_variant(self.b_applica, "success")
        self.b_applica.setAutoDefault(False)
        riga = QHBoxLayout()
        riga.addWidget(self.b_applica, 1)
        if posizione:
            b_salta = QPushButton(tr("Salta ▸"))
            b_salta.setToolTip(tr("Passa al fumetto successivo senza cambiare questo"))
            b_salta.setAutoDefault(False)
            b_salta.clicked.connect(self._salta)
            riga.addWidget(b_salta)
        b_chiudi = QPushButton(tr("Torna ai campi"))
        set_variant(b_chiudi, "muted")
        b_chiudi.setToolTip(tr("Chiude la ricerca senza importare niente"))
        b_chiudi.setAutoDefault(False)
        b_chiudi.clicked.connect(self.reject)
        riga.addWidget(b_chiudi)
        sinistra.addLayout(riga)
        self.auto = QCheckBox(tr("Applica da solo quando un solo risultato ha serie e numero del file"))
        self.auto.setToolTip(tr("Con più fumetti di fila: se un solo risultato ha la stessa serie e lo stesso numero\n"
                                "del file, le sue info si applicano e si passa al prossimo. Se no si ferma e scegli tu."))
        self.auto.setChecked(_settings().value("ricerca/auto", False, type=bool))
        self.auto.toggled.connect(lambda acceso: _settings().setValue("ricerca/auto", acceso))
        sinistra.addWidget(self.auto)                 # prima di setVisible: se no si apre un attimo come finestra
        self.auto.setVisible(self.in_sequenza)
        self.avviso_auto = QLabel(tr("⚠ Se è accesa, le copertine alternative vengono saltate. Spegnila per sceglierle."))
        self.avviso_auto.setWordWrap(True)
        self.avviso_auto.setStyleSheet("color: #ffb300;")
        sinistra.addWidget(self.avviso_auto)
        self.avviso_auto.setVisible(self.in_sequenza and self.auto.isChecked())
        self.auto.toggled.connect(self.avviso_auto.setVisible)
        # solo ComicsBox: il sito rifiuta le richieste ravvicinate. Accese, avvisano dei rischi
        self.insisti = QCheckBox(tr("Insisti fino alla fine della serie (a ogni rifiuto aspetta 30 o 45 secondi)"))
        self.schede = QCheckBox(tr("Scarica anche le schede di tutti gli albi della serie (molto lento)"))
        self.schede.setToolTip(tr("Dopo una serie incollata come link: autori e trama di ogni albo, salvati sul disco.\n"
                                  "Poi applicare le info a tutta la serie è immediato."))
        for casella, chiave in ((self.insisti, "insisti"), (self.schede, "schede")):
            casella.setChecked(_settings().value(f"ricerca/cb_{chiave}", False, type=bool))
            casella.toggled.connect(lambda acceso, c=chiave, w=casella: self._casella_comicsbox(c, w, acceso))
            sinistra.addWidget(casella)

        self.copertina = VistaCopertina()             # cresce con la finestra
        self.copertina.imposta(None, "Nessuna copertina")
        destra.addWidget(self.copertina, 1)
        riga_frecce, riga_prendi = QHBoxLayout(), QHBoxLayout()
        self.b_indietro, self.b_avanti = QPushButton("◀"), QPushButton("▶")
        self.b_indietro.setToolTip(tr("Copertina precedente"))
        self.b_avanti.setToolTip(tr("Copertina successiva"))
        self.b_indietro.clicked.connect(lambda: self._sfoglia(-1))
        self.b_avanti.clicked.connect(lambda: self._sfoglia(1))
        self.conta_copertine = QLabel()
        riga_frecce.addStretch()
        for w in (self.b_indietro, self.conta_copertine, self.b_avanti):
            riga_frecce.addWidget(w)
        riga_frecce.addStretch()
        self.b_tutte = QPushButton(tr("Prendi tutte"))
        self.b_tutte.setToolTip(tr("Fra le immagini di ComicVine può esserci anche qualche pagina interna:\n"
                                   "sfogliale con le frecce e togli quelle che non vuoi."))
        self.b_una = QPushButton(tr("Prendi selezionata"))
        self.b_una.setToolTip(tr("Premi di nuovo per toglierla."))
        self.b_tutte.clicked.connect(lambda: self._prendi(self._indirizzi()))
        self.b_una.clicked.connect(lambda: self._prendi([self.copertina_corrente]))
        for b in (self.b_tutte, self.b_una):
            b.setCheckable(True)
            riga_prendi.addWidget(b)
        for b in (self.b_indietro, self.b_avanti, self.b_tutte, self.b_una):
            b.setProperty("sz", "small")
            b.setAutoDefault(False)
        destra.addLayout(riga_frecce)
        destra.addLayout(riga_prendi)
        self.principale = QCheckBox(tr("Mettila come copertina principale"))
        self.principale.setToolTip(tr("Accesa: la copertina che stai vedendo diventa la prima pagina, poi le altre prese,\n"
                                      "poi quella del fumetto. Spenta: vanno dopo la prima pagina, dalla 2 in poi."))
        self.principale.setChecked(_settings().value("ricerca/copertina_principale", False, type=bool))
        self.principale.toggled.connect(self._aggiorna_prese)   # vale per questo fumetto: l'opzione non cambia
        destra.addWidget(self.principale)

        self.timer = QTimer(self)
        self.timer.setInterval(500)
        self.timer.timeout.connect(self._aggiorna_timer)
        self.timer_schede = QTimer(self)
        self.timer_schede.setInterval(500)
        self.timer_schede.timeout.connect(self._aggiorna_schede)
        self.timer_dettagli = QTimer(self)            # «riprovo fra 30 s» anche mentre aspetta i dettagli
        self.timer_dettagli.setInterval(1000)
        self.timer_dettagli.timeout.connect(self._aggiorna_dettagli)
        self.timer_dettagli.start()
        self.combo_fonte.currentTextChanged.connect(self._cambio_fonte)
        self.filtro.textChanged.connect(self._filtra)
        self.lista.currentRowChanged.connect(self._cambia_risultato)
        self.albi.currentRowChanged.connect(self._seleziona)
        self.b_cerca.clicked.connect(lambda: self.cerca())
        self.query.returnPressed.connect(self.cerca)
        self.b_applica.clicked.connect(self.applica)
        self.lista.itemDoubleClicked.connect(lambda _item: self.applica())
        self.albi.itemDoubleClicked.connect(lambda _item: self.applica())
        self._prepara_fonte()
        self.query.setFocus()
        QTimer.singleShot(0, self._scarica_schede)   # serie già letta in una ricerca prima: si riprende da lì

    def fonte(self):
        return FONTI_RICERCA[self.combo_fonte.currentText()]

    def exec(self):
        """Come QDialog.exec: torna quando si preme Applica, Salta (1) o Torna ai campi (0)."""
        self.giro = QEventLoop(self)
        self.show()
        self.query.setFocus()
        self.giro.exec()
        return self.esito

    def accept(self):
        self.done(1)

    def reject(self):
        self.done(0)

    def done(self, esito):
        cb_ferma.set()                                # niente attese né download dopo la chiusura
        self.chiusa = True
        cb_insisti.clear()
        self.id_ricerca += 1                          # ricerca ancora in corso: niente avvisi a finestra chiusa
        self.timer.stop()
        self.timer_dettagli.stop()
        self.esito = esito
        if self.giro:
            self.giro.quit()

    def _casella_comicsbox(self, chiave, casella, acceso):
        """Accesa la prima volta: un avviso con i rischi (con «Non mostrare più»); Annulla la rispegne."""
        if acceso and not _settings().value(f"ricerca/avviso_{chiave}_visto", False, type=bool):
            testo = (tr("Quando ComicsBox rifiuta le richieste il programma non si arrende: aspetta 30 secondi, poi 45, "
                        "e riprova finché la serie non è completa.\n\nPuò volerci molto tempo, e insistere a lungo "
                        "potrebbe far bloccare il tuo indirizzo da ComicsBox per più tempo. Si ferma chiudendo la "
                        "ricerca.") if chiave == "insisti" else
                     tr("Dopo una serie incollata come link il programma scarica la scheda di ogni albo (autori, "
                        "trama): almeno 4 secondi l'una, e 30 o 45 secondi di attesa a ogni rifiuto. Per 200 albi "
                        "ci vuole almeno un quarto d'ora, spesso di più.\n\nTante richieste di fila potrebbero far "
                        "bloccare il tuo indirizzo da ComicsBox per un po'. Le schede scaricate restano salvate; il "
                        "download va avanti solo con la ricerca aperta (Stop o chiuderla lo fermano)."))
            box = QMessageBox(QMessageBox.Icon.Warning, tr("ComicsBox"), testo,
                              QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel, self)
            non_piu = QCheckBox(tr("Non mostrare più questo avviso"))
            box.setCheckBox(non_piu)
            if box.exec() != QMessageBox.StandardButton.Ok:
                casella.blockSignals(True)
                casella.setChecked(False)
                casella.blockSignals(False)
                return
            if non_piu.isChecked():
                _settings().setValue(f"ricerca/avviso_{chiave}_visto", True)
        _settings().setValue(f"ricerca/cb_{chiave}", acceso)
        if chiave == "insisti":
            (cb_insisti.set if acceso else cb_insisti.clear)()
            r = self._selezionato()
            if acceso and r is not None and r.get("dettagli_stato") == "errore":
                self._seleziona()                     # si era arreso: riprova subito
        elif acceso:
            self._scarica_schede()
        elif self._scaricando:
            cb_ferma.set()

    def _scarica_schede(self):
        """Le schede di tutti gli albi della serie letta dal link (casella accesa, finestra aperta)."""
        codice = cb_pagine_serie.get("codice")
        if self._scaricando or not (codice and self.schede.isChecked() and self.combo_fonte.currentText() == "ComicsBox"):
            return
        urls = [r["grezzo"]["url"] for r in self.risultati if f"/albo/{codice}_" in r["grezzo"].get("url", "")]
        if not urls:
            return
        self._scaricando = True
        cb_ferma.clear()
        cb_schede.update(fatte=0, totale=len(urls))
        self._aggiorna_schede()
        self.timer_schede.start()
        log.info(f"ComicsBox: scarico le schede di {len(urls)} albi della serie {codice}")

        def fine(esito, errore):
            self._scaricando = False
            if self.b_cerca.isEnabled():              # fermato: ora si possono leggere le schede scelte a mano
                cb_ferma.clear()
            self.timer_schede.stop()
            self._nascondi_banner_serie()
            fatte = cb_schede.get("fatte", 0)
            log.info(f"ComicsBox: schede della serie {codice}: {fatte} di {len(urls)}")
            self.stato.setText(tr("Schede degli albi scaricate: {fatte} di {totale}.", fatte=fatte, totale=len(urls))
                               if fatte >= len(urls) else
                               tr("Download delle schede fermato: {fatte} di {totale}, quelle scaricate restano salvate.",
                                  fatte=fatte, totale=len(urls)))

        in_background(self, lambda: cb_scarica_schede(urls), fine)

    def _riprovo_fra(self):
        rimasti = int(cb_attesa.get("fino", 0) - time.monotonic()) + 1
        return "\n" + tr("ComicsBox ha rifiutato: riprovo fra {s} s.", s=rimasti) if rimasti > 0 else ""

    def _aggiorna_schede(self):
        fatte, totale = cb_schede.get("fatte", 0), cb_schede.get("totale", 0)
        self.banner_serie.setText(tr("📥 Schede degli albi: {fatte} di {totale}. Quelle già salvate sono subito pronte; "
                                     "il download va avanti solo con la ricerca aperta.", fatte=fatte, totale=totale)
                                  + self._riprovo_fra())
        self.barra_serie.setRange(0, max(totale, 1))
        self.barra_serie.setValue(fatte)
        for w in (self.banner_serie, self.barra_serie, self.b_stop_schede):
            w.show()

    def _salta(self):
        self.saltato = True
        self.accept()

    def _cambio_fonte(self):
        _settings().setValue("ricerca/fonte", self.combo_fonte.currentText())
        self._prepara_fonte()

    def _prepara_fonte(self):
        f = self.fonte()
        su_comicsbox = self.combo_fonte.currentText() == "ComicsBox"
        self.insisti.setVisible(su_comicsbox)
        self.schede.setVisible(su_comicsbox)
        self.b_autore.setVisible("autori" in f)
        # non solo con Cerca: anche i dettagli di un albo trovato sul disco si chiedono al sito
        (cb_insisti.set if su_comicsbox and self.insisti.isChecked() else cb_insisti.clear)()
        if not su_comicsbox and self._scaricando:
            cb_ferma.set()
        elif su_comicsbox and not self._scaricando:
            cb_ferma.clear()
        self.aiuto.setText(tr(f["aiuto"]))
        self._stato_chiave()
        # quello che hai scritto tu vale per ogni fonte (un link di ComicsBox no: le altre non lo capiscono);
        # la proposta del programma cambia con la fonte
        scritto = self.query.text().strip()
        tuo = scritto and scritto != self.query_proposta and "comicsbox.it/" not in scritto
        self.query_proposta = senza_zeri(titolo_da_nome(self.nome_file) if f.get("memoria") is not None and not self.serie
                                         else f["query_iniziale"](self.serie_iniziale, self.numero)).strip()
        if not tuo:
            self.query.setText(self.query_proposta)
        testo = self._testo_cercato(self.query.text().strip())
        self.fonte_disco = f.get("disco")
        self.id_ricerca += 1                          # una ricerca ancora in corso non conta più
        self.timer.stop()
        self._nascondi_banner_serie()
        self._ricerca_attiva(False)
        self._svuota()
        self.stato.setText("")
        if f.get("memoria"):
            for r in f["memoria"].values():
                if r.get("dettagli_stato") != "ok":
                    r["dettagli_stato"] = None        # scheda rimasta a metà: si riprova
            self.risultati.extend(ordina_per_parole(f["memoria"].values(), testo, self.numero_file))
            self._filtra()
            if not self.fonte_disco:
                self._primo()
            else:                                     # quelli di un altro fumetto non si selezionano da soli
                giusto = cb_piu_simile([r for r in self.risultati if "/albo/" in r["grezzo"]["url"]],
                                       testo, self.numero_file)
                if giusto is not None:
                    self.lista.setCurrentRow(next(i for i, r in enumerate(self.visibili) if r is giusto))
                if self.query_proposta:
                    self._disco_da_solo()
            self.stato.setText(tr("{n} risultati già trovati, i più simili in cima. Se manca, premi Cerca.",
                                  n=len(self.risultati)))

    def _chiave(self):
        f = self.fonte()
        return (_settings().value(f"ricerca/{f['chiave_config']}", "") or "").strip() if f["chiave_config"] else ""

    def _stato_chiave(self):
        f = self.fonte()
        pronta = not f["chiave_config"] or f.get("chiave_facoltativa", False) or bool(self._chiave())
        self.icona_chiave.setText("✔" if pronta else "✘")
        self.icona_chiave.setStyleSheet("font-size: 16px; font-weight: bold; color: %s;"
                                        % ("#4caf50" if pronta else "#f44336"))
        self.icona_chiave.setToolTip(tr("Chiave inserita nelle Opzioni") if self._chiave()
                                     else tr("Questa fonte non chiede una chiave") if pronta
                                     else tr("Manca la chiave ({nome}): si inserisce nelle Opzioni",
                                             nome=tr(f['etichetta_chiave']).rstrip(':')))
        self.b_chiave.setVisible(not pronta)

    def _apri_opzioni(self):
        """Le Opzioni sulla scheda Ricerca online, poi si ricontrolla la chiave."""
        finestra = self.parentWidget()
        while finestra is not None and not hasattr(finestra, "library"):
            finestra = finestra.parentWidget()
        if finestra is not None:
            finestra.library.options(scheda="Ricerca online")
        self._stato_chiave()

    def _svuota(self):
        self.risultati.clear()
        self.b_applica.setText(self.testo_applica)
        self.serie_aperta = None
        self.riquadro_albi.hide()
        self.b_sito.hide()
        self.filtro.clear()
        self._filtra()
        self.anteprima.clear()
        self._mostra_copertina(None)

    def _filtra(self):
        testo = self.filtro.text()
        aperta = self.serie_aperta                    # resta visibile: il filtro cerca anche fra i suoi albi
        self.visibili = [r for r in self.risultati if r is aperta or passa_filtro(testo, r["etichetta"])]
        self.lista.blockSignals(True)
        self.lista.clear()
        self.lista.addItems(r["etichetta"] for r in self.visibili)
        if aperta is not None:
            self.lista.setCurrentRow(next(i for i, r in enumerate(self.visibili) if r is aperta))
        self.lista.blockSignals(False)
        if aperta is not None:
            self._elenca_albi()

    def _cambia_risultato(self):
        """Scelta una serie di ComicsBox: sotto si apre l'elenco dei suoi albi, letto dal disco. Lo stesso con le
        serie di un autore su ComicVine, ma gli albi si chiedono al sito."""
        self.serie_aperta = None
        self.riquadro_albi.hide()
        r = self._selezionato()
        autore = r is not None and r.get("autore")
        self.b_applica.setText(tr("Vedi le opere ▸") if autore else self.testo_applica)
        if r is None:
            return
        if autore:
            self.anteprima.setPlainText(r["etichetta"] + "\n\n" + tr("Fai doppio clic o premi «Vedi le opere»."))
            self._mostra_copertina(None)
            return
        if "serie" in r.get("grezzo", {}):
            self._apri_serie_autore(r)
            return
        if self.combo_fonte.currentText() != "ComicsBox" or "/serie/" not in r["grezzo"].get("url", ""):
            self._seleziona()
            return
        self.anteprima.setPlainText(self._testo_anteprima(r))
        self._mostra_copertina(r.get("copertina"))

        def fine(esito, errore):
            if self.lista.currentRow() < 0 or self._selezionato() is not r or self.serie_aperta is not None:
                return                                # nel frattempo ne hai scelto un altro
            if errore:
                log.warning(f"ComicsBox: albi salvati non letti: {errore!r}")
            albi, completa = esito or ([], False)
            memoria = self.fonte()["memoria"]
            self.albi_serie = [memoria.get(a["grezzo"]["url"], a) for a in albi]
            self.serie_aperta = r
            self.titolo_albi.setText(tr("Scegli il numero ({n} albi sul disco):", n=len(albi)) if albi
                                     else tr("Nessun albo di questa serie sul disco."))
            self.b_altri_albi.setVisible(not completa)
            self.riquadro_albi.show()
            self._elenca_albi()

        in_background(self, lambda: cb_albi_salvati(r["grezzo"]["url"]), fine)

    def _apri_serie_autore(self, r):
        testo = self._testo_anteprima(r)
        self._mostra_copertina(r.get("copertina"))
        self.anteprima.setPlainText(testo + "\n\n" + tr("(leggo gli albi…)"))
        f, chiave = self.fonte(), self._chiave()

        def fine(esito, errore):
            if not errore:
                r["albi"] = esito                     # riscegliendola non si richiede
            if self.lista.currentRow() < 0 or self._selezionato() is not r or self.serie_aperta is not None:
                return
            if errore:
                log.warning(f"Albi di «{r['etichetta']}» non letti: {errore!r}")
                self.anteprima.setPlainText(testo + "\n\n" + tr("(dettagli non disponibili: {errore})", errore=errore))
                return
            self.albi_serie, self.serie_aperta = esito, r
            self.titolo_albi.setText(tr("Scegli il numero ({n} albi):", n=len(esito)))
            self.b_altri_albi.hide()
            self.riquadro_albi.show()
            self._elenca_albi()

        def avvia():                                  # di passaggio con le frecce: niente richieste inutili
            if self._selezionato() is r and self.fonte() is f:
                in_background(self, lambda: f["albi"](chiave, r), fine)

        if "albi" in r:
            fine(r["albi"], None)
        else:
            QTimer.singleShot(400, avvia)

    def _elenca_albi(self):
        """Gli albi della serie aperta che passano il filtro; già scelto il più simile al fumetto."""
        prima = self._selezionato()
        filtro, cercato = self.filtro.text(), self.query.text()
        trovati = [a for a in self.albi_serie if passa_filtro(filtro, a["etichetta"])]
        self.albi_visibili = [self.serie_aperta] + trovati
        testo = self._testo_cercato(cercato.strip())
        scelto = prima if any(a is prima for a in trovati) else cb_piu_simile(trovati, testo, self.numero_file)
        if scelto is None and "serie" in self.serie_aperta.get("grezzo", {}) and len(trovati) == 1 and not self.numero_file:
            scelto = trovati[0]                       # volume unico di un autore: è quello
        righe = [tr("— solo la serie, senza numero —")]
        for a in trovati:
            campi, data = a["campi"], a["grezzo"].get("data") or a["campi"].get("Year")
            righe.append(" - ".join(filter(None, (campi.get("Number"), campi.get("Title"), data))) or a["etichetta"])
        self.albi.blockSignals(True)
        self.albi.clear()
        self.albi.addItems(righe)
        self.albi.setCurrentRow(next((i for i, a in enumerate(self.albi_visibili) if a is scelto), 0))
        self.albi.blockSignals(False)
        self.albi.scrollToItem(self.albi.currentItem(), QAbstractItemView.ScrollHint.PositionAtCenter)
        self._seleziona()

    def _primo(self):
        """Il risultato più simile è già selezionato: se è giusto basta "Applica"."""
        if self.visibili:
            self.lista.setCurrentRow(0)

    def _selezionato(self):
        """L'albo scelto sotto, se è aperta una serie; se no il risultato scelto nell'elenco."""
        riga = self.albi.currentRow()
        if self.serie_aperta is not None and 0 <= riga < len(self.albi_visibili):
            return self.albi_visibili[riga]
        riga = self.lista.currentRow()
        return self.visibili[riga] if 0 <= riga < len(self.visibili) else None

    def _testo_anteprima(self, r):
        campi = senza_sigla(r["campi"])
        righe = [f"{c}: {campi[c]}" for c in ORDINE_ANTEPRIMA if campi.get(c)]
        righe += r.get("note") or []
        if r.get("dettagli_stato") == "in corso":
            righe.append("\n" + tr("(carico autori, trama e altri dettagli...)") + self._riprovo_fra())
        elif r.get("dettagli_stato") == "errore":
            righe.append("\n" + tr("(dettagli non disponibili: {errore})", errore=r.get('dettagli_errore', '')))
        if r["campi"].get("Summary"):
            righe.append(f"\nSummary:\n{r['campi']['Summary']}")
        return "\n".join(righe)

    def _aggiorna_dettagli(self):
        r = self._selezionato()
        if r is not None and r.get("dettagli_stato") == "in corso":
            testo = self._testo_anteprima(r)
            if testo != self.anteprima.toPlainText():
                self.anteprima.setPlainText(testo)

    def _seleziona(self):
        r = self._selezionato()
        if r is None:
            return
        self.anteprima.setPlainText(self._testo_anteprima(r))
        self._mostra_copertina(r.get("copertina"))
        f = self.fonte()
        if f["dettagli"] and r.get("dettagli_stato") in (None, "errore"):   # dopo un errore, riscegliendolo si riprova
            r["dettagli_stato"] = "in corso"
            self.anteprima.setPlainText(self._testo_anteprima(r))
            chiave = self._chiave()

            def fine(esito, errore):
                if errore:
                    r["dettagli_stato"] = "errore"
                    r["dettagli_errore"] = str(errore).splitlines()[0] if str(errore) else "errore"
                else:
                    r["campi"].update({k: v for k, v in (esito or {}).items() if v})
                    r["dettagli_stato"] = "ok"
                if self._selezionato() is r:
                    self.anteprima.setPlainText(self._testo_anteprima(r))
                    self._mostra_copertina(r.get("copertina"))
                    self._prova_da_solo()
                    if r is self.serie_aperta and not self.albi_serie and not errore:
                        self._cambia_risultato()      # la pagina della serie ora è sul disco, con i primi albi

            def avvia():
                if self._selezionato() is r:
                    in_background(self, lambda: f["dettagli"](chiave, r), fine)
                else:
                    r["dettagli_stato"] = None        # di passaggio con le frecce: niente richieste inutili

            QTimer.singleShot(400, avvia)

    def _scrivi_copertina(self, testo):
        self.copertina.imposta(None, testo)

    def _indirizzi(self):
        """Le copertine del risultato scelto: la principale, poi le alternative (ComicVine e Metron)."""
        r = self._selezionato() or {}
        return [u for u in (r.get("copertina"), *r.get("alternative", ())) if u]

    def _sfoglia(self, passo):
        urls = self._indirizzi()
        if self.copertina_corrente in urls:
            self._mostra_copertina(urls[(urls.index(self.copertina_corrente) + passo) % len(urls)])

    def _prendi(self, urls):
        """Le prende, o le toglie se erano già tutte prese."""
        if self.prese.issuperset(urls):
            self.prese.difference_update(urls)
        else:
            self.prese.update(urls)
            self._scarica_prese()
        self._aggiorna_prese()

    def _aggiorna_prese(self, *_):
        urls, url = self._indirizzi(), self.copertina_corrente
        for w in (self.b_indietro, self.conta_copertine, self.b_avanti, self.b_tutte):
            w.setVisible(len(urls) > 1)
        for w in (self.b_una, self.principale):
            w.setEnabled(url in urls)
        if url in urls:
            self.conta_copertine.setText(f"{urls.index(url) + 1} / {len(urls)}")
        for b, sue in ((self.b_tutte, urls), (self.b_una, [url])):
            presa = bool(urls) and self.prese.issuperset(sue)
            b.setChecked(presa)
            set_variant(b, "success" if presa else "")
        prese = len(self.prese.intersection(urls)) if self.principale.isChecked() else 0
        prima = bool(prese) and url in self.prese     # quella che si vede diventa la prima pagina
        colora_riquadro(self.riquadro, "verde" if prima else "giallo")
        self.titolo_copertina.setText(tr("Copertina principale") if prima else tr("Copertina trovata"))
        self.copertina_file.emit(prese + 1)

    def _scarica(self, url, poi):
        self.in_download.add(url)

        def lavoro():
            dati = richiesta_bytes(url, timeout=30)
            if QImage.fromData(dati).isNull():        # una pagina d'errore non deve finire nel fumetto
                raise ValueError("non è un'immagine")
            return dati

        def fine(esito, errore):
            if errore:
                log.warning(f"Copertina non scaricata: {errore!r}")
            self.copertine[url] = None if errore else esito
            self.in_download.discard(url)
            poi()

        in_background(self, lavoro, fine)

    def _scarica_prese(self):
        """Una alla volta, per non caricare il sito."""
        url = next((u for u in self._indirizzi() if u in self.prese and u not in self.copertine
                    and u not in self.in_download), None)
        if url and not self.chiusa:
            self._scarica(url, lambda: (self._ridisegna(url), self._scarica_prese()))

    def _ridisegna(self, url):
        if self.copertina_corrente == url:
            self._mostra_copertina(url)

    def _mostra_copertina(self, url):
        self.copertina_corrente = url
        self._aggiorna_prese()
        if not url:
            self._scrivi_copertina("Nessuna copertina")
        elif url in self.copertine:
            immagine = QPixmap()
            if self.copertine[url] and immagine.loadFromData(self.copertine[url]):
                self.copertina.imposta(immagine)
            else:
                self._scrivi_copertina("Copertina non disponibile")
        else:
            self._scrivi_copertina("Caricamento copertina...")
            if url not in self.in_download:
                self._scarica(url, lambda: self._ridisegna(url))

    def _aggiorna_timer(self):
        trascorso = int(time.monotonic() - self.inizio)
        lento = tr(" (il server è lento, attendi...)") if trascorso > 20 else ""
        attesa = self._riprovo_fra() if self.nome_ricerca == "ComicsBox" else ""
        self.stato.setText(tr("Ricerca su {fonte} in corso... {s}s", fonte=self.nome_ricerca, s=trascorso) + (attesa or lento))
        totale, fatte = cb_pagine_serie.get("totale", 0), cb_pagine_serie.get("fatte", 0)
        if totale > 1 and self.nome_ricerca == "ComicsBox":
            puntini = "." * (trascorso % 3 + 1)
            self.banner_serie.setText(tr(
                "📚 Serie lunga: circa {albi} albi su {pagine} pagine di ComicsBox. Leggo la pagina {pagina} di "
                "{pagine}{puntini}\nCi vuole un po' perché il sito accetta poche richieste alla volta, non perché "
                "è lento. La prossima volta sarà subito pronta.",
                albi=totale * 50, pagine=totale, pagina=min(fatte + 1, totale), puntini=puntini) + self._riprovo_fra())
            self.barra_serie.setRange(0, totale)
            self.barra_serie.setValue(fatte)
            self.banner_serie.show()
            self.barra_serie.show()

    def _nascondi_banner_serie(self):
        if self._scaricando:                          # il riquadro ora è del download delle schede
            return
        self.banner_serie.hide()
        self.barra_serie.hide()
        self.b_stop_schede.hide()

    def _ricerca_attiva(self, attiva):
        self.b_cerca.setEnabled(not attiva)
        self.b_autore.setEnabled(not attiva)
        self.b_ferma.setEnabled(attiva)

    def _ferma_ricerca(self):
        self.timer.stop()
        if self.nome_ricerca == "ComicsBox":          # si interrompe da sola, e consegna gli albi già letti
            cb_ferma.set()
            self.b_ferma.setEnabled(False)
            self.stato.setText(tr("Fermo la ricerca…"))
        else:                                         # una richiesta sola: la risposta si ignora
            self.id_ricerca += 1
            self._ricerca_attiva(False)
            self.stato.setText(tr("Ricerca fermata."))

    def _chiedi_autore(self):
        """Il nome in una finestrella: nel campo di ricerca resta il fumetto, che serve per trovare l'opera più simile.
        Propone quello che hai scritto nel campo, o l'ultimo autore cercato."""
        scritto = self.query.text().strip()
        nome, ok = QInputDialog.getText(self, tr("Cerca autore"), tr("Nome dell'autore:"), text=(
            scritto if scritto != self.query_proposta and "comicsbox.it/" not in scritto else SearchDialog.ultimo_autore))
        if ok and nome.strip():
            SearchDialog.ultimo_autore = nome.strip()
            self.query.setText(self.query_proposta)
            self.cerca(autore=nome.strip())

    def cerca(self, sito=False, link="", autore=None):
        """`sito`: senza guardare prima le pagine già salvate sul disco. `link`: questa serie, tutta, dal sito.
        `autore`: un nome da cercare, o un autore scelto fra quelli trovati, per averne le opere."""
        if not self.b_cerca.isEnabled():
            return
        nome, f = self.combo_fonte.currentText(), self.fonte()
        chiave, query = self._chiave(), link or self.query.text().strip()
        if autore:
            query = autore if isinstance(autore, str) else autore["etichetta"]
        dal_disco = []
        isbn = "" if autore else isbn_da_testo(query)             # con qualunque fonte: lo conosce solo SBN
        if not autore and isbn_sbagliato(query):
            QMessageBox.warning(self, tr("Ricerca"), tr("Questo ISBN sembra sbagliato: controlla le cifre."))
            return
        if not isbn and f["chiave_config"] and not chiave and not f.get("chiave_facoltativa"):
            self._apri_opzioni()                      # la chiave si inserisce lì, poi si cerca
            chiave = self._chiave()
            if not chiave:
                return
        if not query:
            QMessageBox.warning(self, tr("Ricerca"), tr("Inserisci un termine di ricerca."))
            return
        _settings().setValue("ricerca/fonte", nome)
        nome = "SBN" if isbn else nome
        self._svuota()
        cb_pagine_serie.clear()
        cb_ferma.clear()
        (cb_insisti.set if nome == "ComicsBox" and self.insisti.isChecked() else cb_insisti.clear)()
        self.id_ricerca += 1
        mio_id = self.id_ricerca
        self.inizio, self.nome_ricerca = time.monotonic(), nome
        self._ricerca_attiva(True)
        self._aggiorna_timer()
        self.timer.start()

        def fine(esito, errore):
            if mio_id != self.id_ricerca:
                return                                # nel frattempo hai cambiato fonte, fermato o chiuso
            fermata = nome == "ComicsBox" and cb_ferma.is_set()
            if fermata and not self._scaricando:
                cb_ferma.clear()
            self.timer.stop()
            self._nascondi_banner_serie()
            self._ricerca_attiva(False)
            self.stato.setText("")
            if fermata and not esito:
                self.stato.setText(tr("Ricerca fermata."))
                return
            if errore:
                testo = str(errore) if isinstance(errore, ErroreRicerca) else tr("Errore imprevisto: {e}", e=errore)
                log.warning(f"Ricerca su {nome} per «{query}» non riuscita: {errore!r}")
                QMessageBox.warning(self, tr("Errore {fonte}", fonte=nome), testo)
                return
            if not esito:
                QMessageBox.information(self, tr("Risultati"), tr("Nessun risultato su {fonte} per questa ricerca.", fonte=nome))
                return
            if isbn:                                  # non nella memoria di ComicsBox: è un'altra fonte
                self.risultati.extend(esito)
                self._filtra()
                self._primo()
                return
            if dal_disco:
                self._mostra_dal_disco(esito, query)
            else:
                # prima chi ha più parole in comune con la ricerca; a parità resta l'ordine della fonte
                if esito[0].get("autore"):            # nell'ordine della fonte: prima il nome più simile
                    self.stato.setText(tr("{n} autori trovati: scegli quello giusto.", n=len(esito)))
                elif f.get("memoria") is not None:
                    esito = ordina_per_parole(
                        [f["memoria"].setdefault(r["grezzo"]["url"], r) for r in esito], self.testo_file, self.numero_file)
                else:
                    # in cima il numero del file; fra le opere di un autore, quella col titolo del file
                    esito = ordina_per_parole(esito, self.testo_file if autore else query, self.numero_file)
                self.risultati.extend(esito)
                self._filtra()
                self._primo()
            if fermata:                               # elenco a metà: niente schede né scelta automatica
                self.stato.setText(tr("Ricerca fermata: {n} risultati letti finora.", n=len(self.risultati)))
                return
            if nome == "ComicsBox" and cb_pagine_serie.get("interrotta"):
                self.stato.setText(tr("Lette {fatte} pagine della serie su {totale}: ComicsBox limita le richieste. "
                                      "Le pagine lette restano salvate: ripremi Cerca fra un minuto per le altre.",
                                      fatte=cb_pagine_serie["fatte"], totale=cb_pagine_serie["totale"]))
            self._scarica_schede()
            self.da_solo = self._sicuro()
            self._prova_da_solo()

        def lavoro():
            if isbn:
                return sbn_cerca(isbn)
            if autore:
                opere = f["autori" if isinstance(autore, str) else "opere"](chiave, autore)
                if "albo_autore" in f and self.numero_file and opere and not opere[0].get("autore"):
                    opere = f["albo_autore"](chiave, opere[0], self.query_proposta, self.numero_file) + opere
                return opere
            if f.get("disco") and not sito and not link and (trovati := self._leggi_disco(query)):
                dal_disco.append(True)
                return trovati
            return f["cerca"](chiave, query)

        in_background(self, lavoro, fine)

    def _testo_cercato(self, query):
        """Finché la ricerca è quella proposta conta tutto il nome del file, che dice di più; se l'hai cambiata, quella."""
        return self.testo_file if query == self.query_proposta or "comicsbox.it/" in query else query

    def _leggi_disco(self, query):
        """Le pagine già salvate che corrispondono (gira in un thread); [] per un link."""
        if "comicsbox.it/" in query:
            return []
        disco = self.fonte_disco
        return disco(self._testo_cercato(query)) or disco(query)

    def _mostra_dal_disco(self, esito, query):
        """Prima l'albo cercato, poi le serie: da lì si sceglie il numero. Se l'albo non c'è, in cima la serie:
        un albo a caso già selezionato si applicherebbe per sbaglio."""
        memoria, testo = self.fonte()["memoria"], self._testo_cercato(query)
        e_serie = lambda r: "/serie/" in r["grezzo"]["url"]
        # anche fra i risultati di prima: quelli trovati dalla ricerca del sito non sono negli elenchi sul disco
        gia_trovato = cb_piu_simile([r for r in memoria.values() if not e_serie(r)], testo, self.numero_file)
        esito = [memoria.setdefault(r["grezzo"]["url"], r) for r in esito]
        if gia_trovato is not None and not any(r is gia_trovato for r in esito):
            esito.append(gia_trovato)
        esito = ordina_per_parole(esito, testo, self.numero_file)
        giusto = cb_piu_simile([r for r in esito if not e_serie(r)], testo, self.numero_file)
        esito.sort(key=lambda r: 0 if r is giusto else 1 if e_serie(r) else 2)
        manca = giusto is None and e_serie(esito[0]) and parole_utili(testo) - parole_utili(esito[0]["etichetta"])
        self.stato.setText(tr("L'albo cercato non è sul disco: scegli tu il numero qui sotto, o cerca sul sito.") if manca
                           else tr("{n} risultati trovati sul disco, senza andare sul sito.", n=len(esito)))
        self.b_sito.show()
        self.risultati.extend(esito)
        self._filtra()
        self._primo()

    def _disco_da_solo(self):
        """Fumetto nuovo con i risultati di quello di prima in memoria: si guarda subito sul disco, mai sul sito."""
        mio_id, query = self.id_ricerca, self.query.text().strip()

        def fine(esito, errore):
            if errore:
                log.warning(f"ComicsBox: pagine salvate non lette: {errore!r}")
            if not esito or mio_id != self.id_ricerca:
                return                                # restano i risultati di prima, o ne hai già cercati altri
            self._svuota()
            self._mostra_dal_disco(esito, query)
            self.da_solo = self._sicuro()
            self._prova_da_solo()

        in_background(self, lambda: self._leggi_disco(query), fine)

    def _sicuro(self):
        """Con l'interruttore acceso, il primo risultato se è l'unico con la serie e il numero del file, o l'unico
        col titolo scritto per intero nel nome del file; se no None."""
        if not (self.in_sequenza and self.auto.isChecked() and self.visibili):
            return None
        # «Batman & Robin» nel file, «Batman and Robin» sulla fonte: «and», «e», «the» non contano
        parole_serie = lambda t: [p for p in parole(t) if p not in ("and", "e", "the")]
        serie = parole_serie(self.serie or (self.dal_nome[0] if self.dal_nome else ""))
        numero = pulisci_numero(self.numero_campo) or (self.dal_nome[1] if self.dal_nome else "")
        giusti = [r for r in self.visibili if parole_serie(r["campi"].get("Series", "")) == serie
                  and pulisci_numero(r["campi"].get("Number", "")) == numero] if serie and numero else []
        giusti = giusti or [r for r in self.visibili if titolo_nel_nome(r, self.nome_file)]
        return giusti[0] if len(giusti) == 1 and giusti[0] is self.visibili[0] else None

    def _prova_da_solo(self):
        """Applica il risultato sicuro appena ha i dettagli (autori, trama), se è ancora quello selezionato."""
        r = self.da_solo
        if r is None or self._selezionato() is not r or self.prese.intersection(self._indirizzi()):
            return
        if not self.fonte()["dettagli"] or r.get("dettagli_stato") == "ok":
            self.da_solo = None
            self.applica()

    def applica(self):
        r = self._selezionato()
        if r is None:
            QMessageBox.information(self, tr("Ricerca"), tr("Seleziona un elemento dalla lista."))
            return
        if r.get("autore"):
            self.cerca(autore=r)
            return
        if r.get("dettagli_stato") == "in corso":
            QMessageBox.information(self, tr("Ricerca"), tr("Sto ancora caricando i dettagli: attendi un istante e riprova."))
            return
        prese = [u for u in self._indirizzi() if u in self.prese]
        if any(u not in self.copertine for u in prese):
            self._scarica_prese()                     # scelto un altro risultato a metà, la fila si era fermata
            QMessageBox.information(self, tr("Ricerca"), tr("Sto ancora scaricando le copertine: attendi un istante."))
            return
        mancanti = [u for u in prese if not self.copertine[u]]
        if mancanti and QMessageBox.question(
                self, tr("Ricerca"), tr("Copertine non scaricate: {n}. Applicare senza?", n=len(mancanti))
        ) != QMessageBox.StandardButton.Yes:
            for u in mancanti:                        # al prossimo Applica si riprova
                del self.copertine[u]
            self._scarica_prese()
            return
        if self.principale.isChecked():
            prese.sort(key=lambda u: u != self.copertina_corrente)   # quella che si vede per prima
        self.copertine_scelte = [self.copertine[u] for u in prese if self.copertine[u]]
        campi = senza_sigla(r["campi"])
        # una raccolta non ha numero: via anche quello già scritto nel file
        self.scelti = {"Number": ""} if r["campi"].get("Number") and not campi["Number"] else {}
        for campo, valore in campi.items():
            if valore:
                valore = str(valore)
                if self.fonte()["formatta_titoli"] and campo in ("Series", "Title"):
                    valore = formatta_testo_intelligente(valore)
                self.scelti[campo] = valore
        self.accept()


class ConfermaRinomina(QDialog):
    """Elenco completo: nome attuale in grigio, nome nuovo in grassetto. Con `scegli` ogni riga ha una
    casella: `scelti()` dà le righe spuntate, o tutte se non ne è spuntata nessuna."""

    def __init__(self, piano, parent=None, finestra="Conferma rinomina", domanda=None, azione="Rinomina",
                 scegli=False):
        super().__init__(parent)
        self.setWindowTitle(tr(finestra))
        fit_dialog_to_screen(self, 760, min(240 + 58 * len(piano), 620), min_w=460, min_h=240)
        l = QVBoxLayout(self)
        titolo = QLabel(domanda or tr("Rinominare {n} file?", n=len(piano)))
        titolo.setStyleSheet("font-size: 15px; font-weight: bold;")
        l.addWidget(titolo)
        self.piano, self.azione = piano, tr(azione)
        # spostamenti (stesso nome, cartella diversa): si mostra il percorso intero
        nome = lambda v, n, p: p if os.path.dirname(v) != os.path.dirname(n) else os.path.basename(p)
        if scegli:
            self.elenco = QListWidget()
            for v, n in piano:
                riga = QListWidgetItem(f"{nome(v, n, v)}\n   → {nome(v, n, n)}")
                riga.setFlags(riga.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                riga.setCheckState(Qt.CheckState.Unchecked)
                self.elenco.addItem(riga)
            self.elenco.itemChanged.connect(self._conta)
        else:
            self.elenco = QTextEdit()
            self.elenco.setReadOnly(True)
            self.elenco.setHtml("".join(
                f'<p style="margin-bottom:10px"><span style="color:#9e9e9e">{html.escape(nome(v, n, v))}</span><br>'
                f'<b>→ {html.escape(nome(v, n, n))}</b></p>' for v, n in piano))
        l.addWidget(self.elenco, 1)
        pulsanti = QHBoxLayout()
        pulsanti.addStretch()
        self.b_si = QPushButton(self.azione)
        set_variant(self.b_si, "success")
        self.b_si.setDefault(True)
        self.b_si.clicked.connect(self.accept)
        self.b_no = QPushButton(tr("Annulla"))
        self.b_no.setAutoDefault(False)
        self.b_no.clicked.connect(self.reject)
        pulsanti.addWidget(self.b_si)
        pulsanti.addWidget(self.b_no)
        pulsanti.addStretch()
        l.addLayout(pulsanti)
        if scegli:
            self._conta()

    def _spuntati(self):
        return [p for i, p in enumerate(self.piano)
                if self.elenco.item(i).checkState() == Qt.CheckState.Checked]

    def _conta(self):
        n = len(self._spuntati())
        self.b_si.setText(f"{self.azione} {n}" if n else tr("{azione} tutti", azione=self.azione))

    def scelti(self):
        return self._spuntati() or list(self.piano)


class MetadataDialog(QDialog):
    """
    Info e nome dei fumetti, una finestra sola. I valori modificati restano in `pending`, file per
    file, finché non si salva. Con più file selezionati i campi vuoti e diversi non si toccano.
    on_rename(coppie) rinomina sul disco e restituisce le coppie riuscite.
    I file non CBZ salvati vanno in `conversioni` = {percorso: valori}: le info si scrivono convertendoli.
    «Salva dati, converti e sposta ▸» chiude con `da_sistemare` = True (e `converti_webp`): il resto lo fa MainWindow.
    """

    def __init__(self, paths, parent=None, on_rename=None, chiudi="Chiudi", dalla_cartella=()):
        super().__init__(parent)
        self.setWindowTitle(tr("Info e rinomina"))
        self.testo_chiudi = tr(chiudi)                    # "Avanti ▸ …" quando si apre dopo un'importazione
        fit_dialog_to_screen(self, 1560, 1000, min_w=1200, min_h=500)
        self.on_rename = on_rename
        self.paths = sorted(paths, key=lambda p: get_natural_sort_key(os.path.basename(p)))
        self.disco = {}
        self.pending = {}
        self.dalla_cartella = set(dalla_cartella)   # capitoli di Suwayomi: la serie dalla cartella sopra
        self.conversioni = {}
        self.da_sistemare = False
        self.converti_webp = False
        self.alla_libreria = False   # «Chiudi» dopo un'importazione: si torna alla Libreria, la lista resta
        self._converti_dopo = False  # «Salva dati, converti e sposta» aspetta la fine del salvataggio
        self.copertine_nuove = {}    # percorso → (copertine prese dalla ricerca online, True se vanno davanti)
        self.toccati = set()         # campi cambiati da te nella selezione corrente
        self.automatici = set()      # riempiti dal programma: contano solo quando salvi
        self.diversi = set()
        self.vista = {}              # i valori caricati nella selezione corrente
        self.selezione = []
        self.salvataggio_in_corso = False
        self._caricamento = False
        self.percorso_copertina = None
        self.lettura_copertina = False
        self.ricerca = None                           # la SearchDialog aperta al posto dei campi
        self.ultima_lingua = normalizza_lingua(_settings().value("metadati/ultima_lingua", "") or "") or ""

        principale = QHBoxLayout(self)
        sinistra = QVBoxLayout()
        principale.addLayout(sinistra, 5)
        self._costruisci_sinistra(sinistra)
        # Scorrono solo i campi: Salva e Rinomina restano sempre in vista
        campi = QWidget()
        colonna = QVBoxLayout(campi)
        pagina = QWidget()
        destra = QVBoxLayout(pagina)
        destra.setContentsMargins(0, 0, 0, 0)
        scorri = QScrollArea()
        scorri.setWidgetResizable(True)
        scorri.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scorri.setWidget(campi)
        destra.addWidget(scorri, 1)
        self._costruisci_campi(colonna, destra)
        self._costruisci_rinomina(destra)
        self.centro = QStackedWidget()                # i campi, o la ricerca online
        self.centro.addWidget(pagina)
        principale.addWidget(self.centro, 6)
        self._costruisci_copertina(principale)

        for nome in self.paths:
            self.lista.addItem(os.path.basename(nome))
        self.lista.selectAll()
        self._nuova_selezione()
        self.lista.itemSelectionChanged.connect(self._nuova_selezione)

    # --- costruzione ---

    def _costruisci_copertina(self, principale):
        self.gruppo_copertina = QGroupBox(tr("Copertina"))
        v = QVBoxLayout(self.gruppo_copertina)
        self.titolo_copertina = QLabel()              # solo durante la ricerca, al posto dello zoom
        self.titolo_copertina.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.titolo_copertina.hide()
        v.addWidget(self.titolo_copertina)
        self.riga_zoom = QWidget()
        riga = QHBoxLayout(self.riga_zoom)
        riga.setContentsMargins(0, 0, 0, 0)
        riga.addWidget(QLabel(tr("Zoom:")))
        self.combo_zoom = QComboBox()
        self.combo_zoom.addItem(tr("x1 (Adatta)"), 1)
        self.combo_zoom.addItem("x2", 2)
        self.combo_zoom.addItem("x3", 3)
        self.combo_zoom.currentIndexChanged.connect(lambda: self.vista_copertina.zoom(self.combo_zoom.currentData()))
        riga.addWidget(self.combo_zoom)
        riga.addStretch()
        v.addWidget(self.riga_zoom)
        self.vista_copertina = VistaCopertina()
        v.addWidget(self.vista_copertina, 1)
        self.colonna_copertine = QVBoxLayout()
        self.colonna_copertine.addWidget(self.gruppo_copertina, 5)
        principale.addLayout(self.colonna_copertine, 6)

    def _costruisci_sinistra(self, l):
        l.addWidget(QLabel(tr("Fumetti (Ctrl o Maiusc per selezionarne più di uno):")))
        self.lista = QListWidget()
        self.lista.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.lista.setMinimumWidth(320)               # i nomi dei file sono lunghi: mai più stretta di così
        l.addWidget(self.lista, 1)

        gruppo = self.gruppo_estrazione = QGroupBox(tr("Estrazione dal nome"))
        griglia = QGridLayout(gruppo)
        griglia.setColumnStretch(0, 1)
        griglia.setColumnStretch(1, 1)
        self.regole = []
        for i, campo in enumerate(("Series", "Title")):
            attiva = QCheckBox(tr("Copia ({n}) in", n=i + 1))
            combo = QComboBox()
            combo.addItems(CAMPI_TESTO)
            combo.setCurrentText(campo)
            dopo, fino = QLineEdit(), QLineEdit()
            dopo.setPlaceholderText(tr("dopo"))
            fino.setPlaceholderText(tr("fino a"))
            # le caselle su una riga loro: accanto al menu restavano larghe due lettere
            griglia.addWidget(attiva, 2 * i, 0)
            griglia.addWidget(combo, 2 * i, 1)
            griglia.addWidget(dopo, 2 * i + 1, 0)
            griglia.addWidget(fino, 2 * i + 1, 1)
            attiva.toggled.connect(self._regole_cambiate)
            combo.currentTextChanged.connect(self._regole_cambiate)
            dopo.textEdited.connect(self._regole_cambiate)
            fino.textEdited.connect(self._regole_cambiate)
            self.regole.append((attiva, combo, dopo, fino))
        self.anteprima_regole = QTextEdit()
        self.anteprima_regole.setReadOnly(True)
        self.anteprima_regole.setAcceptRichText(False)
        self.anteprima_regole.setFixedHeight(70)
        griglia.addWidget(self.anteprima_regole, 4, 0, 1, 2)
        self.b_invia = QPushButton(tr("Invia ai campi dei file selezionati"))
        self.b_invia.setAutoDefault(False)
        self.b_invia.clicked.connect(self.invia_estrazione)
        griglia.addWidget(self.b_invia, 5, 0, 1, 2)
        l.addWidget(gruppo)

    def _costruisci_campi(self, l, sotto):
        griglia = QGridLayout()
        self.caselle, self.svuota, self.etichette = {}, {}, {}
        for riga, campo in enumerate(CAMPI_TESTO):
            etichetta = QLabel(campo)
            griglia.addWidget(etichetta, riga, 0, Qt.AlignmentFlag.AlignTop)
            self.etichette[campo] = etichetta
            if campo == "Summary":
                casella = QTextEdit()
                casella.setAcceptRichText(False)
                casella.setTabChangesFocus(True)
                casella.setFixedHeight(90)
                casella.textChanged.connect(lambda c=campo: self._toccato(c))
            else:
                casella = QLineEdit()
                casella.textEdited.connect(lambda _t, c=campo: self._toccato(c))
                casella.returnPressed.connect(lambda c=campo: self._prossimo_file(c))
            griglia.addWidget(casella, riga, 1)
            self.caselle[campo] = casella
            svuota = QCheckBox(tr("Svuota"))
            svuota.toggled.connect(lambda on, c=campo: self._svuota_cambiato(c, on))
            griglia.addWidget(svuota, riga, 2, Qt.AlignmentFlag.AlignTop)
            self.svuota[campo] = svuota
        griglia.setColumnStretch(1, 1)
        l.addLayout(griglia)
        self.caselle["LanguageISO"].editingFinished.connect(self._ricorda_lingua)

        self.legenda = QLabel(tr("≠  valori diversi tra i file selezionati (vuoto = non toccarli)"))
        self.legenda.setStyleSheet(COLORE_DIVERSI + " padding: 3px;")
        self.legenda.hide()
        sotto.addWidget(self.legenda)

        riga = QHBoxLayout()
        self.manga = QCheckBox(tr("Manga (destra → sinistra)"))
        self.manga.clicked.connect(lambda: (self.manga.setTristate(False), self._toccato("Manga")))
        riga.addWidget(self.manga)
        self.numera = QCheckBox(tr("Numera in automatico, partendo da"))
        self.numera.toggled.connect(self._aggiorna_anteprime)
        self.inizio = QSpinBox()
        self.inizio.setRange(0, 999999)
        self.inizio.setValue(1)
        self.inizio.valueChanged.connect(self._aggiorna_anteprime)
        riga.addWidget(self.numera)
        riga.addWidget(self.inizio)
        riga.addStretch()
        self.b_cerca = QPushButton(tr("🔍 Cerca online"))
        set_variant(self.b_cerca, "info")
        self.b_cerca.setAutoDefault(False)
        self.b_cerca.clicked.connect(self.apri_ricerca)
        riga.addWidget(self.b_cerca)
        self.b_salva = QPushButton(tr("Salva metadati"))
        set_variant(self.b_salva, "success")
        self.b_salva.setAutoDefault(False)
        self.b_salva.clicked.connect(self.salva)
        riga.addWidget(self.b_salva)
        sotto.addLayout(riga)
        self.stato = QLabel()
        self.stato.setWordWrap(True)
        sotto.addWidget(self.stato)

    def _costruisci_rinomina(self, l):
        gruppo = QGroupBox(tr("Rinomina dai metadati"))
        v = QVBoxLayout(gruppo)
        riga = QHBoxLayout()
        riga.addWidget(QLabel(tr("Schema:")))
        self.schema = QComboBox()
        self.schema.setEditable(True)
        self.schema.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        recenti = _settings().value("metadati/schemi_recenti", [], type=list)
        scelto = opzione("metadati/schema_predefinito", "")   # dalle Opzioni: sempre il primo
        recenti = recenti or [SCHEMA_PREDEFINITO]
        self.schema.addItems([scelto] + [s for s in recenti if s != scelto] if scelto else recenti)
        self.schema.lineEdit().setCursorPosition(len(self.schema.currentText()))
        self.schema.currentTextChanged.connect(self._aggiorna_anteprime)
        riga.addWidget(self.schema, 1)
        riga.addWidget(QLabel(tr("Cifre:")))
        self.cifre = QSpinBox()
        self.cifre.setRange(1, 5)
        self.cifre.setValue(3)
        self.cifre.valueChanged.connect(self._aggiorna_anteprime)
        riga.addWidget(self.cifre)
        v.addLayout(riga)

        griglia = QGridLayout()
        self.bottoni_tag = {}
        for posizione, campo in enumerate(c for c in CAMPI_TESTO if c != "Summary"):
            b = QPushButton(f"+{campo}")
            b.setProperty("sz", "small")
            b.setAutoDefault(False)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # il cursore resta nello schema
            b.clicked.connect(lambda _on, c=campo: self.inverti_tag(c))
            griglia.addWidget(b, posizione // 5, posizione % 5)
            self.bottoni_tag[campo] = b
        v.addLayout(griglia)

        self.anteprima_nome = QLineEdit()
        self.anteprima_nome.setReadOnly(True)
        v.addWidget(self.anteprima_nome)
        self.b_rinomina = QPushButton(tr("Rinomina selezionati"))
        set_variant(self.b_rinomina, "primary")
        self.b_rinomina.setAutoDefault(False)
        self.b_rinomina.clicked.connect(self.rinomina)
        self.b_chiudi = QPushButton(self.testo_chiudi)
        set_variant(self.b_chiudi, "accent")
        self.b_chiudi.setAutoDefault(False)
        self.b_chiudi.setToolTip(tr("Chiude la finestra (se ci sono modifiche non salvate lo chiede)"))
        self.b_chiudi.clicked.connect(self.reject)
        riga = QHBoxLayout()
        riga.addWidget(self.b_rinomina, 3)
        riga.addWidget(self.b_chiudi, 1)
        v.addLayout(riga)
        # interruttore invece di una casella: acceso è verde, si vede da lontano
        self.chk_webp = QPushButton()
        self.chk_webp.setCheckable(True)
        self.chk_webp.setAutoDefault(False)
        self.chk_webp.toggled.connect(lambda on: (self.chk_webp.setText(tr("✔ In WebP") if on else tr("✘ Non in WebP")),
                                                  set_variant(self.chk_webp, "success" if on else "")))
        self.chk_webp.setChecked(_settings().value("metadati/webp", False, type=bool))
        self.chk_webp.toggled.emit(self.chk_webp.isChecked())
        self.chk_webp.setToolTip(tr("Acceso: i fumetti diventano WebP (molto più leggeri). Spento: CBZ come sono"))
        self.b_converti = QPushButton(tr("Salva dati, converti e sposta ▸"))
        set_variant(self.b_converti, "accent")
        self.b_converti.setAutoDefault(False)
        self.b_converti.setToolTip(tr("Salva le info, poi una conversione sola per fumetto: CBZ (o WebP) con le info e "
                                      "il nome scelti, poi nella libreria; i fumetti sistemati escono dalla lista di lavoro"))
        self.b_converti.clicked.connect(self.converti)
        from .library import in_libreria, librerie
        if self.paths and all(any(in_libreria(p, r) for r in librerie()) for p in self.paths):
            # già in libreria: auto_move non li sposta, il nome non deve prometterlo
            self.b_converti.setText(tr("Salva dati e converti ▸"))
            self.b_converti.setToolTip(tr("Salva le info, poi una conversione sola per fumetto: CBZ (o WebP) con le info "
                                          "e il nome scelti; restano dove sono nella libreria"))
        riga = QHBoxLayout()
        riga.addWidget(self.chk_webp)
        riga.addWidget(self.b_converti, 3)
        if self.testo_chiudi != tr("Chiudi"):        # sopra c'è «Avanti ▸»: serve anche un Chiudi vero
            b_libreria = QPushButton(tr("Chiudi"))
            set_variant(b_libreria, "muted")
            b_libreria.setAutoDefault(False)
            b_libreria.setToolTip(tr("Chiude la finestra e torna alla Libreria (la lista di lavoro resta)"))
            b_libreria.clicked.connect(self._chiudi_alla_libreria)
            riga.addWidget(b_libreria, 1)
        else:
            riga.addStretch(1)
        v.addLayout(riga)
        l.addWidget(gruppo)

    # --- valori ---

    def _dati(self, percorso):
        if percorso not in self.disco:
            self.disco[percorso] = leggi_dati(percorso)
            if percorso in self.dalla_cartella and not self.disco[percorso].get("Series"):
                # «Chapter 12» senza info: serie dalla cartella, numero dal nome; da salvare come le tue modifiche
                for campo, valore in dalla_cartella(percorso).items():
                    if not self.disco[percorso].get(campo):
                        self.pending.setdefault(percorso, {}).setdefault(campo, valore)
        return self.disco[percorso]

    def _leggi(self, campo):
        if campo == "Manga":
            return MANGA_SI if self.manga.checkState() == Qt.CheckState.Checked else ""
        casella = self.caselle[campo]
        testo = (casella.toPlainText() if campo == "Summary" else casella.text()).strip()
        return pulisci_numero(testo) if campo == "Number" else testo

    def _scrivi(self, campo, testo):
        testo = togli_maiuscole(campo, testo)
        casella = self.caselle[campo]
        if campo == "Summary":
            casella.setPlainText(testo)
        else:
            casella.setText(pulisci_numero(testo) if campo == "Number" else testo)

    def _toccato(self, campo):
        if self._caricamento:
            return
        self.toccati.add(campo)
        self.automatici.discard(campo)
        self._aggiorna_anteprime()

    def _svuota_cambiato(self, campo, attivo):
        if self._caricamento:
            return
        self._caricamento = True
        self._scrivi(campo, "" if attivo else self.vista.get(campo, ""))
        self._caricamento = False
        self.caselle[campo].setEnabled(not attivo)
        if attivo:
            self._toccato(campo)
        else:
            self.toccati.discard(campo)
            self._aggiorna_anteprime()

    def _ricorda_lingua(self):
        # Solo la lingua scritta da te: quella letta da un file non cambia la tua scelta
        codice = normalizza_lingua(self.caselle["LanguageISO"].text())
        if "LanguageISO" in self.toccati and codice and codice != self.ultima_lingua:
            self.ultima_lingua = codice
            _settings().setValue("metadati/ultima_lingua", codice)

    def _conserva(self):
        """Porta tra le modifiche del file quello che hai cambiato a video."""
        for campo in self.toccati:
            valore = self._leggi(campo)
            for p in self.selezione:
                voce = self.pending.setdefault(p, {})
                if valore == self._dati(p).get(campo, ""):
                    voce.pop(campo, None)
                else:
                    voce[campo] = valore
                if not voce:
                    del self.pending[p]

    def _nuova_selezione(self):
        self._conserva()
        self._carica()

    def _selezionati(self):
        return [self.paths[self.lista.row(i)] for i in self.lista.selectedItems()]

    def _estrazioni(self, percorso):
        risultati = {}
        for attiva, combo, dopo, fino in self.regole:
            if attiva.isChecked():
                testo = estrai_dal_nome(split_name(percorso)[0], dopo.text(), fino.text())
                if testo:
                    risultati[combo.currentText()] = pulisci_numero(testo) if combo.currentText() == "Number" else testo
        return risultati

    def _valori_file(self, percorso):
        return {**self._dati(percorso), **self.pending.get(percorso, {})}

    def _carica(self):
        self._caricamento = True
        self.selezione = sorted(self._selezionati(), key=self.paths.index)
        self.toccati.clear()
        self.automatici.clear()
        self.diversi.clear()
        self.vista = {}
        for campo in CAMPI_TESTO:
            self.svuota[campo].setChecked(False)
            self.caselle[campo].setEnabled(True)
            self._scrivi(campo, "")
        self.manga.setTristate(False)
        self.manga.setChecked(False)

        if len(self.selezione) == 1:
            percorso = self.selezione[0]
            self.vista = self._valori_file(percorso)
            for campo, testo in self._estrazioni(percorso).items():
                if not self.vista.get(campo):
                    self.vista[campo] = testo
                    self.automatici.add(campo)
        elif self.selezione:
            valori = [self._valori_file(p) for p in self.selezione]
            for campo in CAMPI:
                insieme = {v.get(campo, "") for v in valori}
                if len(insieme) == 1:
                    self.vista[campo] = next(iter(insieme))
                else:
                    self.vista[campo] = ""
                    self.diversi.add(campo)
        if self.selezione and not self.vista.get("LanguageISO") and "LanguageISO" not in self.diversi \
                and self.ultima_lingua:
            voce_vuota = all("LanguageISO" not in self.pending.get(p, {}) for p in self.selezione)
            if voce_vuota:
                self.vista["LanguageISO"] = self.ultima_lingua
                self.automatici.add("LanguageISO")
        for campo in CAMPI_TESTO:
            self._scrivi(campo, self.vista.get(campo, ""))
            diverso = campo in self.diversi
            self.caselle[campo].setStyleSheet(COLORE_DIVERSI if diverso else "")
            self.etichette[campo].setText(campo + (" ≠" if diverso else ""))
        if "Manga" in self.diversi:
            self.manga.setTristate(True)
            self.manga.setCheckState(Qt.CheckState.PartiallyChecked)
        else:
            self.manga.setChecked(bool(self.vista.get("Manga")))
        self.legenda.setVisible(bool(self.diversi))
        self.b_cerca.setEnabled(bool(self.selezione))
        self._caricamento = False
        self._mostra_copertina()
        self._aggiorna_anteprime()

    def _mostra_copertina(self):
        percorso = self.selezione[0] if self.selezione else None
        if percorso == self.percorso_copertina:
            return
        self.percorso_copertina = percorso
        self.vista_copertina.imposta(None, "Caricamento copertina..." if percorso else "Nessuna copertina")
        if percorso and not self.lettura_copertina:
            self._leggi_copertina(percorso)

    def _leggi_copertina(self, percorso):
        # Una lettura alla volta: scorrendo la lista in fretta non parte un processo per ogni CBR
        self.lettura_copertina = True

        def fine(dati, _errore):
            self.lettura_copertina = False
            if percorso != self.percorso_copertina:
                if self.percorso_copertina:
                    self._leggi_copertina(self.percorso_copertina)
                return
            immagine = QPixmap()
            if dati and immagine.loadFromData(dati):
                self.vista_copertina.imposta(immagine)
            else:
                self.vista_copertina.imposta(None, "Nessuna copertina")

        in_background(self, lambda: leggi_copertina(percorso), fine)

    # --- estrazione ---

    def _regole_cambiate(self):
        if len(self.selezione) == 1:
            self._caricamento = True
            for campo, testo in self._estrazioni(self.selezione[0]).items():
                if campo not in self.toccati and not self.svuota[campo].isChecked():
                    self._scrivi(campo, testo)
                    self.automatici.add(campo)
            self._caricamento = False
        self._aggiorna_anteprime()

    def invia_estrazione(self):
        if not any(r[0].isChecked() for r in self.regole):
            QMessageBox.information(self, tr("Estrazione"), tr("Spunta almeno una regola «Copia» prima di inviare."))
            return
        if not self.selezione:
            QMessageBox.information(self, tr("Estrazione"), tr("Seleziona almeno un fumetto."))
            return
        self._conserva()
        copiati, mancanti, campi = 0, 0, []
        for p in self.selezione:
            estrazioni = self._estrazioni(p)
            if not estrazioni:
                mancanti += 1
                continue
            voce = self.pending.setdefault(p, {})
            for campo, testo in estrazioni.items():
                if testo == self._dati(p).get(campo, ""):
                    voce.pop(campo, None)
                else:
                    voce[campo] = testo
                if campo not in campi:
                    campi.append(campo)
            if not voce:
                del self.pending[p]
            copiati += 1
        self._carica()
        testo = tr("Inviato a {n} file", n=copiati)
        if campi:
            testo += " (" + ", ".join(campi) + ")"
        if mancanti:
            testo += tr(" · {n} senza corrispondenza", n=mancanti)
        self.stato.setText(testo + tr(". Ricorda di salvare."))

    # --- anteprime e tag ---

    def _aggiorna_colori_tag(self):
        schema = self.schema.currentText()
        for campo, bottone in self.bottoni_tag.items():
            attivo = f"<{campo}>" in schema
            if bool(bottone.property("variant")) != attivo:
                set_variant(bottone, "success" if attivo else "")

    def inverti_tag(self, campo):
        schema = self.schema.currentText()
        if f"<{campo}>" in schema:
            self.schema.setEditText(togli_tag_schema(schema, campo))
        else:
            self.schema.lineEdit().insert(f"<{campo}>")

    def _valori_nome(self, percorso):
        """I valori per il nome: quelli del file più quelli ancora solo a video."""
        valori = self._valori_file(percorso)
        if percorso in self.selezione:
            valori.update({c: self._leggi(c) for c in self.toccati | self.automatici})
            if self.numera.isChecked() and len(self.selezione) > 1:
                valori["Number"] = str(self.inizio.value() + self.selezione.index(percorso))
        return valori

    def _aggiorna_anteprime(self):
        if self._caricamento:
            return
        self._aggiorna_colori_tag()
        if self.selezione:
            nome = nome_da_schema(self.schema.currentText(), self._valori_nome(self.selezione[0]), self.cifre.value())
            self.anteprima_nome.setText(nome + split_name(self.selezione[0])[1] if nome else "")
        else:
            self.anteprima_nome.setText(tr("(nessun file selezionato)"))
        righe = []
        if not any(r[0].isChecked() for r in self.regole):
            righe.append(tr("(nessuna regola attiva)"))
        else:
            for p in self.selezione[:100]:
                parti = []
                for attiva, combo, dopo, fino in self.regole:
                    if attiva.isChecked():
                        testo = estrai_dal_nome(split_name(p)[0], dopo.text(), fino.text())
                        if testo is None:
                            testo = tr("(non trovato)")
                        parti.append(f"{combo.currentText()}: {testo or tr('(vuoto)')}")
                righe.append("  |  ".join(parti))
            if len(self.selezione) > 100:
                righe.append(tr("... e altri {n} file", n=len(self.selezione) - 100))
        self.anteprima_regole.setPlainText("\n".join(righe))

    # --- ricerca ---

    def _mostra_ricerca(self, ricerca):
        """La ricerca al posto dei campi, con le due copertine a destra. L'elenco si vede ma non si tocca."""
        self.ricerca = ricerca
        self.setWindowTitle(ricerca.windowTitle())
        self.lista.setEnabled(False)
        self.gruppo_estrazione.setEnabled(False)
        self.combo_zoom.setCurrentIndex(0)
        self.riga_zoom.hide()
        self.gruppo_copertina.setTitle("")
        self.titolo_copertina.show()
        ricerca.copertina_file.connect(self._colora_copertina)
        self._colora_copertina(1)
        self.centro.addWidget(ricerca)
        self.centro.setCurrentWidget(ricerca)
        self.colonna_copertine.addWidget(ricerca.riquadro, 6)
        ricerca.riquadro.show()

    def _colora_copertina(self, pagina):
        colora_riquadro(self.gruppo_copertina, "verde" if pagina == 1 else "grigio")
        self.titolo_copertina.setText(tr("Copertina del file") if pagina == 1 else
                                      tr("Copertina del file (va a pagina {n})", n=pagina))

    def _togli_ricerca(self):
        ricerca, self.ricerca = self.ricerca, None
        ricerca.copertina_file.disconnect(self._colora_copertina)
        self.centro.removeWidget(ricerca)
        self.colonna_copertine.removeWidget(ricerca.riquadro)
        ricerca.riquadro.setParent(ricerca)           # nascosta con lei
        ricerca.hide()
        self.setWindowTitle(tr("Info e rinomina"))
        self.lista.setEnabled(True)
        self.gruppo_estrazione.setEnabled(True)
        self.titolo_copertina.hide()
        self.riga_zoom.show()
        self.gruppo_copertina.setStyleSheet("")
        self.gruppo_copertina.setTitle(tr("Copertina"))

    def keyPressEvent(self, evento):
        if self.ricerca and evento.key() == Qt.Key.Key_Escape:
            self.ricerca.reject()                     # Esc chiude la ricerca, non tutta la finestra
        else:
            super().keyPressEvent(evento)

    def done(self, esito):
        if self.ricerca:                              # chiusa con la X durante la ricerca
            self.ricerca.reject()
        super().done(esito)

    def apri_ricerca(self):
        """Ricerca online del fumetto selezionato. Con più fumetti selezionati, uno alla volta: "Applica"
        passa al successivo (la lista e la copertina lo seguono), "Salta" lo lascia com'è, "Torna ai campi" smette."""
        coda = list(self.selezione)
        for n, percorso in enumerate(coda, 1):
            if len(coda) > 1:
                self.lista.setCurrentRow(self.paths.index(percorso))   # solo lui: campi e copertina sono i suoi
            finestra = SearchDialog(split_name(percorso)[0], {c: self._leggi(c) for c in CAMPI_TESTO}, self,
                                    tr("{n} di {totale}", n=n, totale=len(coda)) if len(coda) > 1 else "")
            # dal secondo in poi la ricerca parte da sola, ma non se ci sono già i risultati trovati prima
            # (ComicsBox li tiene in memoria: rifarla chiede di nuovo le pagine al sito, che limita le richieste)
            if n > 1 and not finestra.risultati:
                QTimer.singleShot(0, finestra.cerca)
            self._mostra_ricerca(finestra)
            esito = finestra.exec()
            self._togli_ricerca()
            if not esito:
                break                                 # Torna ai campi
            if finestra.copertine_scelte:
                self.copertine_nuove[percorso] = (finestra.copertine_scelte, finestra.principale.isChecked())
                n = len(finestra.copertine_scelte)
                self.stato.setText(tr("Copertine prese: {n}. Si aggiungono salvando.", n=n) if file_status(percorso) in (1, 3)
                                   else tr("Copertine prese: {n}. Si aggiungono con «{pulsante}».", n=n,
                                           pulsante=self.b_converti.text()))
            scelti = finestra.scelti or {}
            titolo = {"Title": self._leggi("Title")}
            if scelti and senza_sigla(titolo) != titolo:      # «HC» rimasto da una ricerca di prima
                scelti = {**senza_sigla(titolo), **scelti}
            for campo, valore in scelti.items():
                if campo == "Format" and self._leggi(campo):
                    continue                              # il tipo scritto dall'utente resta
                if campo in self.caselle:
                    self.svuota[campo].setChecked(False)
                    self._caricamento = True
                    self._scrivi(campo, valore)
                    self._caricamento = False
                    self._toccato(campo)
        if len(coda) > 1:                             # di nuovo tutti selezionati, pronti da salvare e rinominare
            self.lista.blockSignals(True)
            for i, p in enumerate(self.paths):
                self.lista.item(i).setSelected(p in coda)
            self.lista.blockSignals(False)
            self._nuova_selezione()

    # --- salvataggio ---

    def _scritture(self):
        """(cbz, conversioni, campi coinvolti, errori lingua) di ciò che va scritto, senza toccare `pending`."""
        self._conserva()
        modifiche = {p: dict(v) for p, v in self.pending.items()}
        for p in self.selezione:
            voce = modifiche.setdefault(p, {})
            voce.update({c: self._leggi(c) for c in self.automatici})
            if self.numera.isChecked() and len(self.selezione) > 1:
                voce["Number"] = str(self.inizio.value() + self.selezione.index(p))
        cbz, conversioni, coinvolti, errori = {}, {}, set(), []
        for p, valori in modifiche.items():
            valori = dict(valori)
            lingua = valori.get("LanguageISO", "")
            if lingua:
                codice = normalizza_lingua(lingua)
                if codice is None:
                    errori.append(f"{os.path.basename(p)}: «{lingua}»")
                    continue
                valori["LanguageISO"] = codice
            base = self._dati(p)
            # Anche i campi non toccati: un file salvato non deve restare con campi tutti maiuscoli
            completi = {c: togli_maiuscole(c, v) for c, v in {**base, **valori}.items()}
            differenze = {c: v for c, v in completi.items() if v != base.get(c, "")}
            if not differenze:
                continue
            coinvolti.update(differenze)
            if file_status(p) in (1, 3):
                cbz[p] = differenze
            else:
                conversioni[p] = completi
        for p in self.copertine_nuove:
            if file_status(p) in (1, 3):
                cbz.setdefault(p, {})
            elif p not in self.conversioni:           # come le info: entrano convertendo il file
                conversioni.setdefault(p, dict(self._dati(p)))
            else:
                continue
            coinvolti.add("copertina")
        return cbz, conversioni, coinvolti, errori

    def _occupato(self, occupato):
        self.salvataggio_in_corso = occupato
        for w in (self.b_salva, self.b_rinomina, self.b_cerca, self.b_invia, self.lista):
            w.setEnabled(not occupato)

    def salva(self):
        cbz, conversioni, coinvolti, errori = self._scritture()
        if errori:
            QMessageBox.warning(self, tr("Lingua non riconosciuta"), "\n".join(errori) + "\n\n" + tr(
                "Scrivi il nome (es. Italiano) o il codice (es. it). Nessun file è stato scritto."))
            return
        if not cbz and not conversioni:
            self.stato.setText(tr("Nessuna modifica da salvare."))
            return
        totale = len(cbz) + len(conversioni)
        campi = tr("Campi coinvolti: ") + ", ".join(sorted(coinvolti, key=lambda c: CAMPI.index(c) if c in CAMPI else len(CAMPI)))
        if totale > 1 and QMessageBox.question(
                self, tr("Salva metadati"), tr("Scrivere le modifiche su {n} file?", n=totale) + f"\n\n{campi}"
        ) != QMessageBox.StandardButton.Yes:
            return
        self._occupato(True)
        self.stato.setText(tr("Salvataggio di {n} file...", n=len(cbz)))

        def lavoro():
            problemi = {}
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as esecutore:
                futuri = {esecutore.submit(scrivi_cbz, p, v, None, *self.copertine_nuove.get(p, ())): p
                          for p, v in cbz.items()}
                for futuro in concurrent.futures.as_completed(futuri):
                    if futuro.exception():
                        problemi[futuri[futuro]] = str(futuro.exception())
            return problemi

        in_background(self, lavoro, lambda esito, errore: self._salvato(cbz, conversioni, esito, errore))

    def _salvato(self, cbz, conversioni, problemi, errore):
        problemi = problemi or {}
        if errore:
            problemi = {p: str(errore) for p in cbz}
        self._occupato(False)
        for p in cbz:
            if p not in problemi:
                log.info(f"Info salvate: '{os.path.basename(p)}'")
                self.disco.pop(p, None)
                self.pending.pop(p, None)
                if self.copertine_nuove.pop(p, None):
                    self.percorso_copertina = None    # rileggere: ora la copertina è quella nuova
        if problemi:
            log.error(f"Info non salvate: {problemi}")
            QMessageBox.warning(self, tr("Salva metadati"), avviso(
                tr("Salvati {n} file.", n=len(cbz) - len(problemi)) + "\n\n" + tr("Non salvati:"),
                [(os.path.basename(p), f": {e}") for p, e in problemi.items()]))
        self.stato.setText(tr("Salvati {n} file.", n=len(cbz) - len(problemi)))
        if conversioni:
            # un file non CBZ prende le info solo convertendolo: si scrivono con «Salva dati, converti e sposta ▸»
            for p, completi in conversioni.items():
                self.conversioni[p] = completi
                self.disco[p] = completi              # nella finestra si vedono come salvate
                self.pending.pop(p, None)
            self.stato.setText(self.stato.text() + tr(" Le info di {n} file non CBZ si scrivono con «Salva dati, converti e sposta ▸».",
                                                     n=len(conversioni)))
        self._carica()
        if self._converti_dopo:                       # «Salva dati, converti e sposta»: salvato, ora si converte
            self._converti_dopo = False
            if not problemi:
                self.converti()

    # --- rinomina ---

    def _ricorda_schema(self, schema):
        recenti = [self.schema.itemText(i) for i in range(self.schema.count()) if self.schema.itemText(i) != schema]
        recenti = ([schema] + recenti)[:SCHEMI_MAX]
        self.schema.blockSignals(True)
        self.schema.clear()
        self.schema.addItems(recenti)
        self.schema.blockSignals(False)
        _settings().setValue("metadati/schemi_recenti", recenti)

    def _piano(self, schema):
        """([(vecchio, nuovo)], file col nome risultante vuoto). Un nome già usato prende un suffisso: mai sovrascrivere."""
        piano, senza_nome, riservati = [], [], set()
        for p in self.selezione:
            nome = nome_da_schema(schema, self._valori_nome(p), self.cifre.value())
            if not nome:
                senza_nome.append(os.path.basename(p))
                continue
            cartella = os.path.dirname(p)
            estensione = split_name(p)[1]
            nuovo = os.path.join(cartella, nome + estensione)
            if nuovo == p:
                continue
            candidato, i = nuovo, 1
            while (os.path.exists(candidato) and not os.path.samefile(p, candidato)) \
                    or os.path.normcase(candidato) in riservati:
                candidato = os.path.join(cartella, f"{nome}_{i}{estensione}")
                i += 1
            riservati.add(os.path.normcase(candidato))
            piano.append((p, candidato))
        return piano, senza_nome

    def _avvisa_senza_nome(self, nomi):
        if nomi:
            QMessageBox.warning(self, tr("Rinomina"), avviso(tr(
                "Mancano le info per comporre il nome di questi fumetti, che restano come sono.\n"
                "Scrivi le info usate dallo schema e riprova."), nomi))

    def rinomina(self):
        if not self.selezione:
            QMessageBox.information(self, tr("Rinomina"), tr("Seleziona almeno un fumetto."))
            return
        schema = self.schema.currentText().strip()
        if not schema:
            QMessageBox.warning(self, tr("Rinomina"), tr("Inserisci uno schema di rinomina."))
            return
        self._ricorda_schema(schema)
        self.schema.setEditText(schema)
        self._conserva()
        piano, senza_nome = self._piano(schema)
        if not piano:
            self._avvisa_senza_nome(senza_nome)
            if not senza_nome:
                self.stato.setText(tr("I nomi sono già quelli richiesti."))
            return
        if len(piano) > 1 and not ConfermaRinomina(piano, self).exec():
            return
        fatti = self.on_rename(piano) if self.on_rename else []
        for vecchio, nuovo in fatti:
            riga = self.paths.index(vecchio)
            self.paths[riga] = nuovo
            self.lista.item(riga).setText(os.path.basename(nuovo))
            if vecchio in self.pending:
                self.pending[nuovo] = self.pending.pop(vecchio)
            if vecchio in self.disco:
                self.disco[nuovo] = self.disco.pop(vecchio)
            if vecchio in self.conversioni:
                self.conversioni[nuovo] = self.conversioni.pop(vecchio)
            if vecchio in self.copertine_nuove:
                self.copertine_nuove[nuovo] = self.copertine_nuove.pop(vecchio)
        self.selezione = [dict(fatti).get(p, p) for p in self.selezione]
        self.stato.setText(tr("Rinominati {n} file.", n=len(fatti)))
        self._avvisa_senza_nome(senza_nome)
        self._aggiorna_anteprime()

    # --- chiusura ---

    def reject(self):
        if self.salvataggio_in_corso or getattr(self.parent(), "_spostando", False):   # rinomina a metà
            return
        self._conserva()
        da_salvare = set(self.pending) | set(self.copertine_nuove) | set(self.conversioni)
        if da_salvare and QMessageBox.question(
                self, tr("Info e rinomina"),
                tr("Ci sono modifiche non salvate su {n} file.\nChiudere comunque?", n=len(da_salvare))
                + ("\n\n" + tr("Le info dei file non CBZ si scrivono solo con «Salva dati, converti e sposta ▸».")
                   if self.conversioni else "")
        ) != QMessageBox.StandardButton.Yes:
            return
        super().reject()

    def _chiudi_alla_libreria(self):
        self.alla_libreria = True
        self.reject()
        if self.isVisible():                          # hai scelto di non chiudere: resta tutto com'era
            self.alla_libreria = False

    def converti(self):
        if self.salvataggio_in_corso:
            return
        cbz, conversioni, _coinvolti, errori = self._scritture()
        if cbz or conversioni or errori:              # prima si salvano le modifiche, poi (_salvato) si converte
            self._converti_dopo = True
            self.salva()
            if not self.salvataggio_in_corso:         # salvataggio annullato o lingua sbagliata: niente conversione
                self._converti_dopo = False
            return
        self.pending.clear()                          # restano solo valori uguali a quelli salvati
        self.converti_webp = self.chk_webp.isChecked()
        _settings().setValue("metadati/webp", self.converti_webp)
        self.da_sistemare = True
        self.accept()

    def _prossimo_file(self, campo):
        righe = [self.lista.row(i) for i in self.lista.selectedItems()]
        prossima = min(righe) + 1 if righe else 0
        if prossima < self.lista.count():
            self.lista.setCurrentRow(prossima)        # sostituisce la selezione e salva a video
            casella = self.caselle[campo]
            casella.setFocus()
            casella.selectAll()
