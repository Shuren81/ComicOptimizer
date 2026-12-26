"""Creazione e verifica dei CBZ, ComicInfo.xml."""

import os
import re
import xml.etree.ElementTree as ET
import zipfile

from .archives import formato_effettivo
from .comicinfo import CARATTERI_VIETATI_XML, normalizza_lingua, ordina_campi, pulisci_numero
from .epub import epub_meta
from .config import APP_VERSION
from .logsetup import log
from .utils import is_page_file
from .lingua import tr

# --- COMICINFO / STATO CBZ ---

CBZ_MARK = f"ComicOptimizer {APP_VERSION}"

# campi della finestra Info: ruolo (come nella Rinomina) → elemento di ComicInfo.xml
INFO_FIELDS = (("titolo", "Series"), ("num", "Number"), ("sottotitolo", "Title"), ("anno", "Year"),
               ("autore", "Writer"), ("editore", "Publisher"), ("edizione", "Format"),
               ("lingua", "LanguageISO"), ("disegnatore", "Penciller"), ("volume", "Volume"),
               ("arco", "StoryArc"), ("personaggi", "Characters"), ("team", "Teams"),
               ("totale", "Count"), ("trama", "Summary"), ("isbn", "GTIN"))
def _set_info(root, info):
    """Scrive i campi della finestra Info: un campo vuoto toglie l'elemento; gli altri restano."""
    for role, tag in INFO_FIELDS:
        if role not in info:
            continue
        value = CARATTERI_VIETATI_XML.sub("", str(info[role])).strip()   # stesse regole di scrivi_cbz
        if tag == "LanguageISO":
            value = normalizza_lingua(value) or value
        elif tag == "Number":
            value = pulisci_numero(value)
        el = root.find(tag)
        if not value:
            if el is not None:
                root.remove(el)
            continue
        if el is None:
            el = ET.SubElement(root, tag)
        el.text = value
    if "manga" in info:
        el = root.find("Manga")
        if not info["manga"]:
            if el is not None:
                root.remove(el)
        elif el is None or not (el.text or "").startswith("Yes"):
            if el is None:
                el = ET.SubElement(root, "Manga")
            el.text = "YesAndRightToLeft"            # i manga si leggono da destra a sinistra
    ordina_campi(root)


def read_comicinfo(path):
    """{ruolo: valore, "manga": bool} dal ComicInfo.xml di un CBZ o di una cartella; {} se non c'è
    o non si legge. Per un EPUB, le info del content.opf.
    shortcut: CBR e PDF non vengono letti (si parte dal nome), da fare se servisse."""
    if path.lower().endswith('.epub'):
        info = epub_meta(path)
        return info if any(v for k, v in info.items() if k != "manga") else {}
    try:
        if os.path.isdir(path):
            ci = next((e.path for e in os.scandir(path) if e.is_file()
                       and e.name.lower() == "comicinfo.xml"), None)
            if not ci:
                return {}
            with open(ci, "rb") as f:
                raw = f.read()
        else:
            with zipfile.ZipFile(path) as z:
                name = next((n for n in z.namelist() if os.path.basename(n).lower() == "comicinfo.xml"), None)
                if not name:
                    return {}
                raw = z.read(name)
        root = ET.fromstring(raw)
    except Exception:
        return {}
    out = {role: (root.findtext(tag) or "").strip() for role, tag in INFO_FIELDS}
    out["manga"] = (root.findtext("Manga") or "").startswith("Yes")
    return out


def build_comicinfo(path, page_count, edited=False, title=None, info=None):
    """
    Restituisce i byte di ComicInfo.xml da inserire nel nuovo CBZ.
    Se il numero di pagine è cambiato (o le pagine sono state riordinate
    nell'editor) aggiorna <PageCount> e rimuove <Pages>, che non sarebbe più valido.
    Con `title` (unione di più fumetti) imposta <Title> e rimuove <Number>.
    Con `info` (finestra Info) scrive quei campi; senza `path` crea un ComicInfo nuovo.
    """
    if path is None:
        root = ET.Element("ComicInfo")
        ET.SubElement(root, "PageCount").text = str(page_count)
        _set_info(root, info or {})
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with open(path, "rb") as f:
        raw = f.read()
    try:
        root = ET.fromstring(raw)
        pc = root.find("PageCount")
        pages = root.find("Pages")
        pc_wrong = pc is not None and (pc.text or "").strip() != str(page_count)
        pages_wrong = pages is not None and (edited or len(pages) != page_count)
        if title is not None:
            t = root.find("Title")
            if t is None:
                t = ET.SubElement(root, "Title")
            t.text = title
            num = root.find("Number")
            if num is not None:
                root.remove(num)
        elif not pc_wrong and not pages_wrong and not info:
            return raw
        if pc_wrong:
            pc.text = str(page_count)
        if pages_wrong:
            root.remove(pages)
        if info:
            _set_info(root, info)
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)
    except Exception as e:
        if info:                                      # illeggibile: se ne scrive uno nuovo con le info
            log.warning(f"  ComicInfo.xml non analizzabile ({e}): sostituito con le info nuove")
            return build_comicinfo(None, page_count, info=info)
        log.warning(f"  ComicInfo.xml non analizzabile ({e}): copiato così com'è")
        return raw

