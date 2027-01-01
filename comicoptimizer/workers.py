"""Thread di lavoro (importazione, analisi, elaborazione, miniature...)."""

import hashlib
import json
import multiprocessing
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed

from PIL import Image
from PyQt6.QtCore import QMutex, QMutexLocker, QThread, QWaitCondition, pyqtSignal

from .archives import (
    archive_problem,
    check_integrity,
    check_quick,
    detect_real_format,
    extract_archive,
    formato_effettivo,
    get_archive_file_list,
    get_archive_signature,
    has_comicinfo,
)
from .cbz import CBZ_MARK, build_comicinfo, file_status, gia_convertito, read_comicinfo, scelto_jpg, verify_cbz
from .epub import epub_meta, epub_problem
from .comicinfo import estensione_immagine
from .config import opzione
from .images import _prepare_page, per_qt, quanti_processi, webp_quality
from . import doppioni, history
from .logsetup import log
from .pdf import fitz
from .utils import (
    _ARCHIVE_EXTS,
    Aborted,
    _trash_file_cross_platform,
    cammina,
    cbz_target,
    find_comicinfo,
    folder_comicinfo,
    folder_subdirs,
    in_trash,
    fmt_size,
    allow_tools,
    get_natural_sort_key,
    is_image_folder,
    kill_tools,
    is_page_file,
    list_folder_pages,
    list_page_files,
    make_temp_dir,
    path_size,
    riprova,
    run_tool,
    scrivibile,
    tools_stopped,
)
from .lingua import tr


def _task_tmps(task):
    """Cartelle temporanee di un task (più di una se è un'unione di fumetti)."""
    return [t for t in [task.get('tmp')] + task.get('extra_tmps', []) if t]


_IN_CHIUSURA = []   # thread che hanno dato l'ultimo segnale ma non sono ancora usciti da run()


def tieni_fino_alla_fine(t):
    """Tiene in vita un QThread finché non è davvero finito: se Python lo eliminasse mentre esce da run(),
    Qt chiuderebbe il programma ("QThread: Destroyed while thread is still running", visto nel log)."""
    _IN_CHIUSURA[:] = [x for x in _IN_CHIUSURA if not x.isFinished()] + [t]


class _Stoppable(QThread):
    """Lavoro che si può fermare con Stop: abort() alza il flag e ferma i 7z/unrar del thread;
    il lavoro esce al primo controllo, pulisce i suoi file temporanei e manda "cancelled"."""
    cancelled = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.aborted = False
        self._tid = None
        self._tids = set()                            # anche i thread di aiuto (importazione in parallelo)

    def abort(self):
        self.aborted = True
        for tid in {self._tid, *self._tids} - {None}:
            kill_tools(tid)

    def _stop_point(self):
        if self.aborted:
            raise Aborted()

    def _helper_started(self):
        """In un thread di aiuto (pool): lo Stop deve poterne fermare i 7z/unrar. False se già fermato."""
        tid = threading.get_ident()
        self._tids.add(tid)
        allow_tools(tid)
        if self.aborted:
            kill_tools(tid)
            return False
        return True

    def _started(self):
        self._tid = threading.get_ident()
        allow_tools(self._tid)                        # il thread può essere di un lavoro fermato prima
        if self.aborted:                              # Stop arrivato prima che il thread partisse
            kill_tools(self._tid)

    def run(self):
        """Il lavoro sta in _lavora(). Un errore imprevisto lo chiude come uno Stop: senza un ultimo segnale
        la finestra resterebbe "in corso" fino al riavvio."""
        self._started()
        try:
            self._lavora()
        except Exception as e:
            log.error(f"{type(self).__name__}: errore imprevisto: {e}", exc_info=True)
            self.cancelled.emit()


class ImportWorker(_Stoppable):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(list, list)   # [(percorso, pagine)], [(percorso, motivo)] dei saltati

    def __init__(self, raw_paths, libreria=""):
        super().__init__()
        self.raw_paths = raw_paths
        self.libreria = libreria                      # quella aperta: ci si cercano i possibili doppioni
        self.simili = []                              # [(file nuovo, fumetto della libreria che gli somiglia)]

    def _lavora(self):
        valid, skipped = [], []
        all_to_check = []
        for p in self.raw_paths:
            p = os.path.normpath(p)
            if os.path.isdir(p) and is_image_folder(p):
                all_to_check.append(p)   # cartella di sole immagini: un unico fumetto
            elif os.path.isdir(p):
                all_to_check += [f for f in cammina(p) if f.lower().endswith(_ARCHIVE_EXTS)]
            elif p.lower().endswith(_ARCHIVE_EXTS):
                all_to_check.append(p)
        total = len(all_to_check)
        done = 0

        def take(p, result):
            nonlocal done
            problem, flist = result
            if problem:
                log.warning(f"Importazione: '{p}' saltato: {problem}")
                skipped.append((p, problem))
            else:
                valid.append((p, len(flist)))
            done += 1
            self.progress.emit(done, total)

        # più file insieme (sono quasi tutti 7z/unrar esterni); i PDF in fila: PyMuPDF non regge i thread
        pdfs = [p for p in all_to_check if p.lower().endswith('.pdf')]
        others = [p for p in all_to_check if not p.lower().endswith('.pdf')]
        with ThreadPoolExecutor(self.THREADS) as pool:
            futures = {pool.submit(self._safe_check, p, True): p for p in others}
            for p in pdfs:
                if self.aborted:
                    break
                take(p, self._safe_check(p))
            for f in as_completed(futures):
                if self.aborted:
                    break
                take(futures[f], f.result())
            if self.aborted:
                for f in futures:
                    f.cancel()
        if self.aborted:
            self.cancelled.emit()
            return
        valid.sort(key=lambda x: get_natural_sort_key(x[0]))
        self._cerca_simili([p for p, _n in valid])
        if self.aborted:
            self.cancelled.emit()
            return
        self.finished.emit(valid, skipped)

    def _cerca_simili(self, paths):
        """I file nuovi che somigliano a un fumetto della libreria aperta, se lì i possibili doppioni sono già
        stati cercati."""
        dentro = lambda p: os.path.normcase(p).startswith(os.path.join(os.path.normcase(self.libreria), ""))
        doppioni.carica()
        noti = [p for p in list(doppioni.IMPRONTE) if self.libreria and dentro(p) and os.path.exists(p)]
        fuori = [p for p in paths if not dentro(p)] if noti else []
        with ThreadPoolExecutor(self.THREADS) as pool:
            for n, _ in enumerate(pool.map(lambda p: self._helper_started() and not doppioni.nota(p)
                                           and doppioni.prendi(p), fuori), 1):
                self.progress.emit(n, len(fuori))
        self.simili = doppioni.coppie_simili(noti, fuori, self._helper_started) if fuori and not self.aborted else []

    THREADS = 8

    def _safe_check(self, p, helper=False):
        if helper and not self._helper_started():
            return "fermato", []
        try:
            return self._check(p)
        except Exception as e:                        # un file strano non blocca l'importazione
            return tr("illeggibile ({e})", e=e), []

    @staticmethod
    def _check(p):
        """(motivo per saltarlo o None, pagine)."""
        if p.lower().endswith('.epub'):
            problem = epub_problem(p)
            return problem, ([] if problem else get_archive_file_list(p))
        flist = get_archive_file_list(p)
        if os.path.isdir(p):
            return (None if flist else tr("nessuna immagine")), flist
        # 7z con le sole pagine cifrate: l'elenco si legge, le pagine no
        if not flist or detect_real_format(p) == '7z':
            problem = archive_problem(p)
            if problem or not flist:
                return problem or tr("illeggibile o senza immagini"), flist
        return None, flist

