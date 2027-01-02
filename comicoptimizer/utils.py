"""Funzioni di utilità: cestino, 7z/unrar, nomi, cartelle temporanee, formattazione."""

import faulthandler
import html
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time

from contextlib import contextmanager

from . import config
from .config import IS_MAC, IS_WIN, RES_DIR, TMP_PREFIX
from .logsetup import log
from .lingua import tr


def _senza_cestino(path):
    """Windows: file su un disco di rete (NAS, unità mappata, \\\\server\\…) o rimovibile (chiavetta, scheda SD),
    che non ha cestino."""
    if not IS_WIN:
        return False
    try:
        import ctypes
        root = os.path.splitdrive(os.path.abspath(path))[0] + "\\"
        return ctypes.windll.kernel32.GetDriveTypeW(root) in (2, 4)     # DRIVE_REMOVABLE, DRIVE_REMOTE
    except Exception as e:
        log.warning(f"Tipo di disco non riconosciuto per '{path}': {e}")
        return True                                   # nel dubbio non si cestina: il file resta


# --- FILE OCCUPATI O DI SOLA LETTURA (Windows) ---

def riprova(azione, *argomenti, secondi=10):
    """Su Windows l'antivirus o il disco di rete tengono aperti per un attimo i file appena scritti: si insiste."""
    scade = time.monotonic() + secondi
    while True:
        try:
            return azione(*argomenti)
        except PermissionError:
            if not IS_WIN or time.monotonic() > scade:
                raise
            time.sleep(0.25)


@contextmanager
def scrivibile(path):
    """Windows non cancella e non sostituisce un file di sola lettura: qui dentro si può. Se non riesce, torna com'era."""
    modo = os.stat(path).st_mode if IS_WIN and os.path.isfile(path) else stat.S_IWRITE
    protetto = not modo & stat.S_IWRITE
    if protetto:
        os.chmod(path, modo | stat.S_IWRITE)
    try:
        yield
    except OSError:
        if protetto:
            os.chmod(path, modo)
        raise


# --- CESTINO (cross-platform) ---
def _trash_file_cross_platform(path):
    """
    Sposta il file nel cestino in modo cross-platform.
    Prova send2trash se disponibile, altrimenti fallback per piattaforma.
    False se non si può: il file resta dov'è (mai cancellazioni definitive).
    """
    path = os.path.normpath(path)                     # Windows: Qt dà «C:/Fumetti», che send2trash non trova
    # su un disco di rete o una chiavetta Windows "cestina" cancellando per sempre e in silenzio
    if _senza_cestino(path):
        log.warning(f"Disco senza cestino (di rete o rimovibile): '{path}' resta al suo posto")
        return False
    try:
        import send2trash
        send2trash.send2trash(path)
        return True
    except ImportError:
        pass
    except Exception as e:
        # Prima un errore qui mandava in crash l'app (eccezione non gestita in uno slot Qt)
        log.warning(f"send2trash non riuscito su '{path}': {e} — provo il metodo di sistema")
    if sys.platform.startswith("linux"):
        try:
            res = subprocess.run(['gio', 'trash', path], capture_output=True, timeout=10)
            if res.returncode == 0:
                return True
            res2 = subprocess.run(['trash-put', path], capture_output=True, timeout=10)
            return res2.returncode == 0
        except Exception as e:
            log.error(f"Impossibile cestinare '{path}': {e}")
            return False
    elif sys.platform == "darwin":
        try:
            # il percorso va come argomento, mai dentro il testo dello script (nomi con " o comandi)
            res = subprocess.run(['osascript', '-e', 'on run argv',
                                  '-e', 'tell application "Finder" to delete POSIX file (item 1 of argv)',
                                  '-e', 'end run', path], capture_output=True, timeout=10)
            return res.returncode == 0
        except Exception as e:
            log.error(f"Impossibile cestinare '{path}': {e}")
            return False
    elif sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            class SHFILEOPSTRUCT(ctypes.Structure):
                _fields_ = [
                    ("hwnd",                  wintypes.HWND),
                    ("wFunc",                 wintypes.UINT),
                    ("pFrom",                 wintypes.LPCWSTR),
                    ("pTo",                   wintypes.LPCWSTR),
                    ("fFlags",                wintypes.WORD),
                    ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings",         wintypes.LPVOID),
                    ("lpszProgressTitle",     wintypes.LPCWSTR),
                ]
            op = SHFILEOPSTRUCT()
            op.wFunc = 3        # FO_DELETE
            op.pFrom = path + "\0"
            op.fFlags = 0x0040  # FOF_ALLOWUNDO
            return ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0
        except Exception as e:
            log.error(f"Impossibile cestinare '{path}': {e}")
            return False
    return False

