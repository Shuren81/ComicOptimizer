"""Doppioni: i «possibili doppioni» (lo stesso fumetto in file diversi, es. JPG e WebP), riconosciuti dall'aspetto
di tre pagine, e le copie che l'utente ha scelto di tenere tutte."""
import io
import json
import os
import tempfile
import threading
import zipfile

from PIL import Image, ImageStat

from . import history
from .archives import formato_effettivo, get_archive_file_list
from .cbz import read_comicinfo
from .images import dritta
from .logsetup import log
from .utils import get_natural_sort_key, is_page_file, run_tool, tools_stopped

DALLA_FINE = (4, 7, 10)   # quali pagine: contate dalla fine, le copertine aggiunte davanti non le spostano
SOGLIA = 7                # bit diversi su 64. Provato su 265 fumetti veri: stesso fumetto al massimo 6, diversi almeno 20
PAGINE_DIVERSE = 10       # un volume che finisce con le pagine dell'ultimo albo non è un suo doppione
PIATTA = 5                # contrasto sotto il quale una pagina (bianca, nera) non dice niente

IMPRONTE = {}             # percorso → [dimensione, data, quante pagine, [impronta o None, …]]
TENUTE = []               # gruppi di percorsi da tenere: [[percorso, dimensione, data], …]
_letti = []
_blocco = threading.Lock()


def _file(nome):
    return os.path.join(os.path.dirname(os.path.abspath(history.HISTORY_PATH)), nome)


def _leggi(nome, vuoto):
    try:
        with open(_file(nome), encoding="utf-8") as f:
            dati = json.load(f)
        return dati if isinstance(dati, type(vuoto)) else vuoto
    except (OSError, ValueError) as e:
        if not isinstance(e, FileNotFoundError):
            log.warning(f"{nome} non letto: {e}")
        return vuoto


def _scrivi(nome, dati):
    tmp = _file(nome) + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dati, f, ensure_ascii=False)
        os.replace(tmp, _file(nome))
    except OSError as e:
        log.warning(f"{nome} non salvato: {e}")


def carica():
    """Una volta sola: impronte e scelte salvate."""
    with _blocco:
        if not _letti:
            _letti.append(True)
            IMPRONTE.update(_leggi("impronte.json", {}))
            TENUTE.extend(_leggi("copie.json", []))


def _chiave(p):
    """[dimensione, data] del file; None se non c'è."""
    try:
        st = os.stat(p)
    except OSError:
        return None
    return [st.st_size, st.st_mtime_ns]


def _sparito(p):
    """Non c'è più, ma la sua cartella sì (un disco staccato tornerà)."""
    return not os.path.exists(p) and os.path.isdir(os.path.dirname(p))


def salva_impronte():
    _scrivi("impronte.json", {p: v for p, v in list(IMPRONTE.items()) if not _sparito(p)})


# --- l'aspetto delle pagine ---

def _pagine(path, nomi):
    """I byte di quelle pagine, nell'ordine; [] se non si leggono tutte."""
    if formato_effettivo(path) == 'zip':
        with zipfile.ZipFile(path) as z:
            return [z.read(n) for n in nomi]
    with tempfile.TemporaryDirectory() as tmp:
        for comando in (['unrar', 'x', '-y', '--', path, *nomi, tmp + os.sep],
                        ['7z', 'x', '-y', f'-o{tmp}', '-spd', '--', path, *nomi],
                        ['unar', '-o', tmp, '-f', '-D', '-q', path, *nomi]):
            try:
                run_tool(comando, capture_output=True, timeout=60)
            except FileNotFoundError:
                continue
            trovate = sorted((os.path.join(r, f) for r, _d, fs in os.walk(tmp) for f in fs if is_page_file(f)),
                             key=get_natural_sort_key)
            if len(trovate) == len(nomi):
                dati = []
                for t in trovate:
                    with open(t, "rb") as f:
                        dati.append(f.read())
                return dati
    return []


def _aspetto(dati):
    """64 bit: ogni punto della pagina ridotta a 9×8 è più chiaro di quello alla sua destra? Quasi uguale fra JPG
    e WebP e con le pagine rimpicciolite. None per una pagina senza disegno."""
    grigia = dritta(Image.open(io.BytesIO(dati))).convert("L")
    if ImageStat.Stat(grigia.resize((64, 64))).stddev[0] < PIATTA:
        return None
    g = grigia.resize((9, 8), Image.Resampling.LANCZOS).tobytes()
    return sum((g[y * 9 + x] > g[y * 9 + x + 1]) << (y * 8 + x) for y in range(8) for x in range(8))


def impronta(path):
    """[quante pagine, [aspetto, …]]; senza aspetti se non si può dire (PDF, cartella, pochi fogli, illeggibile)."""
    if os.path.isdir(path) or path.lower().endswith(".pdf"):
        return [0, []]
    try:
        nomi = get_archive_file_list(path)
        if len(nomi) <= max(DALLA_FINE):
            return [len(nomi), []]
        scelte = [nomi[-1 - k] for k in sorted(DALLA_FINE, reverse=True)]   # in ordine di pagina
        return [len(nomi), [_aspetto(d) for d in _pagine(path, scelte)]]
    except Exception as e:                            # un fumetto strano non ferma gli altri
        log.debug(f"Aspetto delle pagine non letto '{path}': {e}")
        return [0, []]


def nota(p):
    """True se l'impronta di `p` c'è e il file non è cambiato."""
    v = IMPRONTE.get(p)
    return bool(v) and v[:2] == _chiave(p)


