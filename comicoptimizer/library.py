"""Scheda Libreria: albero delle cartelle della libreria e miniature dei suoi fumetti.
Le azioni (pagine, info e rinomina, sistema, cestino) sono quelle della finestra principale."""
import ctypes
import functools
import hashlib
import json
import os
import time
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from itertools import islice, takewhile

from PyQt6.QtCore import QDir, QEvent, QMimeData, QModelIndex, QPoint, QRect, QSettings, QSize, QStandardPaths, Qt, QTimer, QUrl, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QDesktopServices, QFont, QIcon, QImage, QPainter, QPen, QPixmap, QPolygon
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListView,
    QListWidget,
    QLineEdit,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QTreeView,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QFileSystemModel

from .logsetup import log
from .comicinfo import nome_da_schema
from .config import IS_WIN, opzione
from .metadata_dialog import SETTINGS, ConfermaRinomina, leggi_dati
from .style import disegno, set_variant, tinta
from .utils import _ARCHIVE_EXTS, _trash_file_cross_platform, cammina, get_natural_sort_key, in_trash
from . import doppioni, history, workers
from .workers import ThumbWorker, _Stoppable
from .lingua import tr

THUMB_W, THUMB_H = 140, 210
THUMBS_AT_ONCE = 4
ICONE_SUBITO = 100    # copertine messe subito in griglia; le altre un po' alla volta, senza bloccare la finestra


GIORNO = 24 * 3600


def _cartella_miniature():
    return os.path.join(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.CacheLocation), "thumbs")


def thumb_path(p):
    """File della miniatura in cache: cambia se cambia il fumetto (dimensione o data)."""
    st = os.stat(p)
    key = f"{p}|{st.st_size}|{st.st_mtime_ns}".encode("utf-8", "surrogateescape")
    return os.path.join(_cartella_miniature(), hashlib.sha1(key).hexdigest() + ".jpg")


def pulisci_miniature():
    """All'avvio, in un thread: via le miniature che la Libreria non mostra da 90 giorni (fumetti cambiati,
    spostati o tolti). Se servissero ancora si rifanno."""
    try:
        with os.scandir(_cartella_miniature()) as voci:
            for v in voci:
                if v.name.endswith(".jpg") and time.time() - v.stat().st_mtime > 90 * GIORNO:
                    os.remove(v.path)
    except OSError as e:
        if not isinstance(e, FileNotFoundError):
            log.debug(f"Miniature vecchie non tolte: {e}")


def save_thumb(p, data):
    """Riduce la prima pagina e la salva in cache. Ritorna il QPixmap o None."""
    img = QImage()
    if not img.loadFromData(data):
        return None
    img = img.scaled(THUMB_W * 2, THUMB_H * 2, Qt.AspectRatioMode.KeepAspectRatio,
                     Qt.TransformationMode.SmoothTransformation)
    try:
        dest = thumb_path(p)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        img.save(dest, "JPG", 85)
    except OSError as e:
        log.debug(f"Miniatura non salvata in cache per '{p}': {e}")
    return QPixmap.fromImage(img)