# Risultati dei controlli per file: (dimensione, data), integro, impronta, stato, ha il ComicInfo, controllo
# completo (ogni pagina letta) o rapido. Valgono finché
# il file non cambia: dopo un lavoro, o al controllo della libreria, si rilegge solo ciò che è cambiato.
# Si salvano su disco (libreria.json, accanto alla cronologia delle rinomine).
_ANALYSIS_CACHE = {}


def _index_path():
    return os.path.join(os.path.dirname(os.path.abspath(history.HISTORY_PATH)), "libreria.json")


def load_index():
    """Rilegge i controlli salvati (una volta, all'avvio della libreria)."""
    try:
        with open(_index_path(), encoding="utf-8") as f:
            data = json.load(f)
        for p, (size, mtime, ok, sig, status, *resto) in data.items():
            info, completo = resto or (None, True)   # righe della 3.9.0: controllo completo, info da leggere
            _ANALYSIS_CACHE.setdefault(os.path.normpath(p), ((size, mtime), ok, sig, status, info, completo))
    except (OSError, ValueError, TypeError) as e:
        if not isinstance(e, FileNotFoundError):
            log.warning(f"Indice della libreria non letto: {e}")


def save_index():
    """Scrittura sicura (.tmp poi sostituzione); i file che non esistono più si tolgono, ma non quelli
    di una cartella che manca del tutto (disco della libreria staccato: tornerà)."""
    data = {p: [k[0], k[1], *rest]
            for p, (k, *rest) in list(_ANALYSIS_CACHE.items())
            if os.path.exists(p) or not os.path.isdir(os.path.dirname(p))}
    tmp = _index_path() + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, _index_path())
    except OSError as e:
        log.warning(f"Indice della libreria non salvato: {e}")


PAGINE = {}    # percorso → [dimensione, data, pagine]: le pagine scritte sulle copertine della Libreria
_pagine_lette = []


def _pagine_path():
    return os.path.join(os.path.dirname(_index_path()), "pagine.json")


def pagine_note(p):
    """Le pagine di un fumetto già contate; None se mai contate o se il file è cambiato."""
    if not _pagine_lette:
        _pagine_lette.append(True)
        try:
            with open(_pagine_path(), encoding="utf-8") as f:
                PAGINE.update({os.path.normpath(p): v for p, v in json.load(f).items()})
        except (OSError, ValueError, AttributeError) as e:
            if not isinstance(e, FileNotFoundError):
                log.warning(f"Pagine della libreria non lette: {e}")
    try:
        st = os.stat(p)
    except OSError:
        return None
    v = PAGINE.get(p)
    return v[2] if isinstance(v, list) and len(v) == 3 and v[:2] == [st.st_size, st.st_mtime_ns] else None


def ricorda_pagine(p, n):
    try:
        st = os.stat(p)
    except OSError:
        return
    PAGINE[p] = [st.st_size, st.st_mtime_ns, n]


def salva_pagine():
    """Come save_index: .tmp poi sostituzione; via i file spariti, non quelli di un disco staccato."""
    data = {p: v for p, v in list(PAGINE.items()) if os.path.exists(p) or not os.path.isdir(os.path.dirname(p))}
    tmp = _pagine_path() + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, _pagine_path())
    except OSError as e:
        log.warning(f"Pagine della libreria non salvate: {e}")


class ContaPagine(QThread):
    """Conta le pagine dei fumetti mostrati nella Libreria (solo l'elenco dell'archivio, una volta per file)."""
    contate = pyqtSignal(str, int)

    def __init__(self, paths):
        super().__init__()
        self.paths = paths

    def run(self):
        for p in self.paths:
            if self.isInterruptionRequested():
                return
            try:
                n = len(get_archive_file_list(p))
            except Exception as e:                    # un archivio rotto: niente numero, si va avanti
                log.debug(f"Pagine non contate '{p}': {e}")
                continue
            if n:
                self.contate.emit(p, n)


def _short_sig(p):
    """Impronta corta (si confronta solo per uguaglianza): l'elenco delle dimensioni peserebbe troppo."""
    sig = get_archive_signature(p)
    return hashlib.sha1(repr(sig).encode()).hexdigest() if sig else None


def remember(p, ok=True):
    """Mette in cache un file appena verificato (es. il CBZ appena creato)."""
    st = os.stat(p)
    _ANALYSIS_CACHE[p] = ((st.st_size, st.st_mtime_ns), ok, _short_sig(p) if ok else None,
                          file_status(p) if ok else None, has_comicinfo(p), True)


def _integrity_and_signature(p, completo=True):
    """(integro, impronta, stato); dalla cache se il file non è cambiato (e, per un controllo completo,
    se non era stato solo rapido). `completo=False`: senza leggere le pagine (vedi check_quick)."""
    if os.path.isdir(p):
        ok = check_integrity(p)
        return ok, None, file_status(p) if ok else None   # cartella: nessun costo, niente memoria
    try:
        st = os.stat(p)
        key = (st.st_size, st.st_mtime_ns)
    except OSError:
        return False, None, None
    hit = _ANALYSIS_CACHE.get(p)
    if hit and hit[0] == key and (hit[5] or not completo):
        if hit[4] is None:                            # indice della 3.9.0: manca solo il ComicInfo
            _ANALYSIS_CACHE[p] = (*hit[:4], has_comicinfo(p), hit[5])
        return hit[1:4]
    ok = (check_integrity if completo else check_quick)(p)
    if tools_stopped():                               # «Ferma» ha interrotto 7z/unrar: l'esito non vale
        raise Aborted()
    sig = _short_sig(p) if ok else None
    status = file_status(p) if ok else None
    _ANALYSIS_CACHE[p] = (key, ok, sig, status, has_comicinfo(p) if ok else False, completo)
    return ok, sig, status