def prendi(p):
    """Legge l'impronta di `p` e la ricorda."""
    chiave = _chiave(p)
    trovata = chiave and impronta(p)
    if trovata and not tools_stopped():               # fermato a metà: non vale
        IMPRONTE[p] = [*chiave, *trovata]


def segui(paths):
    """File spostati o rinominati (anche fuori dal programma): stessa dimensione e data di uno sparito."""
    carica()
    nuovi = [p for p in paths if p not in IMPRONTE] if IMPRONTE or TENUTE else []
    with _blocco:
        tenuti = {m[0] for g in TENUTE for m in g}
        persi = {}
        for m in (m for g in TENUTE for m in g):
            chiave = _chiave(m[0])
            if chiave:
                m[1:] = chiave                        # il file è cambiato (info salvate): si aggiorna
            elif _sparito(m[0]):
                persi.setdefault((m[1], m[2]), []).append(m)
        spariti = {(v[0], v[1]): v for p, v in list(IMPRONTE.items()) if _sparito(p)}
        spostati = 0
        for p in (paths if persi else nuovi if spariti else ()):
            chiave = tuple(_chiave(p) or ())
            if chiave in spariti and p not in IMPRONTE:
                IMPRONTE[p] = spariti[chiave]
            if persi.get(chiave) and p not in tenuti:
                persi[chiave].pop()[0] = p
                spostati += 1
    if spostati:
        _salva_tenute()


def _simili(a, b):
    if abs(a[2] - b[2]) > PAGINE_DIVERSE:
        return False
    coppie = [(x, y) for x, y in zip(a[3], b[3]) if x is not None and y is not None]
    return len(coppie) >= 2 and all((x ^ y).bit_count() <= SOGLIA for x, y in coppie)


def _altra_edizione(a, b):
    """Le info dicono che sono due fumetti: numero, editore o lingua diversi (se ci sono in tutti e due)."""
    return any(a.get(c) and b.get(c) and a[c].lower().lstrip("0") != b[c].lower().lstrip("0")
               for c in ("num", "editore", "lingua"))


def coppie_simili(paths, cercati=None):
    """Le coppie (cercato, simile) dentro `paths`; `cercati`: solo i loro simili (di partenza tutti)."""
    noti = [p for p in paths if len(IMPRONTE.get(p, (0,) * 4)[3] or ()) == len(DALLA_FINE)]
    # con al massimo 7 bit diversi uno degli 8 byte è uguale: si confrontano solo quelli con un byte in comune.
    # Bastano le prime due pagine: ne devono combaciare almeno due su tre
    def cassetti(p):
        return [(n, k, h >> (8 * k) & 255) for n, h in enumerate(IMPRONTE[p][3][:2]) if h is not None for k in range(8)]
    indice = {}
    for p in noti:
        for c in cassetti(p):
            indice.setdefault(c, []).append(p)
    info, coppie, viste = {}, [], set()

    def leggi(p):
        if p not in info:
            info[p] = read_comicinfo(p)
        return info[p]
    for p in noti if cercati is None else cercati:
        if len(IMPRONTE.get(p, (0,) * 4)[3] or ()) != len(DALLA_FINE):
            continue
        for q in {q for c in cassetti(p) for q in indice.get(c, ())}:
            if q == p or (q, p) in viste or not _simili(IMPRONTE[p], IMPRONTE[q]):
                continue
            viste.add((p, q))
            if not tenute_insieme(p, q) and not _altra_edizione(leggi(p), leggi(q)):
                coppie.append((p, q))
    return coppie


def gruppi(coppie):
    """Le coppie messe insieme: [[a, b, c], …], in ordine di nome."""
    capo = {}

    def trova(p):
        while capo.setdefault(p, p) != p:
            p = capo[p]
        return p
    for a, b in coppie:
        capo[trova(a)] = trova(b)
    insieme = {}
    for p in capo:
        insieme.setdefault(trova(p), []).append(p)
    return sorted((sorted(g, key=get_natural_sort_key) for g in insieme.values()), key=lambda g: get_natural_sort_key(g[0]))


# --- «Tieni tutte le copie» ---

def _salva_tenute():
    _scrivi("copie.json", TENUTE)


def tenute_insieme(p, q):
    return any({p, q} <= {m[0] for m in g} for g in TENUTE)


def e_tenuta(p):
    return any(m[0] == p for g in TENUTE for m in g)


def tieni(paths):
    """Queste copie non sono più segnate come doppioni l'una dell'altra."""
    carica()
    with _blocco:
        TENUTE.append([[p, *(_chiave(p) or (0, 0))] for p in paths])
    _salva_tenute()


def segnala_di_nuovo(paths):
    with _blocco:
        TENUTE[:] = [g for g in ([m for m in g if m[0] not in paths] for g in TENUTE) if len(g) > 1]
    _salva_tenute()


def rinominati(coppie):
    """Dopo uno spostamento o una rinomina del programma: impronte e scelte seguono il file (o la cartella)."""
    carica()
    toccate = False
    with _blocco:
        for vecchio, nuovo in coppie:
            dentro = vecchio + os.sep
            for g in TENUTE:
                for m in g:
                    if m[0] == vecchio or m[0].startswith(dentro):
                        m[0] = nuovo + m[0][len(vecchio):]
                        toccate = True
            if vecchio in IMPRONTE:
                IMPRONTE[nuovo] = IMPRONTE.pop(vecchio)
    if toccate:
        _salva_tenute()
