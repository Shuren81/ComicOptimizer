"""CBZ → EPUB 3 a impaginazione fissa, per i lettori (Kobo, Kindle con Send to Kindle, Komga verso Kobo).
Il CBZ non si tocca: l'EPUB è un file nuovo, verificato prima di consegnarlo."""

import io
import os
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import escape

from PIL import Image

from .archives import get_archive_file_list
from .cbz import read_comicinfo
from .epub import epub_pages
from .images import _to_saveable_rgb, dritta, quanti_processi
from .utils import Aborted, clean_filename


def destinazione_libera(cartella, cbz):
    """«Nome.epub» nella cartella; se c'è già, «Nome_1.epub»…: mai sovrascrivere."""
    base = os.path.join(cartella, os.path.splitext(os.path.basename(cbz))[0])
    dest, n = base + ".epub", 1
    while os.path.exists(dest):
        dest, n = f"{base}_{n}.epub", n + 1
    return dest


def _pagina(dati, lato, grigi=False):
    """(byte, estensione, larghezza, altezza). JPEG e PNG restano come sono se non vanno ridotti;
    il resto (WebP, GIF, CMYK…) diventa JPEG: molti lettori (Kobo, Kindle) non leggono il WebP.
    `grigi`: pagine in scala di grigi, per i lettori in bianco e nero (file più leggeri)."""
    with Image.open(io.BytesIO(dati)) as img:
        w, h = img.size
        if img.format in ("JPEG", "PNG") and img.mode in (("L",) if grigi else ("RGB", "L", "RGBA", "P")) \
                and not (lato and max(w, h) > lato) and dritta(img) is img:
            return dati, ".jpg" if img.format == "JPEG" else ".png", w, h
        img.load()
        rgb = _to_saveable_rgb(dritta(img))
    if grigi:
        rgb = rgb.convert("L")
    if lato and max(rgb.size) > lato:
        rgb.thumbnail((lato, lato), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    rgb.save(out, "JPEG", quality=90, optimize=True)
    return out.getvalue(), ".jpg", *rgb.size


def _opf(info, titolo, pagine, prima):
    e = lambda t: escape(str(t), quote=True)
    autori = list(dict.fromkeys(a.strip() for campo in ("autore", "disegnatore")
                                for a in info.get(campo, "").split(",") if a.strip()))
    meta = [f'<dc:identifier id="uid">urn:uuid:{uuid.uuid4()}</dc:identifier>',
            f"<dc:title>{e(titolo)}</dc:title>",
            f"<dc:language>{e(info.get('lingua') or 'und')}</dc:language>",
            f'<meta property="dcterms:modified">{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}</meta>',
            '<meta property="rendition:layout">pre-paginated</meta>',
            '<meta property="rendition:spread">none</meta>',
            '<meta name="cover" content="img0001"/>',
            # per Kindle (Send to Kindle): fumetto a pagine fisse
            '<meta name="fixed-layout" content="true"/>', '<meta name="book-type" content="comic"/>',
            f'<meta name="original-resolution" content="{prima[0]}x{prima[1]}"/>']
    meta += [f"<dc:creator>{e(a)}</dc:creator>" for a in autori]
    if info.get("editore"):
        meta.append(f"<dc:publisher>{e(info['editore'])}</dc:publisher>")
    if info.get("anno"):
        meta.append(f"<dc:date>{e(info['anno'])}</dc:date>")
    if info.get("trama"):
        meta.append(f"<dc:description>{e(info['trama'])}</dc:description>")
    if info.get("titolo"):                            # la serie: Calibre, Kobo e Komga la raggruppano
        meta += [f'<meta name="calibre:series" content="{e(info["titolo"])}"/>',
                 f'<meta property="belongs-to-collection" id="serie">{e(info["titolo"])}</meta>',
                 '<meta refines="#serie" property="collection-type">series</meta>']
        if info.get("num"):
            meta += [f'<meta name="calibre:series_index" content="{e(info["num"])}"/>',
                     f'<meta refines="#serie" property="group-position">{e(info["num"])}</meta>']
    manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>']
    spine = []
    for i, (nome, mime, _w, _h) in enumerate(pagine, 1):
        copertina = ' properties="cover-image"' if i == 1 else ""
        manifest += [f'<item id="img{i:04d}" href="images/{nome}" media-type="{mime}"{copertina}/>',
                     f'<item id="p{i:04d}" href="pages/{i:04d}.xhtml" media-type="application/xhtml+xml"/>']
        spine.append(f'<itemref idref="p{i:04d}"/>')
    verso = ' page-progression-direction="rtl"' if info.get("manga") else ""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" '
            'prefix="rendition: http://www.idpf.org/vocab/rendition/#">\n'
            '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n' + "\n".join(meta) + "\n</metadata>\n"
            "<manifest>\n" + "\n".join(manifest) + "\n</manifest>\n"
            f'<spine toc="ncx"{verso}>\n' + "\n".join(spine) + "\n</spine>\n</package>\n")