def classify(paths, checked, log_dupes=True):
    """({percorso: stato}, numero di doppioni, {doppione: file che si tiene}), dai controlli (integro,
    impronta, stato) di ogni file. 5 = danneggiato, 4 = doppione (stesso nome o stesse pagine),
    altrimenti lo stato del file."""
    doppioni.carica()
    results, groups, by_sig = {}, {}, {}   # stesso nome (fumetto.cbr + fumetto.cbz) / stesso contenuto
    nomi = {cbz_target(p): p for p in paths if not os.path.isdir(p)}

    def stesso_nome(p):
        # «Nome_1.cbz» è la copia che rinomina/spostamento crea se «Nome» c'è già: stesso fumetto
        # shortcut: «Serie.cbz» + «Serie_2.cbz» voluti come numeri diversi finirebbero doppioni (raro)
        t = cbz_target(p)
        base = re.sub(r"_\d+(\.cbz)$", r"\1", t)
        if base == t or base not in nomi:
            return t
        # ma due fumetti diversi con lo stesso nome (Batman 001 del 1940 e del 2011) lo dicono le info
        a, b = read_comicinfo(p), read_comicinfo(nomi[base])
        diversi = any(a.get(c) and b.get(c) and a[c].lower() != b[c].lower()
                      for c in ("titolo", "num", "anno", "editore", "volume"))
        return t if diversi else base

    for p in paths:
        is_ok, sig, _status = checked[p]
        if not is_ok:
            results[p] = 5
        else:
            # una cartella di immagini non è il doppione di un CBZ con lo stesso nome
            if not os.path.isdir(p):
                groups.setdefault(stesso_nome(p), []).append(p)
            if sig:
                by_sig.setdefault(sig, []).append(p)

    def keep_first(x):
        # Tiene preferibilmente il .cbz che è davvero uno ZIP, poi l'ordine naturale
        # poi il nome più corto (le copie di solito sono "… (1)", "… - Copia")
        # e quello con le info (ComicInfo.xml): di solito è la copia già sistemata e rinominata
        good_cbz = x.lower().endswith('.cbz') and detect_real_format(x) == 'zip'
        hit = _ANALYSIS_CACHE.get(x)
        info = hit[4] if hit and hit[4] is not None else has_comicinfo(x)
        return (0 if good_cbz else 1, 0 if info else 1, len(os.path.basename(x)), get_natural_sort_key(x))

    dupes_count, dupe_of = 0, {}
    for ps in list(groups.values()) + list(by_sig.values()):
        if len(ps) > 1:
            ps = sorted(ps, key=keep_first)
            # «Tieni tutte le copie»: restano quelle scelte, sono doppioni solo le altre
            tenute = [p for p in ps if doppioni.e_tenuta(p) and any(doppioni.tenute_insieme(p, q) for q in ps if q != p)]
            ps = (tenute or ps[:1]) + [p for p in ps if p not in (tenute or ps[:1])]
            for loser in ps[len(tenute) or 1:]:
                if loser not in results:
                    results[loser] = 4
                    dupe_of[loser] = ps[0]
                    dupes_count += 1
                    if log_dupes:
                        log.debug(f"  Duplicato: '{os.path.basename(loser)}' "
                                  f"= '{os.path.basename(ps[0])}'")
    for p in paths:
        if p not in results:
            results[p] = checked[p][2]
    return results, dupes_count, dupe_of

def esito_controllo(futuro, p, checked):
    """Il risultato del controllo di `p` in `checked`. Un file che lo fa fallire resta «non controllato»:
    non ferma gli altri."""
    try:
        checked[p] = futuro.result()
    except Aborted:
        pass
    except subprocess.TimeoutExpired:
        log.warning(f"Controllo di '{p}' troppo lungo: non controllato")
    except Exception as e:
        log.error(f"Controllo di '{p}' non riuscito: {e}", exc_info=True)


class AnalysisWorker(_Stoppable):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(dict, int)
    THREADS = 6        # non di più: i controlli leggono tutti dallo stesso disco

    def _check_one(self, p):
        if not self._helper_started():
            return False, None, None
        return _integrity_and_signature(p)

    def __init__(self, cards_paths):
        super().__init__()
        self.paths = cards_paths

    def _lavora(self):
        total   = len(self.paths)
        # più controlli insieme: ognuno decomprime un archivio intero su un solo core
        checked = {}
        with ThreadPoolExecutor(self.THREADS) as pool:
            futures = {pool.submit(self._check_one, p): p for p in self.paths}
            for f in as_completed(futures):
                if self.aborted:
                    break
                esito_controllo(f, futures[f], checked)
                self.progress.emit(len(checked), total)
            if self.aborted:
                for f in futures:
                    f.cancel()
        if self.aborted:                              # controlli fermati a metà: non valgono come "rotto"
            for p in self.paths:
                if p not in checked:
                    _ANALYSIS_CACHE.pop(p, None)
            self.cancelled.emit()
            return
        results, n, self.dupe_of = classify([p for p in self.paths if p in checked], checked)
        self.finished.emit(results, n)


class CancellaDoppioni(_Stoppable):
    """Cancella per sempre i doppioni che non hanno un cestino (disco di rete). Un file alla volta, e solo se la
    copia che resta è integra e completa: nel dubbio il doppione resta. Stop: si ferma prima del prossimo."""
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(list, list)                 # [cancellati], [(percorso, motivo)] dei lasciati

    def __init__(self, paths, dupe_of):
        super().__init__()
        self.paths, self.dupe_of = paths, dupe_of

    def _lavora(self):
        cancellati, lasciati = [], []
        for i, p in enumerate(self.paths):
            if self.aborted:
                break
            self.progress.emit(i, len(self.paths))
            try:
                motivo = self._cancella(p)
            except Aborted:
                break
            except Exception as e:                    # file in uso, senza permessi, rete caduta: il doppione resta
                motivo = str(e)
            if motivo:
                log.warning(f"Doppione lasciato al suo posto: '{p}': {motivo}")
                lasciati.append((p, motivo))
            else:
                cancellati.append(p)
        self.finished.emit(cancellati, lasciati)

    def _che_resta(self, p):
        """La copia che resta: un doppione può esserlo di un altro, anche lui da cancellare."""
        visti = set()
        while p in self.paths and p not in visti:
            visti.add(p)
            p = self.dupe_of.get(p)
        return None if p in visti else p

    def _cancella(self, p):
        """None se cancellato, se no il motivo per cui resta."""
        resta = self._che_resta(p)
        if not resta or not os.path.isfile(resta):
            return tr("non trovo la copia che resta")
        if os.path.samefile(p, resta):
            return tr("è lo stesso file della copia che resta, visto da un altro percorso")
        if len(get_archive_file_list(resta)) < len(get_archive_file_list(p)):
            return tr("la copia che resta ha meno pagine")
        if not _integrity_and_signature(resta)[0]:
            return tr("la copia che resta è danneggiata")
        if self.aborted:
            raise Aborted()
        # stesso file da due unità di rete: samefile può non accorgersene. Si rinomina, e se la copia che resta
        # non si legge più era lei
        prova = _free_name(p + ".doppione")
        os.rename(p, prova)
        try:
            with open(resta, "rb") as f:
                f.read(1)
        except OSError:
            os.rename(prova, p)
            return tr("è lo stesso file della copia che resta, visto da un altro percorso")
        try:
            os.remove(prova)
        except OSError:
            os.rename(prova, p)
            raise
        log.info(f"Doppione cancellato per sempre: '{p}' (resta '{resta}')")

