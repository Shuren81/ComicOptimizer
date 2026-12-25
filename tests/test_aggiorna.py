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
    pronta = aggiorna.scarica_appimage(asset, in_uso, stato)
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
            aggiorna.scarica_appimage(asset, in_uso)
            raise AssertionError("doveva fallire")
        except RuntimeError:
            pass
    # Annulla durante il download: niente file a metà
    try:
        aggiorna.scarica_appimage(asset, in_uso, {"annulla": True})
        raise AssertionError("doveva fermarsi")
    except aggiorna.Annullato:
        pass
    assert open(in_uso, "rb").read() == b"\x7fELF nuova"
    assert sorted(os.listdir(work)) == [asset["name"], "scaricata"], "la vecchia è stata tolta, niente .nuova"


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
    with tempfile.TemporaryDirectory() as w:
        test_sostituzione(w)
    with tempfile.TemporaryDirectory() as w:
        test_finestre(w)
    print("OK")
