"""Lettura, controllo ed estrazione degli archivi (CBZ, CBR, CB7, ZIP, RAR, 7Z, CBT, PDF, EPUB)."""

import json
import os
import subprocess
import zipfile

from .epub import epub_pages
from .logsetup import log
from .pdf import HAS_PDF, extract_pdf_pages, fitz
from .config import IS_WIN
from .utils import get_natural_sort_key, is_page_file, list_folder_pages, run_tool
from .lingua import tr

# --- RILEVAMENTO FORMATO REALE (magic bytes) ---

# Firme dei formati archivio (primi byte del file)
_MAGIC = {
    b'Rar!\x1a\x07':   'rar',   # RAR (v1.5+)
    b'Rar!\x1a\x07\x01': 'rar', # RAR5
    b'PK\x03\x04':     'zip',   # ZIP / CBZ
    b'PK\x05\x06':     'zip',   # ZIP vuoto
    b'PK\x07\x08':     'zip',   # ZIP multi-volume
    b'\x25\x50\x44\x46': 'pdf', # PDF (%PDF)
    b'7z\xbc\xaf\x27\x1c': '7z',
}

def detect_real_format(path):
    """
    Legge i primi 8 byte del file e restituisce il formato reale:
    'rar', 'zip', 'pdf', '7z' oppure None se sconosciuto.
    Non si fida dell'estensione.
    """
    try:
        with open(path, 'rb') as f:
            header = f.read(8)
        for sig, fmt in _MAGIC.items():
            if header[:len(sig)] == sig:
                return fmt
    except Exception as e:
        log.debug(f"detect_real_format: impossibile leggere '{path}': {e}")
    return None

def formato_effettivo(path):
    """Come si legge un file: 'pdf', 'zip', '7z' o 'rar'. Dai primi byte; se non si riconoscono,
    dall'estensione (un formato sconosciuto si prova con unrar e poi 7z). Una regola sola per
    elenco, controlli, estrazione e miniature."""
    real = detect_real_format(path)
    ext = os.path.splitext(path)[1].lower()
    if ext == '.pdf' or real == 'pdf':
        return 'pdf'
    return real or ('zip' if ext in ('.cbz', '.zip') else 'rar')


def _format_mismatch_log(path, declared_ext, real_fmt):
    """Logga un avviso quando estensione e formato reale non coincidono."""
    log.warning(
        f"Estensione/formato non coincidono: '{os.path.basename(path)}' "
        f"ha estensione '{declared_ext}' ma è un file {real_fmt.upper()}"
    )

_LISTE_7Z = {}   # (percorso, dimensione, data) → «7z l»: all'importazione elenco e controllo password ne fanno uno


def _cifrato(res):
    out = res.stdout + res.stderr
    return "Cannot open encrypted archive" in out or "Encrypted = +" in out


def _lista_7z(path):
    st = os.stat(path)
    chiave = (path, st.st_size, st.st_mtime_ns)
    res = _LISTE_7Z.get(chiave)
    if res is None:
        res = run_tool(['7z', 'l', '-ba', '-slt', path], capture_output=True, text=True, timeout=30,
                       encoding='utf-8', errors='replace')
        if res.returncode == 0 or _cifrato(res):      # mai un 7z fermato a metà (Stop)
            if len(_LISTE_7Z) >= 64:                  # basta per un'importazione in parallelo
                _LISTE_7Z.clear()
            _LISTE_7Z[chiave] = res
    return res


def _parse_7z_entries(path):
    """[(nome, dimensione)] delle sole pagine: con 7z, se no con lsar (Debian: 7z senza RAR, niente unrar)."""
    return _entries_7z(path) or _lsar_entries(path)


def _lsar_entries(path):
    try:
        res = run_tool(['lsar', '-j', path], capture_output=True, text=True, timeout=30,
                       encoding='utf-8', errors='replace')
        voci = json.loads(res.stdout).get("lsarContents") or [] if res.returncode == 0 else []
    except Exception as e:
        log.debug(f"lsar fallito su '{path}': {e}")
        return []
    return [(v["XADFileName"], v.get("XADFileSize") or 0) for v in voci if is_page_file(v.get("XADFileName", ""))]


def _entries_7z(path, rovinati=False):
    """
    Usa '7z l -ba -slt' (output strutturato) e restituisce [(nome, dimensione)]
    delle sole pagine. `rovinati`: anche da un archivio troncato (7z elenca quello che c'è, ma esce con 2).
    """
    entries = []
    try:
        res = _lista_7z(path)
        if res.returncode not in ((0, 2) if rovinati else (0,)):
            return entries
        name, size = None, 0
        for line in res.stdout.splitlines() + [""]:
            line = line.strip()
            low = line.lower()
            if low.startswith("path = "):
                if name is not None and is_page_file(name):
                    entries.append((name, size))
                name, size = line[7:].strip(), 0
            elif low.startswith("size = "):
                try:
                    size = int(line[7:].strip())
                except ValueError:
                    size = 0
        if name is not None and is_page_file(name):
            entries.append((name, size))
    except Exception as e:
        log.warning(f"7z list fallito su '{path}': {e}")
    return entries