class ProcessingWorker(QThread):
    """
    Crea i nuovi CBZ. Sequenza sicura per ogni fumetto:
      1. pagine preparate in una cartella temporanea (WebP su più core)
      2. CBZ scritto come .tmp e VERIFICATO (integrità + numero di pagine)
      3. solo dopo: vecchio file nel cestino e .tmp rinominato nel file finale
    Le cartelle temporanee di TUTTI i task vengono eliminate anche in caso
    di interruzione o errore.
    """
    progress_val   = pyqtSignal(int)
    progress_max   = pyqtSignal(int)
    status_msg     = pyqtSignal(str)
    ask_permission = pyqtSignal(str, str, int, int)
    file_finished  = pyqtSignal(str, str, int)
    job_done       = pyqtSignal(dict)   # riepilogo (non si chiama "finished" per non
                                        # nascondere il segnale nativo di QThread)

    def __init__(self, tasks, to_webp=False):
        super().__init__()
        self.tasks   = tasks            # lista di dict: src, images, tmp, comicinfo, edited
                                        # ("lazy": solo src/pages/loose_last, si estrae qui)
                                        # (unione: anche extra_srcs, extra_tmps, dest, title;
                                        #  finestra Info: info, dest)
        self.to_webp = to_webp          # False: ripara, True: WebP, "jpg": JPG
        self.formato = "JPG" if to_webp == "jpg" else "WebP"
        self.tieni_recuperati = False   # riga di comando: chi ha perso pagine non sostituisce l'originale
        self._is_running = True
        self._stop_after_current = False
        self._mutex = QMutex()
        self._condition = QWaitCondition()
        self._permission_result = None
        self._prep_threads = set()      # thread che estraggono in anticipo (per lo Stop)

    def set_permission(self, res):
        with QMutexLocker(self._mutex):
            self._permission_result = res
            self._condition.wakeAll()

    def abort_now(self):
        self._is_running = False
        for tid in list(self._prep_threads):         # ferma anche le estrazioni in anticipo
            kill_tools(tid)
        # sblocca un'eventuale attesa della scelta sul conflitto
        self.set_permission('skip')

    def stop_later(self):
        self._stop_after_current = True

    def run(self):
        summary = {
            'mode': self.formato.lower() if self.to_webp else (
                'info' if self.tasks and all(t.get('info_job') for t in self.tasks) else
                'grigi' if self.tasks and all(t.get('grigi') for t in self.tasks) else
                # «Salva» in Pagine (l'unione ha anche il titolo)
                'pagine' if self.tasks and all(t.get('edited') and not t.get('title') for t in self.tasks) else 'repair'),
            'total': len(self.tasks), 'done': 0, 'skipped': 0,
            'errors': [], 'pages_kept': 0, 'recuperati': [],
            'fumetti': [],                     # una riga per fumetto, per il rapporto (rapporto.py)
            'gia_fatti': 0,                    # già convertiti con questi parametri: saltati
            'size_before': 0, 'size_after': 0,
            'page_size': None,                 # (prima, dopo) della pagina più grande, per il riepilogo
            'rimasti': 0,                      # originali che non si sono potuti cestinare o cancellare
            'aborted': False, 'start': time.time(),
        }
        pool = None
        try:
            # riparando le pagine si copiano e basta: più processi servono solo se si ricomprimono
            if self.to_webp or opzione("lavoro/grigi", False) or any(t.get('grigi') for t in self.tasks):
                workers = quanti_processi()
                pool = ProcessPoolExecutor(max_workers=workers,
                                           mp_context=multiprocessing.get_context("spawn"))
            if self.to_webp:
                lato = opzione("webp/lato", 0)
                log.info(f"Conversione {self.formato} su {workers} processi paralleli: qualità {webp_quality()}, "
                         f"lato massimo {f'{lato} px' if lato else 'originale'}, "
                         f"{self.formato} già fatti "
                         f"{'ricompressi' if opzione('webp/ricomprimi', False) and self.to_webp != 'jpg' else 'copiati'}")
            self._run_tasks(pool, summary)
        except Exception as e:
            log.error(f"ProcessingWorker: errore imprevisto: {e}", exc_info=True)
            summary['errors'].append((tr("(generale)"), str(e)))
        finally:
            if pool:
                pool.shutdown(wait=True, cancel_futures=True)
            for task in self.tasks:
                for tmp in _task_tmps(task):
                    shutil.rmtree(tmp, ignore_errors=True)
            summary['elapsed'] = time.time() - summary['start']
            log.info(f"ProcessingWorker completato: {summary['done']} ok, "
                     f"{summary['skipped']} saltati, {len(summary['errors'])} errori"
                     f"{' (INTERROTTO)' if summary['aborted'] else ''}.")
            self.job_done.emit(summary)

    PREFETCH = 2   # fumetti estratti in anticipo mentre se ne converte uno (e non di più sul disco)

    def _prepare_lazy(self, task):
        """Estrae un fumetto "lazy" (in un thread a parte) e completa il task; False se non si può."""
        tid = threading.get_ident()
        self._prep_threads.add(tid)
        allow_tools(tid)
        if not self._is_running:
            return False

        def stop(v, t):
            if not self._is_running:
                raise Aborted()
        loose = [task['src']] if task.get('loose_last') else ()
        try:
            ready = prepare_comic(task['src'], loose, stop, recupera=not self.to_webp)
        except Exception as e:
            if self._is_running:
                log.error(f"  ✗ '{os.path.basename(task['src'])}': estrazione non riuscita: {e}")
            return False
        if not ready:
            return False
        for key, value in ready[0].items():
            if key in ('images', 'tmp', 'comicinfo') or key not in task:
                task[key] = value                     # le info già nel task (finestra Info) restano
        return True

    def _run_tasks(self, pool, summary):
        total_p = sum(len(t['images']) if 'images' in t else t.get('pages', 0) for t in self.tasks)
        self.progress_max.emit(total_p)
        log.info(f"ProcessingWorker avviato: {len(self.tasks)} file, "
                 f"{total_p} immagini totali, webp={self.to_webp}")
        # estrazione e conversione insieme: niente attesa di tutte le estrazioni, niente decine di GB
        prep = ThreadPoolExecutor(self.PREFETCH) if any(t.get('lazy') for t in self.tasks) else None
        try:
            self._task_loop(pool, summary, prep)
        finally:
            if prep:
                if not self._is_running:
                    for tid in list(self._prep_threads):
                        kill_tools(tid)
                prep.shutdown(wait=True, cancel_futures=True)   # poi run() pulisce i temporanei

    def _parametri(self, task, grigi):
        """Per il commento dello ZIP: con quali parametri è stato fatto (gia_convertito li rilegge).
        shortcut: q= anche se le pagine già WebP sono state copiate (Ricomprimi spento), non ricompresse."""
        if self.to_webp:
            return f"{self.formato.lower()} q={webp_quality()} lato={opzione('webp/lato', 0)} grigi={grigi}"
        # riparato, in grigio o con le pagine cambiate: se era stato messo in JPG apposta lo resta
        return "repair" + (f" grigi={grigi}" if grigi else "") + (" jpg" if scelto_jpg(task['src']) else "")

    def _firma(self, task, grigi):
        """Riga di comando, originali che restano: parametri e originale (dimensione, data) nel commento del CBZ."""
        return f"{self._parametri(task, grigi)} orig={path_size(task['src'])}-{int(os.path.getmtime(task['src']))}"

    def _gia_uscito(self, task, grigi):
        """L'originale resta, quindi si ritrova a ogni lancio: il suo CBZ (o NOME_1, NOME_2…) c'è già?"""
        firma = self._firma(task, grigi)
        base, ext = os.path.splitext(task.get('dest') or cbz_target(task['src']))
        cand, c = base + ext, 0
        while os.path.exists(cand):
            try:
                with zipfile.ZipFile(cand) as z:      # commento: "ComicOptimizer 4.0.1 <firma>"
                    if z.comment.decode(errors="ignore").split(" ", 2)[2:] == [firma]:
                        return True
            except (OSError, zipfile.BadZipFile):
                pass
            c += 1
            cand = f"{base}_{c}{ext}"
        return False

    def _gia_fatto(self, task):
        """Un fumetto già convertito con questi parametri (o più stretti) si salta: rifarlo toglierebbe
        solo qualità. Mai quelli con info, unioni o pagine scelte nell'editor."""
        grigi = 2 if task.get('grigi') else (1 if opzione("lavoro/grigi", False) else 0)
        if self.tieni_recuperati and self._gia_uscito(task, grigi):
            return True
        if task.get('tieni_jpg') and scelto_jpg(task['src']):
            return True                               # «Converti WebP» su tutti: i JPG scelti apposta restano
        if not task.get('lazy') or any(task.get(k) for k in ('info', 'dest', 'extra_srcs', 'title', 'edited', 'copertine')):
            return False
        if not (self.to_webp or task.get('grigi')):
            return False
        return gia_convertito(task['src'], self.to_webp, webp_quality(), opzione("webp/lato", 0), grigi,
                              opzione("webp/ricomprimi", False))

    def _stato(self, testo):
        """Il messaggio di avanzamento, con davanti a che fumetto siamo: «[3/120] …»."""
        self.status_msg.emit(self._quale + testo)

    def _task_loop(self, pool, summary, prep):
        processed, future, curr_p = set(), {}, 0
        gia = {id(t) for t in self.tasks if self._gia_fatto(t)}
        for k, task in enumerate(self.tasks):
            if not self._is_running or self._stop_after_current:
                log.info("ProcessingWorker: interrotto dall'utente.")
                summary['aborted'] = True
                break
            self._quale = f"[{k + 1}/{len(self.tasks)}] " if len(self.tasks) > 1 else ""
            if id(task) in gia:
                log.info(f"Già fatto con questi parametri, saltato: '{os.path.basename(task['src'])}'")
                summary['gia_fatti'] += 1
                summary['fumetti'].append({'originale': task['src'], 'esito': 'gia_a_posto'})
                curr_p += task.get('pages', 0)
                self.progress_val.emit(curr_p)
                continue
            if task.get('lazy'):
                for nxt in self.tasks[k:k + self.PREFETCH + 1]:
                    if nxt.get('lazy') and id(nxt) not in future and id(nxt) not in gia:
                        future[id(nxt)] = prep.submit(self._prepare_lazy, nxt)
                self._stato(tr("Estrazione: {nome}", nome=os.path.basename(task['src'])))
                if not future.pop(id(task)).result():
                    if not self._is_running:
                        summary['aborted'] = True
                        break
                    summary['errors'].append((os.path.basename(task['src']), tr("estrazione non riuscita")))
                    summary['fumetti'].append({'originale': task['src'], 'esito': 'errore',
                                               'errore': "estrazione non riuscita"})
                    curr_p += task.get('pages', 0)
                    self.progress_val.emit(curr_p)
                    continue
            orig_p   = task['src']
            srcs     = [orig_p] + task.get('extra_srcs', [])
            img_list = task['images']
            final_p  = task.get('dest') or cbz_target(orig_p)
            if task.get('recuperato') and self.tieni_recuperati:
                task['tieni_originale'] = True        # riga di comando: pagine perse, l'originale resta
            if task.get('tieni_originale') and (os.path.exists(final_p) or final_p in processed):
                base, ext = os.path.splitext(final_p)   # mai sopra a un file che c'è (nemmeno l'originale)
                c = 1
                while os.path.exists(f"{base}_{c}{ext}") or f"{base}_{c}{ext}" in processed:
                    c += 1
                final_p = f"{base}_{c}{ext}"
            log.info(f"Elaborazione: '{os.path.basename(orig_p)}' "
                     f"({len(img_list)} immagini) → '{os.path.basename(final_p)}'")

            # samefile: su Windows/macOS "x.CBZ" e "x.cbz" sono lo stesso file, non un conflitto
            if (os.path.exists(final_p) and not os.path.samefile(orig_p, final_p)) \
                    or (final_p in processed):
                self._permission_result = None
                pages_on_disk = len(get_archive_file_list(final_p)) if os.path.exists(final_p) else 0
                log.warning(f"  Conflitto: '{os.path.basename(final_p)}' esiste già "
                            f"({pages_on_disk} pag. su disco vs {len(img_list)} nuove)")
                self.ask_permission.emit(orig_p, final_p, len(img_list), pages_on_disk)
                with QMutexLocker(self._mutex):
                    while self._permission_result is None:
                        self._condition.wait(self._mutex)
                log.info(f"  Scelta conflitto: {self._permission_result}")
                if not self._is_running:
                    summary['aborted'] = True
                    break
                if self._permission_result == 'skip':
                    curr_p += len(img_list)
                    self.progress_val.emit(curr_p)
                    summary['skipped'] += 1
                    summary['fumetti'].append({'originale': orig_p, 'esito': 'saltato'})
                    self.file_finished.emit(orig_p, orig_p, 4)
                    continue
                if self._permission_result == 'rename':
                    base, ext = os.path.splitext(final_p)
                    c = 1
                    while os.path.exists(f"{base}_{c}{ext}") or f"{base}_{c}{ext}" in processed:
                        c += 1
                    final_p = f"{base}_{c}{ext}"
                    log.info(f"  Rinominato in: '{os.path.basename(final_p)}'")

            processed.add(final_p)
            out      = make_temp_dir()
            tmp_zip  = final_p + ".tmp"
            nuovo_pronto = False
            os.makedirs(os.path.dirname(final_p) or ".", exist_ok=True)   # --output-dir: sottocartelle nuove
            start_p  = curr_p
            size_before = sum(path_size(s) for s in srcs if os.path.exists(s))

            # rimuovi eventuali .tmp orfani prima di procedere
            if os.path.exists(tmp_zip):
                try:
                    os.remove(tmp_zip)
                    log.debug(f"  Rimosso tmp orfano: '{tmp_zip}'")
                except Exception as e:
                    log.warning(f"Impossibile rimuovere tmp orfano '{tmp_zip}': {e}")

            try:
                if not img_list:                      # es. editor con tutte le pagine tolte
                    raise RuntimeError(tr("nessuna pagina: il fumetto non viene sostituito"))
                if task.get('copertine'):             # prese dalla ricerca online: come scrivi_cbz sui CBZ
                    dati, davanti = task['copertine']
                    nuove = []
                    for i, d in enumerate(dati):
                        nuove.append(os.path.join(out, f"copertina_{i}{estensione_immagine(d)}"))
                        with open(nuove[-1], "wb") as f:
                            f.write(d)
                    img_list = nuove + img_list if davanti else img_list[:1] + nuove + img_list[1:]
                grigi = 2 if task.get('grigi') else (1 if opzione("lavoro/grigi", False) else 0)
                pages = self._build_pages(pool, img_list, out, orig_p, start_p, summary, grigi)
                if pages is None:
                    log.info("ProcessingWorker: abort_now() ricevuto.")
                    summary['aborted'] = True
                    break

                with zipfile.ZipFile(tmp_zip, 'w', zipfile.ZIP_STORED) as z:
                    for i, fp in enumerate(pages):
                        z.write(fp, os.path.basename(fp))
                    ci = task.get('comicinfo')
                    ci = ci if ci and os.path.exists(ci) else None
                    if ci or task.get('info'):
                        z.writestr("ComicInfo.xml",
                                   build_comicinfo(ci, len(pages), bool(task.get('edited') or task.get('copertine')),
                                                   task.get('title'), task.get('info')))
                        log.info("  ComicInfo.xml " + ("con le info nuove" if task.get('info') else "conservato"))
                    firma = self._firma(task, grigi) if task.get('tieni_originale') else self._parametri(task, grigi)
                    z.comment = f"{CBZ_MARK} {firma}".encode()

                verify_cbz(tmp_zip, len(pages))
                summary['rimasti'] += self._commit(srcs, final_p, tmp_zip, task.get('tieni_originale'))
                remember(final_p)

                size_after = os.path.getsize(final_p)
                summary['done'] += 1
                summary['size_before'] += size_before
                summary['size_after']  += size_after
                result_label = (f"CONVERTITO ({self.formato})" if self.to_webp else
                                "IN SCALA DI GRIGI" if task.get('grigi') else "RIPARATO")
                if task.get('recuperato'):
                    result_label = f"RECUPERATO ({task['recuperato']})"
                    summary['recuperati'].append((os.path.basename(orig_p), task['recuperato']))
                summary['fumetti'].append({
                    'originale': orig_p, 'nuovo': final_p, 'esito': 'recuperato' if task.get('recuperato') else 'ok',
                    'pagine_attese': task.get('pagine_attese', len(img_list)), 'pagine_scritte': len(pages),
                    'byte': size_after})
                log.info(f"  ✓ {result_label}: '{os.path.basename(final_p)}' — "
                         f"{fmt_size(size_before)} → {fmt_size(size_after)}")
                for s in srcs:
                    self.file_finished.emit(s, final_p, 3 if self.to_webp else 2)

            except Exception as e:
                nuovo_pronto = isinstance(e, _NonSostituito)
                summary['tolti'] = summary.get('tolti', False) or nuovo_pronto
                log.error(f"  ✗ Errore elaborazione '{os.path.basename(orig_p)}': {e}"
                          + ("" if nuovo_pronto else " — originale NON modificato"))
                summary['errors'].append((os.path.basename(orig_p), str(e)))
                summary['fumetti'].append({'originale': orig_p, 'esito': 'errore', 'errore': str(e)})
            finally:
                curr_p = start_p + len(img_list)
                self.progress_val.emit(curr_p)
                shutil.rmtree(out, ignore_errors=True)
                if os.path.exists(tmp_zip) and not nuovo_pronto:
                    try:
                        os.remove(tmp_zip)
                    except Exception:
                        pass
                for tmp_src in _task_tmps(task):
                    shutil.rmtree(tmp_src, ignore_errors=True)

    def _build_pages(self, pool, img_list, out, orig_p, start_p, summary, grigi=0):
        """Prepara le pagine numerate 0001, 0002... Restituisce None se interrotto."""
        n    = len(img_list)
        name = os.path.basename(orig_p)
        extra = (webp_quality(), opzione("webp/lato", 0), opzione("webp/ricomprimi", False), grigi)
        jobs = [(src, os.path.join(out, f"{i + 1:04d}"), self.to_webp, *extra)
                for i, src in enumerate(img_list)]
        results = [None] * n

        if pool is None:
            for i, job in enumerate(jobs):
                if not self._is_running:
                    return None
                results[i] = _prepare_page(job)
                self._stato(tr("Ottimizzazione: {nome} ({i}/{n})", nome=name, i=i + 1, n=n))
                self.progress_val.emit(start_p + i + 1)
        else:
            futures = {pool.submit(_prepare_page, job): i for i, job in enumerate(jobs)}
            done = 0
            for fut in as_completed(futures):
                if not self._is_running:
                    for f in futures:
                        f.cancel()
                    return None
                results[futures[fut]] = fut.result()
                done += 1
                self._stato(tr("Ottimizzazione: {nome} ({i}/{n})", nome=name, i=done, n=n) if not self.to_webp
                            else tr("Conversione JPG: {nome} ({i}/{n})", nome=name, i=done, n=n) if self.to_webp == "jpg"
                            else tr("Conversione WebP: {nome} ({i}/{n})", nome=name, i=done, n=n))
                self.progress_val.emit(start_p + done)

        notes = {}
        for dst, note in results:
            if note:
                key = note.split(" (")[0]
                notes[key] = notes.get(key, 0) + 1
        for note, count in notes.items():
            log.info(f"  {count} pagine lasciate nel formato originale: {note}")
            summary['pages_kept'] += count
        for src, (dst, _note) in zip(img_list, results):
            try:
                with Image.open(src) as a, Image.open(dst) as b:   # solo l'intestazione: veloce
                    before, after = a.size, b.size
            except Exception:
                continue
            old = summary['page_size']
            if not old or before[0] * before[1] > old[0][0] * old[0][1]:
                summary['page_size'] = (before, after)
        return [r[0] for r in results]

    def _commit(self, srcs, final_p, tmp_zip, tieni_originale=False):
        """Il nuovo CBZ è già verificato: ora si possono toccare i file originali.
        `tieni_originale` (riga di comando: --output-dir, pagine perse): gli originali restano dove sono.
        Ritorna quanti originali sono rimasti perché non si sono potuti togliere."""
        if tieni_originale:
            if os.path.exists(final_p):               # il nome libero l'ha già scelto _task_loop
                raise RuntimeError(tr("«{nome}» esiste già", nome=final_p))
            riprova(os.replace, tmp_zip, final_p)
            return 0
        rimasti = 0
        # con «cancella gli originali» il file vecchio lo sostituisce os.replace, in un colpo solo
        tolto = os.path.exists(final_p) and not opzione("lavoro/cancella_originali", False)
        if tolto:
            # file che verrà sostituito (originale .cbz o "Sovrascrivi"): nel cestino,
            # oppure, se il cestino non c'è, messo da parte con un nome .bak (mai perso)
            if not _togli_originale(final_p):
                bak = _free_name(final_p + ".bak")
                riprova(os.replace, final_p, bak)
                rimasti += 1
                log.warning(f"  Cestino non disponibile: il vecchio file è conservato come "
                            f"'{os.path.basename(bak)}'")
        try:
            with scrivibile(final_p):
                riprova(os.replace, tmp_zip, final_p)
        except OSError as e:                          # es. un antivirus su Windows tiene aperto il .tmp
            if not tolto:
                raise                                 # il vecchio file è ancora al suo posto
            raise _NonSostituito(tr("il fumetto nuovo è pronto ma non ha preso il suo nome ({errore}): è «{nome}», "
                                    "togli «.tmp» dal nome. Quello vecchio è nel cestino, o accanto con «.bak».",
                                    errore=e.strerror or e, nome=os.path.basename(tmp_zip))) from e
        for orig_p in srcs:
            if not os.path.exists(orig_p) or os.path.samefile(orig_p, final_p):
                continue
            if _togli_originale(orig_p):
                log.info(f"  Originale tolto: '{os.path.basename(orig_p)}'")
            else:
                # mai cancellazioni definitive: l'originale resta dov'è
                rimasti += 1
                log.warning(f"  Cestino non disponibile: originale lasciato al suo posto "
                            f"'{os.path.basename(orig_p)}'")
        return rimasti

