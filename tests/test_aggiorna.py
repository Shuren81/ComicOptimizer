"""Test dell'aggiornamento (confronto versioni e sostituzione dell'AppImage). Uso:

    venv/bin/python tests/test_aggiorna.py
"""
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from comicoptimizer import aggiorna


def test_versioni():
    assert aggiorna.piu_nuova("v3.4.1", "3.4.0")
    assert aggiorna.piu_nuova("v3.10.0", "3.9.9")
    assert not aggiorna.piu_nuova("v3.4.0", "3.4.0")
    assert not aggiorna.piu_nuova("v3.1.0", "3.4.0")


def test_sostituzione(work):
    in_uso = os.path.join(work, "ComicOptimizer.AppImage")
    open(in_uso, "wb").write(b"vecchia")
    nuova = os.path.join(work, "scaricata")
    open(nuova, "wb").write(b"\x7fELF nuova")
    import hashlib
    asset = {"name": "ComicOptimizer-v9.0.0-x86_64.AppImage", "browser_download_url": pathlib.Path(nuova).as_uri(),
             "size": os.path.getsize(nuova), "digest": "sha256:" + hashlib.sha256(b"\x7fELF nuova").hexdigest()}
    stato = {}
    pronta = aggiorna.scarica(asset, in_uso, stato)
    assert pronta == os.path.join(work, asset["name"]) + ".nuova" and stato["fatti"] == asset["size"]
    assert open(in_uso, "rb").read() == b"vecchia", "scaricata, ma la versione in uso non si tocca ancora"
    in_uso = aggiorna.installa_appimage(pronta, in_uso)
    assert in_uso == os.path.join(work, asset["name"]), "prende il nome della release"
    assert open(in_uso, "rb").read() == b"\x7fELF nuova"
    assert os.access(in_uso, os.X_OK)

    # file sbagliato o con un'impronta diversa: la versione in uso non si tocca e non restano file a metà
    for contenuto in (b"<html>errore</html>", b"\x7fELF NUOVA"):
        open(nuova, "wb").write(contenuto)
        asset["size"] = os.path.getsize(nuova)
        try:
            aggiorna.scarica(asset, in_uso)
            raise AssertionError("doveva fallire")
        except RuntimeError:
            pass
    # Annulla durante il download: niente file a metà
    try:
        aggiorna.scarica(asset, in_uso, {"annulla": True})
        raise AssertionError("doveva fermarsi")
    except aggiorna.Annullato:
        pass
    assert open(in_uso, "rb").read() == b"\x7fELF nuova"
    assert sorted(os.listdir(work)) == [asset["name"], "scaricata"], "la vecchia è stata tolta, niente .nuova"


def test_release_per_sistema():
    """Su Mac e Windows conta la release più recente che ha il file per quel sistema, non la «Latest»."""
    def release(tag, *file, **altro):
        return {"tag_name": tag, "assets": [{"name": f"ComicOptimizer-{tag}{f}"} for f in file], **altro}
    elenco = [release("v4.10.0", ".AppImage"), release("v4.9.0", ".AppImage", "-windows.zip"),
              release("v4.11.0", "-windows.zip", "-macos-arm64.dmg", prerelease=True),
              release("v4.2.4", "-windows.zip", "-macos-arm64.dmg"), release("v4.3.1", "-windows.zip", "-macos-arm64.dmg")]
    veri = aggiorna.richiesta_json, aggiorna.IS_MAC, aggiorna.IS_WIN, aggiorna.platform.machine
    aggiorna.richiesta_json = lambda url, timeout: elenco[0] if url.endswith("/latest") else elenco
    try:
        for mac, win, processore, atteso in ((False, False, "x86_64", "v4.10.0"), (False, True, "AMD64", "v4.9.0"),
                                             (True, False, "arm64", "v4.3.1"), (True, False, "x86_64", None)):
            aggiorna.IS_MAC, aggiorna.IS_WIN, aggiorna.platform.machine = mac, win, lambda p=processore: p
            assert aggiorna.ultima_release().get("tag_name") == atteso, (mac, win, processore)
        assert not aggiorna.piu_nuova("", "4.4.0"), "nessun file per questo sistema: niente da aggiornare"
    finally:
        aggiorna.richiesta_json, aggiorna.IS_MAC, aggiorna.IS_WIN, aggiorna.platform.machine = veri


def _finto_programma(work, versione):
    """Una cartella come quella di Windows, con l'exe finto, e lo zip di `versione` scaricato lì accanto."""
    import zipfile
    cartella = os.path.join(work, "Comic Optimizer è")
    os.makedirs(os.path.join(cartella, "_internal"))
    for nome in (aggiorna.ESEGUIBILE, "README.md", os.path.join("_internal", "solo_vecchia.dll"), "miei appunti.txt"):
        with open(os.path.join(cartella, nome), "w") as f:
            f.write("vecchia")
    scaricato = os.path.join(cartella, f"ComicOptimizer-{versione}-windows.zip.nuova")
    with zipfile.ZipFile(scaricato, "w") as z:
        for nome in (aggiorna.ESEGUIBILE, "README.md", "_internal/nuova.dll", "LEGGIMI.txt"):
            z.writestr("ComicOptimizer/" + nome, "nuova")
    return cartella, scaricato