# --- PROGRAMMI ESTERNI (7z, unrar) ---

_TOOL_CACHE = {}

def find_tool(name):
    """
    Trova 7z/unrar: prima quello incluso nell'exe (cartella bin), poi il PATH,
    poi (su Windows) le cartelle di installazione standard. None se assente.
    """
    if name in _TOOL_CACHE:
        return _TOOL_CACHE[name]
    exe = name + (".exe" if IS_WIN else "")
    candidates = [os.path.join(RES_DIR, "bin", exe)]
    found = shutil.which(name)
    if found:
        candidates.append(found)
    if IS_WIN:
        for env in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(env)
            if base:
                candidates.append(os.path.join(base, "7-Zip" if name == "7z" else "WinRAR",
                                               "7z.exe" if name == "7z" else "UnRAR.exe"))
    if name == "7z" and not IS_WIN:
        candidates.append(shutil.which("7zz"))        # 7-Zip ufficiale (Mac, e Fedora con «7zip») a volte ha solo 7zz
    if IS_MAC:
        # un'app aperta dal Finder non ha Homebrew nel PATH
        names = [name, "7zz"] if name == "7z" else [name]
        candidates += [os.path.join(d, n) for d in ("/opt/homebrew/bin", "/usr/local/bin") for n in names]
    path = next((c for c in candidates if c and os.path.isfile(c)), None)
    _TOOL_CACHE[name] = path
    return path

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

class Aborted(Exception):
    """Lavoro fermato dall'utente con Stop."""


_RUNNING = {}                    # thread → processi 7z/unrar in corso, per poterli fermare (Stop)
_STOPPED = set()                 # thread fermati: non avviano altri 7z/unrar (es. 7z dopo unrar)
_RUNNING_LOCK = threading.Lock()


def allow_tools(thread_id):
    """Un lavoro nuovo su questo thread: può di nuovo usare 7z/unrar."""
    with _RUNNING_LOCK:
        _STOPPED.discard(thread_id)


def kill_tools(thread_id):
    """Ferma i 7z/unrar avviati da quel thread (Stop durante un'estrazione lunga) e gli impedisce
    di avviarne altri."""
    with _RUNNING_LOCK:
        _STOPPED.add(thread_id)
        procs = list(_RUNNING.get(thread_id, ()))
    for p in procs:
        _kill(p)


def tools_stopped():
    """True se questo thread è stato fermato con kill_tools."""
    with _RUNNING_LOCK:
        return threading.get_ident() in _STOPPED


def _kill(p):
    try:
        if IS_WIN:
            p.kill()
        else:                                         # tutto il gruppo, anche eventuali sotto-processi
            os.killpg(p.pid, signal.SIGKILL)
    except OSError:
        pass


def run_tool(cmd, **kw):
    """
    Come subprocess.run, ma cmd[0] ('7z' o 'unrar') viene risolto con find_tool
    e su Windows non si apre nessuna finestra di console.
    Il processo si può fermare da un altro thread con kill_tools (Stop).
    Solleva FileNotFoundError se il programma non c'è (gestito dai chiamanti).
    """
    exe = find_tool(cmd[0])
    if not exe:
        raise FileNotFoundError(cmd[0])
    args = list(cmd[1:])
    # mai fermarsi a chiedere una password: un archivio protetto deve fallire subito
    if cmd[0] in ("unar", "lsar"):
        args[0:0] = ["-p", "ComicOptimizer"]
    else:
        args.insert(1, "-p-" if cmd[0] == "unrar" else "-pComicOptimizer")
    kw.setdefault("stdin", subprocess.DEVNULL)
    if IS_WIN and cmd[0] == "7z" and args and args[0] == "l":
        args.insert(1, "-sccUTF-8")   # nomi con accenti corretti nell'elenco
    if IS_WIN:
        kw.setdefault("creationflags", _NO_WINDOW)
    else:
        kw.setdefault("start_new_session", True)      # gruppo di processi proprio: lo Stop lo ferma intero
    timeout = kw.pop("timeout", None)
    if kw.pop("capture_output", False):
        kw["stdout"] = kw["stderr"] = subprocess.PIPE
    me = threading.get_ident()
    with _RUNNING_LOCK:
        if me in _STOPPED:
            raise Aborted()
    with subprocess.Popen([exe] + args, **kw) as p:
        with _RUNNING_LOCK:
            _RUNNING.setdefault(me, set()).add(p)
        try:
            out, err = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill(p)
            p.communicate()
            raise
        finally:
            with _RUNNING_LOCK:
                _RUNNING[me].discard(p)
    return subprocess.CompletedProcess([exe] + args, p.returncode, out, err)