def archive_problem(path):
    """Perché un archivio non si può usare, se si capisce: "protetto da password" o None."""
    try:
        res = _lista_7z(path)
    except Exception:
        return None
    if _cifrato(res):
        return tr("protetto da password")
    return None

def _parse_7z_list(path):
    return [n for n, _ in _parse_7z_entries(path)]

def get_archive_signature(path):
    """
    "Impronta" del contenuto: numero di pagine + dimensioni di ogni pagina.
    Due archivi con la stessa impronta contengono (in pratica) le stesse immagini,
    anche se hanno nomi diversi. None per PDF, cartelle o archivi illeggibili.
    """
    if os.path.isdir(path):
        return None
    fmt = formato_effettivo(path)
    if fmt == 'pdf':
        return None
    sizes = []
    if fmt == 'zip':
        try:
            with zipfile.ZipFile(path, 'r') as z:
                sizes = [i.file_size for i in z.infolist() if is_page_file(i.filename)]
        except Exception:
            sizes = []
    if not sizes:
        sizes = [s for _, s in _parse_7z_entries(path)]
    if not sizes or all(s == 0 for s in sizes):
        return None
    return (len(sizes), tuple(sorted(sizes)))

def get_archive_file_list(path, rovinati=True):
    """
    Elenca le immagini dentro l'archivio usando il formato REALE (magic bytes).
    `rovinati`: anche le pagine rimaste in un archivio troncato, che «Ripara» può recuperare.
    Gestisce il caso di estensione errata (es. .cbz che è un RAR).
    Per una cartella di sole immagini restituisce i percorsi completi delle pagine.
    """
    if os.path.isdir(path):
        return list_folder_pages(path)
    if path.lower().endswith('.epub'):
        return epub_pages(path)                       # nell'ordine di lettura (spine), non dei nomi
    effective_fmt = formato_effettivo(path)

    # PDF
    if effective_fmt == 'pdf':
        if not HAS_PDF:
            return []
        try:
            doc  = fitz.open(path)
            imgs = [f"p{i:04d}" for i in range(len(doc))]
            doc.close()
            return imgs
        except Exception as e:
            log.warning(f"Errore apertura PDF '{path}': {e}")
            return []

    if effective_fmt == 'zip':
        # ZIP: listing nativo Python
        try:
            with zipfile.ZipFile(path, 'r') as z:
                imgs = [n for n in z.namelist() if is_page_file(n)]
            imgs.sort(key=get_natural_sort_key)
            return imgs
        except zipfile.BadZipFile:
            # Potrebbe essere un RAR con estensione sbagliata
            log.warning(f"get_archive_file_list: '{os.path.basename(path)}' non è un ZIP, "
                        "provo unrar/7z")
            # Ricade nel ramo RAR sotto
            effective_fmt = 'rar'
        except OSError as e:                          # senza permesso di lettura, disco staccato…
            log.warning(f"get_archive_file_list: '{path}' non leggibile: {e}")
            return []

    # qui il formato è 'rar' o '7z': unrar, poi 7z. Su Windows prima 7z (è nel programma, e scrive in UTF-8):
    # unrar scrive nella codifica della console, e i nomi con gli accenti arrivavano rovinati
    imgs = _parse_7z_list(path) if IS_WIN else []
    if not imgs:
        try:
            res = run_tool(['unrar', 'lb', path], capture_output=True, text=True, errors='replace', timeout=10)
            if res.returncode == 0:
                imgs = [f.strip() for f in res.stdout.splitlines() if is_page_file(f.strip())]
        except Exception as e:
            log.debug(f"unrar lb fallito su '{path}': {e}")
    # Fallback 7z
    if not imgs:
        imgs = _parse_7z_list(path)
    if not imgs and rovinati:                         # Mac, Windows e chi non ha lsar
        imgs = [n for n, _ in _entries_7z(path, rovinati=True)]
    imgs.sort(key=get_natural_sort_key)
    return imgs