def cbz_status(path):
    """3 = convertito in WebP (o in JPG con «Converti in JPG»), 1 = CBZ valido. Solleva eccezione se non è uno ZIP."""
    with zipfile.ZipFile(path, 'r') as z:
        comment = z.comment or b""
        if comment.startswith(b"ComicOptimizer") and (b"webp" in comment or b" jpg" in comment):
            return 3
        imgs = [n for n in z.namelist() if is_page_file(n)]
        return 3 if imgs and all(n.lower().endswith('.webp') for n in imgs) else 1

def scelto_jpg(path):
    """Messo in JPG con «Converti in JPG»: resta così finché non si chiede il WebP proprio per lui."""
    try:
        with zipfile.ZipFile(path) as z:
            return z.comment.startswith(b"ComicOptimizer") and b" jpg" in z.comment
    except (OSError, zipfile.BadZipFile):
        return False


def gia_convertito(path, webp, qualita, lato, grigi, ricomprimi):
    """Rifare la conversione non migliorerebbe niente? Lo dice il commento dello ZIP, dove dalla 3.17 si
    scrivono i parametri ("ComicOptimizer 3.17.0 webp q=85 lato=2388 grigi=0"): qualità uguale o più bassa,
    lato uguale o più piccolo (rifarla più grande non ridà i dettagli). Senza parametri (CBZ di prima):
    solo se le pagine sono tutte WebP, stanno nel lato e «Ricomprimi» è spento.
    `webp` False: «Converti in scala di grigi» (grigi 2), già fatta se il commento dice grigi=2.
    `webp` "jpg": solo se il commento dice JPG (la qualità non conta: le pagine già JPG si copiano)."""
    try:
        with zipfile.ZipFile(path) as z:
            commento = (z.comment or b"").decode(errors="ignore")
            fatti = {k: int(v) for k, v in re.findall(r"\b(q|lato|grigi)=(\d+)", commento)} \
                if commento.startswith("ComicOptimizer") else {}
            if not webp:
                return fatti.get("grigi", 0) >= 2
            lato_ok = not lato or 0 < fatti.get("lato", 0) <= lato
            if webp == "jpg":
                return " jpg q=" in commento and fatti.get("grigi", 0) >= grigi and lato_ok
            if " webp q=" in commento:
                return fatti["q"] <= qualita and fatti.get("grigi", 0) >= grigi and lato_ok
            pagine = [n for n in z.namelist() if is_page_file(n)]
            if ricomprimi or grigi or not pagine or not all(n.lower().endswith(".webp") for n in pagine):
                return False
            if lato:
                from PIL import Image
                for n in pagine:
                    with z.open(n) as f, Image.open(f) as img:   # solo l'intestazione
                        if max(img.size) > lato:
                            return False
            return True
    except Exception:
        return False


def file_status(path):
    """
    Stato di un fumetto integro, dal formato REALE (non dall'estensione):
    0 = da sistemare (PDF, RAR, cartella, ZIP illeggibile, altro), 1 = CBZ ok, 3 = convertito.
    Unica regola, usata sia all'importazione sia nell'analisi.
    """
    if os.path.isdir(path) or path.lower().endswith('.epub'):
        return 0                                      # un EPUB è uno ZIP, ma non un CBZ
    if formato_effettivo(path) == 'zip':
        try:
            return cbz_status(path)
        except Exception as e:
            log.debug(f"file_status: '{os.path.basename(path)}' non leggibile come ZIP: {e}")
    return 0

def verify_cbz(path, expected_pages):
    """Controlla il CBZ appena creato PRIMA di toccare l'originale."""
    with zipfile.ZipFile(path, 'r') as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError(tr("archivio creato corrotto ('{nome}')", nome=bad))
        n = sum(1 for name in z.namelist() if is_page_file(name))
    if n != expected_pages:
        raise RuntimeError(tr("il nuovo archivio ha {n} pagine invece di {attese}", n=n, attese=expected_pages))