# --- UTILITY ---

def dialogo_file(apri, *argomenti):
    """Una finestra di sistema per scegliere file o cartelle (`apri`: QFileDialog.get…). Su Windows Esplora file
    solleva e gestisce da sé eccezioni che faulthandler scambia per crash: migliaia di righe nel log."""
    if not (IS_WIN and config.CRASH_LOG):
        return apri(*argomenti)
    faulthandler.disable()
    try:
        return apri(*argomenti)
    finally:
        faulthandler.enable(config.CRASH_LOG)


# Estensioni delle pagine: UNA sola lista usata ovunque (prima erano due liste
# diverse e le GIF/BMP/TIFF venivano impacchettate ma non contate).
PAGE_EXTS = ('.jpg', '.jpeg', '.jfif', '.jpe', '.png', '.webp', '.gif', '.bmp', '.tif', '.tiff', '.avif',
             '.jp2', '.j2k', '.jpx', '.jpf', '.j2c',   # JPEG 2000
             '.jxl')   # JPEG XL

def get_natural_sort_key(s):
    # isascii: «²» per isdigit() è una cifra, ma int() non la legge
    return [int(text) if text.isascii() and text.isdigit() else text.lower() for text in re.split('([0-9]+)', s)]

_JUNK_NAMES = (".ds_store", "thumbs.db", "ehthumbs.db", "desktop.ini")

def is_junk_file(path):
    name = os.path.basename(path)
    return name.startswith("._") or name.lower() in _JUNK_NAMES or "__macosx" in path.lower()

def is_page_file(name):
    return name.lower().endswith(PAGE_EXTS) and not is_junk_file(name)

def is_comicinfo(name):
    return os.path.basename(name).lower() == "comicinfo.xml"

def make_temp_dir():
    return tempfile.mkdtemp(prefix=TMP_PREFIX)

def cleanup_stale_temp(max_age_hours=6):
    """Rimuove le cartelle temporanee rimaste da sessioni chiuse male."""
    base = tempfile.gettempdir()
    limit = time.time() - max_age_hours * 3600
    removed = 0
    try:
        for name in os.listdir(base):
            full = os.path.join(base, name)
            if name.startswith(TMP_PREFIX) and os.path.isdir(full):
                try:
                    if os.path.getmtime(full) < limit:
                        shutil.rmtree(full, ignore_errors=True)
                        removed += 1
                except OSError:
                    pass
    except OSError:
        pass
    if removed:
        log.info(f"Pulizia avvio: rimosse {removed} cartelle temporanee orfane.")

def list_page_files(folder):
    """Tutte le pagine (immagini) sotto `folder`, in ordine naturale."""
    pages = [
        os.path.join(r, f)
        for r, _, fs in os.walk(folder)
        for f in fs
        if is_page_file(os.path.join(r, f))
    ]
    pages.sort(key=get_natural_sort_key)
    return pages

TRASH = "TRASH"    # cartella dei doppioni messi da parte (MainWindow.cestina_doppioni): la svuota l'utente


def cammina(folder):
    """I file sotto `folder`, sottocartelle comprese, senza quelli messi da parte in una cartella TRASH
    (tornerebbero fra i doppioni). Aperta di proposito, TRASH si legge come le altre."""
    for r, ds, fs in os.walk(folder):
        ds[:] = [d for d in ds if d != TRASH]
        for f in fs:
            yield os.path.join(r, f)


def percorso_in_trash(path, presi=()):
    """Dove va `path` nella cartella TRASH della sua libreria, con le stesse sottocartelle (fuori da una libreria:
    accanto). Mai un nome che c'è già, sul disco o fra i `presi` (normcase)."""
    from .library import in_libreria, librerie        # qui: library.py importa questo modulo
    radice = max((r for r in librerie() if in_libreria(path, r)), key=len, default=os.path.dirname(path))
    base, est = os.path.join(radice, TRASH, os.path.relpath(path, radice)), ""
    if not os.path.isdir(path):
        base, est = os.path.splitext(base)
    dest, n = base + est, 1
    while os.path.exists(dest) or os.path.normcase(dest) in presi:
        dest, n = f"{base}_{n}{est}", n + 1
    return dest