def _contenuto(cartella):
    return {os.path.relpath(os.path.join(d, f), cartella).replace(os.sep, "/"): open(os.path.join(d, f)).read()
            for d, _c, file in os.walk(cartella) for f in file}


def test_windows(work):
    import shutil
    cartella, scaricato = _finto_programma(work, "v9")
    exe = os.path.join(cartella, aggiorna.ESEGUIBILE)
    copia = os.path.join(work, "copia.zip")
    shutil.copy(scaricato, copia)
    nuova = aggiorna.estrai_zip(scaricato, exe)
    assert not os.path.exists(scaricato) and open(exe).read() == "vecchia", "estratta, ma niente ancora sostituito"
    aggiorna.scarta(nuova)                            # «Annulla aggiornamento»
    prima = _contenuto(cartella)
    assert set(prima) == {aggiorna.ESEGUIBILE, "README.md", "_internal/solo_vecchia.dll", "miei appunti.txt"}, prima

    # zip senza l'exe, o rovinato: errore, e nella cartella non resta niente
    import zipfile
    for scrivi in (lambda: zipfile.ZipFile(scaricato, "w").close(), lambda: open(scaricato, "wb").write(b"PK rotto")):
        scrivi()
        try:
            aggiorna.estrai_zip(scaricato, exe)
            raise AssertionError("doveva fallire")
        except (RuntimeError, zipfile.BadZipFile):
            assert _contenuto(cartella) == prima

    shutil.copy(copia, scaricato)
    nuova = aggiorna.estrai_zip(scaricato, exe)
    pulita = lambda: {k: v for k, v in _contenuto(cartella).items() if not k.startswith(("_nuova/", "_vecchia/"))}
    # programma ancora aperto: Windows rifiuta di scrivere l'exe, e allora non si tocca niente
    aperto = [True]

    def finto_open(percorso, modo="r"):
        if modo == "r+b" and aperto[0]:
            raise PermissionError(13, "in uso")
        return open(percorso, modo)
    aggiorna.open = finto_open
    vera_copia = shutil.copytree
    try:
        try:
            aggiorna.sostituisci(nuova, cartella, attesa=0)
            raise AssertionError("doveva aspettare")
        except aggiorna.AncoraAperto:
            assert pulita() == prima
        aperto[0] = False

        # errore a metà copia (disco pieno): torna tutto com'era
        def disco_pieno(da, a):
            vera_copia(da, a)
            raise OSError(28, "disco pieno")
        aggiorna.shutil.copytree = disco_pieno
        try:
            aggiorna.sostituisci(nuova, cartella)
            raise AssertionError("doveva fallire")
        except OSError:
            assert pulita() == prima, pulita()
        aggiorna.shutil.copytree = vera_copia

        fatti = aggiorna.sostituisci(nuova, cartella)
        assert pulita() == {aggiorna.ESEGUIBILE: "nuova", "README.md": "nuova", "_internal/nuova.dll": "nuova",
                            "LEGGIMI.txt": "nuova", "miei appunti.txt": "vecchia"}, pulita()
        aggiorna._rimetti(cartella, fatti)            # la nuova non parte: si torna indietro
        assert pulita() == prima, pulita()
        aggiorna.sostituisci(nuova, cartella)
    finally:
        aggiorna.shutil.copytree = vera_copia
        del aggiorna.open
    vero = sys.executable
    sys.executable = exe
    try:
        aggiorna.togli_avanzi()
    finally:
        sys.executable = vero
    assert sorted(os.listdir(cartella)) == sorted([aggiorna.ESEGUIBILE, "LEGGIMI.txt", "README.md", "_internal", "miei appunti.txt"])