def check_quick(path):
    """Controllo rapido, senza leggere le pagine: l'archivio si apre e nessuna pagina va oltre la fine
    del file (trova i download troncati e i file che non sono archivi, non una pagina rovinata)."""
    if os.path.isdir(path):
        return True
    fmt = formato_effettivo(path)
    if fmt == 'pdf':
        return HAS_PDF
    if fmt == 'zip':
        try:
            size = os.path.getsize(path)
            with zipfile.ZipFile(path) as z:
                return all(0 <= i.header_offset and i.header_offset + i.compress_size <= size
                           for i in z.infolist())
        except Exception:
            return False
    return bool(get_archive_file_list(path, rovinati=False))   # RAR / 7z: l'elenco delle pagine si legge


def has_comicinfo(path):
    """True se l'archivio ZIP ha il ComicInfo.xml (solo l'indice dello ZIP: veloce)."""
    try:
        with zipfile.ZipFile(path) as z:
            return any(n.lower().endswith("comicinfo.xml") for n in z.namelist())
    except Exception:
        return False


TIMEOUT_CONTROLLO = 600    # come l'estrazione: un RAR enorme su un disco di rete è lento, non rotto


def check_integrity(path):
    """
    Verifica l'integrità dell'archivio usando il formato REALE (magic bytes),
    non l'estensione dichiarata. Questo gestisce correttamente i casi come
    un .cbz che è in realtà un RAR, o un .cbr che è in realtà uno ZIP.
    """
    if os.path.isdir(path):
        return True   # cartella di immagini: non c'è un archivio da verificare
    effective_fmt = formato_effettivo(path)
    if effective_fmt == 'pdf':
        return HAS_PDF
    real_fmt = detect_real_format(path)
    declared_ext = os.path.splitext(path)[1].lower()

    # Avvisa se l'estensione non corrisponde al contenuto reale
    if real_fmt:
        declared_is_zip = declared_ext in ('.cbz', '.zip')
        declared_is_rar = declared_ext in ('.cbr', '.rar')
        if (declared_is_zip and real_fmt == 'rar') or \
           (declared_is_rar and real_fmt == 'zip'):
            _format_mismatch_log(path, declared_ext, real_fmt)

    if effective_fmt == 'zip':
        try:
            with zipfile.ZipFile(path, 'r') as z:
                bad = z.testzip()
                if bad:
                    log.warning(f"check_integrity: file corrotto '{bad}' in '{path}'")
                return bad is None
        except zipfile.BadZipFile:
            log.warning(f"check_integrity: '{os.path.basename(path)}' non è un ZIP valido "
                        f"(real_fmt={real_fmt})")
            return False
        except Exception as e:
            log.warning(f"check_integrity zip errore '{path}': {e}")
            return False

    # qui il formato è 'rar' o '7z'
    if effective_fmt == 'rar':
        try:
            res = run_tool(
                ['unrar', 't', '-y', path],
                capture_output=True, timeout=TIMEOUT_CONTROLLO
            )
            if res.returncode == 0:
                return True
            log.debug(f"unrar t fallito (rc={res.returncode}) su '{path}', provo 7z...")
        except FileNotFoundError:
            log.debug("unrar non trovato, uso 7z per il test di integrità")
        except subprocess.TimeoutExpired:
            log.warning(f"check_integrity unrar timeout su '{path}'")
            raise
        except Exception as e:
            log.debug(f"unrar t eccezione su '{path}': {e}")

    # Fallback / 7z nativo: 7z t, poi lsar -t (RAR senza unrar né il RAR di 7z, come su Debian)
    try:
        if run_tool(['7z', 't', path], capture_output=True, timeout=TIMEOUT_CONTROLLO).returncode == 0:
            return True
    except subprocess.TimeoutExpired:
        log.warning(f"check_integrity 7z timeout su '{path}'")
        raise
    except Exception as e:
        log.debug(f"check_integrity 7z errore su '{path}': {e}")
    try:
        return run_tool(['lsar', '-t', path], capture_output=True, timeout=TIMEOUT_CONTROLLO).returncode == 0
    except FileNotFoundError:
        return False
    except subprocess.TimeoutExpired:
        raise
    except Exception as e:
        log.warning(f"check_integrity lsar errore su '{path}': {e}")
        return False

# --- ESTRAZIONE ARCHIVI ---

