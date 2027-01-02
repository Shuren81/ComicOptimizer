"""Test dei formati CB7 ed EPUB (headless, con il 7z vero). Uso:

    venv/bin/python tests/test_formats.py
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image
from PyQt6.QtWidgets import QApplication

from _finti import programma_finto


def png(path, color):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.new("RGB", (30, 45), color).save(path)


def import_paths(paths):
    from comicoptimizer import workers
    got = []
    iw = workers.ImportWorker(paths)
    iw.finished.connect(lambda ok, skipped: got.append((dict(ok), dict(skipped))))
    iw.run()
    return got[0]


def convert(paths, trash):
    """AZIONI → Ripara/Converti CBZ con i worker veri; restituisce il riepilogo."""
    from comicoptimizer import workers
    workers._trash_file_cross_platform = lambda p: (shutil.move(p, os.path.join(trash, os.path.basename(p))),
                                                    True)[1]
    tasks, done = [], []
    bw = workers.BatchPrepWorker(paths, False)
    bw.ready.connect(lambda t, m: tasks.extend(t))
    bw.run()
    pw = workers.ProcessingWorker(tasks)
    pw.job_done.connect(done.append)
    pw.run()
    return done[0]


def seven_zip(work, name, src, password=None, headers=False):
    out = os.path.join(work, name)
    cmd = ["7z", "a", "-bd", "-t7z", out, "."] + ([f"-p{password}"] if password else []) \
        + (["-mhe=on"] if headers else [])
    subprocess.run(cmd, cwd=src, check=True, capture_output=True)
    return out


def test_cbt(work, trash):
    """Un .cbt è un TAR: si importa, si controlla e diventa CBZ come gli altri."""
    import tarfile
    from comicoptimizer.archives import check_integrity
    src = os.path.join(work, "srct")
    for i, colore in enumerate(((0, 0, 250), (0, 250, 0), (250, 0, 0))):
        png(os.path.join(src, "Capitolo è", f"{i}.png"), colore)
    p = os.path.join(work, "Serie 1.cbt")
    with tarfile.open(p, "w") as t:
        t.add(src, "x")
    ok, saltati = import_paths([work])
    assert p in ok and not saltati and ok[p] == 3, (ok, saltati)
    assert check_integrity(p)
    esito = convert([p], trash)
    assert esito["done"] == 1 and os.path.exists(os.path.join(trash, "Serie 1.cbt")), esito
    with zipfile.ZipFile(os.path.join(work, "Serie 1.cbz")) as z:
        assert sum(n.endswith(".png") for n in z.namelist()) == 3 and z.testzip() is None


def test_cb7(work, trash):
    from comicoptimizer.archives import get_archive_file_list
    from comicoptimizer.cbz import file_status
    src = os.path.join(work, "src7")
    png(os.path.join(src, "Cap 10", "1.png"), (0, 0, 250))
    png(os.path.join(src, "Cap 2", "10.png"), (0, 250, 0))
    png(os.path.join(src, "Cap 2", "2.png"), (250, 0, 0))
    ok = seven_zip(work, "Saga 1.cb7", src)
    locked = seven_zip(work, "Chiuso.cb7", src, password="x", headers=True)    # nomi cifrati
    locked2 = seven_zip(work, "Chiuso 2.cb7", src, password="x")               # solo pagine cifrate
    renamed = os.path.join(work, "Finto.cbz")
    shutil.copy(ok, renamed)                                                   # 7z con estensione .cbz
    # pagine in sottocartelle, in ordine naturale
    assert [n.replace("\\", "/") for n in get_archive_file_list(ok)] == ["Cap 2/2.png", "Cap 2/10.png", "Cap 10/1.png"]
    assert file_status(renamed) == 0                                           # da sistemare, non "CBZ ok"
    from comicoptimizer import archives
    assert archives.formato_effettivo(renamed) == "7z" and archives.formato_effettivo(ok) == "7z"
    sconosciuto = os.path.join(work, "Vuoto.cbz")
    open(sconosciuto, "wb").close()
    assert archives.formato_effettivo(sconosciuto) == "zip"                  # niente firma: dall'estensione
    os.rename(sconosciuto, sconosciuto[:-4] + ".cbr")
    assert archives.formato_effettivo(sconosciuto[:-4] + ".cbr") == "rar"
    os.remove(sconosciuto[:-4] + ".cbr")
    chiamate, vero = [], archives.run_tool
    archives.run_tool = lambda cmd, **kw: (chiamate.append(cmd[:2]), vero(cmd, **kw))[1]
    archives._LISTE_7Z.clear()
    good, skipped = import_paths([ok, locked, locked2, renamed])
    archives.run_tool = vero
    assert chiamate.count(["7z", "l"]) == 4, chiamate                          # uno per file, non due
    assert set(good) == {ok, renamed} and good[ok] == 3
    assert skipped == {locked: "protetto da password", locked2: "protetto da password"}, skipped
    # convertiti in CBZ, pagine nell'ordine giusto
    s = convert([ok, renamed], trash)
    assert s["done"] == 2 and not s["errors"], s
    for name in ("Saga 1.cbz", "Finto.cbz"):
        with zipfile.ZipFile(os.path.join(work, name)) as z:
            pages = sorted(n for n in z.namelist() if n.endswith(".png"))
            colors = [Image.open(z.open(n)).convert("RGB").getpixel((3, 3)) for n in pages]
        assert [max(range(3), key=c.__getitem__) for c in colors] == [0, 1, 2], (name, colors)   # rosso, verde, blu


def epub(path, pages, meta="", spine=None, extra=None, text_only=False):
    """EPUB sintetico: una pagina XHTML per immagine, spine nell'ordine di `spine` (indici)."""
    opf_items, spine_refs = [], []
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip")
        z.writestr("META-INF/container.xml",
                   '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                   '<rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                   '</rootfiles></container>')
        for i, color in enumerate(pages):
            tmp = path + f".{i}.png"
            png(tmp, color)
            z.write(tmp, f"OEBPS/images/img {i}.png")
            os.remove(tmp)
            body = "<p>Solo testo</p>" if text_only else f'<div><img src="../images/img%20{i}.png" alt=""/></div>'
            z.writestr(f"OEBPS/text/p{i}.xhtml", f'<html xmlns="http://www.w3.org/1999/xhtml"><body>{body}</body></html>')
            opf_items.append(f'<item id="p{i}" href="text/p{i}.xhtml" media-type="application/xhtml+xml"/>'
                             f'<item id="i{i}" href="images/img {i}.png" media-type="image/png"/>')
        for i in (spine if spine is not None else range(len(pages))):
            spine_refs.append(f'<itemref idref="p{i}"/>')
        z.writestr("OEBPS/content.opf",
                   '<package xmlns="http://www.idpf.org/2007/opf" version="3.0">'
                   f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">{meta}</metadata>'
                   f'<manifest>{"".join(opf_items)}</manifest><spine>{"".join(spine_refs)}</spine></package>')
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return path