def test_finestra_windows(work):
    """Annulla toglie la versione estratta; Aggiorna e riavvia chiude il programma e avvia quella nuova."""
    from PyQt6.QtWidgets import QApplication, QMessageBox
    app = QApplication.instance() or QApplication([])
    from comicoptimizer import main_window as mw
    cartella, scaricato = _finto_programma(work, "v999")
    exe = os.path.join(cartella, aggiorna.ESEGUIBILE)
    w = mw.MainWindow()
    lavori, scelte, avviati, pulsanti = [], [], [], []
    veri = mw.in_background, QMessageBox.question, QMessageBox.exec, QMessageBox.information, aggiorna.exe_in_uso, \
        aggiorna.avvia, aggiorna.scarica
    mw.in_background = lambda padre, lavoro, al_termine: lavori.append((lavoro, al_termine))
    QMessageBox.question = staticmethod(lambda *a: QMessageBox.StandardButton.Yes)
    QMessageBox.information = staticmethod(lambda *a: None)

    def scegli(box):
        pulsanti[:] = [b.text() for b in box.buttons()]
        scelta = scelte.pop(0)
        box.clickedButton = lambda: next(b for b in box.buttons() if b.text() == scelta)
        return 0
    QMessageBox.exec = scegli
    aggiorna.exe_in_uso = lambda: exe
    aggiorna.avvia = lambda *a, **k: avviati.append(a)
    aggiorna.scarica = lambda asset, in_uso, stato: (shutil.copy(scaricato + ".copia", scaricato), scaricato)[1]
    import shutil
    os.replace(scaricato, scaricato + ".copia")
    release = {"tag_name": "v999", "assets": [{"name": "ComicOptimizer-v999.AppImage"},
                                              {"name": "ComicOptimizer-v999-windows.zip", "size": 10}]}
    try:
        for scelta in ("Annulla aggiornamento", "Aggiorna e riavvia"):
            scelte.append(scelta)
            w._update_checked(release, None)
            lavoro, fine = lavori.pop()
            fine(lavoro(), None)
            assert "Aggiorna, riavvio dopo" not in pulsanti, "su Windows si sostituisce a programma chiuso"
            riavvia = scelta == "Aggiorna e riavvia"
            assert os.path.isdir(os.path.join(cartella, aggiorna.NUOVA)) == w._closing == riavvia
        assert avviati == [(os.path.join(cartella, aggiorna.NUOVA, "ComicOptimizer", aggiorna.ESEGUIBILE), "--sostituisci")]
    finally:
        (mw.in_background, QMessageBox.question, QMessageBox.exec, QMessageBox.information, aggiorna.exe_in_uso,
         aggiorna.avvia, aggiorna.scarica) = veri
        w._closing = True
        w.close()
    app.processEvents()


def test_finestre(work):
    """Download con «Annulla», poi la scelta: Annulla aggiornamento lascia tutto com'era, Aggiorna installa.
    Durante il download «Aggiorna app» resta spento: premuto di nuovo partiva un secondo download."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication, QMessageBox
    app = QApplication.instance() or QApplication([])
    from comicoptimizer import main_window as mw
    w = mw.MainWindow()
    vecchia = os.path.join(work, "ComicOptimizer-vecchia.AppImage")
    open(vecchia, "wb").write(b"vecchia")
    lavori, scelte, avvisi = [], [], []
    vero_bg, vera_domanda, vero_exec, vera_info = mw.in_background, QMessageBox.question, QMessageBox.exec, \
        QMessageBox.information
    mw.in_background = lambda padre, lavoro, al_termine: lavori.append(al_termine)
    QMessageBox.question = staticmethod(lambda *a: QMessageBox.StandardButton.Yes)    # «Scarico e sostituisco?»
    QMessageBox.information = staticmethod(lambda *a: avvisi.append(a[2]))

    def scegli(box):
        scelta = scelte.pop(0)
        box.clickedButton = lambda: next(b for b in box.buttons() if b.text() == scelta)
        return 0
    QMessageBox.exec = scegli
    os.environ["APPIMAGE"] = vecchia
    release = {"tag_name": "v999.0.0", "assets": [{"name": "ComicOptimizer-v999.AppImage", "size": 10}]}
    scaricata = os.path.join(work, "ComicOptimizer-v999.AppImage.nuova")
    try:
        # annullato durante il download
        w._update_checked(release, None)
        assert len(lavori) == 1 and not w.upd_btn.isEnabled() and w.upd_btn.text() == "Scarico…"
        lavori.pop()(None, aggiorna.Annullato("Download annullato."))
        assert w.upd_btn.isEnabled() and w.upd_btn.text() == "Aggiorna app" and "annullato" in avvisi[-1]
        # scaricato, poi «Annulla aggiornamento»: il file scaricato si toglie, la vecchia resta
        open(scaricata, "wb").write(b"\x7fELF nuova")
        w._update_checked(release, None)
        scelte.append("Annulla aggiornamento")
        lavori.pop()(scaricata, None)
        assert sorted(os.listdir(work)) == ["ComicOptimizer-vecchia.AppImage"], os.listdir(work)
        assert open(vecchia, "rb").read() == b"vecchia" and "tolto" in avvisi[-1]
        # scaricato, poi «Aggiorna, riavvio dopo»: installata, la vecchia tolta, nessun riavvio
        open(scaricata, "wb").write(b"\x7fELF nuova")
        w._update_checked(release, None)
        scelte.append("Aggiorna, riavvio dopo")
        lavori.pop()(scaricata, None)
        assert sorted(os.listdir(work)) == ["ComicOptimizer-v999.AppImage"], os.listdir(work)
        assert not w._closing
    finally:
        mw.in_background, QMessageBox.question, QMessageBox.exec, QMessageBox.information = \
            vero_bg, vera_domanda, vero_exec, vera_info
        del os.environ["APPIMAGE"]
        w._closing = True
        w.close()
    app.processEvents()

if __name__ == "__main__":
    test_versioni()
    test_release_per_sistema()
    for prova in (test_sostituzione, test_windows):
        with tempfile.TemporaryDirectory() as w:
            prova(w)
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()     # chiudendo, la finestra scrive nelle impostazioni
    from PyQt6.QtWidgets import QApplication
    app = QApplication([])                            # una sola, viva per tutte e due le prove con le finestre
    with tempfile.TemporaryDirectory() as w:
        test_finestre(w)
    with tempfile.TemporaryDirectory() as w:
        test_finestra_windows(w)
    print("OK")