class _NonSostituito(RuntimeError):
    """Il vecchio file è già stato tolto e il nuovo è rimasto col nome .tmp: non va cancellato."""


def _togli_originale(path):
    """Originale già sostituito da un CBZ verificato: nel cestino, o cancellato se scelto nelle Opzioni."""
    if not opzione("lavoro/cancella_originali", False):
        return _trash_file_cross_platform(path) or in_trash(path)
    try:
        with scrivibile(path):                        # poco: se è il disco di rete a vietarlo, aspettare non serve
            riprova(shutil.rmtree if os.path.isdir(path) else os.remove, path, secondi=2)
        return True
    except OSError as e:
        log.warning(f"  Originale non cancellato '{path}': {e}")
        return False


def _free_name(path):
    """`path`, o `path.1`, `path.2`… se esiste già: per non sovrascrivere nulla."""
    c, cand = 0, path
    while os.path.exists(cand):
        c += 1
        cand = f"{path}.{c}"
    return cand

def _contenuto(path):
    """Per il log: quanti file di ogni tipo ha uno ZIP senza pagine riconosciute, es. «.jxl 24, .xml 1»."""
    try:
        with zipfile.ZipFile(path) as z:
            tipi = Counter(os.path.splitext(n)[1].lower() or "senza estensione"
                           for n in z.namelist() if not n.endswith("/"))
    except (OSError, zipfile.BadZipFile):
        return "non è uno ZIP leggibile"
    return ", ".join(f"{t} {n}" for t, n in tipi.most_common(5)) or "niente"