def test_epub(work, trash):
    from comicoptimizer.archives import get_archive_file_list
    from comicoptimizer.cbz import file_status, read_comicinfo
    from comicoptimizer.epub import epub_meta
    R, G, B = (250, 0, 0), (0, 250, 0), (0, 0, 250)
    calibre = ('<dc:title>La fuga</dc:title><dc:creator>Tizio</dc:creator><dc:creator>Caio</dc:creator>'
               '<dc:publisher>Panini</dc:publisher><dc:date>2019-05-01</dc:date><dc:language>it</dc:language>'
               '<meta name="calibre:series" content="Dylan Dog"/><meta name="calibre:series_index" content="3.0"/>')
    # lo spine (2, 0, 1) comanda, non i nomi dei file
    e = epub(os.path.join(work, "Fumetto.epub"), [R, G, B], calibre, spine=[2, 0, 1])
    assert get_archive_file_list(e) == ["OEBPS/images/img 2.png", "OEBPS/images/img 0.png",
                                        "OEBPS/images/img 1.png"]
    assert file_status(e) == 0
    info = epub_meta(e)
    assert (info["titolo"], info["num"], info["sottotitolo"], info["autore"], info["editore"],
            info["anno"], info["lingua"]) == ("Dylan Dog", "3", "La fuga", "Tizio, Caio", "Panini", "2019", "it")
    assert read_comicinfo(e)["titolo"] == "Dylan Dog"                          # precompila la finestra Info
    # EPUB3 con belongs-to-collection
    e3 = epub(os.path.join(work, "E3.epub"), [R], '<dc:title>Uno</dc:title>'
              '<meta property="belongs-to-collection" id="c">Saga</meta>'
              '<meta refines="#c" property="group-position">7</meta>')
    assert epub_meta(e3)["titolo"] == "Saga" and epub_meta(e3)["num"] == "7"
    # solo testo e DRM: saltati con il motivo, niente CBZ vuoto
    txt = epub(os.path.join(work, "Romanzo.epub"), [R], "<dc:title>R</dc:title>", text_only=True)
    drm = epub(os.path.join(work, "Drm.epub"), [R], "", extra={"META-INF/rights.xml": "<rights/>"})
    font = epub(os.path.join(work, "Font.epub"), [G], "", extra={
        "META-INF/encryption.xml": '<encryption><EncryptedData><CipherData>'
                                   '<CipherReference URI="OEBPS/fonts/a.otf"/></CipherData></EncryptedData></encryption>'})
    good, skipped = import_paths([e, txt, drm, font])
    assert set(good) == {e, font}, good                                        # i font offuscati non sono DRM
    assert skipped[txt].startswith("EPUB di solo testo") and skipped[drm] == "EPUB protetto (DRM)"
    # conversione: CBZ con le pagine nell'ordine dello spine e il ComicInfo dall'OPF
    s = convert([e], trash)
    assert s["done"] == 1 and s["mode"] == "repair", s
    with zipfile.ZipFile(os.path.join(work, "Fumetto.cbz")) as z:
        pages = sorted(n for n in z.namelist() if n.endswith(".png"))
        first = Image.open(z.open(pages[0])).convert("RGB").getpixel((3, 3))
        ci = ET.fromstring(z.read("ComicInfo.xml"))
    assert first[2] > 200                                                      # prima pagina: la blu (img 2)
    assert ci.findtext("Series") == "Dylan Dog" and ci.findtext("Number") == "3"
    assert ci.findtext("Writer") == "Tizio, Caio" and ci.findtext("LanguageISO") == "it"
    assert ci.findtext("PageCount") == "3"
    assert os.path.exists(os.path.join(trash, "Fumetto.epub"))