def _xhtml(titolo, corpo, testa=""):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">\n'
            f"<head><title>{escape(titolo)}</title>{testa}</head>\n<body>{corpo}</body>\n</html>\n")


def titolo_epub(info):
    """Il titolo sul lettore da serie, volume e titolo (col numero se c'è); "" se mancano tutti e tre."""
    if not (info.get("titolo") or info.get("volume") or info.get("sottotitolo")):
        return ""
    testa = " ".join(x for x in (info.get("titolo"), info.get("volume") and f"Vol. {info['volume']}",
                                 info.get("num") and f"#{info['num']}") if x)
    return " - ".join(x for x in (testa, info.get("sottotitolo")) if x)


def crea_epub(cbz, cartella, lato=0, grigi=False, per_serie=False, ferma=None):
    """Scrive l'EPUB del CBZ in `cartella` e restituisce il percorso. `lato`: le pagine più grandi si
    rimpiccioliscono; `grigi`: pagine in scala di grigi; `per_serie`: in una sottocartella col nome della
    serie (Komga raggruppa per cartella). `ferma`: un Event, acceso interrompe (Aborted).
    Solleva ValueError se il CBZ non ha pagine o l'EPUB non torna."""
    nomi = get_archive_file_list(cbz)
    if not nomi:
        raise ValueError(f"nessuna pagina in '{os.path.basename(cbz)}'")
    info = read_comicinfo(cbz)
    titolo = titolo_epub(info) or os.path.splitext(os.path.basename(cbz))[0]
    if per_serie and info.get("titolo") and clean_filename(info["titolo"]).strip(". "):
        cartella = os.path.join(cartella, clean_filename(info["titolo"]).strip(". "))
        os.makedirs(cartella, exist_ok=True)
    dest = destinazione_libera(cartella, cbz)
    parziale = dest + ".part"
    pagine = []
    try:
        # thread e non processi: Pillow lavora fuori dal GIL, e chiudendo il programma non resta niente in giro
        with zipfile.ZipFile(cbz) as z, zipfile.ZipFile(parziale, "w", zipfile.ZIP_DEFLATED) as out, \
                ThreadPoolExecutor(quanti_processi()) as pool:
            # «mimetype» per primo e non compresso: è così che un lettore riconosce l'EPUB
            out.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
            out.writestr("META-INF/container.xml",
                         '<?xml version="1.0" encoding="UTF-8"?>\n'
                         '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                         '<rootfiles><rootfile full-path="OEBPS/content.opf" '
                         'media-type="application/oebps-package+xml"/></rootfiles></container>\n')
            for i, (dati, ext, w, h) in enumerate(pool.map(lambda nome: _pagina(z.read(nome), lato, grigi), nomi), 1):
                if ferma and ferma.is_set():
                    raise Aborted()
                file = f"{i:04d}{ext}"
                # le immagini sono già compresse: comprimerle di nuovo fa solo perdere tempo
                out.writestr(f"OEBPS/images/{file}", dati, compress_type=zipfile.ZIP_STORED)
                # misure relative: i lettori a pagine fisse (Kobo, Play Books) usano il viewport; quelli che
                # impaginano come un libro (Calibre) adattano l'immagine alla finestra, proporzioni intatte
                out.writestr(f"OEBPS/pages/{i:04d}.xhtml", _xhtml(
                    f"{i}", f'<img src="../images/{file}" alt="" width="{w}" height="{h}"/>',
                    f'<meta name="viewport" content="width={w}, height={h}"/>'
                    "<style>html,body{margin:0;padding:0}"
                    "img{display:block;margin:0 auto;width:auto;height:auto;max-width:100%;max-height:100vh}</style>"))
                pagine.append((file, "image/jpeg" if ext == ".jpg" else "image/png", w, h))
            out.writestr("OEBPS/content.opf", _opf(info, titolo, pagine, pagine[0][2:]))
            out.writestr("OEBPS/nav.xhtml", _xhtml(titolo, '<nav epub:type="toc"><ol><li>'
                                                   f'<a href="pages/0001.xhtml">{escape(titolo)}</a></li></ol></nav>'))
            out.writestr("OEBPS/toc.ncx",
                         '<?xml version="1.0" encoding="UTF-8"?>\n'
                         '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head/>'
                         f"<docTitle><text>{escape(titolo)}</text></docTitle><navMap>"
                         '<navPoint id="p1" playOrder="1"><navLabel><text>'
                         f'{escape(titolo)}</text></navLabel><content src="pages/0001.xhtml"/></navPoint>'
                         "</navMap></ncx>\n")
        if len(epub_pages(parziale)) != len(nomi):    # prima di consegnarlo: si rilegge tutto
            raise ValueError(f"EPUB di '{os.path.basename(cbz)}' incompleto")
        os.replace(parziale, dest)
    finally:
        if os.path.exists(parziale):
            os.remove(parziale)
    return dest