class ThumbWorker(QThread):
    # Emette i byte raw dell'immagine invece di QPixmap
    # (QPixmap NON può essere creato fuori dal main thread in Qt6)
    done = pyqtSignal(str, bytes)

    def __init__(self, path):
        super().__init__()
        self.path = path

    def run(self):
        imgs = get_archive_file_list(self.path)
        if not imgs:
            log.debug(f"ThumbWorker: nessuna immagine trovata in '{self.path}' (contiene: {_contenuto(self.path)})")
            return
        if os.path.isdir(self.path):
            try:
                with open(imgs[0], 'rb') as fh:
                    self.done.emit(self.path, per_qt(fh.read()))
            except Exception as e:
                log.warning(f"ThumbWorker lettura '{imgs[0]}': {e}")
            return
        with tempfile.TemporaryDirectory() as tmp:
            fmt = formato_effettivo(self.path)

            if fmt == 'pdf':
                try:
                    doc   = fitz.open(self.path)
                    page  = doc.load_page(0)
                    pix   = page.get_pixmap(alpha=False)
                    img_p = os.path.join(tmp, "t.png")
                    pix.save(img_p)
                    doc.close()
                except Exception as e:
                    log.warning(f"ThumbWorker PDF error '{self.path}': {e}")
                    return
            elif fmt == 'zip':
                # ZIP reale: estrazione nativa Python
                try:
                    first = imgs[0]
                    with zipfile.ZipFile(self.path, 'r') as z:
                        z.extract(first, tmp)
                except zipfile.BadZipFile:
                    log.warning(f"ThumbWorker: '{os.path.basename(self.path)}' non è un ZIP "
                                "provo unrar/7z")
                    fmt = 'rar'   # forza il ramo RAR
                except Exception as e:
                    log.warning(f"ThumbWorker ZIP error '{self.path}': {e}")
                    return

            if fmt in ('rar', '7z'):
                # RAR/CBR o formato sconosciuto: unrar e poi 7z e
                first     = imgs[0]
                extracted = False
                try:
                    res = run_tool(
                        ['unrar', 'e', '-y', '--', self.path, first, tmp + os.sep],
                        capture_output=True, timeout=15
                    )
                    extracted = bool(os.listdir(tmp))
                    if not extracted:
                        log.debug(f"ThumbWorker unrar non ha estratto '{first}'")
                except FileNotFoundError:
                    pass                              # unrar non c'è (normale su Windows): una riga per copertina
                except Exception as e:
                    log.debug(f"ThumbWorker unrar error: {e}")
                if not extracted:
                    try:                              # -spd e --: un nome con «@» o «-» davanti non è un comando
                        res = run_tool(
                            ['7z', 'e', '-y', f'-o{tmp}', '-spd', '--', self.path, first],
                            capture_output=True, timeout=15
                        )
                        extracted = bool(os.listdir(tmp))
                        if not extracted:
                            log.warning(f"ThumbWorker 7z: nessun file estratto "
                                        f"(rc={res.returncode})")
                    except Exception as e:
                        log.warning(f"ThumbWorker 7z error '{self.path}': {e}")
                if not extracted:                     # RAR senza unrar né il RAR di 7z (Debian)
                    try:
                        run_tool(['unar', '-o', tmp, '-f', '-D', '-q', self.path, first],
                                 capture_output=True, timeout=15)
                    except Exception as e:
                        log.debug(f"ThumbWorker unar error: {e}")

            # Leggi bytes del file immagine (sicuro da thread non-GUI)
            for root_dir, _, files in os.walk(tmp):
                for f in sorted(files):
                    full = os.path.join(root_dir, f)
                    if is_page_file(full):
                        try:
                            with open(full, 'rb') as fh:
                                data = fh.read()
                            if data:
                                self.done.emit(self.path, per_qt(data))
                                return
                        except Exception as e:
                            log.warning(f"ThumbWorker lettura bytes '{full}': {e}")