def _extract_with_tools(path, dest):
    """Estrae tutto con unrar, se no con 7z, se no con unar (libero: i RAR su Debian). True se uno riesce."""
    try:
        res = run_tool(['unrar', 'x', '-y', path, dest + os.sep],
                             capture_output=True, timeout=600)
        if res.returncode == 0:
            log.info("  unrar x: OK")
            return True
        log.warning(f"  unrar x: rc={res.returncode}, "
                    f"stderr={res.stderr.decode(errors='replace')[:200]}")
    except FileNotFoundError:
        log.debug("  unrar non trovato, uso 7z x")
    except subprocess.TimeoutExpired:
        log.error(f"  unrar x: TIMEOUT su '{path}'")
    except Exception as e:
        log.warning(f"  unrar x eccezione: {e}")
    try:
        res = run_tool(['7z', 'x', '-y', f'-o{dest}', path],
                             capture_output=True, timeout=600)
        if res.returncode == 0:
            log.info("  7z x: OK")
            return True
        log.warning(f"  7z x: rc={res.returncode}, "
                    f"stderr={res.stderr.decode(errors='replace')[:200]}")
    except subprocess.TimeoutExpired:
        log.error(f"  7z x: TIMEOUT su '{path}'")
        return False
    except Exception as e:
        log.warning(f"  7z x eccezione: {e}")
    try:
        res = run_tool(['unar', '-o', dest, '-f', '-D', '-q', path], capture_output=True, timeout=600)
        if res.returncode == 0:
            log.info("  unar: OK")
            return True
        log.error(f"  unar: rc={res.returncode}, stderr={res.stderr.decode(errors='replace')[:200]}")
    except FileNotFoundError:
        log.error(f"  Nessun programma ha estratto '{os.path.basename(path)}' (unrar, 7z; unar non c'è)")
    except Exception as e:
        log.error(f"  unar eccezione: {e}")
    return False

def _extract_epub(path, dest, progress_cb=None):
    """Pagine dell'EPUB nell'ordine dello spine, come 0001.ext, 0002.ext…"""
    pages = epub_pages(path)
    with zipfile.ZipFile(path) as z:
        for i, name in enumerate(pages):
            ext = os.path.splitext(name)[1].lower()
            with open(os.path.join(dest, f"{i + 1:04d}{ext}"), "wb") as f:
                f.write(z.read(name))
            if progress_cb:
                progress_cb(i + 1, len(pages))
    log.info(f"  EPUB: {len(pages)} pagine estratte nell'ordine di lettura")
    return bool(pages)

def _recupera(path, dest):
    """Archivio rovinato: le pagine che si leggono. ZIP una per una (salta le rovinate),
    RAR con unrar -kb (tiene anche la pagina troncata). "recuperato" se è uscito qualcosa."""
    try:
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                try:
                    z.extract(info, dest)
                except Exception as e:
                    log.warning(f"  recupero: '{info.filename}' rovinata, saltata ({e})")
                    # il nome viene dall'archivio («../x», «C:\x»): si cancella solo dentro dest
                    rotta, base = os.path.realpath(os.path.join(dest, info.filename)), os.path.realpath(dest)
                    try:
                        dentro = os.path.commonpath([rotta, base]) == base
                    except ValueError:                # Windows: un altro disco
                        dentro = False
                    if dentro and os.path.isfile(rotta):
                        os.remove(rotta)
    except zipfile.BadZipFile:
        try:
            run_tool(['unrar', 'x', '-kb', '-y', path, dest + os.sep], capture_output=True, timeout=600)
        except Exception as e:
            log.warning(f"  recupero con unrar non riuscito: {e}")
    return "recuperato" if any(files for _r, _d, files in os.walk(dest)) else False


def extract_archive(path, dest, progress_cb=None, recupera=False):
    """
    Estrae l'intero archivio (pagine + ComicInfo.xml) in `dest`, usando il
    formato REALE del file. Per i PDF estrae/renderizza le pagine.
    `recupera`: se l'archivio è rovinato, estrae le pagine che si leggono (Ripara).
    """
    fmt = formato_effettivo(path)
    real_fmt = detect_real_format(path)
    ext = os.path.splitext(path)[1].lower()
    if fmt == 'pdf':
        if not HAS_PDF:
            log.error("  PDF: PyMuPDF non disponibile")
            return False
        return extract_pdf_pages(path, dest, progress_cb) > 0
    if ext == '.epub':
        return _extract_epub(path, dest, progress_cb)
    if real_fmt and real_fmt != ext.lstrip('.') and not (real_fmt == 'zip' and ext == '.cbz') \
            and not (real_fmt == 'rar' and ext == '.cbr'):
        _format_mismatch_log(path, ext, real_fmt)
    if fmt == 'zip':
        try:
            with zipfile.ZipFile(path, 'r') as z:
                z.extractall(dest)
            log.info("  ZIP: extractall completato")
            return True
        except zipfile.BadZipFile:
            log.warning(f"  ZIP fallito — il file è {real_fmt or 'sconosciuto'}, provo unrar/7z")
        except Exception as e:
            log.error(f"  ZIP extractall errore: {e}")
    if _extract_with_tools(path, dest):
        return True
    if recupera:
        log.warning("  Archivio rovinato: recupero le pagine che si leggono")
        return _recupera(path, dest)
    return False