def in_trash(path):
    """Il cestino non c'è: nella cartella TRASH, se è abilitata. False se il file è rimasto dov'era."""
    if not config.opzione("lavoro/trash", False):
        return False
    dest = percorso_in_trash(path)
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        os.rename(path, dest)                         # stesso disco: o tutto o niente
    except OSError as e:
        log.warning(f"Non messo nella cartella TRASH '{path}': {e}")
        return False
    log.info(f"Messo nella cartella TRASH: '{dest}'")
    return True

# --- CARTELLE DI SOLE IMMAGINI ---

def is_image_folder(folder):
    """True se la cartella (sottocartelle comprese) contiene solo immagini.
    Spazzatura e ComicInfo.xml non contano; senza nessuna immagine è False."""
    has_page = False
    for r, _, fs in os.walk(folder):
        for f in fs:
            full = os.path.join(r, f)
            if is_page_file(full):
                has_page = True
            elif not (is_junk_file(full) or is_comicinfo(f)):
                return False
    return has_page

def list_folder_pages(folder, loose_last=False):
    """
    Pagine di una cartella di sole immagini, in ordine naturale e in profondità:
    prima le immagini della cartella, poi ogni sottocartella (e così via).
    `loose_last` mette le immagini sciolte della cartella principale in fondo.
    """
    pages, subs = [], []
    for e in sorted(os.scandir(folder), key=lambda e: get_natural_sort_key(e.name)):
        if e.is_dir():
            if not is_junk_file(e.path):
                subs += list_folder_pages(e.path)
        elif is_page_file(e.path):
            pages.append(e.path)
    return subs + pages if loose_last else pages + subs

def folder_subdirs(folder, pages):
    """Sottocartelle (relative) da cui vengono le pagine, nell'ordine delle pagine."""
    dirs = dict.fromkeys(os.path.relpath(os.path.dirname(p), folder) for p in pages)
    return [d for d in dirs if d != "."]

def folder_has_loose_and_subs(folder):
    """True se la cartella ha sia immagini sciolte sia sottocartelle con immagini."""
    pages = list_folder_pages(folder)
    loose = sum(1 for p in pages if os.path.dirname(p) == folder)
    return 0 < loose < len(pages)

def folder_comicinfo(folder):
    """ComicInfo.xml della sola cartella principale (quelli nelle sottocartelle si ignorano)."""
    return next((e.path for e in os.scandir(folder) if e.is_file() and is_comicinfo(e.name)), None)

def path_size(path):
    """Dimensione di un file, o di tutti i file di una cartella."""
    if os.path.isdir(path):
        return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(path) for f in fs)
    return os.path.getsize(path)

def cbz_target(path):
    """CBZ di destinazione: accanto all'originale (per una cartella: 'cartella.cbz')."""
    # una cartella non ha estensione: "Vol. 2" non deve diventare "Vol.cbz"
    return path + ".cbz" if os.path.isdir(path) else os.path.splitext(path)[0] + ".cbz"

# --- RINOMINA ---

_BAD_CHARS = re.compile(r'[\\/:*?"<>|]')

def clean_filename(name):
    """Nome di file valido su ogni sistema: i caratteri vietati diventano '_'."""
    return _BAD_CHARS.sub("_", name).strip()

def split_name(path):
    """(nome senza estensione, estensione); una cartella non ha estensione."""
    name = os.path.basename(path)
    return (name, "") if os.path.isdir(path) else os.path.splitext(name)

def find_comicinfo(folder):
    """Cerca ComicInfo.xml (qualsiasi maiuscolo/minuscolo) nella cartella estratta."""
    for r, _, fs in os.walk(folder):
        for f in fs:
            if is_comicinfo(f) and not is_junk_file(os.path.join(r, f)):
                return os.path.join(r, f)
    return None

def fmt_size(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}".replace(".", tr(","))
        n /= 1024

