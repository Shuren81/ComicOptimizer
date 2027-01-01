"""Test dell'elaborazione dei fumetti (headless): riparazione, WebP, cartelle, unione,
originali al sicuro, analisi, un lavoro alla volta. Uso, dalla cartella del progetto:

    venv/bin/python tests/test_processing.py
"""
import io
import os
import shutil
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from _finti import illeggibile  # noqa: E402


def main(work):
    # una pagina che in WebP peserebbe di più resta com'era: il fumetto convertito non deve crescere
    from PIL import Image
    from comicoptimizer.config import WEBP_QUALITY
    from comicoptimizer.images import _prepare_page
    leggera = os.path.join(work, "leggera.jpg")
    Image.effect_noise((400, 600), 100).convert("RGB").save(leggera, quality=1)
    scritto, nota = _prepare_page((leggera, os.path.join(work, "leggera_out"), True, WEBP_QUALITY))
    assert scritto.endswith(".jpg") and nota == "più leggera nel formato originale", (scritto, nota)
    assert open(scritto, "rb").read() == open(leggera, "rb").read()
    scritto, nota = _prepare_page((leggera, os.path.join(work, "leggera_rid"), True, WEBP_QUALITY, 300, False))
    assert scritto.endswith(".webp") and nota is None, "rimpicciolita apposta (Leggi su): resta convertita"

    # Opzioni: lato massimo (anche per i WebP già fatti) e ricompressione dei WebP
    grande = os.path.join(work, "grande.webp")
    Image.effect_noise((1000, 1500), 100).convert("RGB").save(grande, quality=95)
    out = lambda n: os.path.join(work, n)
    scritto, _ = _prepare_page((grande, out("g1"), True, WEBP_QUALITY))
    assert Image.open(scritto).size == (1000, 1500), "di serie un WebP si copia com'è"
    scritto, _ = _prepare_page((grande, out("g2"), True, WEBP_QUALITY, 600, False))
    assert Image.open(scritto).size == (400, 600), "più grande del lato massimo: ridotto"
    scritto, _ = _prepare_page((grande, out("g3"), True, 50, 0, True))
    assert os.path.getsize(scritto) < os.path.getsize(grande), "ricompresso con qualità più bassa"
    scritto, _ = _prepare_page((grande, out("g4"), True, WEBP_QUALITY, 2000, False))
    assert open(scritto, "rb").read() == open(grande, "rb").read(), "entra nel lato: copiato"

    # scala di grigi: 1 = solo le pagine in bianco e nero salvate a colori, 2 = tutte (AZIONI)
    from comicoptimizer.images import e_grigia
    grigia, colori = out("grigia.png"), out("colori.png")
    Image.radial_gradient("L").resize((600, 900)).convert("RGB").save(grigia)
    pagina = Image.radial_gradient("L").resize((600, 900)).convert("RGB")
    pagina.paste((200, 30, 30), (50, 50, 200, 200))
    pagina.save(colori)
    assert e_grigia(Image.open(grigia)) and not e_grigia(Image.open(colori))
    modo = lambda job: Image.open(_prepare_page(job)[0]).mode
    assert modo((grigia, out("s0"), False, WEBP_QUALITY, 0, False, 0)) == "RGB", "spenta: com'era"
    assert modo((grigia, out("s1"), False, WEBP_QUALITY, 0, False, 1)) == "L", "b/n salvata a colori: grigia"
    assert modo((colori, out("s2"), False, WEBP_QUALITY, 0, False, 1)) == "RGB", "un po' di colore: resta"
    assert modo((colori, out("s3"), False, WEBP_QUALITY, 0, False, 2)) == "L", "AZIONI: tutte grigie"
    assert e_grigia(Image.open(_prepare_page((colori, out("s4"), True, WEBP_QUALITY, 0, False, 2))[0])), "anche in WebP"

    from PIL import Image
    import pymupdf
    from PyQt6.QtWidgets import QApplication
    app = QApplication([])
    from comicoptimizer import utils, workers
    from comicoptimizer.cbz import file_status

    trash = os.path.join(work, "_cestino")
    os.makedirs(trash)
    trash_ok = [True]

    def fake_trash(p):
        if not trash_ok[0]:
            return False
        shutil.move(p, os.path.join(trash, os.path.basename(p)))
        return True
    workers._trash_file_cross_platform = fake_trash

    # Opzioni: originali cancellati invece che nel cestino (file e cartelle di immagini)
    vera_opzione = workers.opzione
    workers.opzione = lambda k, d: True if k == "lavoro/cancella_originali" else d
    f, d = os.path.join(work, "via.cbr"), os.path.join(work, "via_dir")
    open(f, "w").close()
    os.makedirs(os.path.join(d, "sub"))
    assert workers._togli_originale(f) and workers._togli_originale(d)
    assert not os.path.exists(f) and not os.path.exists(d) and not os.listdir(trash)
    workers.opzione = vera_opzione

    def png(path, color):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Image.new("RGB", (60, 90), color).save(path)

    def cbz(path, colors, ci=None):
        with zipfile.ZipFile(path, "w") as z:
            for i, c in enumerate(colors):
                p = os.path.join(work, "_tmp.png")
                png(p, c)
                z.write(p, f"pag {i + 1}.png")
            z.writestr("__MACOSX/._x.png", b"junk")
            if ci:
                z.writestr("ComicInfo.xml", ci)
        return path

    def run(paths, webp=False, loose=(), merged=None):
        out = []
        bw = workers.BatchPrepWorker(paths, webp, loose)
        bw.ready.connect(lambda t, m: out.extend(t))
        bw.run()
        if merged:
            out = [merged(out)]
        pw = workers.ProcessingWorker(out, to_webp=webp)
        summ = []
        pw.job_done.connect(summ.append)
        pw.run()
        return summ[0]

    def first_pixel(z, name):
        with z.open(name) as f:
            return Image.open(f).convert("RGB").getpixel((5, 5))

    R, G, B = (250, 0, 0), (0, 250, 0), (0, 0, 250)
    CI = ('<ComicInfo><Title>Cap 2</Title><Number>2</Number><PageCount>9</PageCount>'
          '<Pages><Page Image="0"/></Pages></ComicInfo>')

    # --- riparazione: pagine 0001…, ComicInfo aggiornato, spazzatura fuori, originale nel cestino
    d = os.path.join(work, "ripara")
    os.makedirs(d)
    src = cbz(os.path.join(d, "Fumetto 1.zip"), [R, G, B], CI)
    s = run([src])
    out = os.path.join(d, "Fumetto 1.cbz")
    assert s["done"] == 1 and not os.path.exists(src) and os.path.exists(os.path.join(trash, "Fumetto 1.zip"))
    with zipfile.ZipFile(out) as z:
        assert z.namelist() == ["0001.png", "0002.png", "0003.png", "ComicInfo.xml"], z.namelist()
        ci = z.read("ComicInfo.xml").decode()
        assert "<PageCount>3</PageCount>" in ci and "<Pages" not in ci
    assert file_status(out) == 1

    # --- conversione WebP (su più processi): pagine .webp, stato CONVERTITO
    d = os.path.join(work, "webp")
    os.makedirs(d)
    src = cbz(os.path.join(d, "W.cbr"), [R, G])
    s = run([src], webp=True)
    out = os.path.join(d, "W.cbz")
    with zipfile.ZipFile(out) as z:
        assert z.namelist() == ["0001.webp", "0002.webp"], z.namelist()
    assert s["done"] == 1 and file_status(out) == 3
    assert s["page_size"] == ((60, 90), (60, 90)), s["page_size"]   # piccole: dimensione non modificata
    vera_opzione = workers.opzione
    workers.opzione = lambda k, d: 45 if k == "webp/lato" else d
    s = run([cbz(os.path.join(d, "W2.cbr"), [R, G])], webp=True)
    workers.opzione = vera_opzione
    assert s["page_size"] == ((60, 90), (30, 45)), s["page_size"]  # lato massimo: ridotta

    # --- cartella di immagini: ordine in profondità, ComicInfo solo della principale
    f = os.path.join(work, "Saga Vol. 2")
    png(os.path.join(f, "2.jpg"), R)
    png(os.path.join(f, "10.jpg"), R)
    png(os.path.join(f, "Cap 2", "a.png"), G)
    png(os.path.join(f, "Cap 10", "a.png"), B)
    open(os.path.join(f, "Thumbs.db"), "wb").write(b"x")
    open(os.path.join(f, "ComicInfo.xml"), "w").write("<ComicInfo><Title>S</Title><PageCount>1</PageCount></ComicInfo>")
    open(os.path.join(f, "Cap 2", "ComicInfo.xml"), "w").write("<ComicInfo><Title>SUB</Title></ComicInfo>")
    assert file_status(f) == 0
    s = run([f])
    out = f + ".cbz"                                   # "Vol. 2" non perde il ". 2"
    with zipfile.ZipFile(out) as z:
        pages = [n for n in z.namelist() if n != "ComicInfo.xml"]
        assert len(pages) == 4
        assert [first_pixel(z, n)[1] > 200 for n in pages] == [False, False, True, False]   # 2, 10, Cap 2, Cap 10
        assert "<Title>S</Title>" in z.read("ComicInfo.xml").decode()
    assert not os.path.exists(f) and os.path.isdir(os.path.join(trash, "Saga Vol. 2"))

    # --- unione: CBZ (con ComicInfo) + ZIP + PDF, in quest'ordine
    m = os.path.join(work, "unione")
    os.makedirs(m)
    a = cbz(os.path.join(m, "Naruto 2.cbz"), [R, R], CI)
    doc = pymupdf.open()
    doc.new_page()
    doc.save(os.path.join(m, "Naruto 3.pdf"))
    c = cbz(os.path.join(m, "Naruto 10.zip"), [B])
    sel = [a, os.path.join(m, "Naruto 3.pdf"), c]
    final = os.path.join(m, "Naruto.cbz")

    def merged(tasks):
        assert len(tasks) == 3
        return {"src": sel[0], "extra_srcs": sel[1:], "dest": final,
                "images": [i for t in tasks for i in t["images"]],
                "tmp": tasks[0]["tmp"], "extra_tmps": [t["tmp"] for t in tasks[1:]],
                "comicinfo": tasks[0]["comicinfo"], "edited": True, "title": "Naruto"}
    s = run(sel, merged=merged)
    with zipfile.ZipFile(final) as z:
        pages = [n for n in z.namelist() if n != "ComicInfo.xml"]
        assert [n.split(".")[0] for n in pages] == ["0001", "0002", "0003", "0004"]
        assert first_pixel(z, pages[0])[0] > 200 and first_pixel(z, pages[-1])[2] > 200
        ci = z.read("ComicInfo.xml").decode()
        assert "<Title>Naruto</Title>" in ci and "<Number>" not in ci and "<PageCount>4</PageCount>" in ci
    assert sorted(os.listdir(m)) == ["Naruto.cbz"]

    # --- cestino non disponibile: l'originale resta (mai cancellazioni definitive)
    trash_ok[0] = False
    d = os.path.join(work, "senza_cestino")
    os.makedirs(d)
    src = cbz(os.path.join(d, "P.zip"), [R])
    s = run([src])
    assert os.path.exists(src) and os.path.exists(os.path.join(d, "P.cbz")) and s["rimasti"] == 1, s["rimasti"]
    # riparazione "sul posto" di un .cbz: il vecchio file resta come .bak
    inplace = cbz(os.path.join(d, "Q.cbz"), [G])
    old = open(inplace, "rb").read()
    assert run([inplace])["rimasti"] == 1
    assert os.path.exists(inplace) and open(inplace + ".bak", "rb").read() == old
    run([inplace])                                     # di nuovo: non sovrascrive il .bak
    assert os.path.exists(inplace + ".bak.1")
    trash_ok[0] = True

    # --- Windows e dischi di rete: il file nuovo occupato per un attimo, originali di sola lettura o vietati
    d = os.path.join(work, "occupato")
    os.makedirs(d)
    veri = os.replace, os.remove, utils.IS_WIN
    occupato, vietati = [2], []

    def replace_win(a, b):
        if a.endswith(".cbz.tmp") and occupato[0]:
            occupato[0] -= 1
            raise PermissionError(13, "used by another process", a)
        if os.path.exists(b) and not os.stat(b).st_mode & 0o200:
            raise PermissionError(13, "Access is denied", b)
        veri[0](a, b)

    def remove_win(p, **k):
        if p in vietati or not os.stat(p, **k).st_mode & 0o200:
            raise PermissionError(13, "Access is denied", p)
        veri[1](p, **k)

    def solo_lettura(nome):
        p = cbz(os.path.join(d, nome), [R])
        os.chmod(p, 0o444)
        return p
    try:
        os.replace, os.remove, utils.IS_WIN = replace_win, remove_win, True
        workers.opzione = lambda k, d: True if k == "lavoro/cancella_originali" else d
        src = solo_lettura("A.cbr")
        s = run([src])
        assert s["done"] == 1 and not s["errors"] and not occupato[0], s["errors"]
        assert os.listdir(d) == ["A.cbz"] and s["rimasti"] == 0, os.listdir(d)
        posto = solo_lettura("B.cbz")                  # sostituito sul posto
        s = run([posto])
        assert s["done"] == 1 and file_status(posto) == 1, s["errors"]
        src = solo_lettura("C.cbr")
        vietati.append(src)                            # lo vieta il disco di rete: resta, com'era, e si dice
        s = run([src])
        assert s["done"] == 1 and s["rimasti"] == 1 and os.stat(src).st_mode & 0o777 == 0o444
        occupato[0] = 10 ** 6                          # occupato per sempre: ci si arrende, l'originale resta
        try:
            utils.riprova(os.replace, src + ".cbz.tmp", src, secondi=0.3)
            raise AssertionError("doveva arrendersi")
        except PermissionError:
            pass
    finally:
        os.replace, os.remove, utils.IS_WIN = veri
        workers.opzione = vera_opzione

    # --- analisi: ricontrolla solo i file cambiati; cartella e CBZ omonimi non sono doppioni
    calls = []
    real_check = workers.check_integrity
    workers.check_integrity = lambda p: (calls.append(p), real_check(p))[1]
    an = os.path.join(work, "analisi")
    os.makedirs(an)
    x = cbz(os.path.join(an, "X.cbz"), [R])
    folder_x = os.path.join(an, "X")
    png(os.path.join(folder_x, "1.jpg"), G)
    y = cbz(os.path.join(an, "Y.cbz"), [B, G])         # 2 pagine: su Mac due PNG in tinta unita pesano uguale

    def analyse():
        res = []
        aw = workers.AnalysisWorker([x, folder_x, y])
        aw.finished.connect(lambda r, dup: res.append((r, dup)))
        aw.run()
        return res[0]
    res, dupes = analyse()
    assert dupes == 0 and res[folder_x] == 0 and res[x] == 1, res
    n_first = len(calls)
    analyse()
    assert len(calls) == n_first + 1                   # solo la cartella (non costa nulla)
    with zipfile.ZipFile(y, "a") as z:                 # Y cambia: viene ricontrollato
        z.writestr("nuova.png", b"x")
    analyse()
    assert calls[-2:] == [folder_x, y] or y in calls[n_first + 1:]
    workers.check_integrity = real_check

    # --- editor: LoadingWorker estrae ZIP e PDF; archivio rotto → errore
    for path in (x, os.path.join(trash, "Naruto 3.pdf")):
        got = []
        lw = workers.LoadingWorker(path)
        lw.finished.connect(lambda p, t, pages: got.append((t, pages)))
        lw.run()
        assert got and got[0][1], path
        shutil.rmtree(got[0][0])
    broken = os.path.join(an, "rotto.cbz")
    open(broken, "wb").write(b"PK\x03\x04rotto")
    errs = []
    lw = workers.LoadingWorker(broken)
    lw.error.connect(errs.append)
    lw.run()
    assert errs

    # --- Mac: il percorso va come argomento di osascript, mai dentro lo script
    import types
    seen = []
    real_run, real_platform = utils.subprocess.run, sys.platform
    sys.modules["send2trash"] = types.SimpleNamespace(
        send2trash=lambda p: (_ for _ in ()).throw(OSError("no")))
    utils.subprocess.run = lambda args, **kw: (seen.append(args), types.SimpleNamespace(returncode=0))[1]
    sys.platform = "darwin"
    try:
        evil = '/tmp/x" & (do shell script "touch /tmp/pwned") & ".cbz'
        assert utils._trash_file_cross_platform(evil)
    finally:
        sys.platform = real_platform
        utils.subprocess.run = real_run
        del sys.modules["send2trash"]
    evil = os.path.normpath(evil)                     # su Windows le «/» diventano «\\»
    assert seen[0][-1] == evil and not any(evil in a for a in seen[0][:-1])

    # --- "x.CBZ" → "x.cbz" su Windows/macOS è lo stesso file (simulato con un hard link):
    # niente conflitto con se stesso e il CBZ nuovo resta al suo posto
    d = os.path.join(work, "maiuscole")
    os.makedirs(d)
    src = cbz(os.path.join(d, "M.CBZ"), [R, G])
    if not os.path.exists(os.path.join(d, "M.cbz")):   # su un Mac vero è già lo stesso file
        os.link(src, os.path.join(d, "M.cbz"))
    pw = workers.ProcessingWorker(workers.prepare_comic(src), to_webp=True)
    chiesto = []
    pw.ask_permission.connect(lambda *a: (chiesto.append(a), pw.set_permission("skip")))
    pw.run()
    with zipfile.ZipFile(os.path.join(d, "M.cbz")) as z:
        assert not chiesto and z.namelist() == ["0001.webp", "0002.webp"], (chiesto, z.namelist())

    # --- archivio con una pagina rovinata: WebP lo salta, Ripara recupera le altre e lo segnala
    rd = os.path.join(work, "rovinato")
    os.makedirs(rd)
    rotto = os.path.join(rd, "Rotto.cbz")
    with zipfile.ZipFile(rotto, "w", zipfile.ZIP_DEFLATED) as z:
        for n in range(3):
            pagina = os.path.join(rd, f"{n}.png")
            Image.effect_noise((200, 300), 80).convert("RGB").save(pagina)
            z.write(pagina, f"{n + 1:03d}.png")
            os.remove(pagina)
    with zipfile.ZipFile(rotto) as z:
        seconda = z.infolist()[1]
    with open(rotto, "r+b") as f:                     # dati della seconda pagina azzerati a metà
        f.seek(seconda.header_offset + 30 + len(seconda.filename) + seconda.compress_size // 2)
        f.write(b"\0" * 64)
    assert workers.prepare_comic(rotto) == [], "senza recupero il fumetto rovinato si salta"
    # un nome «../vittima.txt» rovinato non fa cancellare un file fuori dalla cartella temporanea
    from comicoptimizer import archives
    trappola, vittima = os.path.join(rd, "Trappola.cbz"), os.path.join(rd, "vittima.txt")
    open(vittima, "w").write("mio")
    with zipfile.ZipFile(trappola, "w") as z:
        z.writestr("../vittima.txt", b"x" * 100)
    with open(trappola, "r+b") as f:                  # CRC sbagliato: l'estrazione fallisce
        f.seek(30 + len("../vittima.txt") + 50)
        f.write(b"y")
    dest = os.path.join(rd, "dest")
    os.makedirs(dest)
    archives._recupera(trappola, dest)
    assert open(vittima).read() == "mio", "il file fuori da dest resta"
    task = workers.prepare_comic(rotto, recupera=True)
    assert task and task[0]["recuperato"] == "2/3 pagine", task
    pw = workers.ProcessingWorker(task, to_webp=False)
    pw.run()
    with zipfile.ZipFile(rotto) as z:
        assert z.namelist() == ["0001.png", "0002.png"], z.namelist()
    # una pagina tagliata a metà resta nel fumetto, ma non conta fra le recuperate
    tagliato, dati = os.path.join(rd, "Tagliato.cbz"), io.BytesIO()
    Image.effect_noise((200, 300), 80).convert("RGB").save(dati, "JPEG")
    dati = dati.getvalue()
    with zipfile.ZipFile(tagliato, "w") as z:
        for n, pagina in enumerate((dati, dati[:len(dati) // 2], dati), 1):
            z.writestr(f"{n:03d}.jpg", pagina)
        terza = z.infolist()[2]
    with open(tagliato, "r+b") as f:
        f.seek(terza.header_offset + 30 + len(terza.filename) + 500)
        f.write(b"\0" * 64)
    task = workers.prepare_comic(tagliato, recupera=True)
    assert task[0]["recuperato"] == "1/3 pagine" and len(task[0]["images"]) == 2, task

    # «Converti in scala di grigi»: tutte le pagine grigie, stesse pagine, ComicInfo conservato;
    # il riepilogo ha una riga per fumetto (per «Salva rapporto…»)
    gd = os.path.join(work, "grigi")
    os.makedirs(gd)
    src = cbz(os.path.join(gd, "Colori.cbz"), [R, G, B], CI)
    pronti = []
    bw = workers.BatchPrepWorker([src], False, ())
    bw.ready.connect(lambda t, m: pronti.extend(t))
    bw.run()
    pronti[0]["grigi"] = True
    summ = []
    pw = workers.ProcessingWorker(pronti, to_webp=False)
    pw.job_done.connect(summ.append)
    pw.run()
    with zipfile.ZipFile(src) as z:
        pagine = [n for n in z.namelist() if n.endswith(".png")]
        assert len(pagine) == 3 and "ComicInfo.xml" in z.namelist(), z.namelist()
        assert all(Image.open(z.open(n)).mode == "L" for n in pagine)
    riga = summ[0]["fumetti"][0]
    assert riga["esito"] == "ok" and riga["pagine_scritte"] == 3 and riga["nuovo"] == src, riga
    assert summ[0]["mode"] == "grigi", "il riepilogo dice «convertiti in scala di grigi», non «riparati»"
    # già in grigio: la seconda volta si salta (il commento dello ZIP lo dice)
    prima = open(src, "rb").read()
    pw = workers.ProcessingWorker([{"src": src, "lazy": True, "pages": 3, "grigi": True}], to_webp=False)
    summ = []
    pw.job_done.connect(summ.append)
    pw.run()
    assert summ[0]["gia_fatti"] == 1 and open(src, "rb").read() == prima, summ[0]

    # WebP: i parametri vanno nel commento; con gli stessi (o qualità più alta, lato più grande) si salta,
    # con un lato più piccolo si rifà. I CBZ di prima (senza parametri): come prima, salvo tutti WebP nel lato
    from comicoptimizer import config
    from comicoptimizer.cbz import gia_convertito
    wd = os.path.join(work, "giafatti")
    os.makedirs(wd)
    w = cbz(os.path.join(wd, "W.cbz"), [R, G])
    config.SOSTITUZIONI.update({"webp/qualita": 80, "webp/lato": 1000, "webp/ricomprimi": False, "lavoro/grigi": False})
    try:
        def webp_di(p):
            summ = []
            pw = workers.ProcessingWorker([{"src": p, "lazy": True, "pages": 2}], to_webp=True)
            pw.job_done.connect(summ.append)
            pw.run()
            return summ[0]
        assert webp_di(w)["done"] == 1
        assert b"webp q=80 lato=1000 grigi=0" in zipfile.ZipFile(w).comment
        prima = open(w, "rb").read()
        assert webp_di(w)["gia_fatti"] == 1 and open(w, "rb").read() == prima, "stessi parametri: saltato"
        assert gia_convertito(w, True, 90, 2000, 0, False), "qualità più alta o lato più grande: non migliora"
        assert not gia_convertito(w, True, 70, 1000, 0, False), "qualità più bassa: si rifà"
        assert not gia_convertito(w, True, 80, 500, 0, False), "lato più piccolo: si rifà"
        assert not gia_convertito(w, True, 80, 1000, 1, False), "pagine b/n in grigio accese dopo: si rifà"
        vecchio = os.path.join(wd, "Vecchio.cbz")
        with zipfile.ZipFile(w) as z, zipfile.ZipFile(vecchio, "w") as v:
            for n in z.namelist():
                v.writestr(n, z.read(n))
            v.comment = b"ComicOptimizer 3.16.0 webp"
        assert gia_convertito(vecchio, True, 80, 1000, 0, False), "di prima, tutto WebP nel lato: saltato"
        assert not gia_convertito(vecchio, True, 80, 1000, 0, True), "con Ricomprimi acceso: si rifà (opzione A)"
        assert not gia_convertito(vecchio, True, 80, 10, 0, False), "pagine più grandi del lato: si rifà"
    finally:
        for k in ("webp/qualita", "webp/lato", "webp/ricomprimi", "lavoro/grigi"):
            config.SOSTITUZIONI.pop(k, None)

    # «Converti in JPG»: formati diversi → tutte JPG, quelle già JPG identiche, il WebP col nome .jpg riconosciuto,
    # lato massimo come per il WebP; poi il fumetto resta JPG finché non si chiede il WebP proprio per lui
    from comicoptimizer.cbz import file_status, scelto_jpg
    jd = os.path.join(work, "jpg")
    os.makedirs(jd)
    misto, pagine = os.path.join(jd, "Misto.cbz"), []
    base = Image.effect_noise((400, 600), 60).convert("RGB")
    trasparente = Image.new("RGBA", (400, 600), (255, 0, 0, 0))
    for nome, img, formato in (("1.jpg", base, "JPEG"), ("2.webp", base, "WEBP"), ("3.png", trasparente, "PNG"),
                               ("4.jpg", base, "WEBP"), ("5.jpeg", base.resize((1000, 1500)), "JPEG"), ("6.gif", base, "GIF")):
        b = io.BytesIO()
        img.save(b, formato)
        pagine.append((nome, b.getvalue()))
    with zipfile.ZipFile(misto, "w") as z:
        for nome, dati in pagine:
            z.writestr(nome, dati)
        z.writestr("ComicInfo.xml", "<ComicInfo><Series>Prova</Series></ComicInfo>")
    config.SOSTITUZIONI.update({"webp/qualita": 85, "webp/lato": 900, "webp/ricomprimi": False, "lavoro/grigi": False})
    try:
        def lavora(p, formato, **altro):
            summ = []
            pw = workers.ProcessingWorker([{"src": p, "lazy": True, "pages": 6, **altro}], to_webp=formato)
            pw.job_done.connect(summ.append)
            pw.run()
            return summ[0]
        s = lavora(misto, "jpg")
        assert s["done"] == 1 and s["mode"] == "jpg" and not s["pages_kept"] and not s["errors"], s
        with zipfile.ZipFile(misto) as z:
            nomi = sorted(n for n in z.namelist() if n != "ComicInfo.xml")
            assert nomi == [f"{i:04d}.jpg" for i in range(1, 7)] and b"Prova" in z.read("ComicInfo.xml"), nomi
            aperte = [Image.open(io.BytesIO(z.read(n))) for n in nomi]
            assert all(a.format == "JPEG" for a in aperte), [a.format for a in aperte]
            assert z.read("0001.jpg") == pagine[0][1], "già JPG e nel lato: copiata, senza perdere qualità"
            assert aperte[4].size == (600, 900), "più grande di «Leggi su»: ridotta"
            assert min(aperte[2].getpixel((5, 5))) > 240, "trasparente: sfondo bianco"
        assert file_status(misto) == 3 and scelto_jpg(misto), "conta come convertito"
        prima = open(misto, "rb").read()
        assert lavora(misto, "jpg")["gia_fatti"] == 1 and lavora(misto, True, tieni_jpg=True)["gia_fatti"] == 1
        assert open(misto, "rb").read() == prima, "già fatto: non si tocca"
        lavora(misto, False)
        assert file_status(misto) == 3, "riparato dopo: resta JPG scelto"
        assert lavora(misto, True)["done"] == 1 and not scelto_jpg(misto), "chiesto il WebP: torna in WebP"
        # tutto in JPG ma mai scelto: si segna, le pagine restano identiche
        solo = os.path.join(jd, "Solo.cbz")
        with zipfile.ZipFile(solo, "w") as z:
            z.writestr("a.jpg", pagine[0][1])
        assert file_status(solo) == 1 and lavora(solo, "jpg")["done"] == 1 and file_status(solo) == 3
        assert zipfile.ZipFile(solo).read("0001.jpg") == pagine[0][1]
    finally:
        for k in ("webp/qualita", "webp/lato", "webp/ricomprimi", "lavoro/grigi"):
            config.SOSTITUZIONI.pop(k, None)

    # --- audit: errori che prima bloccavano l'app o rovinavano un fumetto
    au = os.path.join(work, "audit")
    os.makedirs(au)
    # fumetto senza pagine (editor con tutte le pagine tolte): errore, originale intatto
    keep = cbz(os.path.join(au, "Intatto.cbz"), [R])
    before = open(keep, "rb").read()
    summ = []
    pw = workers.ProcessingWorker([{"src": keep, "images": [], "tmp": None, "comicinfo": None,
                                    "edited": True}])
    pw.job_done.connect(summ.append)
    pw.run()
    assert summ[0]["done"] == 0 and summ[0]["errors"] and open(keep, "rb").read() == before
    # file senza permesso di lettura: l'importazione lo salta e finisce
    locked = cbz(os.path.join(au, "Bloccato.cbz"), [R])
    got = []
    iw = workers.ImportWorker([au])
    iw.finished.connect(lambda ok, skipped: got.append((ok, skipped)))
    with illeggibile(locked):
        iw.run()
    assert got and [p for p, _ in got[0][0]] == [keep] and [p for p, _ in got[0][1]] == [locked], got
    # errore imprevisto nella preparazione: quel fumetto è saltato, "ready" arriva comunque
    real_tmp = workers.make_temp_dir
    workers.make_temp_dir = lambda: (_ for _ in ()).throw(OSError("disco pieno"))
    ready = []
    bw = workers.BatchPrepWorker([keep], False)
    bw.ready.connect(lambda t, m: ready.append(t))
    bw.run()
    workers.make_temp_dir = real_tmp
    assert ready == [[]]
    # editor su una cartella con ComicInfo.xml illeggibile: messaggio di errore, non blocco
    fold = os.path.join(au, "Cartella")
    png(os.path.join(fold, "1.jpg"), R)
    ci_path = os.path.join(fold, "ComicInfo.xml")
    open(ci_path, "w").write("<ComicInfo/>")
    errs = []
    lw = workers.LoadingWorker(fold)
    lw.error.connect(errs.append)
    with illeggibile(ci_path):
        lw.run()
    assert errs and "apertura" in errs[0]
    # Windows, disco di rete: niente "cestino" (cancellerebbe per sempre), il file resta
    assert utils._senza_cestino(keep) is False                 # non Windows
    real_net = utils._senza_cestino
    utils._senza_cestino = lambda p: True
    assert utils._trash_file_cross_platform(keep) is False and os.path.exists(keep)
    utils._senza_cestino = real_net
    # il percorso arriva a send2trash normalizzato (su Windows «C:/Fumetti» diventa «C:\\Fumetti»)
    import types
    dati = []
    vero_modulo, sys.modules["send2trash"] = sys.modules.get("send2trash"), types.SimpleNamespace(send2trash=dati.append)
    try:
        assert utils._trash_file_cross_platform(os.path.dirname(keep) + "//" + os.path.basename(keep))
    finally:
        sys.modules.pop("send2trash") if vero_modulo is None else sys.modules.update(send2trash=vero_modulo)
    assert dati == [os.path.normpath(keep)], dati
    # e nemmeno su una chiavetta (tipo 2); un disco interno (3) il cestino ce l'ha
    import ctypes
    from unittest import mock
    for tipo, senza in ((2, True), (3, False), (4, True)):
        with mock.patch.object(utils, "IS_WIN", True), mock.patch.object(ctypes, "windll", create=True) as windll:
            windll.kernel32.GetDriveTypeW.return_value = tipo
            assert utils._senza_cestino(keep) is senza, tipo

    # --- editor: due immagini aggiunte con lo stesso nome restano due pagine diverse
    import comicoptimizer.editor as ed
    etmp = os.path.join(au, "editor_tmp")
    png(os.path.join(etmp, "0001.png"), R)
    png(os.path.join(au, "a", "01.png"), G)
    png(os.path.join(au, "b", "01.png"), B)
    ed.QFileDialog.getOpenFileNames = lambda *a: ([os.path.join(au, "a", "01.png"),
                                                    os.path.join(au, "b", "01.png")], "")
    dlg = ed.AdvancedEditor(keep, etmp, [os.path.join(etmp, "0001.png")])
    dlg.add_ext()
    paths = dlg.get_paths()
    assert len(paths) == 3 and len(set(paths)) == 3, paths
    colors = [Image.open(p).convert("RGB").getpixel((5, 5)) for p in paths[1:]]
    assert colors[0][1] > 200 and colors[1][2] > 200, colors
    # miniature caricate poco alla volta, poi l'animazione sparisce
    for _ in range(50):
        app.processEvents()
    assert dlg.attesa.isHidden() and all(not w.img.pixmap().isNull() for w in dlg.page_widgets)
    # pagina tolta prima che arrivi la sua miniatura: il caricamento va avanti (andava in errore all'infinito)
    from PyQt6.QtCore import QTimer
    dlg2 = ed.AdvancedEditor(keep, etmp, [os.path.join(etmp, "0001.png")] * 12)
    dlg2._togli_pagina(dlg2.page_widgets[9])
    QTimer.singleShot(300, app.quit)
    app.exec()
    assert len(dlg2.page_widgets) == 11 and not dlg2._da_caricare and dlg2.attesa.isHidden()
    assert all(not w.img.pixmap().isNull() for w in dlg2.page_widgets)
    # foto girata dal suo EXIF: convertita resta dritta, in WebP, in grigio, dall'EPUB
    from comicoptimizer.epub_export import _pagina
    from comicoptimizer.images import _prepare_page
    girata, exif = os.path.join(au, "girata.jpg"), Image.Exif()
    exif[0x0112] = 6
    Image.effect_noise((300, 200), 90).convert("RGB").save(girata, exif=exif, quality=100)
    for n, (webp, grigi) in enumerate(((True, 0), (False, 2))):
        with Image.open(_prepare_page((girata, os.path.join(au, f"g{n}"), webp, 50, 0, False, grigi))[0]) as im:
            assert im.size == (200, 300) and im.getexif().get(0x0112, 1) == 1, (webp, grigi, im.size)
    assert _pagina(open(girata, "rb").read(), 0)[2:] == (200, 300)
    # esporta: le pagine scelte col click, mai sovrascrivendo
    uscita = os.path.join(au, "esportate")
    os.makedirs(uscita)
    from PyQt6.QtCore import Qt
    ctrl, shift = Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.ShiftModifier
    dlg.clic(dlg.page_widgets[0], Qt.KeyboardModifier.NoModifier)
    dlg.clic(dlg.page_widgets[1], Qt.KeyboardModifier.NoModifier)
    assert [x.scelta for x in dlg.page_widgets[:3]] == [False, True, False], "il click sceglie solo quella"
    dlg.clic(dlg.page_widgets[2], ctrl)
    assert [x.scelta for x in dlg.page_widgets[:3]] == [False, True, True], "Ctrl+click aggiunge"
    dlg.clic(dlg.page_widgets[0], shift)
    assert [x.scelta for x in dlg.page_widgets[:3]] == [True, True, True], "Shift+click: intervallo"
    dlg.clic(dlg.page_widgets[0], ctrl)
    scelte = [w.path for w in dlg.page_widgets if w.scelta]
    assert len(scelte) == 2
    dlg.esporta(scelte, uscita)
    dlg.esporta(scelte[:1], uscita)
    assert sorted(os.listdir(uscita)) == sorted([os.path.basename(scelte[0]), os.path.basename(scelte[1]),
                                                 os.path.splitext(os.path.basename(scelte[0]))[0] + " (1).png"])
    dlg.reject()

    window_checks(app, work)
    print("TUTTO OK")


def window_checks(app, work):
    import comicoptimizer.main_window as mw
    from comicoptimizer.workers import BatchPrepWorker
    from PyQt6.QtTest import QTest

    infos = []
    mw.QMessageBox.information = lambda *a: infos.append(a[-1])
    w = mw.MainWindow()
    w.show()

    # «Converti in scala di grigi»: chiede conferma, poi un lavoro con 'grigi' su ogni fumetto
    lavori, vera_domanda, vero_lavoro = [], mw.QMessageBox.question, w.process_paths
    w.process_paths = lambda p, webp, extra=None: lavori.append((p, webp, extra("x")))
    mw.QMessageBox.question = lambda *a: mw.QMessageBox.StandardButton.No
    w.converti_grigi(["a.cbz"])
    mw.QMessageBox.question = lambda *a: mw.QMessageBox.StandardButton.Yes
    w.converti_grigi(["a.cbz"])
    assert lavori == [(["a.cbz"], False, {"grigi": True})], lavori
    # «Converti in JPG»: chiede conferma anche lui
    w.process_paths = lambda p, formato: lavori.append((p, formato))
    mw.QMessageBox.question = lambda *a: mw.QMessageBox.StandardButton.No
    w.converti_jpg(["a.cbz"])
    mw.QMessageBox.question = lambda *a: mw.QMessageBox.StandardButton.Yes
    w.converti_jpg(["a.cbz"])
    assert lavori[1:] == [(["a.cbz"], "jpg")], lavori
    mw.QMessageBox.question, w.process_paths = vera_domanda, vero_lavoro
    # «Salva rapporto…»: il JSON dove sceglie l'utente, con lo SHA-256 del file nuovo
    import json
    nuovo = os.path.join(work, "Nuovo.cbz")
    open(nuovo, "wb").write(b"abc")
    dove = os.path.join(work, "rapporto.json")
    vero_dialogo = mw.QFileDialog.getSaveFileName
    mw.QFileDialog.getSaveFileName = lambda *a, **k: (dove, "")
    w.salva_rapporto({"fumetti": [{"originale": "x.cbr", "nuovo": nuovo, "esito": "ok"}]})
    mw.QFileDialog.getSaveFileName = vero_dialogo
    from time import monotonic
    fine = monotonic() + 10
    while not os.path.exists(dove) and monotonic() < fine:
        app.processEvents()
    j = json.load(open(dove))
    assert j["totali"]["ok"] == 1 and j["fumetti"][0]["sha256"].startswith("ba7816bf"), j

    # un lavoro alla volta: con un lavoro in corso, Fix/Edita/Unisci/Rinomina/Cestina aspettano
    started = []
    real_start = BatchPrepWorker.start
    BatchPrepWorker.start = lambda self: started.append(self)
    w.current_worker = object()
    for call in (w.merge_selected, lambda: w.open_editor("x"), lambda: w.rename_cards(["x"]),
                 w.trash_selected, lambda: w.confirm_and_trash("x")):
        call()
    assert started == [] and len(infos) == 5
    w.current_worker = None
    fake_prep = BatchPrepWorker([], False)
    w._add_thread(fake_prep)                          # estrazione in corso (prima dell'elaborazione)
    assert w._busy()
    w._discard_thread(fake_prep)
    assert not w._busy()
    BatchPrepWorker.start = real_start

    # Esporta EPUB: chiede la cartella (e la ricorda), lavora in background, intanto è occupato
    import io
    import time
    from PIL import Image
    sorgente = os.path.join(work, "epub_src.cbz")
    pagina = io.BytesIO()
    Image.new("RGB", (40, 60), (9, 9, 200)).save(pagina, "PNG")
    with zipfile.ZipFile(sorgente, "w") as z:
        z.writestr("1.png", pagina.getvalue())
    cartella_epub = os.path.join(work, "epub_out")
    os.makedirs(cartella_epub)
    vero_dir = mw.QFileDialog.getExistingDirectory
    cfg = mw.QSettings(*mw.config.SETTINGS)
    prima = {k: cfg.value(k) for k in ("epub/cartella", "epub/cartella_fissa")}   # le impostazioni vere
    for k in ("epub/lato", "epub/grigi", "epub/per_serie"):
        prima[k] = cfg.value(k)
        cfg.remove(k)
    mw.QFileDialog.getExistingDirectory = lambda *a: cartella_epub
    riepiloghi, scelta = [], ["Usa il nome del file"]

    def finto_exec(box):                              # il riepilogo si annota; alla domanda si sceglie `scelta`
        riepiloghi.append(box.text())
        for b in box.buttons():
            if b.text() == scelta[0]:
                b.click()
        return 0
    mw.QMessageBox.exec = finto_exec

    def aspetta():
        fine = time.monotonic() + 20
        while w._esportando and time.monotonic() < fine:
            app.processEvents()
            time.sleep(0.01)
    try:
        # il fumetto non ha info: si chiede; «Annulla» non fa niente
        scelta[0] = "Annulla"
        w.esporta_epub([sorgente])
        assert not w._esportando and os.listdir(cartella_epub) == [] and "non hanno serie" in riepiloghi[-1]
        scelta[0] = "Usa il nome del file"
        w.esporta_epub([sorgente])
        assert w._busy(), "un lavoro alla volta anche durante l'esportazione"
        aspetta()
        assert os.listdir(cartella_epub) == ["epub_src.epub"], os.listdir(cartella_epub)
        assert riepiloghi[-1].startswith("1 EPUB"), riepiloghi
        assert mw.QSettings(*mw.config.SETTINGS).value("epub/cartella") == cartella_epub
        # cartella fissa delle Opzioni: niente domanda
        mw.QSettings(*mw.config.SETTINGS).setValue("epub/cartella_fissa", True)
        mw.QFileDialog.getExistingDirectory = lambda *a: (_ for _ in ()).throw(AssertionError("non doveva chiedere"))
        w.esporta_epub([sorgente])
        aspetta()
        assert sorted(os.listdir(cartella_epub)) == ["epub_src.epub", "epub_src_1.epub"]
        # «Scrivi le info…»: Info e rinomina sui fumetti senza info, poi l'EPUB col nome nuovo
        rinominato = os.path.join(work, "Lupo 1.cbz")
        os.rename(sorgente, rinominato)
        aperti = []
        vero_rename = w.rename_cards

        def finta_info(ps):                           # chiusa senza scrivere niente: si richiede
            aperti.append(ps)
            scelta[0] = "Usa il nome del file"
            return type("Dlg", (), {"paths": [rinominato], "da_sistemare": False})
        w.rename_cards = finta_info
        scelta[0] = "Scrivi le info…"
        domande = len(riepiloghi)
        try:
            w.esporta_epub([sorgente])
            aspetta()
        finally:
            w.rename_cards = vero_rename
        assert aperti == [[sorgente]] and "Lupo 1.epub" in os.listdir(cartella_epub)
        assert sum("non hanno serie" in r for r in riepiloghi[domande:]) == 2, "ha richiesto"
    finally:
        mw.QFileDialog.getExistingDirectory = vero_dir
        if "exec" in vars(mw.QMessageBox):         # con del: rimettere QMessageBox.exec lo romperebbe
            del mw.QMessageBox.exec
        for k, v in prima.items():
            cfg.remove(k) if v is None else cfg.setValue(k, v)

    # Suwayomi: chi prende la serie dalla cartella dipende dalla libreria aperta e dalle risposte
    serie = os.path.join(work, "One Piece")
    os.makedirs(serie)
    cap, normale = os.path.join(serie, "TCB_Chapter 3.cbz"), os.path.join(work, "Batman 1.cbz")
    for f in (cap, normale):
        open(f, "w").close()
    norm_lib, suwa_lib = os.path.join(work, "lib_fumetti"), os.path.join(work, "lib_suwa")
    infos = {norm_lib: {"nome": "Fumetti"}, suwa_lib: {"nome": "Manga", "suwayomi": True}}
    veri = mw.librerie, mw.info_libreria, mw.salva_info, w._chiedi, w._apri_libreria, w.library.root, w.library.options
    domande, risposte, aperte, salvate = [], [], [], []
    mw.librerie = lambda: list(infos)
    mw.info_libreria = lambda c: infos[c]
    mw.salva_info = lambda c, **v: salvate.append((c, v))
    w._chiedi = lambda testo, *a: domande.append(testo) or risposte.pop(0)
    w._apri_libreria = aperte.append
    mw.config.SOSTITUZIONI["libreria/auto"] = True
    try:
        w.library.root = suwa_lib                     # A: libreria Suwayomi, il normale chiede dove
        risposte[:] = [(False, None, True)]           # «Tieni», non chiedere più
        assert w._suwayomi([cap, normale]) == {cap} and "Batman 1.cbz" in domande[-1]
        assert salvate == [(suwa_lib, {"normali_ok": True})]
        infos[suwa_lib]["normali_ok"] = True
        n = len(domande)
        assert w._suwayomi([cap, normale]) == {cap} and len(domande) == n, "non chiede più"
        w.library.root = norm_lib                     # B: libreria normale, c'è una Suwayomi: si propone
        risposte[:] = [(True, None, False), (True, suwa_lib, False)]
        assert w._suwayomi([cap, normale]) == {cap} and aperte == [suwa_lib]
        risposte[:] = [(False, None, False)]          # «No, sono fumetti normali»
        assert w._suwayomi([cap]) == set()
        assert w._suwayomi([normale]) == set() and not risposte, "nomi normali: nessuna domanda"
        del infos[suwa_lib]                           # nessuna libreria Suwayomi: Opzioni, poi da capo
        opzioni, rifatti = [], []
        w.library.options = lambda: opzioni.append(1)
        vero_dopo, w.info_dopo_import = w.info_dopo_import, rifatti.append
        risposte[:] = [(True, None, False), (True, None, False)]
        assert w._suwayomi([cap]) is None and opzioni and rifatti == [[cap]]
        w.info_dopo_import = vero_dopo
        mw.config.SOSTITUZIONI["libreria/auto"] = False   # spostamento spento: solo la domanda sulla serie
        risposte[:] = [(True, None, False)]
        n = len(domande)
        assert w._suwayomi([cap, normale]) == {cap} and len(domande) == n + 1 and "cartella sopra" in domande[-1]
    finally:
        mw.librerie, mw.info_libreria, mw.salva_info, w._chiedi, w._apri_libreria, w.library.root, \
            w.library.options = veri
        mw.config.SOSTITUZIONI.pop("libreria/auto", None)

    # tanti fumetti fuori dalla lista (fine di «Salva dati, converti e sposta»): la griglia si ridisegna una volta
    molti = []
    for i in range(40):
        molti.append(os.path.join(work, f"molti_{i}.cbz"))
        open(molti[-1], "w").close()
    w.import_files([(p, 1) for p in molti])
    ridisegni, vero_refresh = [], w.refresh_grid
    w.refresh_grid = lambda: ridisegni.append(1)
    w.togli(molti + ["non in lista"])
    w.refresh_grid = vero_refresh
    assert ridisegni == [1] and not any(p in w.cards for p in molti), ridisegni
    w.refresh_grid()

    # «Azioni» sulla card: il menu del tasto destro, solo per quella card (anche con altre selezionate)
    uno, due = (os.path.join(work, n) for n in ("azioni_1.cbz", "azioni_2.cbz"))
    for f in (uno, due):
        open(f, "w").close()
    w.import_files([(uno, 1), (due, 1)])
    w.cards[due].selected = True
    voci, vero_menu = [], mw.QMenu.exec
    mw.QMenu.exec = lambda self, *a: voci.extend(x.text() for x in self.actions())
    try:
        assert w.cards[uno].btn_r.text() == "Azioni"
        w.cards[uno].btn_r.click()
    finally:
        mw.QMenu.exec = vero_menu
    assert w._selected() == [uno] and "Info e rinomina" in voci and not any(v.startswith("Unisci") for v in voci), voci
    w.togli([uno, due])

    # Unisci: l'elenco si riordina trascinando, e l'unione segue quell'ordine
    from PyQt6.QtCore import Qt
    unioni = []
    w._run_prep = lambda sel, webp, ready: unioni.append(sel)
    real_exec = mw.MergeDialog.exec

    def trascina(dlg):
        assert dlg.lst.dragDropMode() == dlg.lst.DragDropMode.InternalMove
        assert dlg.name.text() == "b 1", "il nome del primo"
        dlg.lst.insertItem(0, dlg.lst.takeItem(2))     # quello che fa il trascinamento
        assert dlg.name.text() == "b 10", "segue il nuovo primo"
        spunte = lambda: [dlg.lst.item(i).checkState() == Qt.CheckState.Checked for i in range(3)]
        assert spunte() == [False, True, False], "di serie le info del primo, anche dopo lo spostamento"
        dlg.lst.item(2).setCheckState(Qt.CheckState.Checked)
        assert spunte() == [False, False, True], "una spunta sola"
        dlg.lst.item(2).setCheckState(Qt.CheckState.Unchecked)
        assert spunte() == [False, False, True], "l'ultima spunta non si toglie"
        dlg.name.setText("Scelto da me")
        dlg.lst.insertItem(0, dlg.lst.takeItem(1))
        assert dlg.name.text() == "Scelto da me", "il nome scritto a mano resta"
        dlg.lst.insertItem(1, dlg.lst.takeItem(0))   # di nuovo come prima: b 10, b 1, b 2
        return True
    mw.MergeDialog.exec = trascina
    w.merge_paths(["/x/b 2.cbz", "/x/b 10.cbz", "/x/b 1.cbz"])
    mw.MergeDialog.exec = real_exec
    del w._run_prep
    assert unioni == [["/x/b 10.cbz", "/x/b 1.cbz", "/x/b 2.cbz"]], unioni
    pronti = [{'images': [n], 'tmp': None, 'comicinfo': n + ".xml"} for n in unioni[0]]
    w.start_processing = lambda tasks, webp: unioni.append(tasks)
    w._run_prep = lambda sel, webp, ready: ready(pronti, False)
    mw.MergeDialog.exec = trascina
    w.merge_paths(["/x/b 2.cbz", "/x/b 10.cbz", "/x/b 1.cbz"])
    mw.MergeDialog.exec = real_exec
    del w._run_prep, w.start_processing
    assert unioni[-1][0]['comicinfo'] == "/x/b 2.cbz.xml", "le info del fumetto spuntato"

    # col mouse sopra: solo i campi riempiti, mai la trama
    from comicoptimizer.dialogs import info_scritte
    con_info = os.path.join(work, "con info.cbz")
    with zipfile.ZipFile(con_info, "w") as z:
        z.writestr("001.jpg", b"x")
        z.writestr("ComicInfo.xml", "<ComicInfo><Series>Rocket Fox</Series><Title></Title>"
                                    "<Summary>Lunga trama</Summary><Year>2025</Year></ComicInfo>")
    assert info_scritte(con_info) == "Series: Rocket Fox\nYear: 2025", info_scritte(con_info)
    assert info_scritte("/x/non esiste.cbr") == ""

    # cartella con più sottocartelle: si chiede se è davvero un solo fumetto
    from PIL import Image
    lib = os.path.join(work, "Libreria")
    for sub in ("Saga", "Naruto"):
        os.makedirs(os.path.join(lib, sub))
        Image.new("RGB", (10, 10)).save(os.path.join(lib, sub, "1.jpg"))
    answer = ["No"]
    mw.QMessageBox.exec = lambda self: 0
    mw.QMessageBox.clickedButton = lambda self: next(
        b for b in self.buttons() if b.text().startswith(answer[0]))
    w.import_files([(lib, 2)])
    assert lib not in w.cards
    answer[0] = "Sì"
    w.import_files([(lib, 2)])
    assert lib in w.cards and w.cards[lib].status_code == 0
    w.clear_all()

    # OFFICINA ▸ apre la lista anche vuota; i fumetti trascinati lì non passano da Info e rinomina.
    # Dopo ← LIBRERIA si torna come prima: trascinati, aprono Info e rinomina
    from PyQt6.QtCore import QMimeData, QPointF, QUrl
    from PyQt6.QtGui import QDropEvent
    sciolto = os.path.join(work, "sciolto.cbz")
    with zipfile.ZipFile(sciolto, "w") as z:
        z.writestr("001.jpg", b"x")
    aperte = []
    w.rename_cards = lambda paths, chiudi="", **_k: aperte.append(paths)

    def trascina_file():
        dati = QMimeData()
        dati.setUrls([QUrl.fromLocalFile(sciolto)])
        w.dropEvent(QDropEvent(QPointF(5, 5), Qt.DropAction.CopyAction, dati, Qt.MouseButton.NoButton,
                               Qt.KeyboardModifier.NoModifier))
        for _ in range(100):
            QTest.qWait(50)
            if sciolto in w.cards and not w.active_threads:
                break
        assert sciolto in w.cards and w.views.currentWidget() is w.work_tab
    w.library.b_lavoro.click()
    assert w.views.currentWidget() is w.work_tab and not w.cards and w.top_bar_scroll.isVisibleTo(w), "vuota, ma aperta"
    assert w.library.b_lavoro.text() == "OFFICINA ▸"
    trascina_file()
    assert aperte == []
    w.clear_all()
    assert w.views.currentWidget() is w.work_tab, "svuotata: resta aperta"
    w.btn_lib.click()
    trascina_file()
    assert aperte == [[sciolto]], aperte
    del w.rename_cards
    w.clear_all()

    # miniature: poche alla volta, e nessun thread dimenticato (anche se falliscono)
    fakes = []
    for i in range(30):
        p = os.path.join(work, f"finto {i}.cbz")
        open(p, "wb").write(b"non un archivio")
        fakes.append((p, 1))
    w.import_files(fakes)
    assert w._thumbs_running <= w.THUMBS_AT_ONCE
    for _ in range(200):
        QTest.qWait(50)
        if not w._thumbs_running and not w._thumb_queue:
            break
    assert w._thumbs_running == 0 and not w._thumb_queue
    assert not any(isinstance(t, mw.ThumbWorker) for t in w.active_threads)

    # AZIONI: senza selezione i fumetti idonei della lista, con una selezione solo quelli ("AZIONI (N)")
    from PyQt6.QtWidgets import QMenu
    tenuti = []

    def voci():
        m = QMenu()
        tenuti.append(m)                               # altrimenti Qt cancella le voci
        w._riempi_azioni(m)
        return {a.text(): a for a in m.actions() if a.text()}
    lavori = []
    w.process_paths = lambda paths, webp: lavori.append((len(paths), webp))
    n = len(w.cards)
    testi = list(voci())
    assert testi[testi.index(f"Converti WebP ({n})") + 1].startswith("Converti in JPG ("), testi
    voci()[f"Converti WebP ({n})"].trigger()
    list(w.cards.values())[0].selected = True
    w._update_sel_buttons()
    voci()["Ripara/Converti CBZ (1)"].trigger()
    assert lavori == [(n, True), (1, False)], lavori
    assert w.btn_all.text() == "AZIONI (1)"
    assert w.btn_rename.text() == "INFO E RINOMINA"

    # cestino non disponibile per più file: un solo messaggio, i file restano
    warns = []
    mw.QMessageBox.warning = lambda *a: warns.append(a[-1])
    mw._trash_file_cross_platform = lambda p: False
    w.trash_files(list(w.cards)[:3])
    assert len(warns) == 1 and "3 file non spostati" in warns[0] and len(w.cards) == 30
    w._closing = True


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        main(work)
