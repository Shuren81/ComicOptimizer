"""Preparazione e conversione delle singole pagine (WebP, JPEG...)."""

import io
import os
import shutil

from PIL import Image, ImageChops, ImageOps

from .config import WEBP_MAX_SIDE, WEBP_QUALITY, opzione

try:
    import pillow_jxl
    pillow_jxl.Decoder                                # basta importarla: insegna a Pillow il JPEG XL
except ImportError:                                   # dai sorgenti può mancare: utils.LIBRERIE la propone
    pass


def webp_quality():
    """Qualità WebP scelta nelle Opzioni (Medio se mai scelta)."""
    return opzione("webp/qualita", WEBP_QUALITY)


def quanti_processi():
    """Pagine da preparare insieme: la scelta delle Opzioni, 0 = tutti i core meno uno, libero per l'interfaccia."""
    return opzione("lavoro/processi", 0) or max(1, (os.cpu_count() or 2) - 1)

# --- ELABORAZIONE PAGINE (eseguita in processi separati, su più core) ---

def dritta(img):
    """La pagina girata come dice il suo EXIF (foto, scansioni): salvandola di nuovo l'EXIF si perde."""
    try:
        return ImageOps.exif_transpose(img) if img.getexif().get(0x0112, 1) != 1 else img
    except Exception:                                 # EXIF rovinato: la pagina resta com'è
        return img


def per_qt(dati, lato=0):
    """I byte di una pagina da mostrare: JPEG 2000, JPEG XL e AVIF, che Qt non legge, diventano JPEG; il resto resta com'è.
    `lato`: basta una miniatura così grande (il JPEG 2000 si legge già rimpicciolito: molto più veloce)."""
    def leggi(riduci):
        with Image.open(io.BytesIO(dati)) as img:
            if img.format not in ("JPEG2000", "JXL", "AVIF"):
                return dati
            if riduci and img.format == "JPEG2000":
                img.reduce = riduci
            rgb = _to_saveable_rgb(dritta(img))
            if lato:
                rgb.thumbnail((lato, lato))
            uscita = io.BytesIO()
            rgb.save(uscita, "JPEG", quality=90)
        return uscita.getvalue()
    for riduci in (3, 0) if lato else (0,):           # non tutti i file hanno le versioni ridotte
        try:
            return leggi(riduci)
        except Exception:                             # rovinata, o non è un'immagine: se ne accorge chi la mostra
            pass
    return dati


def _to_saveable_rgb(img):
    """Porta qualsiasi modalità (CMYK, 16 bit, palette, alpha...) in RGB/L a 8 bit."""
    mode = img.mode
    if mode in ("RGB", "L"):
        return img
    if mode == "1":
        return img.convert("L")
    if mode.startswith("I;16") or mode in ("I", "F"):
        # 16/32 bit: riscala a 8 bit invece di "tagliare" (altrimenti pagina bianca)
        img = img.convert("I") if mode != "F" else img
        hi = img.getextrema()[1] or 1
        # 16 bit → dividi per 256; valori già a 8 bit restano uguali
        scale = 1.0 if hi <= 255 else (1 / 256 if hi <= 65535 else 255.0 / hi)
        return img.point(lambda v: v * scale).convert("L")
    if mode in ("RGBA", "LA", "PA") or (mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.getchannel("A"))
        return bg
    return img.convert("RGB")   # CMYK, YCbCr, LAB, P, ...