def test_no_password_prompt(work):
    """7z e unrar non devono mai fermarsi a chiedere una password."""
    from comicoptimizer import utils
    fake = programma_finto(work, "fake_tool", 'echo "$@"\nread x && echo "ha letto da tastiera"\n',
                           "print(*sys.orig_argv[1:]); sys.stdin.readline() and print('ha letto da tastiera')")
    real = utils.find_tool
    utils.find_tool = lambda name: fake
    try:
        seven = utils.run_tool(["7z", "t", "x.cb7"], capture_output=True, text=True, timeout=10)
        rar = utils.run_tool(["unrar", "lb", "x.cbr"], capture_output=True, text=True, timeout=10)
        lsar = None if utils.IS_WIN else utils.run_tool(["lsar", "-j", "x.cbr"], capture_output=True, text=True, timeout=10)
    finally:
        utils.find_tool = real
    assert seven.stdout.split()[:2] == ["t", "-pComicOptimizer"] and rar.stdout.split()[:2] == ["lb", "-p-"]
    assert lsar is None or lsar.stdout.split()[:3] == ["-p", "ComicOptimizer", "-j"]
    assert "tastiera" not in seven.stdout + rar.stdout + (lsar.stdout if lsar else "")   # niente input: non resta in attesa


def test_accenti_su_windows(work):
    """Windows in spagnolo: unrar scrive nella codifica della console. I nomi arrivavano rovinati («Capit n»,
    niente miniatura) o l'elenco falliva: lì si usa 7z, e unrar non fa più errori con byte che non capisce."""
    from comicoptimizer import archives, utils
    png(os.path.join(work, "accenti", "Capitán Ñ", "001.png"), (9, 90, 9))
    f = seven_zip(work, "accenti.cbr", os.path.join(work, "accenti"))
    finto = programma_finto(work, "unrar_console", "printf 'Capit\\240n \\220/001.png\\n'\n",
                            "os.write(1, b'Capit\\xa0n \\x90/001.png\\n')")
    vero, win = utils.find_tool, archives.IS_WIN
    utils.find_tool = lambda nome: finto if nome == "unrar" else vero(nome)
    try:
        archives.IS_WIN = False
        assert archives.get_archive_file_list(f) == ["Capit\ufffdn \ufffd/001.png"], "byte ignoti: nessun errore"
        archives.IS_WIN = True
        assert [n.replace("\\", "/") for n in archives.get_archive_file_list(f)] == ["Capitán Ñ/001.png"]
    finally:
        utils.find_tool, archives.IS_WIN = vero, win