class LoadingWorker(_Stoppable):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(str, str, list)
    error    = pyqtSignal(str)

    def __init__(self, path, loose_last=False):
        super().__init__()
        self.path       = path
        self.loose_last = loose_last

    def run(self):
        self._started()
        try:
            self._load()
        except Exception as e:                        # senza segnale l'app resterebbe "occupata"
            if self.aborted:
                self.cancelled.emit()
                return
            log.error(f"LoadingWorker '{self.path}': {e}", exc_info=True)
            self.error.emit(tr("Errore durante l'apertura: {e}", e=e))

    def _load(self):
        if os.path.isdir(self.path):
            # cartella di immagini: l'editor lavora sugli originali, nella cartella
            # temporanea vanno solo ComicInfo.xml e le pagine aggiunte
            tmp = make_temp_dir()
            ci  = folder_comicinfo(self.path)
            if ci:
                try:
                    shutil.copy2(ci, tmp)
                except OSError:
                    shutil.rmtree(tmp, ignore_errors=True)
                    raise
            self.finished.emit(self.path, tmp, list_folder_pages(self.path, self.loose_last))
            return
        if not get_archive_file_list(self.path):
            self.error.emit(tr("Archivio vuoto."))
            return
        tmp = make_temp_dir()
        try:
            success = extract_archive(self.path, tmp,
                                      lambda v, t: (self._stop_point(), self.progress.emit(v, t)))
        except Exception as e:
            log.error(f"LoadingWorker '{self.path}': {e}")
            success = False
        if self.aborted:
            shutil.rmtree(tmp, ignore_errors=True)
            self.cancelled.emit()
            return
        pages = list_page_files(tmp) if success else []
        if pages:
            self.finished.emit(self.path, tmp, pages)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
            self.error.emit(tr("Errore durante l'estrazione."))