def e_grigia(img):
    """Pagina a colori che in realtà è in bianco e nero (R=G=B, come i JPEG a colori dei manga)?
    Tollera il rumore del JPEG; prima un controllo sulla miniatura, poi su tutta la pagina."""
    if img.mode == "L":
        return True
    for prova in (img.resize((max(1, img.width // 8), max(1, img.height // 8))), img):
        r, g, b = prova.convert("RGB").split()
        storto = ImageChops.lighter(ImageChops.difference(r, g), ImageChops.difference(g, b)).histogram()
        if sum(storto[13:]) > prova.width * prova.height / 1000:   # più di un pixel su mille colorato
            return False
    return True


def _da_ingrigire(src, grigi):
    """grigi 1: solo le pagine in bianco e nero (opzione); 2: tutte (AZIONI → Converti in scala di grigi)."""
    try:
        with Image.open(src) as img:
            img.load()
            rgb = _to_saveable_rgb(img)
            return rgb.mode != "L" and (grigi == 2 or e_grigia(rgb))
    except Exception:
        return False


def _salva_grigia(src, dst_base, src_ext, quality, forzata):
    """Senza WebP: la pagina in grigio nel suo formato (PNG se non è JPEG/PNG/WebP). Solo se pesa meno,
    o se è richiesta per tutte le pagine. Restituisce il file scritto o None."""
    formato = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}.get(src_ext)
    dst = dst_base + (src_ext if formato else ".png")
    try:
        with Image.open(src) as img:
            img.load()
            grigia = _to_saveable_rgb(dritta(img)).convert("L")
        grigia.save(dst, formato or "PNG", **({"quality": 90} if formato == "JPEG" else
                                               {"quality": quality} if formato == "WEBP" else {}))
    except Exception:
        return None
    if not forzata and os.path.getsize(dst) >= os.path.getsize(src):
        os.remove(dst)
        return None
    return dst


def _e_jpeg(src):
    """Dal contenuto, non dal nome: un WebP o un PNG chiamato .jpg va convertito."""
    try:
        with Image.open(src) as img:
            return img.format == "JPEG"
    except Exception:
        return False


def _prepare_page(job):
    """
    job = (sorgente, destinazione_senza_estensione, to_webp, qualità[, lato_massimo, ricomprimi_webp, grigi])
    to_webp: False lascia il formato, True WebP, "jpg" JPG (quelle già JPG si copiano, le altre lo diventano
    anche se pesano di più: il fumetto deve avere un formato solo).
    lato_massimo 0 = dimensione originale. grigi: 0 no, 1 le pagine in bianco e nero, 2 tutte.
    Restituisce (file_scritto, nota). La nota spiega perché una pagina è stata
    lasciata nel formato originale (None se tutto normale).
    Una pagina problematica NON fa più fallire l'intero fumetto.
    """
    src, dst_base, to_webp, quality, max_side, redo, grigi = (*job, 0, False, 0)[:7]
    src_ext = os.path.splitext(src)[1].lower() or ".jpg"
    if src_ext in (".jfif", ".jpe"):                  # sono JPG: col nome solito li aprono tutti i lettori
        src_ext = ".jpg"
    keep = dst_base + src_ext
    grigio = bool(grigi) and _da_ingrigire(src, grigi)

    if not to_webp:
        fatta = grigio and _salva_grigia(src, dst_base, src_ext, quality, grigi == 2)
        if fatta:
            return fatta, None
        shutil.copy2(src, keep)
        return keep, None
    jpg = to_webp == "jpg"
    gia_jpg = jpg and _e_jpeg(src)
    if gia_jpg:
        keep = dst_base + ".jpg"
    if (gia_jpg or (not jpg and src_ext == ".webp" and not redo)) and not grigio:
        try:
            with Image.open(src) as img:
                fits = not max_side or max(img.size) <= max_side
        except Exception:
            fits = True
        if fits:
            shutil.copy2(src, keep)        # già WebP (o JPG): niente ricompressione
            return keep, None

    dst = dst_base + (".jpg" if jpg else ".webp")
    try:
        with Image.open(src) as img:
            if not jpg and max(img.size) > WEBP_MAX_SIDE and not max_side:
                shutil.copy2(src, keep)
                return keep, "troppo grande per WebP"
            formato = img.format
            img.load()
            rgb = _to_saveable_rgb(dritta(img))
            if grigio:
                rgb = rgb.convert("L")
            ridotta = bool(max_side and max(rgb.size) > max_side)
            if ridotta:
                rgb.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            if jpg:
                rgb.save(dst, "JPEG", quality=quality, optimize=True)
            else:
                rgb.save(dst, "WEBP", quality=quality, method=4)
        # convertita pesa di più (pagina già molto compressa): resta com'era, il fumetto non deve crescere.
        # Non se è stata rimpicciolita apposta ("Leggi su"). Il CBZ risulta comunque convertito (commento)
        # Le JPEG 2000 e XL si convertono sempre: quasi nessun lettore di fumetti le apre
        if not ridotta and grigi != 2 and (gia_jpg or not jpg) and formato not in ("JPEG2000", "JXL") and os.path.getsize(dst) > os.path.getsize(src):
            os.remove(dst)
            shutil.copy2(src, keep)
            return keep, None if jpg else "più leggera nel formato originale"
        return dst, None
    except Exception as e:
        if os.path.exists(dst):
            try:
                os.remove(dst)
            except OSError:
                pass
        shutil.copy2(src, keep)
        return keep, f"conversione fallita ({e})"