def test_dialoghi_su_windows(work):
    """Mentre è aperta una finestra di Esplora file faulthandler tace, poi si riaccende (anche dopo un errore)."""
    import faulthandler
    from comicoptimizer import config, utils
    prima, win, log_crash = faulthandler.is_enabled(), utils.IS_WIN, config.CRASH_LOG
    with open(os.path.join(work, "crash.log"), "w") as g:
        utils.IS_WIN, config.CRASH_LOG = True, g
        try:
            assert utils.dialogo_file(lambda a: (a, faulthandler.is_enabled()), "x") == ("x", False)
            assert faulthandler.is_enabled()
            try:
                utils.dialogo_file(lambda: 1 / 0)
            except ZeroDivisionError:
                pass
            assert faulthandler.is_enabled()
        finally:
            utils.IS_WIN, config.CRASH_LOG = win, log_crash
            faulthandler.disable()
    if prima:
        faulthandler.enable()


def rar4(file):
    """Un RAR 4 «stored» (senza compressione), scritto a mano: per provare i RAR senza il programma rar."""
    import struct
    import zlib

    def blocco(tipo, flags, corpo):
        h = struct.pack("<BHH", tipo, flags, 7 + len(corpo)) + corpo
        return struct.pack("<H", zlib.crc32(h) & 0xFFFF) + h
    out = b"Rar!\x1a\x07\x00" + blocco(0x73, 0, b"\0" * 6)
    for nome, dati in file.items():
        n = nome.replace("/", "\\").encode()               # come WinRAR: cartelle con «\»
        corpo = struct.pack("<IIBIIBBHI", len(dati), len(dati), 2, zlib.crc32(dati), 0x58210000, 20, 0x30, len(n), 0x20)
        out += blocco(0x74, 0x8000, corpo + n) + dati
    return out + blocco(0x7B, 0x4000, b"")


