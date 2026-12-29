"""Test dei possibili doppioni (JPG e WebP) e di «Tieni tutte le copie», su fumetti inventati. Uso:

    venv/bin/python tests/test_doppioni.py
"""
import io
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def attendi(app, condizione, secondi=20):
    fine = time.time() + secondi
    while time.time() < fine:
        app.processEvents()
        if condizione():
            return True
        time.sleep(0.01)
    return False


def pagina(seme):
    """Una tavola inventata: riquadri grigi a caso."""
    from PIL import Image, ImageDraw
    r = random.Random(seme)
    img = Image.new("RGB", (600, 900), "white")
    d = ImageDraw.Draw(img)
    for _ in range(25):
        x, y = r.randrange(500), r.randrange(800)
        d.rectangle((x, y, x + r.randrange(60, 300), y + r.randrange(60, 300)), fill=(r.randrange(256),) * 3)
    return img


def fumetto(path, semi, formato="JPEG", lato=1.0, info=""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        for i, s in enumerate(semi):
            img, b = pagina(s), io.BytesIO()
            img.resize((int(600 * lato), int(900 * lato))).save(b, formato, quality=80)
            z.writestr(f"{i + 1:03d}.{'jpg' if formato == 'JPEG' else 'webp'}", b.getvalue())
        if info:
            z.writestr("ComicInfo.xml", f"<ComicInfo>{info}</ComicInfo>")
    return path


def test_aspetto(work):
    """Stesso fumetto in JPG e WebP, anche rimpicciolito e con copertine in più; un altro no, un volume neppure."""
    from comicoptimizer import doppioni
    semi = list(range(14))
    f = lambda nome, *a, **k: fumetto(os.path.join(work, nome), *a, **k)
    jpg = f("a.cbz", semi, info="<Number>1</Number><LanguageISO>it</LanguageISO>")
    webp = f("b.cbz", [100, 101] + semi, "WEBP", 0.6, info="<Number>01</Number>")
    altro = f("c.cbz", range(200, 214))
    volume = f("d.cbz", list(range(300, 320)) + semi)
    inglese = f("e.cbz", semi, "WEBP", info="<LanguageISO>en</LanguageISO>")
    corto = f("f.cbz", semi[:5])
    bianche = f("g.cbz", semi)
    # stesse pagine in fondo (pubblicità), fumetti diversi
    pubblicita2 = f("l.cbz", list(range(710, 720)) + list(range(20, 32)))
    pubblicita3 = f("m.cbz", list(range(730, 740)) + list(range(20, 32)))
    tutti = [jpg, webp, altro, volume, inglese, corto, bianche, pubblicita2, pubblicita3]
    for p in tutti:
        doppioni.prendi(p)
    assert not doppioni.IMPRONTE[corto][3] and all(doppioni.nota(p) for p in tutti)
    trovate = {frozenset(c) for c in doppioni.coppie_simili(tutti)}
    assert frozenset((jpg, webp)) in trovate and frozenset((webp, bianche)) in trovate, trovate
    assert frozenset((jpg, inglese)) not in trovate, "lingua diversa nelle info: un'altra edizione"
    assert doppioni._simili(doppioni.IMPRONTE[pubblicita2], doppioni.IMPRONTE[pubblicita3])
    assert frozenset((pubblicita2, pubblicita3)) not in trovate, "uguali solo in fondo: due numeri diversi"
    assert not any({altro, volume, corto} & c for c in trovate), trovate
    assert doppioni.gruppi([(jpg, webp), (webp, bianche)]) == [[jpg, webp, bianche]]
    if shutil.which("7z"):                            # non ZIP: le tre pagine le tira fuori 7z
        cb7 = os.path.join(work, "h.cb7")
        with tempfile.TemporaryDirectory() as t:
            zipfile.ZipFile(jpg).extractall(t)
            subprocess.run(["7z", "a", "-t7z", cb7, "."], cwd=t, check=True, capture_output=True)
        assert doppioni.impronta(cb7) == doppioni.IMPRONTE[jpg][2:4]
    # una pagina senza disegno non dice niente, e da sola non basta
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (600, 900), "white").save(b, "JPEG")
    assert doppioni._aspetto(b.getvalue()) is None
    a = [0, 0, 14, [1, 2, 3]]
    assert doppioni._simili(a, [0, 0, 14, [1, 2, None]]) and not doppioni._simili(a, [0, 0, 14, [1, None, None]])