def icona_fissa(pix, info=False, pagine=0):
    """Icona di misura fissa (copertina in basso al centro, il resto trasparente): con copertine di
    proporzioni diverse le scritte sotto restavano a altezze diverse e venivano tagliate.
    Con `info` un bollino verde ✓ in alto a destra della copertina: ha il ComicInfo.
    Con `pagine` la fascia azzurra «N PAGINE» a metà copertina, come sulle card di OFFICINA."""
    tela = QPixmap(THUMB_W * 2, THUMB_H * 2)
    tela.fill(Qt.GlobalColor.transparent)
    pix = pix.scaled(tela.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    p = QPainter(tela)
    x, y = (tela.width() - pix.width()) // 2, tela.height() - pix.height()
    p.drawPixmap(x, y, pix)
    if pagine:
        alta = tela.height() // 10
        fascia = QRect(x, y + (pix.height() - alta) // 2, pix.width(), alta)
        azzurro = QColor(tinta("#00e5ff"))
        azzurro.setAlpha(180)
        p.fillRect(fascia, azzurro)
        p.setPen(QColor("white"))
        p.drawLine(fascia.topLeft(), fascia.topRight())
        p.drawLine(fascia.bottomLeft(), fascia.bottomRight())
        carattere = p.font()
        carattere.setPixelSize(alta * 11 // 24)
        carattere.setWeight(QFont.Weight.Black)
        p.setFont(carattere)
        p.setPen(QColor("black"))
        p.drawText(fascia, Qt.AlignmentFlag.AlignCenter, tr("{n} PAGINE", n=pagine))
    if info:
        d = tela.width() // 5
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor("white"), 3))
        p.setBrush(QColor("#2e7d32"))
        p.drawEllipse(x + pix.width() - d - 6, y + 6, d, d)
        p.setPen(QPen(QColor("white"), d // 7))
        cx, cy = x + pix.width() - d - 6, y + 6
        p.drawPolyline(QPolygon([QPoint(cx + d * 27 // 100, cy + d // 2), QPoint(cx + d * 43 // 100, cy + d * 67 // 100),
                                 QPoint(cx + d * 73 // 100, cy + d * 33 // 100)]))
    p.end()
    return QIcon(tela)


def list_comics(folder, recursive=False, fermo=lambda: False):
    """Fumetti (archivi, PDF, EPUB) della cartella, in ordine naturale. `fermo`: True interrompe la ricerca.
    shortcut: le cartelle di sole immagini non compaiono, da aggiungere se servissero nella libreria"""
    if recursive:
        found = [p for p in takewhile(lambda _p: not fermo(), cammina(folder)) if p.lower().endswith(_ARCHIVE_EXTS)]
    else:
        try:
            found = [e.path for e in os.scandir(folder) if e.is_file() and e.name.lower().endswith(_ARCHIVE_EXTS)]
        except OSError:
            found = []
    return sorted(found, key=get_natural_sort_key)


# stato (vedi classify in workers.py) → (testo, colore) nella griglia
STATI = {0: ("da sistemare", "#ff9800"), 1: ("CBZ, non WebP", "#ffc107"), 3: ("convertito", None),
         4: ("doppione", "#e040fb"), 5: ("danneggiato", "#f44336")}
FILTRI = (("Cartella scelta", None), ("Da convertire in WebP", {0, 1}), ("Doppioni", {4}), ("Danneggiati", {5}),
          ("Senza info (ComicInfo)", {0, 1, 3}),    # i fumetti sani senza ComicInfo.xml (vedi refresh)
          ("Solo CBR", None),                       # dalla cartella scelta in giù, anche senza controllo
          ("Possibili doppioni", None))             # stesso fumetto in file diversi (vedi cerca_simili)
CBR = (".cbr", ".rar")
CHIEDI_SIMILI = 200    # più fumetti di così da leggere: si chiede prima


SCHEMA_PREDEFINITO = "<Publisher>/<Series>"


def cartella_da_schema(schema, valori):
    """Sottocartella della libreria dalle info, es. "<Publisher>/<Series>" → "DC Comics/Batman".
    I campi vuoti spariscono con il loro separatore, i pezzi vuoti spariscono del tutto."""
    pezzi = [nome_da_schema(pezzo, valori, 1) for pezzo in schema.split("/")]
    return os.path.join(*[p for p in pezzi if p]) if any(pezzi) else ""


def cartelle_di_sistema():
    """Home, Scrivania, Scaricati, Documenti, Immagini: mai nel cestino, anche se restano vuote."""
    L = QStandardPaths.StandardLocation
    return [QStandardPaths.writableLocation(t) for t in (L.HomeLocation, L.DesktopLocation,
            L.DownloadLocation, L.DocumentsLocation, L.PicturesLocation)]


def _chiave(c):
    return os.path.normcase(os.path.normpath(c))   # Windows: «C:\Fumetti» e «c:/fumetti» sono la stessa


def cartelle_vuote(cartelle, radici):
    """Le cartelle rimaste vuote dopo uno spostamento, da cestinare. Dentro una libreria si sale
    finché il genitore è vuoto (DC Comics/Batman → DC Comics), mai la libreria stessa; fuori solo
    la cartella del fumetto, mai i genitori, le cartelle di sistema (un fumetto da solo in
    Scaricati la lascerebbe vuota) né la radice di un disco."""
    radici = [_chiave(r) for r in radici if r]
    mai = set(radici) | {_chiave(c) for c in cartelle_di_sistema() if c}
    vuote = []
    for c in dict.fromkeys(os.path.normpath(c) for c in cartelle):
        while (_chiave(c) not in mai and os.path.dirname(c) != c and c not in vuote and os.path.isdir(c)
               and all(os.path.join(c, f) in vuote for f in os.listdir(c))):
            vuote.append(c)
            if not any(_chiave(c).startswith(r.rstrip(os.sep) + os.sep) for r in radici):
                break
            c = os.path.dirname(c)
    # "DC Comics" si cestina con dentro "Batman": basta la più esterna
    return [c for c in vuote if not any(c.startswith(v + os.sep) for v in vuote)]


def volumi_unici(root, schema, unici, dati):
    """I fumetti di `dati` ({percorso: info}) senza numero e soli nella loro serie: vanno nella cartella `unici`.
    Gli altri della serie si cercano tra quelli da spostare, nella cartella della serie, in quella dei volumi
    unici e, per chi è già in libreria, in quella dove sta."""
    def serie(d):
        return d["Series"].casefold(), d["Publisher"].casefold()

    elenco = functools.cache(list_comics)
    quanti = Counter(serie(d) for d in dati.values())
    pezzi = schema.split("/")
    fino = next((i for i, pezzo in enumerate(pezzi, 1) if "<Series>" in pezzo), 0)    # la cartella della serie
    trovati = set()
    for p, d in dati.items():
        if not d["Series"] or d["Number"] or quanti[serie(d)] > 1:
            continue
        def altri(cartella, sotto=False):
            return [f for f in elenco(cartella, sotto) if _chiave(f) != _chiave(p)]
        if fino and altri(os.path.join(root, cartella_da_schema("/".join(pezzi[:fino]), d)), True):
            continue
        # shortcut: si aprono solo i file con la serie nel nome, da leggere tutti se qualcuno la toglie dai nomi
        nome = nome_da_schema("<Series>", d, 1).casefold()
        vicine = {os.path.join(root, cartella_da_schema(unici, d))} | ({os.path.dirname(p)} if in_libreria(p, root) else set())
        if not any(nome in os.path.basename(f).casefold() and serie(leggi_dati(f)) == serie(d)
                   for c in vicine for f in altri(c)):
            trovati.add(p)
    return trovati


def piano_spostamenti(root, schema, paths, unici=""):
    """([(vecchio, nuovo)], [senza info]). Un nome già usato prende un suffisso: mai sovrascrivere.
    `unici`: lo schema delle cartelle per i volumi unici; vuoto, vanno come gli altri."""
    piano, senza_info, riservati = [], [], set()
    dati = {p: leggi_dati(p) for p in paths}
    soli = volumi_unici(root, schema, unici, dati) if unici else ()
    for p in paths:
        cartella = cartella_da_schema(unici if p in soli else schema, dati[p])
        if not cartella:
            senza_info.append(p)
            continue
        base, ext = os.path.splitext(os.path.basename(p))
        dest = os.path.join(root, cartella)
        nuovo, i = os.path.join(dest, base + ext), 1
        if os.path.normcase(nuovo) == os.path.normcase(p):
            continue
        while os.path.exists(nuovo) or os.path.normcase(nuovo) in riservati:
            nuovo = os.path.join(dest, f"{base}_{i}{ext}")
            i += 1
        riservati.add(os.path.normcase(nuovo))
        piano.append((p, nuovo))
    return piano, senza_info


def _cached(p, completo=False):
    """True se il controllo del file è già in cache e il file non è cambiato (per un controllo
    completo: se anche quello in cache era completo; senza il ComicInfo registrato va riletto)."""
    hit = workers._ANALYSIS_CACHE.get(p)
    try:
        st = os.stat(p)
    except OSError:
        return False
    return (bool(hit) and hit[0] == (st.st_size, st.st_mtime_ns) and hit[4] is not None
            and (hit[5] or not completo))


def disco_meccanico(path):
    """Linux: True se `path` sta su un disco a piatti (lì leggere più file insieme fa saltare la testina).
    Il disco dal punto di montaggio in /proc/mounts: con btrfs il numero di dispositivo del file non serve."""
    try:
        path = os.path.realpath(path)
        with open("/proc/mounts") as f:
            montaggi = [riga.split()[:2] for riga in f]
        dev = max((m for m in montaggi if m[0].startswith("/dev/")
                   and (path + "/").startswith(m[1].replace("\\040", " ").rstrip("/") + "/")),
                  key=lambda m: len(m[1]))[0]
        base = os.path.realpath(os.path.join("/sys/class/block", os.path.basename(os.path.realpath(dev))))
        for d in (base, os.path.dirname(base)):       # partizione, poi il suo disco
            f = os.path.join(d, "queue", "rotational")
            if os.path.exists(f):
                with open(f) as fh:
                    return fh.read().strip() == "1"
    except (OSError, ValueError):
        pass
    return False


def adopt_moved(paths):
    """Un file spostato o rinominato (anche fuori dall'app) ha la stessa dimensione e data di uno
    sparito: riprende il suo controllo invece di essere riletto da capo."""
    found = set(paths)
    gone = {k: rest for p, (k, *rest) in list(workers._ANALYSIS_CACHE.items())
            if p not in found and not os.path.exists(p)}
    for p in paths:
        if p not in workers._ANALYSIS_CACHE:
            try:
                st = os.stat(p)
            except OSError:
                continue
            key = (st.st_size, st.st_mtime_ns)
            if key in gone:
                workers._ANALYSIS_CACHE[p] = (key, *gone.pop(key))


class LibraryScanWorker(_Stoppable):
    """Controlla tutta la libreria: integrità, doppioni, WebP. Rilegge solo i file nuovi o cambiati
    (gli altri vengono dall'indice su disco), che salva ogni SALVA_OGNI secondi: uno Stop non perde niente."""
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(dict, list)    # {percorso: stato}, percorsi ricontrollati in questo giro
    THREADS = 6
    SALVA_OGNI = 60    # secondi, non fumetti: l'indice si riscrive intero, e con 85.000 ci vogliono secondi

    def __init__(self, roots, completo=False):
        super().__init__()
        self.roots = [roots] if isinstance(roots, str) else list(roots)
        self.completo = completo                      # False: rapido, senza leggere le pagine
        self.dupe_of = {}                             # doppione → il file che si tiene

    def _check(self, p):
        if not self._helper_started():
            return None
        return workers._integrity_and_signature(p, self.completo)

    def _lavora(self):
        per_libreria = [list_comics(r, True, lambda: self.aborted) for r in self.roots]
        if self.aborted:
            self.cancelled.emit()
            return
        paths = list(dict.fromkeys(p for ps in per_libreria for p in ps))
        adopt_moved(paths)
        doppioni.segui(paths)
        fresh = [p for p in paths if self.aborted or not _cached(p, self.completo)]
        # controllo completo su un disco a piatti: un file alla volta (leggerne 6 insieme è più lento)
        threads = 1 if self.completo and any(disco_meccanico(r) for r in self.roots) else self.THREADS
        log.info(f"Libreria: {len(paths)} fumetti, {len(fresh)} da controllare "
                 f"({'completo' if self.completo else 'rapido'}, {threads} alla volta)")
        nuovi = set(fresh)
        checked = {p: workers._ANALYSIS_CACHE[p][1:4] for p in paths if p not in nuovi}
        pool = ThreadPoolExecutor(threads)
        coda, pending = iter(fresh), {}
        n, salvato = 0, time.monotonic()
        try:
            while not self.aborted:                   # lo Stop si vede entro un attimo, non a fine file
                # pochi alla volta: con decine di migliaia in attesa ogni wait() li ripassa tutti
                pending.update((pool.submit(self._check, p), p) for p in islice(coda, threads * 4 - len(pending)))
                if not pending:
                    break
                done, _ = wait(pending, timeout=0.2, return_when=FIRST_COMPLETED)
                for f in done:
                    workers.esito_controllo(f, pending.pop(f), checked)
                    n += 1
                    self.progress.emit(n, len(fresh))
                if time.monotonic() - salvato > self.SALVA_OGNI:
                    workers.save_index()
                    salvato = time.monotonic()
        finally:
            # shortcut: i file già in lettura finiscono da soli in background (finiscono nell'indice)
            pool.shutdown(wait=False, cancel_futures=True)
        workers.save_index()
        # dove i possibili doppioni sono già stati cercati, i file nuovi entrano subito nel confronto
        nuovi = [] if self.aborted else [p for ps in per_libreria if any(p in doppioni.IMPRONTE for p in ps)
                                         for p in ps if p in nuovi and not doppioni.nota(p)]
        if nuovi:
            with ThreadPoolExecutor(self.THREADS) as pool:
                list(pool.map(lambda p: self._helper_started() and doppioni.prendi(p), nuovi))
            doppioni.salva_impronte()
        if self.aborted:
            self.cancelled.emit()
            return
        # 7: niente riga per doppione a ogni controllo (dopo ogni lavoro), solo il totale
        # ogni libreria per conto suo: lo stesso fumetto in due librerie non è un doppione
        results = {}
        for ps in per_libreria:
            res, _n, dupe_of = workers.classify([p for p in ps if p in checked], checked, log_dupes=False)
            results.update(res)
            self.dupe_of.update(dupe_of)
        results.update(dict.fromkeys(self.dupe_of, 4))   # una libreria dentro l'altra: resta doppione
        log.info(f"Libreria: {len(self.dupe_of)} doppioni")
        self.finished.emit(results, fresh)


class SimiliWorker(_Stoppable):
    """I possibili doppioni di una libreria. Legge tre pagine dei soli fumetti nuovi o cambiati; uno Stop non perde
    quelli già letti."""
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(list)    # gruppi di percorsi
    THREADS = 6
    SAVE_EVERY = 500

    def __init__(self, paths, dupe_of):
        super().__init__()
        self.paths, self.dupe_of = paths, dupe_of

    def _leggi(self, p):
        if self._helper_started():
            doppioni.prendi(p)

    def _lavora(self):
        doppioni.segui(self.paths)
        nuovi = [p for p in self.paths if not doppioni.nota(p)]
        log.info(f"Possibili doppioni: {len(self.paths)} fumetti, {len(nuovi)} da leggere")
        with ThreadPoolExecutor(self.THREADS) as pool:
            for n, _ in enumerate(pool.map(self._leggi, nuovi), 1):
                self.progress.emit(n, len(nuovi))
                if n % self.SAVE_EVERY == 0 and not self.aborted:
                    doppioni.salva_impronte()
        coppie = [] if self.aborted else doppioni.coppie_simili(self.paths, pronto=self._helper_started)
        doppioni.salva_impronte()
        if self.aborted:
            self.cancelled.emit()
            return
        # i doppioni certi hanno già il loro filtro
        certo = lambda p, q: self.dupe_of.get(p, p) == self.dupe_of.get(q, q)
        gruppi = doppioni.gruppi([c for c in coppie if not certo(*c)])
        log.info(f"Possibili doppioni: {len(gruppi)} gruppi")
        self.finished.emit(gruppi)


CAMPI_CARTELLE = ("Publisher", "Series", "Writer", "Penciller", "Year", "StoryArc")


MAX_LIBRERIE = 6
INFO_FILE = ".comicoptimizer.json"     # nella cartella base di ogni libreria: nome e schema


def librerie():
    """Cartelle delle librerie, in ordine (la prima volta: quella della 3.5, se c'era)."""
    cfg = QSettings(*SETTINGS)
    lista = cfg.value("librerie", [], type=list)
    if not lista and cfg.value("libreria/cartella", ""):
        lista = [cfg.value("libreria/cartella")]
    # normpath: su Windows Qt scrive «C:/Fumetti», e lo stesso fumetto finirebbe con due percorsi diversi
    return [os.path.normpath(c) for c in lista if c]


def info_libreria(cartella):
    """{'nome', 'schema', 'unici'} dal file nascosto della libreria (o i valori di partenza)."""
    vecchio = (QSettings(*SETTINGS).value("libreria/schema", "") or "").strip()   # opzione della 3.5
    info = {"nome": os.path.basename(os.path.normpath(cartella)),
            "schema": vecchio or SCHEMA_PREDEFINITO, "unici": ""}
    try:
        with open(os.path.join(cartella, INFO_FILE), encoding="utf-8") as f:
            info.update(json.load(f))
    except (OSError, ValueError):
        pass
    return info


def salva_info(cartella, **valori):
    """Aggiorna il file nascosto della libreria; OSError se la cartella non è scrivibile."""
    info = info_libreria(cartella)
    info.update(valori)
    path = os.path.join(cartella, INFO_FILE)
    if IS_WIN and os.path.exists(path):
        ctypes.windll.kernel32.SetFileAttributesW(path, 0x80)   # nascosto: altrimenti open("w") fallisce
    with open(path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    if IS_WIN:
        ctypes.windll.kernel32.SetFileAttributesW(path, 0x2)    # su Windows il punto non basta a nasconderlo


def libreria_suwayomi(p):
    """Il fumetto sta in una libreria con la casella Suwayomi (la serie è la cartella sopra il capitolo)?"""
    return any(in_libreria(p, r) and info_libreria(r).get("suwayomi") for r in librerie())


def in_libreria(p, root):
    return _chiave(os.path.abspath(p)).startswith(os.path.join(_chiave(os.path.abspath(root)), ""))


class _Cartelle(QFileSystemModel):
    """Le cartelle dell'albero: passandoci sopra col mouse il nome intero (nella colonna è tagliato)."""

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.ToolTipRole:
            return self.fileName(index)
        return super().data(index, role)


def apri_cartella(cartella):
    QDesktopServices.openUrl(QUrl.fromLocalFile(cartella))


class _ComicList(QListWidget):
    """Griglia di miniature; trascinando i fumetti escono i loro percorsi (per l'albero)."""

    def supportedDropActions(self):
        return Qt.DropAction.MoveAction              # sull'albero i fumetti si spostano, non si copiano

    def mimeData(self, items):
        data = QMimeData()
        data.setUrls([QUrl.fromLocalFile(i.data(Qt.ItemDataRole.UserRole)) for i in items])
        return data


class LibraryView(QWidget):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        attiva, tutte = QSettings(*SETTINGS).value("libreria/attiva", ""), librerie()
        self.root = attiva if attiva in tutte else (tutte[0] if tutte else "")
        self.folder = self.root
        self.paths = []
        self.results = {}                             # stato di ogni fumetto, dall'ultimo controllo
        self._contatore = None                        # thread che conta le pagine dei fumetti mostrati
        self.scanned_roots = []                       # librerie dell'ultimo controllo
        self.dupe_of = {}                             # doppione → il file che si tiene
        self.simili = []                              # gruppi di possibili doppioni della libreria aperta
        self.scanner = None                           # controllo, o ricerca dei possibili doppioni
        self._queue = deque()
        self._senza_icona = deque()                   # fumetti già in griglia che aspettano la copertina
        self._timer_icone = QTimer(self)
        self._timer_icone.timeout.connect(self._altre_icone)
        self._elementi = {}
        self._running = set()

        l = QVBoxLayout(self)
        l.setContentsMargins(0, 0, 0, 0)
        bar = QHBoxLayout()
        self.lbl_root = QLabel()
        self.lbl_root.setStyleSheet("color: #aaa")
        self.scelta = QComboBox()
        self.scelta.setToolTip(tr("Libreria da mostrare (si aggiungono in Opzioni)"))
        self.scelta.currentIndexChanged.connect(self._cambia_libreria)
        b_home = QPushButton(tr("⌂ Tutta la libreria"))
        b_home.setToolTip(tr("Torna alla cartella principale della libreria"))
        b_home.clicked.connect(self.go_root)
        self.cerca = QLineEdit()
        self.cerca.setPlaceholderText(tr("Cerca per nome…"))
        self.cerca.setClearButtonEnabled(True)
        self.cerca.setToolTip(tr("Cerca nei fumetti mostrati; dalla cartella principale, in tutta la libreria.\n"
                                 "Più parole: devono esserci tutte."))
        self._attesa = QTimer(self, singleShot=True, interval=300)   # non a ogni tasto
        self._attesa.timeout.connect(lambda: self.refresh(force=True))
        self.cerca.textChanged.connect(self._attesa.start)
        self.chk_sub = QCheckBox(tr("Includi sottocartelle"))
        self.chk_sub.toggled.connect(lambda: self.show_folder(self.folder))
        self.filtro = QComboBox()
        for testo, _stati in FILTRI:
            self.filtro.addItem(tr(testo))
        self.filtro.currentIndexChanged.connect(self._cambia_filtro)
        self.lbl_scan = QLabel()
        self.lbl_scan.setStyleSheet(tinta("color: #00e5ff"))
        self.b_stop = QPushButton(tr("■ Ferma"))
        self.b_stop.setToolTip(tr("Ferma il controllo della libreria (la volta dopo riprende da dove era arrivato)"))
        self.b_stop.clicked.connect(self._stop_scan)
        self.b_stop.hide()                            # solo durante il controllo (che si avvia dalle Opzioni)
        self.b_apri = QPushButton(tr("📂 Apri cartella"))
        self.b_apri.clicked.connect(lambda: apri_cartella(self.folder))
        bar.addWidget(self.scelta)
        bar.addWidget(b_home)
        bar.addWidget(self.b_apri)
        bar.addWidget(self.lbl_root)
        bar.addWidget(self.cerca, 1)
        bar.addWidget(self.lbl_scan)
        bar.addWidget(self.b_stop)
        b_opts = QPushButton(tr("Opzioni"))
        b_opts.setToolTip(tr("Librerie, controllo della libreria, conversione WebP, Info e rinomina"))
        b_opts.clicked.connect(self.options)
        bar.addWidget(b_opts)
        bar.addWidget(self.filtro)
        bar.addWidget(self.chk_sub)
        l.addLayout(bar)


        actions = QHBoxLayout()
        self.pulsanti = {}
        for text, slot, variant, tip in (
                ("SELEZIONA TUTTO", self.toggle_all, None, "Seleziona tutti i fumetti mostrati, o toglie la selezione"
                                                          " (anche Ctrl+A)"),
                ("PAGINE", self.open_pages, None, "Apre le pagine del fumetto (anche con doppio click)"),
                ("INFO E RINOMINA", self.rename, None, "Metadati (ComicInfo.xml), ricerca online e rinomina"),
                ("AZIONI", None, "primary", "Ripara, converti in WebP o JPG, cestina i doppioni:\n"
                                              "sui selezionati, o su tutti i fumetti mostrati"),
                ("ORDINA IN CARTELLE", lambda: self.ordina_da_pulsante(self.pulsanti["ORDINA IN CARTELLE"],
                                                                      self.selected()), None,
                 "Sposta i selezionati nelle cartelle dello schema (es. Editore/Serie) lette dalle info;\n"
                 "si annulla dalla Cronologia"),
                ("CESTINA", self.trash, "danger", "Sposta nel cestino i selezionati")):
            b = QPushButton(tr(text))
            b.setMinimumHeight(36)
            b.setToolTip(tr(tip))
            if variant:
                set_variant(b, variant)
            if slot:
                b.clicked.connect(slot)
            actions.addWidget(b)
            self.pulsanti[text] = b
        self.b_lavoro = QPushButton(tr("OFFICINA ▸"))
        self.b_lavoro.setMinimumHeight(36)
        self.b_lavoro.setToolTip(tr("Lista di lavoro: i fumetti trascinati lì si convertono o si uniscono\n"
                                    "senza passare da Info e rinomina"))
        set_variant(self.b_lavoro, "accent")
        self.b_lavoro.clicked.connect(lambda: self.win.show_view(self.win.work_tab, solo=True))
        actions.addWidget(self.b_lavoro)
        azioni = QMenu(self)
        azioni.aboutToShow.connect(lambda: (azioni.clear(), self._riempi_azioni(azioni)))
        self.pulsanti["AZIONI"].setMenu(azioni)
        actions.addStretch()
        l.addLayout(actions)

        self.model = _Cartelle(self)
        self.model.setFilter(QDir.Filter.Dirs | QDir.Filter.NoDotAndDotDot)
        self.model.setReadOnly(False)                 # rinomina delle cartelle e spostamento trascinando
        self.tree = QTreeView()
        self.tree.setModel(self.model)
        for col in (1, 2, 3):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)
        self.tree.setEditTriggers(QAbstractItemView.EditTrigger.EditKeyPressed)   # doppio click apre, F2 rinomina
        self.tree.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
        self.tree.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.tree.viewport().installEventFilter(self)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._tree_menu)
        self.model.fileRenamed.connect(
            lambda *_: self.show_folder(self.model.filePath(self.tree.currentIndex()) or self.root))
        self.tree.selectionModel().currentChanged.connect(
            lambda cur, _prev: self.show_folder(self.model.filePath(cur) or self.root))

        self.list = _ComicList()
        self.list.setViewMode(QListView.ViewMode.IconMode)
        self.list.setResizeMode(QListView.ResizeMode.Adjust)
        self.set_thumb_size()
        # sempre: la finestra è stretta sulle colonne, la barra che compare dopo ne farebbe andare a capo una
        self.list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.list.setWordWrap(True)
        self.list.setUniformItemSizes(True)
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.list.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.list.setMovement(QListView.Movement.Static)
        self.list.setDragEnabled(True)                # setMovement(Static) lo spegne: i fumetti si trascinano sull'albero
        self.list.itemDoubleClicked.connect(lambda _i: self.open_pages())
        self.list.itemSelectionChanged.connect(self._selezione_cambiata)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._list_menu)

        split = self.split = QSplitter()
        split.addWidget(self.tree)
        from .main_window import _EmptyArea           # qui: main_window importa questo file
        self.vuota = _EmptyArea(
            "<div style='font-size: 24px; font-weight: 800;'>" + tr("SCAFFALE VUOTO (PER ORA)") + "</div>"
            "<div style='font-size: 14px; margin-top: 10px;'>" + tr(
                "Scegli una cartella a sinistra per sfogliare la libreria,<br>oppure trascina qui i fumetti nuovi: "
                "li sistemiamo, li rinominiamo<br>e li mettiamo al loro posto. Tu pensa solo a leggerli.") + "</div>",
            disegno("drop"))
        self.vuota.label.setStyleSheet("color: #bbb;")
        self.vuota.label.setWordWrap(True)            # se no, nascosta, tiene larga la griglia (vedi _trim_library)
        self.griglia = QStackedWidget()
        self.griglia.addWidget(self.list)
        self.griglia.addWidget(self.vuota)
        split.addWidget(self.griglia)
        split.setStretchFactor(1, 1)
        split.setSizes([220, 700])
        l.addWidget(split, 1)
        self._riempi_scelta()
        self.set_root(self.root)

    # --- librerie e cartelle ---

    def _riempi_scelta(self):
        self.scelta.blockSignals(True)
        self.scelta.clear()
        for cartella in librerie():
            self.scelta.addItem(info_libreria(cartella)["nome"], cartella)
            self.scelta.setItemData(self.scelta.count() - 1, cartella, Qt.ItemDataRole.ToolTipRole)
        self.scelta.setCurrentIndex(max(0, self.scelta.findData(self.root)))
        self.scelta.setVisible(self.scelta.count() > 0)
        self.scelta.blockSignals(False)

    def _cambia_libreria(self, i):
        cartella = self.scelta.itemData(i) or ""
        QSettings(*SETTINGS).setValue("libreria/attiva", cartella)
        self.set_root(cartella)
        self.cerca_simili()

    def schema(self):
        return info_libreria(self.root)["schema"] if self.root else SCHEMA_PREDEFINITO

    def options(self, scheda=None):
        from .opzioni import Opzioni                  # qui: opzioni.py usa le funzioni di questo file
        dlg = Opzioni(self)
        if scheda:                                    # es. "Ricerca online", dalla finestra di ricerca
            # il titolo della scheda è tradotto: in inglese «Ricerca online» non c'era e si andava in crash
            dlg.schede.setCurrentIndex(next((i for i in range(dlg.schede.count()) if dlg.schede.tabText(i) == tr(scheda)),
                                            dlg.schede.currentIndex()))
        if dlg.exec():
            self.set_thumb_size()
            tutte = librerie()
            nuove = [c for c in tutte if c not in self.scanned_roots]
            root = self.root if self.root in tutte else (tutte[0] if tutte else "")
            self.root = root
            self._riempi_scelta()
            self._cambia_libreria(self.scelta.currentIndex()) if tutte else self.set_root("")
            if dlg.controllo is not None:             # "Controlla ora" / "Controllo completo…"
                self.scan(always_ask=True, completo=dlg.controllo)
            elif nuove:
                self.scan()
            self.win.refresh_grid()                   # larghezza della finestra sulle nuove miniature

    def eventFilter(self, obj, ev):
        # file trascinati da fuori dal programma sull'albero: nella lista di lavoro, non spostati nella libreria;
        # quelli trascinati dentro il programma (cartelle dell'albero, fumetti della griglia) si spostano lì
        if ev.type() in (QEvent.Type.DragEnter, QEvent.Type.DragMove, QEvent.Type.Drop) and ev.mimeData().hasUrls():
            ev.setDropAction(Qt.DropAction.MoveAction if ev.source() else ev.proposedAction())
            ev.accept()
            if ev.type() == QEvent.Type.Drop:
                # normpath: su Windows Qt dà «C:/Fumetti/x.cbz», il resto del programma usa «C:\Fumetti\x.cbz»
                paths = [os.path.normpath(u.toLocalFile()) for u in ev.mimeData().urls() if u.isLocalFile()]
                if ev.source() is None:
                    self.win.import_paths(paths)
                else:
                    QTimer.singleShot(0, lambda d=self.model.filePath(self.tree.indexAt(ev.position().toPoint())):
                                      self.sposta_in(paths, d))   # fuori dal drop: la conferma è una finestra
            return True
        return False

    def sposta_in(self, paths, dest):
        """Fumetti o cartelle trascinati su una cartella dell'albero: spostati lì, con conferma e Cronologia.
        Mai sovrascrivendo; nella cartella in cui sono già, o una cartella dentro sé stessa, restano dove sono."""
        if not dest or not os.path.isdir(dest) or not self.win._free():
            return
        dest = os.path.normpath(dest)
        chiave = lambda p: os.path.normcase(os.path.abspath(p))
        piano = [(p, os.path.join(dest, os.path.basename(p))) for p in paths
                 if chiave(os.path.dirname(p)) != chiave(dest) and not in_libreria(dest, p) and chiave(p) != chiave(dest)]
        if piano and ConfermaRinomina(piano, self, tr("Sposta"), tr("Spostare {n} elementi in «{cartella}»?", n=len(piano),
                                      cartella=os.path.basename(dest)), tr("Sposta")).exec():
            self.win._do_renames(piano, history.new_batch())
            self.win._refresh_undo()
            if self.folder and not os.path.isdir(self.folder):
                self.show_folder(self.root)
            self.refresh()

    def set_root(self, folder):
        self.root = folder
        self.tree.setEnabled(bool(folder))
        if folder:
            self.tree.setRootIndex(self.model.setRootPath(folder))
        self.show_folder(folder)

    def set_thumb_size(self):
        """Dimensione delle miniature scelta nelle Opzioni (la cache è al doppio: nitide anche grandi)."""
        w = opzione("libreria/miniature", THUMB_W)
        h = w * THUMB_H // THUMB_W
        self.list.setIconSize(QSize(w, h))
        self.list.setGridSize(QSize(w + 24, h + 48))
        self._placeholder = QPixmap(w, h)
        self._placeholder.fill(Qt.GlobalColor.darkGray)

    def go_root(self):
        self.tree.setCurrentIndex(QModelIndex())      # niente cartella scelta: show_folder(root)
        if self.folder != self.root:
            self.show_folder(self.root)

    def show_folder(self, folder):
        self.folder = folder = os.path.normpath(folder) if folder else folder   # l'albero dà «C:/…» anche su Windows
        self.lbl_root.setText(tr("Nessuna libreria: scegli la cartella in Opzioni, o trascina qui i file da sistemare"))
        self.lbl_root.setVisible(not folder)
        self.b_apri.setVisible(bool(folder))
        self.b_apri.setToolTip(tr("Apre nel gestore file:\n{cartella}", cartella=folder))
        self.refresh(force=True)

    def refresh(self, force=False):
        """Rilegge la cartella; ricostruisce la griglia solo se i fumetti sono cambiati o con `force`.
        Senza `force` (dopo un lavoro, una rinomina, il cestino) ricontrolla la libreria: solo i file cambiati."""
        nome_filtro, stati = FILTRI[self.filtro.currentIndex()]
        solo_cbr, possibili = nome_filtro == "Solo CBR", nome_filtro == "Possibili doppioni"
        parole = self.cerca.text().lower().split()
        trovato = lambda p: all(w in os.path.basename(p).lower() for w in parole)
        gruppi = {}                                   # doppioni: ogni fumetto accanto a quello che si tiene
        if stati:
            senza_info = nome_filtro.startswith("Senza info")
            paths = sorted((p for p, s in self.results.items()
                            if s in stati and in_libreria(p, self.root) and os.path.exists(p)
                            and not (senza_info and workers._ANALYSIS_CACHE.get(p, (0,) * 6)[4])),
                           key=get_natural_sort_key)
            if stati == {4}:
                for p in paths:
                    gruppi.setdefault(self.dupe_of.get(p, p), []).append(p)
                gruppi = {k: ([k] if k not in v and os.path.exists(k) else []) + v
                          for k, v in sorted(gruppi.items(), key=lambda kv: get_natural_sort_key(kv[0]))
                          if not parole or any(trovato(p) for p in [k] + v)}   # tutto il gruppo se uno combacia
                # un doppione può essere anche quello da tenere di un altro: una volta sola, se no si cestina due volte
                paths = list(dict.fromkeys(p for v in gruppi.values() for p in v))
        elif possibili:
            vivi = ([p for p in g if os.path.exists(p) and in_libreria(p, self.root)] for g in self.simili)
            gruppi = {g[0]: g for g in vivi if len(g) > 1 and (not parole or any(trovato(p) for p in g))}
            paths = [p for g in gruppi.values() for p in g]
        elif solo_cbr:
            paths = [p for p in list_comics(self.folder, True) if p.lower().endswith(CBR)] if self.folder else []
        elif parole and self.folder == self.root and self.root:   # dalla radice: tutta la libreria
            noti = [p for p in self.results if in_libreria(p, self.root)]
            paths = sorted(noti or list_comics(self.root, True), key=get_natural_sort_key)
        else:
            paths = list_comics(self.folder, self.chk_sub.isChecked()) if self.folder else []
        if parole and not gruppi:
            paths = [p for p in paths if trovato(p)]
        if not force and self.results:
            QTimer.singleShot(0, self.scan)           # dopo un lavoro: stati aggiornati (rilegge solo i cambiati)
        if paths == self.paths and not force:
            return
        self.paths = paths
        self._queue.clear()
        self._senza_icona = deque(paths[ICONE_SUBITO:])
        grigia = icona_fissa(self._placeholder)
        self.list.clear()
        self._elementi = {}                            # percorso → elemento, per le miniature
        simile_a = {p: g for g in gruppi.values() for p in g}
        sfondo = {p: n % 2 for n, v in enumerate(gruppi.values()) for p in v}   # gruppi a colori alterni
        for n, p in enumerate(paths):
            item = QListWidgetItem(os.path.basename(p))
            if sfondo.get(p):
                item.setBackground(QBrush(QColor(tinta("#263238"))))
            item.setData(Qt.ItemDataRole.UserRole, p)
            testo, colore = STATI.get(self.results.get(p), ("", None))
            testo = tr(testo) if testo else ""
            if p in self.dupe_of:
                testo += tr(" di «{nome}»", nome=os.path.basename(self.dupe_of[p]))
            elif possibili:
                testo = tr("somiglia a «{nome}»", nome=os.path.basename(next(q for q in simile_a[p] if q != p)))
            if self._ha_info(p) is False:
                testo += ("\n" if testo else "") + tr("senza info (ComicInfo)")
            item.setToolTip(p + (f"\n{testo}" if testo else ""))
            if colore:
                item.setForeground(QBrush(QColor(colore)))
            item.setIcon(self._icona(p) if n < ICONE_SUBITO else grigia)
            self.list.addItem(item)
            self._elementi[p] = item
        # niente da mostrare (non per un filtro o una ricerca): il disegno e due righe su cosa fare
        self.griglia.setCurrentWidget(self.vuota if not (paths or stati or parole or solo_cbr or possibili) else self.list)
        self._next_thumbs()
        self._timer_icone.start(0)
        self._conta_pagine([p for p in paths if workers.pagine_note(p) is None])

    def _altre_icone(self):
        """Le copertine dopo le prime ICONE_SUBITO, per 20 ms alla volta."""
        fine = time.monotonic() + 0.02
        while self._senza_icona and time.monotonic() < fine:
            p = self._senza_icona.popleft()
            self._elementi[p].setIcon(self._icona(p))
        self._next_thumbs()
        if not self._senza_icona:
            self._timer_icone.stop()

    def _cached_thumb(self, p):
        try:
            cached = thumb_path(p)
        except OSError:
            return None
        if os.path.exists(cached):
            pix = QPixmap(cached)
            if not pix.isNull():
                try:                                  # ancora in uso: pulisci_miniature la lascia
                    if time.time() - os.path.getmtime(cached) > 30 * GIORNO:
                        os.utime(cached)
                except OSError:
                    pass
                return pix
        self._queue.append(p)
        return None

    # --- miniature (poche alla volta, come nella lista di lavoro) ---

    def _next_thumbs(self):
        while self._queue and len(self._running) < THUMBS_AT_ONCE:
            p = self._queue.popleft()
            w = ThumbWorker(p)
            w.done.connect(self._thumb_done)
            w.finished.connect(lambda w=w: (self._running.discard(w), workers.tieni_fino_alla_fine(w),
                                            self._next_thumbs()))
            self._running.add(w)
            w.start()

    def _icona(self, p, pix=None):
        return icona_fissa(pix or self._cached_thumb(p) or self._placeholder, self._ha_info(p),
                           workers.pagine_note(p) or 0)

    def _conta_pagine(self, paths):
        """Le pagine dei fumetti mostrati che non sono ancora state contate, in un thread; poi si salvano."""
        if self._contatore:
            self._contatore.requestInterruption()
            workers.tieni_fino_alla_fine(self._contatore)
            self._contatore = None
        if not paths:
            return
        c = self._contatore = workers.ContaPagine(paths)
        c.contate.connect(self._pagine_contate)
        c.finished.connect(lambda c=c: (workers.salva_pagine(), workers.tieni_fino_alla_fine(c)))
        c.start()

    def _pagine_contate(self, p, n):
        workers.ricorda_pagine(p, n)
        item = self._elementi.get(p)
        if item is not None:
            item.setIcon(self._icona(p))

    def _ha_info(self, p):
        """True/False dall'ultimo controllo; None se non ancora controllato (niente bollino, niente avviso)."""
        if p not in self.results or self.results[p] == 5:
            return None
        return bool(workers._ANALYSIS_CACHE.get(p, (0,) * 6)[4])

    def _thumb_done(self, p, data):
        pix = save_thumb(p, data)
        if pix is None:
            return
        item = self._elementi.get(p)
        if item is not None:
            item.setIcon(self._icona(p, pix))

    # --- controllo della libreria ---

    def scan(self, always_ask=False, completo=False):
        roots = librerie()
        if not roots or self.scanner:
            return
        workers.load_index()
        if completo and QMessageBox.question(
                self, tr("Controllo completo"),
                tr("Il controllo completo legge ogni pagina di ogni fumetto, per trovare anche quelle "
                   "rovinate.<br><br><b>Con migliaia di fumetti può durare molte ore.</b> Intanto puoi usare "
                   "il programma, e fermarlo quando vuoi con «Ferma»: la volta dopo riprende da dove "
                   "era arrivato.<br><br>Avvio il controllo completo?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        self.scanned_roots = roots
        self.scanner = LibraryScanWorker(roots, completo)
        self.scanner.progress.connect(lambda v, t: self.lbl_scan.setText(tr("Controllo: {v}/{t}", v=v, t=t)))
        self.scanner.finished.connect(lambda res, fresh: self._scanned(res, fresh, always_ask))
        self.scanner.cancelled.connect(self._scan_ended)
        self.b_stop.show()
        self.lbl_scan.setText(tr("Controllo completo…") if completo else tr("Controllo…"))
        self.scanner.start()

    def _cambia_filtro(self):
        if not self.scanner:
            self.lbl_scan.setText("")                 # via «Nessun possibile doppione»
        self.refresh(force=True)
        self.cerca_simili()

    def cerca_simili(self):
        """Filtro «Possibili doppioni»: li cerca nella libreria aperta. Se c'è già un controllo, parte quando finisce."""
        if FILTRI[self.filtro.currentIndex()][0] != "Possibili doppioni" or not self.root or self.scanner:
            return
        paths = list_comics(self.root, True)
        doppioni.carica()
        nuovi = sum(p not in doppioni.IMPRONTE for p in paths)
        if nuovi > CHIEDI_SIMILI and QMessageBox.question(
                self, tr("Possibili doppioni"),
                tr("Cerco in questa libreria lo stesso fumetto salvato in file diversi, per esempio uno in JPG e uno in "
                   "WebP, confrontando alcune pagine di ognuno.<br><br><b>Devo leggere {n} fumetti: con qualche migliaio ci "
                   "vuole anche mezz'ora o più.</b> Intanto puoi usare il programma, e fermarlo con «Ferma»: la volta "
                   "dopo riprende, e poi legge solo quelli nuovi.<br><br>Comincio?", n=nuovi)
                ) != QMessageBox.StandardButton.Yes:
            self.filtro.setCurrentIndex(0)
            return
        w = self.scanner = SimiliWorker(paths, dict(self.dupe_of))
        w.progress.connect(lambda v, t: self.lbl_scan.setText(tr("Possibili doppioni: {v}/{t}", v=v, t=t)))
        w.finished.connect(lambda gruppi, root=self.root: self._simili_trovati(gruppi, root))
        w.cancelled.connect(self._scan_ended)
        self.b_stop.show()
        self.lbl_scan.setText(tr("Cerco i possibili doppioni…"))
        w.start()

    def _simili_trovati(self, gruppi, root):
        self._scan_ended()
        if root != self.root:                         # intanto si è aperta un'altra libreria: tocca a lei
            self.cerca_simili()
            return
        self.simili = gruppi
        if FILTRI[self.filtro.currentIndex()][0] == "Possibili doppioni":
            self.refresh(force=True)
            if not gruppi:
                self.lbl_scan.setText(tr("Nessun possibile doppione"))

    def _stop_scan(self):
        self.lbl_scan.setText(tr("Fermo il controllo…"))
        self.scanner.abort()

    def _scan_ended(self):
        if self.scanner:
            workers.tieni_fino_alla_fine(self.scanner)   # sta ancora uscendo da run(): non va eliminato
        self.scanner = None
        self.lbl_scan.setText("")
        self.b_stop.hide()

    def _scanned(self, results, fresh, always_ask):
        self.dupe_of = self.scanner.dupe_of
        self._scan_ended()
        self.results = results
        self.refresh(force=True)
        self.cerca_simili()                           # con quel filtro aperto: aggiornati anche loro
        if always_ask or any(results.get(p) in (0, 1, 4, 5) for p in fresh):   # solo problemi nuovi
            self.report()

    def report(self):
        """Riepilogo del controllo e cosa fare."""
        dupes = [p for p, s in self.results.items() if s == 4]
        broken = [p for p, s in self.results.items() if s == 5]
        convert = [p for p, s in self.results.items() if s in (0, 1)]
        if not (dupes or broken or convert):
            QMessageBox.information(self, tr("Libreria"), tr("Tutti i {n} fumetti sono in ordine.", n=len(self.results)))
            return
        righe = []
        for root in self.scanned_roots or [self.root]:
            n = [sum(1 for p in gruppo if in_libreria(p, root)) for gruppo in (dupes, broken, convert)]
            if any(n):
                righe.append(tr("<b>{nome}</b>: {doppioni} doppioni, {danneggiati} danneggiati, {webp} da convertire in WebP",
                                nome=info_libreria(root)['nome'], doppioni=n[0], danneggiati=n[1], webp=n[2]))
        box = QMessageBox(self)
        box.setWindowTitle(tr("Libreria"))
        box.setText(tr("<b>Controllo delle librerie: {n} fumetti</b>", n=len(self.results)) + "<br><br>" + "<br>".join(righe))
        b_show = box.addButton(tr("Mostra"), QMessageBox.ButtonRole.AcceptRole)
        b_conv = box.addButton(tr("Converti in WebP ({n})", n=len(convert)), QMessageBox.ButtonRole.ActionRole) if convert else None
        b_dup = box.addButton(tr("Cestina doppioni ({n})", n=len(dupes)), QMessageBox.ButtonRole.ActionRole) if dupes else None
        box.addButton(tr("Più tardi"), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        if clicked is b_show:
            self.win.show_view(self)
            problemi = dupes + broken + convert
            if not any(in_libreria(p, self.root) for p in problemi):   # apre la libreria con i problemi
                self.scelta.setCurrentIndex(max(0, self.scelta.findData(
                    next(r for r in librerie() if any(in_libreria(p, r) for p in problemi)))))
            self.filtro.setCurrentIndex(next(i for i, (_t, st) in enumerate(FILTRI)
                                             if st and any(self.results[p] in st for p in problemi
                                                           if in_libreria(p, self.root))))
        elif clicked is b_conv and self.win._free():
            self.win.process_paths(convert, True)
        elif clicked is b_dup:
            self.cestina_doppioni(dupes)

    def stop(self):
        """Alla chiusura: niente miniature nuove, controllo fermato, attesa dei thread."""
        if self.scanner:
            self.scanner.abort()
            self.scanner.wait(15000)
        self._queue.clear()
        self._senza_icona.clear()
        for w in list(self._running):
            w.wait(2000)
        if self._contatore:
            self._contatore.requestInterruption()
            self._contatore.wait(5000)

    # --- azioni (quelle della finestra principale) ---

    def selected(self):
        return [i.data(Qt.ItemDataRole.UserRole) for i in self.list.selectedItems()]

    def open_pages(self):
        sel = self.selected()
        if sel:
            self.win.open_editor(sel[0])

    def rename(self):
        sel = self.selected()
        if sel:
            self.win.rename_cards(sel)

    def _selezione_cambiata(self):
        n = len(self.list.selectedItems())
        self.pulsanti["AZIONI"].setText(tr("AZIONI ({n})", n=n) if n else tr("AZIONI"))   # la freccia la mette Qt (menu)
        self.pulsanti["SELEZIONA TUTTO"].setText(tr("DESELEZIONA TUTTO") if n else tr("SELEZIONA TUTTO"))

    def toggle_all(self):
        self.list.clearSelection() if self.list.selectedItems() else self.list.selectAll()

    def _riempi_azioni(self, menu):
        """Voci di AZIONI ▾: sui selezionati, o su tutti i fumetti mostrati."""
        sel = self.selected()
        paths = sel or list(self.paths)
        # senza selezione i fumetti messi in JPG apposta non tornano in WebP
        extra = None if sel else lambda _p: {'tieni_jpg': True}
        menu.addAction(f"{tr('Ripara/Converti CBZ')} ({len(paths)})",
                       lambda: self.win._free() and self.win.process_paths(paths, False)).setEnabled(bool(paths))
        menu.addAction(f"{tr('Converti WebP')} ({len(paths)})",
                       lambda: self.win._free() and self.win.process_paths(paths, True, extra)).setEnabled(bool(paths))
        menu.addAction(tr("Converti in JPG ({n})", n=len(paths)),
                       lambda: self.win.converti_jpg(paths)).setEnabled(bool(paths))
        menu.addAction(tr("Converti in scala di grigi ({n})", n=len(paths)),
                       lambda: self.win.converti_grigi(paths)).setEnabled(bool(paths))
        self.voci_librerie(menu, tr("Sistema tutti in libreria ({n})", n=len(paths)), paths)   # = Ordina in cartelle
        cbz = [p for p in paths if p.lower().endswith(".cbz") and self.results.get(p) != 5]   # 5: danneggiato
        menu.addAction(tr("Esporta EPUB ({n})", n=len(cbz)), lambda: self.win.esporta_epub(cbz)).setEnabled(bool(cbz))
        doppi = [p for p in paths if self.results.get(p) == 4]
        if doppi:
            menu.addSeparator()
            menu.addAction(tr("Cestina doppioni ({n})", n=len(doppi)), lambda: self.cestina_doppioni(doppi))
        copie = self._copie(sel)
        if copie:
            menu.addAction(tr("Non sono doppioni / tieni tutte le copie"), lambda: self.tieni_copie(copie))
        if any(doppioni.e_tenuta(p) for p in sel):
            menu.addAction(tr("Segnala di nuovo i doppioni"), lambda: self.segnala_di_nuovo(sel))

    def _copie(self, sel):
        """I gruppi di doppioni, certi o possibili, dei selezionati."""
        certi = {}
        for p in self.dupe_of:
            capo, visti = p, set()
            while capo in self.dupe_of and capo not in visti:   # un doppione può esserlo di un altro
                visti.add(capo)
                capo = self.dupe_of[capo]
            certi.setdefault(capo, [capo]).append(p)
        return [g for g in [*certi.values(), *self.simili] if set(sel) & set(g)]

    def tieni_copie(self, gruppi):
        """«Non sono doppioni / tieni tutte le copie»: non sono più segnate, e «Cestina doppioni» non le tocca. Una copia nuova sì."""
        for g in gruppi:
            doppioni.tieni(g)
            log.info(f"Copie da tenere: {g}")
            for p in g:
                if self.dupe_of.pop(p, None):
                    self.results[p] = workers._ANALYSIS_CACHE.get(p, (0, 0, 0, 3))[3]
        self.simili = [g for g in self.simili if g not in gruppi]
        self.refresh(force=True)

    def segnala_di_nuovo(self, paths):
        doppioni.segnala_di_nuovo(paths)
        self.scan()                                   # li ritrova; coi possibili doppioni aperti, anche quelli

    def cestina_doppioni(self, doppi):
        self.win.cestina_doppioni(doppi, self.dupe_of)

    def voci_librerie(self, menu, testo, paths):
        """«Ordina in cartelle»: con una libreria sola una voce; con più librerie un sottomenu, prima quella
        aperta, poi le altre (i fumetti vanno nelle cartelle dello schema di quella scelta)."""
        if not self._altre_librerie():
            menu.addAction(testo, lambda: self.reorder(paths)).setEnabled(bool(paths and self.root))
            return
        sotto = menu.addMenu(testo)
        sotto.setEnabled(bool(paths))
        self._riempi_librerie(sotto, paths)

    def _altre_librerie(self):
        return [r for r in librerie() if self.root and os.path.normcase(r) != os.path.normcase(self.root)]

    def _riempi_librerie(self, menu, paths):
        menu.addAction(tr("{nome} (libreria aperta)", nome=info_libreria(self.root)["nome"]), lambda: self.reorder(paths))
        menu.addSeparator()
        for r in self._altre_librerie():
            menu.addAction(info_libreria(r)["nome"], lambda r=r: self.reorder(paths, r))

    def ordina_da_pulsante(self, pulsante, paths):
        """Pulsanti ORDINA IN CARTELLE / SPOSTA IN LIBRERIA: con una libreria sola si ordina subito,
        con più librerie si sceglie dove, dal menu sotto il pulsante."""
        if not paths or not self._altre_librerie():
            self.reorder(paths)
            return
        menu = QMenu(pulsante)
        self._riempi_librerie(menu, paths)
        menu.exec(pulsante.mapToGlobal(pulsante.rect().bottomLeft()))

    def reorder(self, sel=None, root=None):
        """Sposta i fumetti (i selezionati della Libreria, o quelli della lista di lavoro) nelle cartelle
        dello schema dentro la libreria (quella aperta, o `root`), con conferma; si annulla dalla Cronologia."""
        sel = sel or self.selected()
        root = root or self.root
        if not sel or not root or not self.win._free():
            return
        if not os.path.isdir(root):                   # disco della libreria non collegato
            QMessageBox.warning(self, tr("Libreria"), tr("La cartella della libreria non c'è: {cartella}", cartella=root))
            return
        piano, senza_info = piano_spostamenti(root, info_libreria(root)["schema"], sel, info_libreria(root)["unici"])
        if piano and ConfermaRinomina(piano, self, tr("Riordina dalle info"), tr("Spostare {n} fumetti?", n=len(piano)),
                                      tr("Sposta")).exec():
            self.win._do_renames(piano, history.new_batch())
            self.win._refresh_undo()
        self._avvisa_senza_info(senza_info, "" if piano else tr("Niente da spostare: sono già nelle cartelle giuste."), info_libreria(root)["schema"])

    def auto_move(self, paths):
        """A fine lavoro: i CBZ sistemati fuori dalle librerie finiscono in quella aperta, nelle cartelle
        del suo schema. Restituisce {vecchio: nuovo} di quelli spostati (per il rapporto)."""
        if not (self.root and opzione("libreria/auto", False)):
            return {}
        fuori = [p for p in paths if os.path.exists(p)
                 and not any(in_libreria(p, r) for r in librerie() + [self.root])]
        piano, senza_info = piano_spostamenti(self.root, self.schema(), fuori, info_libreria(self.root)["unici"])
        if piano:
            log.info(f"Libreria: {len(piano)} fumetti spostati nella libreria")
            self.win._do_renames(piano, history.new_batch())
            self.win._refresh_undo()
        self._avvisa_senza_info(senza_info)
        return {vecchio: nuovo for vecchio, nuovo in piano if os.path.exists(nuovo)}

    def _avvisa_senza_info(self, senza_info, altrimenti="", schema=None):
        if senza_info:
            nomi = "\n".join(os.path.basename(p) for p in senza_info[:8])
            QMessageBox.information(self, tr("Libreria"), tr("{n} fumetti non hanno le info dello schema "
                                                             "«{schema}» e restano dove sono:\n{nomi}",
                                                             n=len(senza_info), schema=schema or self.schema(), nomi=nomi))
        elif altrimenti:
            QMessageBox.information(self, tr("Libreria"), altrimenti)

    def trash(self):
        sel = self.selected()
        if sel and self.win._free() and QMessageBox.question(
                self, tr("Cestina"), tr("Spostare {n} file nel cestino?", n=len(sel))) == QMessageBox.StandardButton.Yes:
            self.win.trash_files(sel)

    def list_menu(self):
        """Le azioni possibili sulla selezione (tasto destro sulla griglia)."""
        sel = self.selected()
        menu = QMenu(self)
        if sel:
            if len(sel) == 1:
                menu.addAction(tr("Pagine"), self.open_pages)
            menu.addAction(tr("Info e rinomina"), self.rename)
            self._riempi_azioni(menu)
            menu.addSeparator()
            if len(sel) > 1:
                menu.addAction(tr("Unisci"), lambda: self.win.merge_paths(sel))
            self.voci_librerie(menu, tr("Ordina in cartelle"), sel)
            menu.addSeparator()
            menu.addAction(tr("Cestina"), self.trash)
            menu.addAction(tr("Apri la cartella del fumetto"), lambda: apri_cartella(os.path.dirname(sel[0])))
        if self.win.cards:
            menu.addAction(tr("Torna alla lista di lavoro"), lambda: self.win.show_view(self.win.work_tab))
        return menu

    def _list_menu(self, pos):
        menu = self.list_menu()
        if not menu.isEmpty():
            menu.exec(self.list.viewport().mapToGlobal(pos))

    def _tree_menu(self, pos):
        index = self.tree.indexAt(pos)
        folder = self.model.filePath(index) if index.isValid() else self.root
        if not folder:
            return
        menu = QMenu(self)
        menu.addAction(tr("Apri nel gestore file"), lambda: apri_cartella(folder))
        menu.addAction(tr("Nuova cartella…"), lambda: self._new_folder(folder))
        if index.isValid():
            menu.addAction(tr("Rinomina (F2)"), lambda: self.tree.edit(index))
            menu.addAction(tr("Sposta nel cestino"), lambda: self._trash_folder(folder))
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def _new_folder(self, parent):
        name, ok = QInputDialog.getText(self, tr("Nuova cartella"), tr("Nome:"))
        if ok and name.strip():
            if not self.model.mkdir(self.model.index(parent), name.strip()).isValid():
                QMessageBox.warning(self, tr("Nuova cartella"), tr("Cartella non creata (esiste già o nome non valido)."))

    def _trash_folder(self, folder):
        if QMessageBox.question(self, tr("Sposta nel cestino"),
                                tr("Spostare nel cestino la cartella «{nome}» con tutto il suo contenuto?",
                                   nome=os.path.basename(folder))) != QMessageBox.StandardButton.Yes:
            return
        if not (_trash_file_cross_platform(folder) or in_trash(folder)):
            QMessageBox.warning(self, tr("Cestino"), tr("La cartella non è stata spostata: il disco non ha un cestino "
                                                       "o non è accessibile. Non è stato cancellato niente."))
        elif self.folder and in_libreria(os.path.join(self.folder, "x"), folder):   # lei o una cartella dentro
            self.show_folder(self.root)