def elenco(voci, altri="… e altri {n}"):
    """L'elenco di file di un avviso, in HTML: «- », il nome in grassetto fino alla prima parentesi, al massimo 8.
    Ogni voce è un nome, o (nome, quello che gli va dopo)."""
    righe = []
    for voce in voci[:8]:
        nome, dopo = (voce, "") if isinstance(voce, str) else voce
        titolo = re.match(r".[^(]*", nome, re.S).group() if nome else ""
        righe.append(f"- <b>{html.escape(titolo)}</b>" + html.escape(nome[len(titolo):] + dopo).replace("\n", "<br>"))
    if len(voci) > 8:
        righe.append(html.escape(tr(altri, n=len(voci) - 8)))
    return "<br>".join(righe)


def avviso(testo, voci, **altro):
    """Il testo (normale) di un avviso, una riga vuota e l'`elenco`."""
    return html.escape(testo).replace("\n", "<br>") + "<br><br>" + elenco(voci, **altro)


def fmt_duration(sec):
    sec = int(sec)
    if sec < 60:
        return f"{sec} s"
    m, s = divmod(sec, 60)
    if m < 60:
        return f"{m} min {s} s"
    h, m = divmod(m, 60)
    return f"{h} h {m} min"

# --- WORKERS ---

_ARCHIVE_EXTS = ('.cbz', '.cbr', '.zip', '.rar', '.pdf', '.cb7', '.7z', '.cbt', '.epub')   # .cbt: un TAR, lo legge 7z



def comando_riavvio():
    """Il comando che riapre il programma: l'AppImage, l'eseguibile (Windows, Mac) o main.py dai sorgenti."""
    if os.environ.get("APPIMAGE"):
        return [os.environ["APPIMAGE"]]
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable] + sys.argv


# --- DIPENDENZE MANCANTI (Opzioni → Installa mancanti) ---

# nomi dei pacchetti per gestore; l'ordine conta: il primo gestore presente vince
PACCHETTI = {"apt": {"7z": "p7zip-full", "unrar": "unrar"},
             "dnf": {"7z": "7zip", "unrar": "unar"},   # Fedora 44: p7zip tolto; unrar solo con RPM Fusion
             "pacman": {"7z": "7zip", "unrar": "unrar"}}
LIBRERIE = {"pymupdf": "pymupdf", "send2trash": "send2trash", "bs4": "beautifulsoup4", "pillow_jxl": "pillow-jxl-plugin"}


def dipendenze_mancanti():
    """(programmi, librerie) che mancano. Su Windows e Mac basta 7z (legge anche i RAR); nell'app
    impacchettata le librerie Python sono incluse."""
    import importlib.util
    programmi = ["7z"] if IS_WIN or IS_MAC else ["7z", "unrar"]
    librerie = [] if getattr(sys, "frozen", False) else \
        [pip for modulo, pip in LIBRERIE.items() if importlib.util.find_spec(modulo) is None]
    mancanti = [p for p in programmi if not find_tool(p)]
    if "unrar" in mancanti and find_tool("unar") and find_tool("lsar"):   # unar legge i RAR al suo posto
        mancanti.remove("unrar")
    return mancanti, librerie


def apt_ha(nome):
    """False se apt non può installare il pacchetto (unrar su Debian, dove sta in non-free, spento di partenza)."""
    try:
        r = subprocess.run(["apt-cache", "policy", nome], capture_output=True, text=True, timeout=30,
                           env={**os.environ, "LC_ALL": "C"})
    except Exception:
        return True
    return "Candidate:" in r.stdout and "Candidate: (none)" not in r.stdout


def comandi_installazione(programmi, librerie, trova=shutil.which, ha=apt_ha):
    """I comandi per installare ciò che manca. None se servono programmi ma non c'è un gestore noto
    (Windows, Mac, Linux senza apt/dnf/pacman): allora si installano a mano."""
    comandi = [[sys.executable, "-m", "pip", "install", *librerie]] if librerie else []
    if not programmi:
        return comandi
    gestore = None if IS_WIN or IS_MAC else next((g for g in PACCHETTI if trova(g)), None)
    if not gestore:
        return None
    nomi = [PACCHETTI[gestore][p] for p in programmi]
    if gestore == "apt" and "unrar" in nomi and not ha("unrar"):
        nomi[nomi.index("unrar")] = "unar"            # libero (Debian main), legge anche i RAR5
    installa = ["-S", "--noconfirm"] if gestore == "pacman" else ["install", "-y"]
    return comandi + [["pkexec", gestore, *installa, *nomi]]   # pkexec: il sistema chiede la password