def test_libreria(app, work):
    """Il filtro, «Tieni tutte le copie» (certi e possibili), la copia nuova, la rinomina, l'avviso importando."""
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QMenu, QMessageBox
    from comicoptimizer import doppioni, history, library
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.main_window import MainWindow
    lib, altra = os.path.join(work, "lib"), os.path.join(work, "altra")
    semi = list(range(400, 414))
    jpg, webp = fumetto(os.path.join(lib, "X", "A.cbz"), semi), fumetto(os.path.join(lib, "Y", "B.cbz"), semi, "WEBP")
    uno = fumetto(os.path.join(lib, "Uno.cbz"), range(500, 514))
    due = shutil.copy(uno, os.path.join(lib, "Due.cbz"))
    fumetto(os.path.join(altra, "Z.cbz"), semi, "WEBP")   # un'altra libreria: non c'entra
    QSettings(*SETTINGS).setValue("librerie", [lib, altra])
    QSettings(*SETTINGS).setValue("libreria/attiva", lib)
    doppioni.IMPRONTE.clear()
    win = MainWindow()
    v = win.library
    v.set_root(lib)
    v.report = lambda: None
    vero_info, vera_dom, avvisi = QMessageBox.information, QMessageBox.question, []
    QMessageBox.information = staticmethod(lambda *a, **k: avvisi.append(a[2]))
    filtro = lambda nome: v.filtro.setCurrentIndex([t for t, _s in library.FILTRI].index(nome))
    fermo, menu = lambda: v.scanner is None, []

    def voci(*paths):
        for i in range(v.list.count()):
            v.list.item(i).setSelected(v.paths[i] in paths)
        m = QMenu()
        v._riempi_azioni(m)
        menu.append(m)                                # tenuto vivo: con lui spariscono le sue voci
        return {a.text(): a for a in m.actions()}
    try:
        v.scan()
        assert attendi(app, fermo) and list(v.dupe_of) in ([due], [uno]), v.dupe_of
        filtro("Possibili doppioni")
        assert attendi(app, lambda: fermo() and v.paths == [jpg, webp]), (v.paths, v.simili)
        assert "somiglia a «B.cbz»" in v.list.item(0).toolTip()
        assert not any(t.startswith("Cestina doppioni") for t in voci(jpg, webp)), "mai fra quelli da cestinare"
        assert "Non sono doppioni / tieni tutte le copie" not in voci(), "solo su quelli scelti"

        # tenute tutte e due: spariscono, anche dopo una ricerca nuova e una rinomina
        voci(jpg)["Non sono doppioni / tieni tutte le copie"].trigger()
        assert v.paths == [] and doppioni.tenute_insieme(jpg, webp)
        nuovo = os.path.join(lib, "X", "Altro nome.cbz")
        win._do_renames([(jpg, nuovo)], history.new_batch())
        assert doppioni.tenute_insieme(nuovo, webp)
        fuori = os.path.join(lib, "Y", "Rinominato fuori.cbz")
        os.rename(webp, fuori)                        # fuori dal programma: lo riconosce il controllo
        v.scan()
        assert attendi(app, fermo)
        v.cerca_simili()
        assert attendi(app, fermo) and doppioni.tenute_insieme(nuovo, fuori) and v.simili == [], v.simili

        # doppioni certi: tenuti, una terza copia si segnala, e si può ripensarci
        filtro("Doppioni")
        assert sorted(v.paths) == sorted([uno, due])
        voci(due)["Non sono doppioni / tieni tutte le copie"].trigger()
        assert v.paths == [] and not v.dupe_of
        terza = shutil.copy(uno, os.path.join(lib, "0.cbz"))   # il nome più corto: non deve far togliere le altre due
        v.scan()
        assert attendi(app, fermo) and list(v.dupe_of) == [terza], v.dupe_of
        filtro("Cartella scelta")
        v.show_folder(lib)
        voci(uno)["Segnala di nuovo i doppioni"].trigger()
        assert attendi(app, fermo) and len(v.dupe_of) == 2, v.dupe_of
        # salvate su disco
        doppioni.TENUTE.clear(), doppioni.IMPRONTE.clear(), doppioni._letti.clear()
        doppioni.carica()
        assert doppioni.tenute_insieme(nuovo, fuori) and not doppioni.e_tenuta(uno) and doppioni.nota(nuovo)

        # riscaricato in JPG con un altro nome: un avviso, e resta nella lista
        scaricato = fumetto(os.path.join(work, "scaricati", "riscaricato.cbz"), semi, lato=0.8)
        diverso = fumetto(os.path.join(work, "scaricati", "diverso.cbz"), range(600, 614))
        avvisi.clear()
        win.import_paths([scaricato, diverso], info=False)
        assert attendi(app, lambda: avvisi and len(win.cards) == 2), avvisi
        assert "riscaricato.cbz" in avvisi[0] and "diverso.cbz" not in avvisi[0] and altra not in avvisi[0], avvisi

        # tanti da leggere: si chiede, e con No non si cerca
        library.CHIEDI_SIMILI, domande = 0, []
        doppioni.IMPRONTE.clear()
        QMessageBox.question = staticmethod(lambda *a, **k: domande.append(a[2]) or QMessageBox.StandardButton.No)
        filtro("Possibili doppioni")
        assert domande and fermo() and v.filtro.currentIndex() == 0
    finally:
        QMessageBox.information, QMessageBox.question = vero_info, vera_dom
        QSettings(*SETTINGS).remove("librerie")
        QSettings(*SETTINGS).remove("libreria/attiva")
    v.stop()
    win.close()


def main():
    work = tempfile.mkdtemp(prefix="comicopt_doppioni_")
    os.environ["XDG_CACHE_HOME"] = os.path.join(work, "cache")   # miniature non nella cache vera
    from PyQt6.QtCore import QSettings
    QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
    from comicoptimizer import history
    history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")
    from comicoptimizer import main_window          # niente nel cestino vero
    main_window._trash_file_cross_platform = lambda p: False
    from PyQt6.QtWidgets import QApplication
    app = QApplication([])
    try:
        os.makedirs(os.path.join(work, "uno"))
        test_aspetto(os.path.join(work, "uno"))
        print("ok: test_aspetto")
        test_libreria(app, os.path.join(work, "due"))
        print("ok: test_libreria")
        print("TUTTO OK")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