class BatchPrepWorker(_Stoppable):
    """Estrae gli archivi e prepara i task per ProcessingWorker."""
    progress      = pyqtSignal(int, int)
    page_progress = pyqtSignal(str, int, int, int)   # nome file, pagina, pagine totali, n. file nel lotto
    ready         = pyqtSignal(list, bool)

    def __init__(self, paths, to_webp, loose_last=()):
        super().__init__()
        self.paths      = paths
        self.to_webp    = to_webp
        self.loose_last = loose_last   # cartelle con le immagini sciolte in fondo

    def run(self):
        self._started()
        tasks = []
        total = len(self.paths)
        for i, p in enumerate(self.paths):
            try:
                tasks += self._prepare(p, total)
            except Exception as e:                    # senza "ready" l'app resterebbe "occupata"
                if not self.aborted:
                    log.error(f"  ✗ '{os.path.basename(p)}' saltato: {e}", exc_info=True)
            if self.aborted:                          # Stop: via tutte le estrazioni fatte, niente lavoro
                for t in tasks:
                    if t['tmp']:
                        shutil.rmtree(t['tmp'], ignore_errors=True)
                log.info(f"BatchPrep fermato dall'utente: {len(tasks)} estrazioni annullate")
                self.cancelled.emit()
                return
            self.progress.emit(i + 1, total)

        log.info(f"BatchPrep completato: {len(tasks)}/{total} file pronti per l'elaborazione")
        self.ready.emit(tasks, self.to_webp)

    def _prepare(self, p, total):
        name = os.path.basename(p)
        return prepare_comic(p, self.loose_last,
                             lambda v, t: (self._stop_point(), self.page_progress.emit(name, v, t, total)),
                             recupera=not self.to_webp)


def prepare_comic(p, loose_last=(), on_page=None, recupera=False):
    """[task] di un fumetto pronto per ProcessingWorker (pagine estratte in una cartella temporanea),
    [] se non si può elaborare. on_page(pagina, totale) durante l'estrazione: può fermarla (Aborted).
    `recupera` (Ripara): da un archivio rovinato si tengono le pagine che si leggono."""
    if os.path.isdir(p):
        return _folder_task(p, loose_last)
    tmp = make_temp_dir()
    try:
        return _archive_task(p, tmp, on_page, recupera)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def _archive_task(p, tmp, on_page, recupera=False):
    log.info(f"Estrazione: '{os.path.basename(p)}' → '{tmp}'")
    ok = False
    try:
        ok = extract_archive(p, tmp, on_page, recupera)
    except Exception as e:
        log.error(f"Estrazione: eccezione su '{p}': {e}")

    extracted = list_page_files(tmp)
    expected  = len(get_archive_file_list(p))

    # Controllo: TUTTE le pagine devono essere state estratte.
    # (Sostituisce il vecchio filtro "< 5 KB" che scartava in silenzio
    #  pagine bianche o pagine WebP leggere.)
    if not ok or not extracted:
        log.error(f"  ✗ Nessuna immagine estratta da '{os.path.basename(p)}' — file saltato")
        shutil.rmtree(tmp, ignore_errors=True)
    elif len(extracted) < expected and not recupera:
        log.error(f"  ✗ Estratte solo {len(extracted)} pagine su {expected} da "
                  f"'{os.path.basename(p)}' — file saltato, originale intatto")
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        unreadable = []
        for fp in extracted:
            try:
                with Image.open(fp) as im:
                    # da un archivio rovinato la pagina può essere tagliata a metà: si legge tutta
                    im.load() if ok == "recuperato" else im.size
            except Exception:
                unreadable.append(os.path.basename(fp))
        if unreadable:
            log.warning(f"  {len(unreadable)} pagine non leggibili (conservate "
                        f"comunque così come sono): {', '.join(unreadable[:5])}")
        comicinfo = find_comicinfo(tmp)
        log.info(f"  ✓ {len(extracted)} immagini estratte correttamente"
                 f"{' + ComicInfo.xml' if comicinfo else ''}")
        task = {'src': p, 'images': extracted, 'tmp': tmp, 'comicinfo': comicinfo, 'edited': False}
        if ok == "recuperato":
            # un RAR troncato spesso non dà l'elenco delle pagine (expected 0): solo quante ne sono uscite
            # si mostra nel riepilogo: tradotto (il log lo scrive com'è)
            # la pagina troncata resta nel fumetto ma non conta fra le recuperate
            buone = len(extracted) - len(unreadable)
            task['recuperato'] = (tr("{n}/{attese} pagine", n=buone, attese=expected) if expected >= len(extracted)
                                  else tr("{n} pagine", n=buone))
            task['pagine_attese'] = expected if expected >= len(extracted) else None   # None: non si sa
            log.warning(f"  ⚠ Recuperato da un archivio rovinato: {task['recuperato']}")
        if p.lower().endswith('.epub') and not comicinfo:
            info = {k: v for k, v in epub_meta(p).items() if v}
            if info:
                task['info'] = info                   # le info dell'EPUB vanno nel ComicInfo.xml
        return [task]
    return []


def _folder_task(p, loose_last):
    """Cartella di sole immagini: le pagine si leggono direttamente, senza estrazione."""
    pages = list_folder_pages(p, p in loose_last)
    if not pages:
        log.error(f"  ✗ Nessuna immagine in '{os.path.basename(p)}' — cartella saltata")
        return []
    subs = folder_subdirs(p, pages)
    log.info(f"Cartella '{os.path.basename(p)}', {len(pages)} immagini"
             + (f", sottocartelle in ordine: {', '.join(subs)}" if subs else ""))
    return [{'src': p, 'images': pages, 'tmp': None,
             'comicinfo': folder_comicinfo(p), 'edited': False}]