def test_troncati_solo_7z(work, trash):
    """Mac e Windows: c'è solo 7z. Un download troncato (ZIP o RAR) si importa e si ripara con le pagine
    rimaste; per il controllo rapido della Libreria resta danneggiato."""
    from comicoptimizer import archives, utils
    d = os.path.join(work, "solo7z")
    pagine = {}
    for i in range(1, 4):
        p = os.path.join(d, "src", f"{i}.bmp")             # grandi: il taglio cade nell'ultima
        png(p, (200, 30 * i, 0))
        with open(p, "rb") as f:
            pagine[f"{i:03d}.bmp"] = f.read()
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for nome, dati in pagine.items():
            z.writestr(nome, dati)
    vero = utils.find_tool
    utils.find_tool = lambda nome: vero(nome) if nome == "7z" else None
    archives._LISTE_7Z.clear()
    try:
        for nome, dati in (("zip troncato.cbr", b.getvalue()), ("rar troncato.cbr", rar4(pagine))):
            f = os.path.join(d, nome)
            with open(f, "wb") as g:
                g.write(dati[:len(dati) * 5 // 6])
            assert len(archives.get_archive_file_list(f)) >= 2, nome
            assert not archives.check_quick(f) and not archives.check_integrity(f), nome
            ok, scartati = import_paths([f])
            assert f in ok and not scartati, (nome, scartati)
            riepilogo = convert([f], trash)
            with zipfile.ZipFile(os.path.splitext(f)[0] + ".cbz") as z:
                assert len([n for n in z.namelist() if n.endswith(".bmp")]) >= 2, (nome, riepilogo)
        niente = os.path.join(d, "niente.cbr")
        with open(niente, "wb") as g:
            g.write(b"non un archivio" * 50)
        assert archives.get_archive_file_list(niente) == []
    finally:
        utils.find_tool = vero
        archives._LISTE_7Z.clear()


def test_rar_senza_unrar(work, trash):
    """Debian: unrar sta in non-free e il 7z di sistema non ha il RAR. I CBR si aprono con unar/lsar."""
    from comicoptimizer import archives, utils
    if not (shutil.which("unar") and shutil.which("lsar")):
        print("unar non installato: test dei RAR senza unrar saltato")
        return
    pagine = {}
    for i in (1, 2):
        png(os.path.join(work, "rarsrc", f"{i}.png"), (200, 30 * i, 0))
        with open(os.path.join(work, "rarsrc", f"{i}.png"), "rb") as f:
            pagine[f"Albo/{i:03d}.png"] = f.read()
    cbr = os.path.join(work, "debian.cbr")
    with open(cbr, "wb") as f:
        f.write(rar4(pagine))
    vero = utils.find_tool
    utils.find_tool = lambda nome: None if nome in ("unrar", "7z") else vero(nome)
    archives._LISTE_7Z.clear()
    try:
        assert archives.get_archive_file_list(cbr) == ["Albo/001.png", "Albo/002.png"]
        assert archives.get_archive_signature(cbr) == (2, tuple(sorted(len(d) for d in pagine.values())))
        assert archives.check_integrity(cbr)
        dest = os.path.join(work, "rar_out")
        os.makedirs(dest)
        assert archives.extract_archive(cbr, dest)
        with open(os.path.join(dest, "Albo", "002.png"), "rb") as f:
            assert f.read() == pagine["Albo/002.png"]
        tronco = os.path.join(work, "tronco.cbr")
        with open(cbr, "rb") as f, open(tronco, "wb") as g:
            g.write(f.read()[:-60])
        assert not archives.check_integrity(tronco)
        assert "unrar" not in utils.dipendenze_mancanti()[0] or utils.IS_WIN or utils.IS_MAC, "unar basta"
        # tutto il giro: importazione e Ripara/Converti CBZ
        ok, scartati = import_paths([cbr])
        assert cbr in ok and not scartati, (ok, scartati)
        riepilogo = convert([cbr], trash)
        assert os.path.exists(os.path.join(work, "debian.cbz")), riepilogo
        with zipfile.ZipFile(os.path.join(work, "debian.cbz")) as z:
            assert len([n for n in z.namelist() if n.endswith(".png")]) == 2
    finally:
        utils.find_tool = vero


def test_esporta_epub(work):
    """CBZ → EPUB: pagine in ordine (il WebP diventa JPEG), info e serie, manga da destra, riduzione,
    mai sovrascrivere, il CBZ intatto."""
    import io
    from comicoptimizer.epub import epub_meta, epub_pages
    from comicoptimizer.epub_export import crea_epub

    def immagine(formato, lato):
        b = io.BytesIO()
        Image.new("RGB", (lato, lato * 3 // 2), (10, 200, 90)).save(b, formato)
        return b.getvalue()
    cbz = os.path.join(work, "Star Courier 004.cbz")
    with zipfile.ZipFile(cbz, "w") as z:
        z.writestr("10.jpg", immagine("JPEG", 60))
        z.writestr("2.webp", immagine("WEBP", 60))
        z.writestr("1.png", immagine("PNG", 300))
        z.writestr("ComicInfo.xml", "<ComicInfo><Series>Star Courier</Series><Number>4</Number><Title>Nebula</Title>"
                   "<Writer>Ada Rossi, Bo Chen</Writer><Penciller>Bo Chen</Penciller><LanguageISO>it</LanguageISO>"
                   "<Manga>YesAndRightToLeft</Manga></ComicInfo>")
    prima = open(cbz, "rb").read()
    uscita = os.path.join(work, "epub")
    os.makedirs(uscita)
    epub = crea_epub(cbz, uscita, lato=100)
    assert epub == os.path.join(uscita, "Star Courier 004.epub")
    with zipfile.ZipFile(epub) as z:
        info = z.infolist()[0]
        assert info.filename == "mimetype" and info.compress_type == zipfile.ZIP_STORED
        assert z.read("mimetype") == b"application/epub+zip"
        opf = z.read("OEBPS/content.opf").decode()
        pagine = epub_pages(epub)
        assert pagine == ["OEBPS/images/0001.jpg", "OEBPS/images/0002.jpg", "OEBPS/images/0003.jpg"], pagine
        # il PNG da 300 px e il WebP diventano JPEG; il JPEG piccolo resta com'era
        assert max(Image.open(io.BytesIO(z.read(pagine[0]))).size) <= 100
        assert z.read(pagine[2]) == immagine("JPEG", 60)
        ET.fromstring(opf)                                                     # XML valido
        pagina = z.read("OEBPS/pages/0001.xhtml").decode()
        ET.fromstring(pagina)
        assert "max-width:100%" in pagina and "px;height" not in pagina, "si adatta anche a Calibre"
    assert 'page-progression-direction="rtl"' in opf and "pre-paginated" in opf
    assert opf.count("<dc:creator>") == 2, "autori senza doppioni"
    meta = epub_meta(epub)
    assert (meta["titolo"], meta["num"], meta["sottotitolo"], meta["lingua"]) == ("Star Courier", "4", "Star Courier #4 - Nebula", "it"), meta
    assert crea_epub(cbz, uscita).endswith("Star Courier 004_1.epub"), "mai sovrascrivere"
    # programma chiuso a metà: si ferma e non lascia il file .part
    import threading
    from comicoptimizer.utils import Aborted
    ferma, elenco = threading.Event(), sorted(os.listdir(uscita))
    ferma.set()
    try:
        crea_epub(cbz, uscita, ferma=ferma)
        raise AssertionError("doveva fermarsi")
    except Aborted:
        assert sorted(os.listdir(uscita)) == elenco
    from comicoptimizer.epub_export import titolo_epub
    assert titolo_epub({"sottotitolo": "Il ladro"}) == "Il ladro", "basta il titolo"
    assert titolo_epub({"titolo": "Lupin", "volume": "2", "num": "3", "sottotitolo": "Il ladro"}) == "Lupin Vol. 2 #3 - Il ladro"
    assert titolo_epub({"autore": "Leblanc", "anno": "1907", "num": "3"}) == "", "autori, anno e numero non bastano"
    # per i lettori in bianco e nero, in una sottocartella per serie (Komga)
    grigio = crea_epub(cbz, uscita, grigi=True, per_serie=True)
    assert grigio == os.path.join(uscita, "Star Courier", "Star Courier 004.epub"), grigio
    with zipfile.ZipFile(grigio) as z:
        assert all(Image.open(io.BytesIO(z.read(n))).mode == "L" for n in epub_pages(grigio))
    assert open(cbz, "rb").read() == prima, "il CBZ non si tocca"
    assert not [f for f in os.listdir(uscita) if f.endswith(".part")]


if __name__ == "__main__":
    app = QApplication([])
    with tempfile.TemporaryDirectory() as work:
        trash = os.path.join(work, "_cestino")
        os.makedirs(trash)
        test_no_password_prompt(work)
        os.makedirs(os.path.join(work, "cbt"))
        test_cbt(os.path.join(work, "cbt"), trash)
        test_cb7(work, trash)
        test_epub(work, trash)
        test_rar_senza_unrar(work, trash)
        test_troncati_solo_7z(work, trash)
        test_accenti_su_windows(work)
        test_dialoghi_su_windows(work)
        test_esporta_epub(work)
    print("TUTTO OK")
