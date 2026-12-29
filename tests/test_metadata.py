"""Test della finestra Info e rinomina (headless), senza rete. Uso:

    venv/bin/python tests/test_metadata.py
"""
import io
import logging
import os
import shutil
import sys
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image
from PyQt6.QtCore import QEvent, QObject, QPointF, QSettings, Qt, QTimer
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QApplication, QMessageBox


def cbz(path, ci=None):
    immagine = path + ".png"
    Image.new("RGB", (40, 60), "red").save(immagine)
    with zipfile.ZipFile(path, "w") as z:
        z.write(immagine, "0001.png")
        z.writestr("0002.png", open(immagine, "rb").read())
        if ci:
            z.writestr("ComicInfo.xml", ci)
    os.remove(immagine)
    return path


def xml(path):
    with zipfile.ZipFile(path) as z:
        return ET.fromstring(z.read("ComicInfo.xml"))


def attendi(app, condizione, secondi=20):
    fine = time.time() + secondi
    while time.time() < fine:
        app.processEvents()
        if condizione():
            return True
        time.sleep(0.01)
    return False


def seleziona(d, *righe):
    d.lista.clearSelection()
    for r in righe:
        d.lista.item(r).setSelected(True)
    app = QApplication.instance()
    app.processEvents()


def scrivi(d, campo, testo):
    """Come se lo scrivessi tu: textEdited parte solo per le modifiche dell'utente."""
    casella = d.caselle[campo]
    casella.setText(testo)
    casella.textEdited.emit(testo)


def rispondi(app, si=True):
    """Risponde al prossimo messaggio o alla prossima conferma."""
    def premi():
        w = app.activeModalWidget()
        if isinstance(w, QMessageBox):
            w.button(w.StandardButton.Yes if si else w.StandardButton.No).click()
        elif w is not None and hasattr(w, "b_si"):
            (w.b_si if si else w.b_no).click()
        else:
            QTimer.singleShot(20, premi)
    QTimer.singleShot(20, premi)


def test_finestra(app, work, md):
    a = cbz(os.path.join(work, "a_01.cbz"),
            "<ComicInfo><Series>DYLAN DOG</Series><Notes>tienimi</Notes><Number>007</Number></ComicInfo>")
    b = cbz(os.path.join(work, "b_02.cbz"), "<ComicInfo><Series>Altra</Series></ComicInfo>")
    rinominati = []

    def rinomina(coppie):
        for v, n in coppie:
            os.rename(v, n)
        rinominati.extend(coppie)
        return coppie

    d = md.MetadataDialog([b, a], on_rename=rinomina)
    d.resize(1200, 860)                                # anche nella finestra più stretta «dopo» e «fino a» si leggono
    d.layout().activate()
    for _attiva, _combo, *caselle in d.regole:
        assert all(c.width() > c.fontMetrics().horizontalAdvance(c.placeholderText()) + 40 for c in caselle), \
            [c.width() for c in caselle]
    assert d.paths == [a, b] and d.selezione == [a, b]

    # Anche nella finestra più piccola Salva e Rinomina restano in vista
    d.resize(d.minimumSize())
    d.show()
    app.processEvents()
    for pulsante in (d.b_salva, d.b_rinomina):
        fondo = pulsante.mapTo(d, pulsante.rect().bottomRight())
        assert pulsante.isVisible() and d.rect().contains(fondo), (fondo, d.size())

    # --- più file: i valori diversi si segnalano e guardarli non basta a modificarli
    assert d.caselle["Series"].text() == "" and "Series" in d.diversi and d.legenda.isHidden() is False
    assert d.etichette["Series"].text() == "Series ≠"
    seleziona(d, 0)
    seleziona(d, 0, 1)
    assert not d.pending

    # --- un file: maiuscole corrette a video, numero pulito, niente modifiche senza un tuo gesto
    seleziona(d, 0)
    assert d.caselle["Series"].text() == "Dylan Dog" and d.caselle["Number"].text() == "7"
    seleziona(d, 1)
    assert not d.pending

    # --- la modifica resta al file giusto cambiando selezione
    scrivi(d, "Title", "Il titolo")
    seleziona(d, 0)
    assert d.pending == {b: {"Title": "Il titolo"}} and d.caselle["Title"].text() == ""
    seleziona(d, 1)
    assert d.caselle["Title"].text() == "Il titolo"
    scrivi(d, "Title", "")                            # tornata uguale al file: nessuna modifica
    seleziona(d, 0)
    assert not d.pending

    # --- più file: valore comune su tutti, Svuota toglie
    seleziona(d, 0, 1)
    scrivi(d, "Writer", "Sclavi")
    scrivi(d, "LanguageISO", "Italiano")
    d._ricorda_lingua()
    assert QSettings(*md.SETTINGS).value("metadati/ultima_lingua") == "it"
    d.numera.setChecked(True)
    d.inizio.setValue(10)
    rispondi(app)
    d.salva()
    assert attendi(app, lambda: not d.salvataggio_in_corso)
    ra, rb = xml(a), xml(b)
    assert ra.findtext("Writer") == rb.findtext("Writer") == "Sclavi"
    assert ra.findtext("LanguageISO") == "it"
    assert (ra.findtext("Number"), rb.findtext("Number")) == ("10", "11")
    assert ra.findtext("Notes") == "tienimi", "i tag non gestiti restano"
    assert ra.findtext("Series") == "Dylan Dog", "un file salvato non resta tutto maiuscolo"
    assert rb.findtext("Series") == "Altra"
    assert not d.pending
    d.numera.setChecked(False)

    d.svuota["Writer"].setChecked(True)
    assert not d.caselle["Writer"].isEnabled()
    rispondi(app)
    d.salva()
    assert attendi(app, lambda: not d.salvataggio_in_corso)
    assert xml(a).find("Writer") is None and xml(b).find("Writer") is None

    # --- lingua sbagliata: non si scrive nulla
    seleziona(d, 0)
    prima = open(a, "rb").read()
    scrivi(d, "LanguageISO", "italiano!")
    QTimer.singleShot(20, lambda: app.activeModalWidget().accept())
    d.salva()
    assert open(a, "rb").read() == prima
    scrivi(d, "LanguageISO", "it")

    # --- manga: su più file diversi la casella non tocca nulla finché non la cambi
    d.manga.click()
    d.salva()
    assert attendi(app, lambda: not d.salvataggio_in_corso)
    assert xml(a).findtext("Manga") == "YesAndRightToLeft"
    seleziona(d, 0, 1)
    assert d.manga.checkState() == Qt.CheckState.PartiallyChecked
    seleziona(d, 0)
    assert not d.pending

    # --- bottoni dei tag: verdi se in uso, il secondo clic toglie
    d.schema.setEditText("<Series> - #<Number> - <Title>")
    assert d.bottoni_tag["Number"].property("variant") == "success"
    assert not d.bottoni_tag["Year"].property("variant")
    d.bottoni_tag["Number"].click()
    assert d.schema.currentText() == "<Series> - <Title>"
    assert not d.bottoni_tag["Number"].property("variant")
    d.schema.lineEdit().setCursorPosition(len(d.schema.currentText()))
    d.bottoni_tag["Year"].click()
    assert d.schema.currentText() == "<Series> - <Title><Year>"
    assert d.bottoni_tag["Year"].property("variant") == "success"

    # --- estrazione: "_" come spazio, non trovato segnalato
    attiva, combo, dopo, fino = d.regole[0]
    combo.setCurrentText("Series")
    fino.setText("0")
    fino.textEdited.emit("0")
    attiva.setChecked(True)
    assert d.caselle["Series"].text() == "A", d.caselle["Series"].text()
    assert "Series" in d.automatici
    attiva.setChecked(False)
    fino.setText("")
    seleziona(d, 0, 1)
    seleziona(d, 0)

    # --- rinomina: nome dai metadati, barre e due punti ripuliti, conferma per più file
    scrivi(d, "Series", "Batman/Tartarughe")
    scrivi(d, "Title", "Crisi: guscio")
    d.schema.setEditText("<Series> - #<Number> - <Title>")
    assert d.anteprima_nome.text() == "Batman-Tartarughe - #010 - Crisi - Guscio.cbz", d.anteprima_nome.text()
    d.rinomina()
    nuovo_a = os.path.join(work, "Batman-Tartarughe - #010 - Crisi - Guscio.cbz")
    assert rinominati == [(a, nuovo_a)] and os.path.exists(nuovo_a)
    assert d.paths[0] == nuovo_a and d.lista.item(0).text() == os.path.basename(nuovo_a)
    assert nuovo_a in d.pending, "le modifiche non salvate seguono il file"
    assert QSettings(*md.SETTINGS).value("metadati/schemi_recenti")[0] == "<Series> - #<Number> - <Title>"
    d.salva()                                         # un file solo: nessuna conferma
    assert attendi(app, lambda: not d.salvataggio_in_corso)
    assert xml(nuovo_a).findtext("Series") == "Batman/Tartarughe"

    # --- stesso nome su più file: suffisso, mai sovrascrivere; Annulla non cambia nulla
    seleziona(d, 0, 1)
    d.schema.setEditText("Uguale")
    rinominati.clear()
    rispondi(app, si=False)
    d.rinomina()
    assert not rinominati and os.path.exists(nuovo_a) and os.path.exists(b)
    rispondi(app)
    d.rinomina()
    assert sorted(os.path.basename(n) for _v, n in rinominati) == ["Uguale.cbz", "Uguale_1.cbz"]

    # --- chiusura con modifiche: chiede prima
    seleziona(d, 0)
    scrivi(d, "Title", "Non salvato")
    rispondi(app, si=False)
    d.reject()
    assert d.pending and d.result() == 0
    d.pending.clear()
    d.toccati.clear()
    d.reject()


def test_altri_formati(app, work, md):
    """Un file che non è un CBZ non si tocca: le info aspettano «Salva dati, converti e sposta», la finestra resta aperta."""
    rar = os.path.join(work, "finto.cbr")
    with open(rar, "wb") as f:
        f.write(b"Rar!\x1a\x07\x00altro")
    d = md.MetadataDialog([rar], on_rename=lambda piano: [(o, n) for o, n in piano if not os.rename(o, n)])
    assert not d.pending
    scrivi(d, "Series", "Serie Rar")
    scrivi(d, "Writer", "Autore")
    d.salva()
    assert attendi(app, lambda: d.conversioni)
    info = md.info_per_conversione(d.conversioni[rar])
    assert info["titolo"] == "Serie Rar" and info["autore"] == "Autore" and info["manga"] is False
    assert open(rar, "rb").read().startswith(b"Rar!") and not d.pending and d.result() == 0
    assert d.caselle["Series"].text() == "Serie Rar" and "Salva dati, converti e sposta" in d.stato.text()

    # rinomina prima della conversione: le info seguono il file, il contenuto resta quello
    d.schema.setEditText("<Series>")
    d.rinomina()
    nuovo = os.path.join(work, "Serie Rar.cbr")
    assert list(d.conversioni) == [nuovo] and open(nuovo, "rb").read().startswith(b"Rar!")

    # chiudere senza convertire lo chiede (le info andrebbero perse); «Salva dati, converti e sposta» chiude e basta
    rispondi(app, si=False)
    d.reject()
    assert d.result() == 0 and not d.da_sistemare
    d.chk_webp.setChecked(True)
    assert d.chk_webp.text() == "✔ In WebP"
    d.converti()
    assert d.da_sistemare and d.converti_webp and d.result() == 1
    QSettings(*md.SETTINGS).remove("metadati/webp")

    assert md.MetadataDialog([nuovo]).chk_webp.text() == "✘ Non in WebP", "spento di serie"
    # già in una libreria: non si sposta, il pulsante non lo promette
    cfg = QSettings(*md.SETTINGS)
    prima = cfg.value("librerie")
    cfg.setValue("librerie", [os.path.dirname(nuovo)])
    try:
        assert md.MetadataDialog([nuovo]).b_converti.text() == "Salva dati e converti ▸"
        cfg.setValue("librerie", [os.path.join(os.path.dirname(nuovo), "altra")])
        assert md.MetadataDialog([nuovo]).b_converti.text() == "Salva dati, converti e sposta ▸"
    finally:
        cfg.setValue("librerie", prima) if prima is not None else cfg.remove("librerie")

    # con modifiche non salvate «Salva dati, converti e sposta» prima salva, poi converte
    d = md.MetadataDialog([nuovo])
    scrivi(d, "Writer", "Salvato al volo")
    d.converti()
    assert attendi(app, lambda: d.da_sistemare) and d.result() == 1
    assert d.conversioni[nuovo]["Writer"] == "Salvato al volo" and not d.pending
    # lingua sbagliata: il salvataggio non parte e neppure la conversione
    d = md.MetadataDialog([nuovo])
    scrivi(d, "LanguageISO", "Klingon")
    avvisi = []
    vero, md.QMessageBox.warning = md.QMessageBox.warning, staticmethod(lambda *a: avvisi.append(a[1]))
    try:
        d.converti()
    finally:
        md.QMessageBox.warning = vero
    assert avvisi and not d.da_sistemare and not d._converti_dopo and d.result() == 0
    d.pending.clear()
    d.toccati.clear()
    d.reject()


def test_cartella(app, work, md):
    """Rinominando una cartella non si aggiunge un'estensione."""
    cartella = os.path.join(work, "Vol. 2")
    os.makedirs(cartella)
    coppie = []
    d = md.MetadataDialog([cartella], on_rename=lambda c: (coppie.extend(c), c)[1])
    scrivi(d, "Series", "Serie")
    d.schema.setEditText("<Series>")
    d.rinomina()
    assert coppie == [(cartella, os.path.join(work, "Serie"))]
    d.pending.clear()
    d.toccati.clear()
    d.reject()


def test_ricerca(app, work, md):
    """Finestra di ricerca con una fonte finta: filtro, dettagli, chiave, Applica."""
    chiamate = []

    def cerca(chiave, query):
        chiamate.append((chiave, query))
        return [{"etichetta": "ROBIN 2", "copertina": None, "campi": {"Series": "ROBIN", "Number": "2"}, "note": ["una nota"]},
                {"etichetta": "BATMAN 1", "copertina": None, "campi": {"Series": "BATMAN", "Number": "1"}, "note": []}]

    def dettagli(_chiave, _r):
        return {"Writer": "Morrison", "Summary": "https://x\n\nTrama"}

    md.FONTI_RICERCA["Finta"] = {
        "chiave_config": "chiave_finta", "etichetta_chiave": "Chiave:", "aiuto": "aiuto",
        "url_aiuto": "https://example.invalid", "cerca": cerca, "dettagli": dettagli,
        "query_iniziale": lambda s, n: f"{s} {n}".strip(), "formatta_titoli": True}
    QSettings(*md.SETTINGS).setValue("ricerca/fonte", "Finta")

    a = cbz(os.path.join(work, "ricerca.cbz"), "<ComicInfo><Series>batman</Series></ComicInfo>")
    d = md.MetadataDialog([a])
    s = md.SearchDialog("ricerca", {c: d._leggi(c) for c in md.CAMPI_TESTO}, d)
    assert s.combo_fonte.currentText() == "Finta" and s.query.text() == "batman"

    # senza chiave: ✘ rossa e il pulsante per le Opzioni; Cerca non parte
    assert s.icona_chiave.text() == "✘" and not s.b_chiave.isHidden()
    s.cerca()
    assert not chiamate
    md.FONTI_RICERCA["Finta"]["chiave_facoltativa"] = True    # come Grand Comics Database: senza account si cerca lo stesso
    s._stato_chiave()
    assert s.icona_chiave.text() == "✔" and s.b_chiave.isHidden()
    s.cerca()
    assert attendi(app, lambda: s.lista.count() == 2) and chiamate == [("", "batman")]
    del md.FONTI_RICERCA["Finta"]["chiave_facoltativa"]
    chiamate.clear()

    md.salva_chiave("chiave_finta", "segreta")        # come dalle Opzioni → Ricerca online
    s._stato_chiave()
    assert s.icona_chiave.text() == "✔" and s.b_chiave.isHidden()
    s.cerca()
    assert attendi(app, lambda: s.lista.count() == 2)
    assert chiamate == [("segreta", "batman")] and s.b_cerca.isEnabled()
    assert [r["etichetta"] for r in s.visibili] == ["BATMAN 1", "ROBIN 2"], "prima chi somiglia alla ricerca"
    assert s.lista.currentRow() == 0 and s._selezionato()["etichetta"] == "BATMAN 1", "il primo già selezionato"
    if os.name == "posix":
        assert os.stat(QSettings(*md.SETTINGS).fileName()).st_mode & 0o077 == 0, "chiavi leggibili solo da te"

    s.filtro.setText("robin")
    assert s.lista.count() == 1 and s.visibili[0]["etichetta"] == "ROBIN 2"
    s.lista.setCurrentRow(0)
    assert "una nota" in s.anteprima.toPlainText()
    assert s._selezionato()["dettagli_stato"] == "in corso"
    QTimer.singleShot(20, lambda: app.activeModalWidget().accept())
    s.applica()
    assert s.scelti is None, "Applica aspetta i dettagli"
    assert attendi(app, lambda: s._selezionato()["dettagli_stato"] == "ok")
    assert "Morrison" in s.anteprima.toPlainText()
    s.applica()
    assert s.scelti["Series"] == "ROBIN" and s.scelti["Writer"] == "Morrison"

    # un ISBN va a SBN con qualunque fonte, anche senza la chiave, e arriva fino al file (GTIN)
    vera, chiesti = md.sbn_cerca, []
    md.sbn_cerca = lambda isbn: chiesti.append(isbn) or [
        {"etichetta": "Libro", "copertina": None, "note": [], "grezzo": {}, "dettagli_stato": "ok",
         "campi": {"Title": "Libro", "Number": "", "GTIN": isbn}}]
    md.salva_chiave("chiave_finta", "")
    avviso, avvisi = md.QMessageBox.warning, []
    try:
        sb = md.SearchDialog("ricerca", {}, d)
        md.QMessageBox.warning = lambda _p, _t, testo: avvisi.append(testo)
        sb.query.setText("978-88-912-3770-6")
        sb.cerca()
        assert len(avvisi) == 1 and "ISBN" in avvisi[0] and not chiesti and len(chiamate) == 1, "sbagliato: avviso e basta"
        sb.query.setText("978-88-912-3770-5")
        sb.cerca()
        assert attendi(app, lambda: sb.lista.count() == 1) and chiesti == ["9788891237705"]
        sb.applica()
        assert sb.scelti == {"Title": "Libro", "GTIN": "9788891237705"}, sb.scelti
        assert sb.combo_fonte.currentText() == "Finta" and len(chiamate) == 1, "la fonte scelta non cambia"
    finally:
        md.sbn_cerca = vera
        md.QMessageBox.warning = avviso
        md.salva_chiave("chiave_finta", "segreta")
    isbn = cbz(os.path.join(work, "isbn.cbz"), "<ComicInfo><Series>x</Series></ComicInfo>")
    md.scrivi_cbz(isbn, {"GTIN": "9788891237705"})
    assert md.read_comicinfo(isbn)["isbn"] == "9788891237705"
    from comicoptimizer.cbz import build_comicinfo         # la strada di CBR e PDF: le info si scrivono convertendo
    assert b"<GTIN>9788891237705</GTIN>" in build_comicinfo(None, 3, info=md.info_per_conversione({"GTIN": "9788891237705"}))

    # link di una serie lunga su ComicsBox: il riquadro con le pagine lette, solo se le pagine sono più di una
    s.inizio, s.nome_ricerca = time.monotonic(), "ComicsBox"
    md.cb_pagine_serie.update(fatte=2, totale=16)
    s._aggiorna_timer()
    assert not s.banner_serie.isHidden() and "pagina 3 di 16" in s.banner_serie.text(), s.banner_serie.text()
    assert s.barra_serie.value() == 2 and s.barra_serie.maximum() == 16
    s._nascondi_banner_serie()
    md.cb_pagine_serie.update(fatte=1, totale=1)
    s._aggiorna_timer()
    assert s.banner_serie.isHidden(), "serie corta: niente riquadro"
    md.cb_pagine_serie.clear()

    # Errore della fonte: messaggio chiaro e Cerca di nuovo attivo
    def rotta(_k, _q):
        raise md.ErroreRicerca("sito giù")
    md.FONTI_RICERCA["Finta"]["cerca"] = rotta
    s2 = md.SearchDialog("ricerca", {}, d)
    QTimer.singleShot(200, lambda: app.activeModalWidget().accept())
    righe = []
    presa = logging.Handler()
    presa.emit = lambda r: righe.append(r.getMessage())
    logging.getLogger().addHandler(presa)
    try:
        s2.cerca()
        assert attendi(app, lambda: s2.b_cerca.isEnabled())
    finally:
        logging.getLogger().removeHandler(presa)
    assert any("Finta" in r and "«ricerca»" in r and "sito giù" in r for r in righe), "l'errore va nel log"

    # la ricerca vera, dentro la finestra: Applica riempie i campi, Esc torna ai campi, la X chiude tutto
    d.show()
    d.toccati.clear()
    QTimer.singleShot(50, lambda: (setattr(d.ricerca, "scelti", {"Series": "Vera"}), d.ricerca.accept()))
    d.apri_ricerca()
    assert d.caselle["Series"].text() == "Vera" and d.ricerca is None and d.centro.currentIndex() == 0
    from PyQt6.QtTest import QTest
    QTimer.singleShot(50, lambda: QTest.keyClick(d.ricerca.query, md.Qt.Key.Key_Escape))
    d.apri_ricerca()
    assert d.isVisible() and d.ricerca is None, "Esc chiude solo la ricerca"
    d.toccati.clear()
    d.pending.clear()
    QTimer.singleShot(50, d.close)
    d.apri_ricerca()
    assert not d.isVisible() and d.ricerca is None, "la X chiude anche la ricerca"

    # Applica riempie i campi come una tua modifica
    md.SearchDialog.exec = lambda self: setattr(self, "scelti", {"Series": "Robin", "Fuori": "x"}) or 1
    d.apri_ricerca()
    assert d.caselle["Series"].text() == "Robin" and d.pending == {} and "Series" in d.toccati
    d.toccati.clear()
    d.reject()

    # zeri davanti al numero: via dalla ricerca ("Green Lantern 040" troverebbe prima il 4, il 5…)
    assert md.senza_zeri("Green Lantern 040 (2026) (digital)") == "Green Lantern 40 (2026) (digital)"
    assert md.senza_zeri("Batman 0 - 007 #00") == "Batman 0 - 7 #0"
    assert md.SearchDialog("Green Lantern 040 (2026) (digital) (Pyrate-DCP)", {}, d).query.text() \
        .startswith("Green Lantern 40 (2026)")
    # «Series» già scritta: numero e anno vengono comunque dal nome del file (prima restava «Green Arrow»)
    nome = "Green Arrow 018 (2025) (Digital) (Pyrate-DCP)"
    for numero, attesa in (("", "Green Arrow 18 (2025)"), ("018", "Green Arrow 18 (2025)"), ("5", "Green Arrow 5")):
        q = md.SearchDialog(nome, {"Series": "Green Arrow", "Number": numero}, d).query.text()
        assert q == attesa, (numero, q)
    # il numero del fumetto, per mettere in cima il suo albo fra quelli della serie
    nome = "Dark_Universe_03_Mondo_putrido_2_Lion_2013_07_c2c_DCP_Italia_1_0"
    assert md.SearchDialog(nome, {}, d).numero_file == "3"
    assert md.SearchDialog(nome, {"Number": "07"}, d).numero_file == "7", "il campo vince se è nel nome"
    assert md.SearchDialog(nome, {"Number": "04"}, d).numero_file == "3", "un campo che il nome smentisce no"

    # «Applica da solo»: solo in sequenza, solo se un solo risultato ha serie e numero del file, e coi dettagli
    s = md.SearchDialog("Barbara Gordon - Breakout 008 (2026) (digital)", {}, d, "2 di 13")
    voce = lambda serie, n: {"etichetta": f"{serie} #{n}", "campi": {"Series": serie, "Number": n}}
    giusto = voce("Barbara Gordon: Breakout", "8")
    s.visibili = [giusto, voce("Barbara Gordon: Breakout", "7"), voce("Batgirl", "8")]
    s.auto.setChecked(False)
    assert s._sicuro() is None and s.avviso_auto.isHidden(), "interruttore spento"
    s.auto.setChecked(True)
    assert not s.avviso_auto.isHidden(), "accesa: le copertine non si possono scegliere"
    assert s._sicuro() is giusto
    s.visibili.append(voce("Barbara Gordon Breakout", "008"))
    assert s._sicuro() is None, "due risultati possibili: sceglie l'utente"
    s.visibili.pop()
    s._selezionato = lambda: giusto
    s.da_solo = s._sicuro()
    giusto["dettagli_stato"] = "in corso"
    s._prova_da_solo()
    assert s.scelti is None, "aspetta autori e trama"
    giusto["dettagli_stato"] = "ok"
    s._prova_da_solo()
    assert s.scelti and s.scelti["Number"] == "8"
    aperte = []                                       # costruendo la finestra niente si apre da solo per un attimo
    spia = type("Spia", (QObject,), {"eventFilter": lambda self, o, e: bool(
        e.type() == QEvent.Type.Show and o.isWidgetType() and o.isWindow() and aperte.append(o))})()
    app.installEventFilter(spia)
    md.SearchDialog("x", {}, d, "2 di 13")
    app.removeEventFilter(spia)
    assert not aperte, aperte
    s2 = md.SearchDialog("Batman & Robin - Year One - Dynamic Duos 005 (2026) (digital)", {}, d, "3 di 13")
    s2.visibili = [voce("Batman and Robin: Year One - Dynamic Duos", "5")]
    assert s2._sicuro() is s2.visibili[0], "«&» e «and» sono la stessa cosa"
    # albo di una collana, senza anno nel nome: il 7 è del titolo, il numero vero (34) lo dice la fonte
    s2 = md.SearchDialog("100%_Prova_Comics_Red_Nova_07_Rinascita+", {}, d, "4 di 13")
    albo = lambda n, titolo: {**voce("100% Prova Comics", n), "campi": {"Series": "100% Prova Comics", "Number": n, "Title": titolo}}
    s2.visibili = [albo("34", "Red Nova, vol 7: Rinascita"), albo("71", "Red Nova, vol 9: La fine"), voce("100% Prova Comics", "")]
    assert s2._sicuro() is s2.visibili[0]
    s2.visibili.append(albo("90", "Red Nova 7: Rinascita"))
    assert s2._sicuro() is None, "ristampa con lo stesso titolo: sceglie l'utente"
    s.auto.setChecked(False)
    assert not md.SearchDialog("x 1 (2026)", {}, d).auto.isVisibleTo(d), "un fumetto solo: niente interruttore"

    # «HC» è il tipo di volume, non il titolo: va in Format, nell'anteprima e nei campi applicati
    sh = md.SearchDialog("ricerca", {}, d)
    sh.risultati = sh.visibili = [{"etichetta": "X", "copertina": None, "note": [], "dettagli_stato": "ok",
                                   "campi": {"Series": "Prova", "Number": "1", "Title": "HC"}}]
    sh._selezionato = lambda: sh.visibili[0]
    assert "Format: Hardcover" in sh._testo_anteprima(sh.visibili[0]) and "Title" not in sh._testo_anteprima(sh.visibili[0])
    sh.applica()
    assert sh.scelti == {"Series": "Prova", "Number": "1", "Format": "Hardcover"}, sh.scelti
    sh.visibili[0]["campi"] = {"Series": "Prova", "Number": "1", "Title": "Vol. 1: Inizio"}
    sr = md.SearchDialog("ricerca", {}, d)
    sr._selezionato = lambda: sh.visibili[0]
    sr.applica()
    assert sr.scelti == {"Series": "Prova", "Number": "", "Title": "Vol. 1: Inizio"}, "una raccolta non è l'albo #1"
    esegui = md.SearchDialog.exec
    md.SearchDialog.exec = lambda self: setattr(self, "scelti", dict(sh.scelti)) or 1
    try:
        for i, (prima, atteso) in enumerate((
                ("<Title>HC</Title>", ("", "Hardcover")),                       # sigla rimasta da prima: via
                ("<Title>Titolo mio</Title><Format>Omnibus</Format>", ("Titolo mio", "Omnibus")))):
            f = cbz(os.path.join(work, f"sigla {i}.cbz"), f"<ComicInfo>{prima}</ComicInfo>")
            dh = md.MetadataDialog([f])
            dh.apri_ricerca()
            assert (dh._leggi("Title"), dh._leggi("Format")) == atteso, (prima, dh._leggi("Title"), dh._leggi("Format"))
            dh._conserva()
            assert dh.pending[f].get("Title", atteso[0]) == atteso[0] and ("Title" in dh.pending[f]) == (i == 0), dh.pending
            dh.done(0)                                    # reject chiederebbe delle modifiche non salvate
    finally:
        md.SearchDialog.exec = esegui

    # più fumetti selezionati: uno alla volta. Applica → il prossimo, Salta lo lascia, Chiudi smette
    fs = [cbz(os.path.join(work, f"seq {i}.cbz"), "<ComicInfo></ComicInfo>") for i in (1, 2, 3)]
    d = md.MetadataDialog(fs)
    assert d.b_cerca.isEnabled() and d.b_chiudi.text() == "Chiudi"
    viste = []

    def una_scelta(self):
        viste.append((self.windowTitle(), d.selezione))
        n = len(viste)
        if n == 1:
            self.scelti = {"Series": "Uno"}
        elif n == 2:
            self._salta()
            return 1
        return 0 if n == 3 else 1                      # al terzo: Chiudi
    md.SearchDialog.exec, md.SearchDialog.cerca = una_scelta, lambda self: None
    d.apri_ricerca()
    assert [v[1] for v in viste] == [[fs[0]], [fs[1]], [fs[2]]], viste
    assert viste[0][0] == "Ricerca online — 1 di 3: seq 1", viste[0][0]
    assert d.selezione == fs and len(d.lista.selectedItems()) == 3, "alla fine di nuovo tutti selezionati"
    assert "Series" in d.diversi and d.caselle["Series"].text() == ""
    d._conserva()
    assert d.pending == {fs[0]: {"Series": "Uno"}}, d.pending
    d.pending.clear()
    d.reject()
    dopo_import = md.MetadataDialog(fs[:1], chiudi="Avanti ▸ Lista di lavoro")
    assert dopo_import.b_chiudi.text() == "Avanti ▸ Lista di lavoro"
    # dopo un'importazione c'è anche «Chiudi»: torna alla Libreria
    chiudi = [b for b in dopo_import.findChildren(md.QPushButton) if b.text() == "Chiudi"]
    assert len(chiudi) == 1
    chiudi[0].click()
    assert dopo_import.alla_libreria and not dopo_import.da_sistemare
    assert not [b for b in md.MetadataDialog(fs[:1]).findChildren(md.QPushButton) if b.text() == "Chiudi"][1:], \
        "finestra normale: un Chiudi solo"

    # dal secondo fumetto la ricerca parte da sola, ma non se la fonte ha già i risultati in memoria (ComicsBox)
    cercate = []
    md.SearchDialog.cerca, md.SearchDialog.exec = lambda self: cercate.append(self), lambda self: 1
    d = md.MetadataDialog(fs[:2])
    d.apri_ricerca()
    app.processEvents()
    assert len(cercate) == 1, "senza memoria il secondo cerca da solo"
    md.FONTI_RICERCA["Finta"]["memoria"] = {"u": {"etichetta": "SEQ 2", "copertina": None, "campi": {"Series": "SEQ"},
                                                  "note": [], "grezzo": {"url": "u"}, "dettagli_stato": "ok"}}
    cercate.clear()
    d.apri_ricerca()
    app.processEvents()
    assert not cercate, "risultati già trovati: niente ricerca da capo"
    del md.FONTI_RICERCA["Finta"]["memoria"]
    md.SearchDialog.cerca = lambda self: None
    d.pending.clear()
    d.toccati.clear()
    d.reject()

    # il testo scritto da te resta uguale con ogni fonte; la proposta del programma cambia con la fonte
    s5 = md.SearchDialog("Batman 012 (2016)", {"Series": "Batman", "Number": "12"}, d)
    fonti = [s5.combo_fonte.itemText(i) for i in range(s5.combo_fonte.count())]

    def con_ogni_fonte(testo):
        s5.query.setText(testo)
        visti = {}
        for fonte in fonti[1:] + fonti[:1]:
            s5.combo_fonte.setCurrentText(fonte)
            visti[fonte] = s5.query.text()
        return visti
    assert set(con_ogni_fonte("Dark Knight 3").values()) == {"Dark Knight 3"}
    proposte = con_ogni_fonte("")                     # svuotato: torna la proposta
    assert proposte["AniList"] == "Batman" and proposte["ComicVine"].startswith("Batman 12"), proposte
    s5.combo_fonte.setCurrentText("ComicsBox")
    s5.query.setText("https://www.comicsbox.it/serie/X")
    s5.combo_fonte.setCurrentText("AniList")
    assert s5.query.text() == "Batman", "un link di ComicsBox non serve alle altre"
    assert md.SearchDialog("Robin 1", {}, d).query.text() == "Robin 1", "il fumetto dopo riparte dalla sua proposta"

    # copertine: frecce, «Prendi tutte» e «Prendi selezionata», prima pagina o da pagina 2
    md._settings().setValue("ricerca/copertina_principale", False)
    s3 = md.SearchDialog("ricerca", {}, d)
    s3.risultati = s3.visibili = [{"etichetta": "X", "copertina": "http://c/1.jpg", "campi": {"Series": "X"},
                                   "alternative": ["http://c/2.jpg", "http://c/3.jpg"], "note": [], "dettagli_stato": "ok"}]
    s3.copertine.update({f"http://c/{n}.jpg": b"\xff\xd8nuova%d" % n for n in (1, 2, 3)})   # già scaricate: niente rete
    s3.lista.addItem("X")
    s3.lista.setCurrentRow(0)
    assert s3.conta_copertine.text() == "1 / 3" and not s3.b_una.isChecked() and not s3.principale.isChecked()
    # dentro «Info e rinomina», al posto dei campi: le due copertine crescono con la finestra
    immagine = md.QPixmap(400, 600)
    immagine.fill()
    s3.copertina.imposta(immagine)
    altezze = []
    d = md.MetadataDialog(fs[:2])
    d.show()
    d._mostra_ricerca(s3)
    s3.show()
    for alta in (600, 960):
        d.resize(1300, alta)
        app.processEvents()
        d.vista_copertina.imposta(immagine)
        altezze.append(s3.copertina.etichetta.pixmap().height())
        assert d.vista_copertina.etichetta.pixmap().height() > 150
    assert d.centro.currentWidget() is s3 and not d.lista.isEnabled() and s3.riquadro.isVisible()
    # colori: verde la principale, gialla quella trovata, grigia quella del file che lascia il posto
    verde, giallo, grigio = (md.RIQUADRI[c][0] for c in ("verde", "giallo", "grigio"))
    colori = lambda: tuple(next(c for c in (verde, giallo, grigio) if c in w.styleSheet())
                           for w in (d.gruppo_copertina, s3.riquadro))
    assert colori() == (verde, giallo)
    s3.b_una.click()
    assert colori() == (verde, giallo), "presa ma non principale"
    s3.principale.setChecked(True)
    assert colori() == (grigio, verde) and "pagina 2" in d.titolo_copertina.text()
    s3.b_avanti.click()
    assert colori() == (grigio, giallo), "quella che si vede adesso non è presa"
    s3.b_indietro.click()
    s3.b_una.click()
    assert not md._settings().value("ricerca/copertina_principale", type=bool), "la casella non cambia l'opzione"
    s3.principale.setChecked(False)
    md._settings().setValue("ricerca/copertina_principale", True)
    assert md.SearchDialog("ricerca", {}, d).principale.isChecked(), "ogni ricerca parte dall'opzione"
    md._settings().setValue("ricerca/copertina_principale", False)
    assert colori() == (verde, giallo)
    d._togli_ricerca()
    assert d.centro.currentIndex() == 0 and d.lista.isEnabled() and not s3.isVisible() and not s3.riquadro.isVisible()
    assert d.gruppo_copertina.styleSheet() == "" and d.windowTitle() == "Info e rinomina"
    # le righe di aiuto lunghe (Metron, GCD) non la schiacciano, in nessuna lingua
    from comicoptimizer import lingua
    prima = lingua.attiva()
    for codice in lingua.LINGUE:
        lingua.imposta(codice)
        s4 = md.SearchDialog("ricerca", {}, d, "2 di 13")
        d._mostra_ricerca(s4)
        s4.show()
        for fonte in md.FONTI_RICERCA:
            s4.combo_fonte.setCurrentText(fonte)
            d.resize(1300, 860)
            app.processEvents()
            larga = s4.copertina.width()
            s4.aiuto.clear()                          # confronto senza la riga: vale con qualunque carattere
            d.resize(1301, 860)
            app.processEvents()
            assert larga >= s4.copertina.width() - 5, (codice, fonte, larga, s4.copertina.width())
        s4.reject()
        d._togli_ricerca()
    lingua.imposta(prima)
    d.reject()
    assert 120 < altezze[0] < altezze[1], altezze
    s3.applica()
    assert s3.copertine_scelte == [] and s3.scelti == {"Series": "X"}, "niente premuto: solo le info"
    s3.b_tutte.click()
    assert s3.b_tutte.isChecked() and s3.b_una.isChecked()
    s3.b_una.click()                                  # tolta la prima
    assert not s3.b_tutte.isChecked()
    s3.b_indietro.click()
    assert s3.conta_copertine.text() == "3 / 3" and s3.b_una.isChecked()
    s3.applica()
    assert s3.copertine_scelte == [b"\xff\xd8nuova2", b"\xff\xd8nuova3"]
    s3.principale.setChecked(True)
    s3.applica()
    assert s3.copertine_scelte == [b"\xff\xd8nuova3", b"\xff\xd8nuova2"], "principale: quella che si vede"
    s3.copertine["http://c/3.jpg"] = None             # non scaricata: si chiede, e si va avanti senza
    domande, vera = [], md.QMessageBox.question
    md.QMessageBox.question = lambda *a: domande.append(a) or md.QMessageBox.StandardButton.Yes
    s3.applica()
    md.QMessageBox.question = vera
    assert len(domande) == 1 and s3.copertine_scelte == [b"\xff\xd8nuova2"]
    s3.risultati = s3.visibili = [{"etichetta": "Y", "copertina": None, "campi": {}, "note": [], "dettagli_stato": "ok"}]
    s3._mostra_copertina(None)
    assert s3.b_avanti.isHidden() and not s3.b_una.isEnabled(), "senza copertine non si prende niente"
    d = md.MetadataDialog(fs[:1])
    md.SearchDialog.exec = lambda self: setattr(self, "scelti", {}) or setattr(
        self, "copertine_scelte", [b"\xff\xd8nuova"]) or self.principale.setChecked(True) or 1
    d.apri_ricerca()
    assert d.copertine_nuove == {fs[0]: ([b"\xff\xd8nuova"], True)}
    d.salva()
    assert attendi(app, lambda: not d.copertine_nuove)
    with zipfile.ZipFile(fs[0]) as z:
        assert z.read("0 001_copertina.jpg") == b"\xff\xd8nuova"
    d.reject()
    del md.FONTI_RICERCA["Finta"]


def test_catena_e_cronologia(app, work, md):
    """Dal pulsante alla conversione vera e all'annullamento dopo il riavvio."""
    import comicoptimizer.main_window as mw
    from comicoptimizer import workers
    workers._trash_file_cross_platform = lambda p: bool(shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)) or True

    cartella = os.path.join(work, "Una cartella")
    os.makedirs(cartella)
    for i in range(2):
        Image.new("RGB", (40, 60), "blue").save(os.path.join(cartella, f"{i}.png"))
    a = cbz(os.path.join(work, "naruto_1.cbz"), "<ComicInfo><Series>Naruto</Series></ComicInfo>")

    w = mw.MainWindow()
    lavori = []
    w.process_paths = lambda paths, webp, extra: lavori.extend({"src": p, "lazy": True, "pages": 2, **extra(p)} for p in paths)

    b = io.BytesIO()
    Image.new("RGB", (40, 60), "red").save(b, "PNG")

    def agisci(self):
        seleziona(self, 0)
        assert self.selezione == [cartella]
        self.copertine_nuove[cartella] = ([b.getvalue()], True)   # presa dalla ricerca: aspetta la conversione
        scrivi(self, "Series", "Serie Cartella")
        scrivi(self, "Penciller", "Disegnatore")
        self.caselle["Summary"].setPlainText("Trama lunga")
        self.manga.click()
        self.salva()
        assert attendi(app, lambda: self.conversioni)
        self.schema.setEditText("<Series>")           # rinominata prima della conversione
        self.rinomina()
        self.converti()
        return 1

    md.MetadataDialog.exec = agisci
    w.rename_cards([cartella])
    rinominata = os.path.join(work, "Serie Cartella")
    assert [t["src"] for t in lavori] == [rinominata] and lavori[0]["info_job"] and w._fuori_dopo
    uscite = []
    pw = workers.ProcessingWorker(lavori, to_webp=False)
    pw.job_done.connect(uscite.append)
    pw.run()
    cartella = rinominata
    finale = os.path.join(work, "Serie Cartella.cbz")
    r = xml(finale)
    assert r.findtext("Series") == "Serie Cartella" and r.findtext("Penciller") == "Disegnatore"
    assert r.findtext("Summary") == "Trama lunga" and r.findtext("Manga") == "YesAndRightToLeft"
    assert not os.path.exists(cartella), "originale nel cestino"
    with zipfile.ZipFile(finale) as z:                # la copertina presa davanti, poi le due pagine blu
        pagine = sorted(n for n in z.namelist() if n != "ComicInfo.xml")
        colori = [Image.open(io.BytesIO(z.read(n))).convert("RGB").getpixel((5, 5)) for n in pagine]
    assert colori == [(255, 0, 0), (0, 0, 255), (0, 0, 255)] and r.findtext("PageCount") == "3", colori
    # non principale: a pagina 2; senza altre modifiche basta la copertina
    solo = os.path.join(work, "Solo copertina")
    os.makedirs(solo)
    for i in range(2):
        Image.new("RGB", (40, 60), "blue").save(os.path.join(solo, f"{i}.png"))
    lavori.clear()

    def solo_copertina(self):
        self.copertine_nuove[solo] = ([b.getvalue()], False)
        self.converti()
        assert attendi(app, lambda: self.da_sistemare), "niente giro senza fine fra salva e converti"
        return 1

    md.MetadataDialog.exec = solo_copertina
    w.rename_cards([solo])
    pw = workers.ProcessingWorker(lavori, to_webp=True)
    pw.run()
    with zipfile.ZipFile(solo + ".cbz") as z:
        colori = [Image.open(io.BytesIO(z.read(n))).convert("RGB").getpixel((5, 5))[0] > 128
                  for n in sorted(n for n in z.namelist() if n != "ComicInfo.xml")]
        assert colori == [False, True, False] and "0002.webp" in z.namelist()

    # La rinomina dalla finestra finisce nella cronologia e si annulla da una finestra nuova
    def rinomina(self):
        seleziona(self, 0)
        self.schema.setEditText("<Series> - <Number>")
        scrivi(self, "Number", "3")
        self.rinomina()
        self.pending.clear()
        self.toccati.clear()
        return 0

    md.MetadataDialog.exec = rinomina
    w.rename_cards([a])
    nuovo = os.path.join(work, "Naruto - 003.cbz")
    assert os.path.exists(nuovo) and not os.path.exists(a) and w.btn_undo_rename.isHidden() is False
    w2 = mw.MainWindow()
    mw.ConfermaRinomina.exec = lambda self: 1
    w2.undo_rename()
    del mw.ConfermaRinomina.exec
    assert os.path.exists(a) and not os.path.exists(nuovo)
    w.close()
    w2.close()
    del md.MetadataDialog.exec


def test_copertina(app, work, md):
    """Copertina a piena risoluzione, zoom, cambio file, e file senza pagine."""
    a = cbz(os.path.join(work, "a.cbz"))
    b = os.path.join(work, "b.cbz")
    Image.new("RGB", (400, 600), "blue").save(b + ".png")
    with zipfile.ZipFile(b, "w") as z:
        z.write(b + ".png", "0001.png")
    os.remove(b + ".png")
    vuoto = os.path.join(work, "vuoto.cbz")
    with zipfile.ZipFile(vuoto, "w") as z:
        z.writestr("nota.txt", "niente pagine")

    d = md.MetadataDialog([a, b, vuoto])
    d.resize(1500, 800)
    d.show()
    vista = d.vista_copertina
    assert attendi(app, lambda: vista.originale is not None)
    assert vista.originale.width() == 40, "subito il primo dei selezionati"

    # scorrendo in fretta conta l'ultimo file scelto
    seleziona(d, 2)
    seleziona(d, 1)
    assert attendi(app, lambda: vista.originale is not None and vista.originale.width() == 400)
    adattata = vista.etichetta.pixmap()
    assert adattata.height() <= vista.viewport().height() and adattata.width() <= vista.viewport().width()

    d.combo_zoom.setCurrentIndex(2)
    assert vista.etichetta.pixmap().width() == 1200 and vista.etichetta.pixmap().height() == 1800
    app.processEvents()
    barra = vista.verticalScrollBar()
    assert barra.maximum() > 0 and barra.value() == 0, "ingrandita si può spostare"
    def mouse(tipo, y, tasti=Qt.MouseButton.LeftButton):
        # sull'immagine, come un clic vero: l'evento risale dall'etichetta alla vista
        punto = QPointF(50, y)
        app.sendEvent(vista.etichetta, QMouseEvent(
            tipo, punto, vista.etichetta.mapToGlobal(punto), Qt.MouseButton.LeftButton, tasti,
            Qt.KeyboardModifier.NoModifier))

    mouse(QEvent.Type.MouseButtonPress, 300)
    mouse(QEvent.Type.MouseMove, 200)
    mouse(QEvent.Type.MouseButtonRelease, 200, Qt.MouseButton.NoButton)
    assert barra.value() == 100, "trascinando verso l'alto si scende nell'immagine"

    # troppo grande: lo zoom scende invece di esaurire la memoria
    md.LIMITE_PIXEL_ZOOM, limite = 500_000, md.LIMITE_PIXEL_ZOOM
    vista.zoom(3)
    md.LIMITE_PIXEL_ZOOM = limite
    assert vista.etichetta.pixmap().width() == 400

    seleziona(d, 2)
    assert attendi(app, lambda: vista.etichetta.text() == "Nessuna copertina")
    assert vista.originale is None
    d.pending.clear()
    d.reject()


def test_suwayomi(app, work, md):
    """Suwayomi: <serie>/<capitolo>.cbz. La serie dalla cartella, numero e titolo dal nome."""
    from comicoptimizer.comicinfo import dalla_cartella
    serie = os.path.join(work, "One Piece")
    os.makedirs(serie)
    a = cbz(os.path.join(serie, "TCB Scans_Chapter 1100.cbz"))
    b = cbz(os.path.join(serie, "Vol.3 Ch.12 - Romance Dawn.cbz"))
    c = cbz(os.path.join(serie, "Ha già le info_Chapter 7.cbz"), "<ComicInfo><Series>Altro</Series></ComicInfo>")
    for nome in ("One Piece 12", "Batman - Year One", "012"):
        assert dalla_cartella(os.path.join(serie, nome + ".cbz")) == {}, nome
    d = md.MetadataDialog([a, b])                     # fuori da Suwayomi: niente proposte
    seleziona(d, 0, 1)
    assert not d.pending
    d.reject()
    d = md.MetadataDialog([a, b, c], dalla_cartella={a, b, c})
    seleziona(d, 0, 1, 2)
    assert d.caselle["Series"].text() == ""          # diverse: «Altro» resta com'è
    rispondi(app)                                     # «Scrivere le modifiche su 2 file?»
    d.salva()
    assert attendi(app, lambda: not d.salvataggio_in_corso)
    ra, rb = xml(a), xml(b)
    assert (ra.findtext("Series"), ra.findtext("Number")) == ("One Piece", "1100")
    assert (rb.findtext("Number"), rb.findtext("Volume"), rb.findtext("Title")) == ("12", "3", "Romance Dawn")
    assert xml(c).findtext("Series") == "Altro" and xml(c).find("Number") is None, "le info scritte non si toccano"
    d.reject()


def test_caselle_comicsbox(app, work, md):
    """«Insisti» e «Scarica le schede»: solo con ComicsBox, avviso dei rischi la prima volta (Annulla la rispegne,
    «Non mostrare più» lo toglie); il download parte dagli albi della serie letta dal link; chiudere ferma tutto."""
    from comicoptimizer import ricerca
    QSettings(*md.SETTINGS).setValue("ricerca/fonte", "ComicsBox")
    s = md.SearchDialog("Flash 4", {})
    assert not s.insisti.isHidden() and not s.schede.isHidden()
    avvisi = []
    md.QMessageBox.exec = lambda box: avvisi.append(box.text()) or md.QMessageBox.StandardButton.Cancel
    try:
        s.insisti.setChecked(True)
        assert not s.insisti.isChecked() and not ricerca.cb_insisti.is_set() and "30 secondi" in avvisi[-1]
        md.QMessageBox.exec = lambda box: (avvisi.append(box.text()), box.checkBox().setChecked(True),
                                           md.QMessageBox.StandardButton.Ok)[2]
        s.insisti.setChecked(True)
        assert s.insisti.isChecked() and ricerca.cb_insisti.is_set()
        s.insisti.setChecked(False)
        s.insisti.setChecked(True)                        # «Non mostrare più»: niente avviso
        assert len(avvisi) == 2, avvisi
        # rifiuto durante una ricerca: si vede che aspetta
        s.nome_ricerca = "ComicsBox"
        ricerca.cb_attesa.update(fino=time.monotonic() + 30)
        s._aggiorna_timer()
        assert "riprovo fra" in s.stato.text(), s.stato.text()
        ricerca.cb_attesa.clear()
        # la finestra del fumetto dopo parte dal disco, senza «Cerca»: la casella accesa deve valere anche lì
        s.reject()
        assert not ricerca.cb_insisti.is_set()
        s = md.SearchDialog("Flash 5", {}, None, "2 di 3")
        assert s.insisti.isChecked() and ricerca.cb_insisti.is_set()
        # dettagli rifiutati: riscegliendo l'albo, o accendendo la casella, si riprova
        prove, veri = [], md.FONTI_RICERCA["ComicsBox"]["dettagli"]

        def dettagli(_chiave, _r):
            prove.append(1)
            if len(prove) < 3:
                raise md.ErroreRicerca("limite", 429)
            return {"Writer": "Rossi"}
        md.FONTI_RICERCA["ComicsBox"]["dettagli"] = dettagli
        try:
            r = {"etichetta": "Flash # 5", "campi": {"Series": "Flash"}, "note": [],
                 "grezzo": {"url": "https://www.comicsbox.it/albo/FLASH_R_005"}}
            s.risultati[:] = [r]
            s._filtra()
            s._primo()
            for attese, riprova in ((1, s._seleziona), (2, lambda: (s.insisti.setChecked(False), s.insisti.setChecked(True)))):
                assert attendi(app, lambda: r["dettagli_stato"] == "errore") and len(prove) == attese
                riprova()
            assert r["dettagli_stato"] == "in corso"
            ricerca.cb_attesa.update(fino=time.monotonic() + 30)
            s._aggiorna_dettagli()
            assert "riprovo fra" in s.anteprima.toPlainText(), s.anteprima.toPlainText()
            ricerca.cb_attesa.clear()
            assert attendi(app, lambda: r["dettagli_stato"] == "ok") and r["campi"]["Writer"] == "Rossi"
        finally:
            md.FONTI_RICERCA["ComicsBox"]["dettagli"] = veri
        # schede: dagli albi della serie del link, in un thread, con Stop
        chiesti = []
        ricerca.cb_pagine_serie.update(codice="FLASH_R", totale=1, fatte=1)
        s.risultati[:] = [{"etichetta": f"Flash # {n}", "campi": {}, "note": [],
                           "grezzo": {"url": f"https://www.comicsbox.it/albo/FLASH_R_{n:03d}"}} for n in (1, 2)]
        s.risultati.append({"etichetta": "Altro", "campi": {}, "note": [], "grezzo": {"url": "https://www.comicsbox.it/albo/ALTRO_001"}})
        vero_scarica = ricerca.cb_scarica
        ricerca.cb_scarica = lambda url, insisti=None: chiesti.append((url, insisti)) or ""
        try:
            s.schede.setChecked(True)
            assert "quarto d'ora" in avvisi[-1]
            assert attendi(app, lambda: not s._scaricando)
        finally:
            ricerca.cb_scarica = vero_scarica
        assert [u for u, _i in chiesti] == [r["grezzo"]["url"] for r in s.risultati[:2]] and all(i for _u, i in chiesti)
        assert "2 di 2" in s.stato.text(), s.stato.text()
    finally:
        del md.QMessageBox.exec                       # con del: rimetterlo lo romperebbe
        ricerca.cb_pagine_serie.clear()
    s.reject()
    assert ricerca.cb_ferma.is_set() and not ricerca.cb_insisti.is_set(), "chiusa: niente attese né download"
    ricerca.cb_ferma.clear()
    QSettings(*md.SETTINGS).setValue("ricerca/fonte", "Finta")


def test_prima_sul_disco(app, work, md):
    """ComicsBox: si cerca prima nelle pagine salvate, anche scadute, col titolo degli albi; scelta la serie si sceglie
    il numero. Il sito si legge solo se sul disco non c'è niente, o con i due pulsanti."""
    import zlib
    from comicoptimizer import ricerca
    S = ricerca.CB_SITO

    def riga(n, titolo, data):
        return (f'<tr><td><a href="/albo/CENTO_P_{n:03}">{n}</a></td><td><span class="title2"><a href="/albo/CENTO_P_{n:03}">'
                f'100% Prova # {n}</a></span></td><td>{titolo}</td><td>{data}</td></tr>')
    titolo = "<title>100% Prova :: ComicsBox</title>"
    altre = '<a href="serie.php?serie=CENTO_P&limite=50">Last</a>'
    pagine = {f"{S}serie/CENTO_P": titolo + altre + "<table>" + riga(2, "Mass Effect", "Aug 2010")
              + riga(10, "Cutting Edge, vol 1", "Oct 2014") + "</table>",
              f"{S}serie.php?serie=CENTO_P&limite=50": titolo + "<table>" + riga(80, "Cutting Edge, vol 2", "Oct 2015") + "</table>",
              f"{S}albo/CENTO_P_080": "<title>100% Prova # 80 - Cutting Edge, vol 2 :: ComicsBox</title>"
              '<div id="intestazione"><h1>100% Prova # 80</h1></div><div id="data_issue">Ottobre 2015</div>',
              f"{S}albo/SOLA_P_005": "<title>Sola # 5 - Titolo :: ComicsBox</title>"}
    chiesti, vera, cache = [], ricerca._cb_richiesta, ricerca.CB_CACHE

    def sito(url):
        chiesti.append(url)
        return pagine.get(url, "<html></html>")

    def salva(*urls):
        with ricerca.sqlite3.connect(ricerca.CB_CACHE) as db:
            for u in urls:                            # di un mese fa: per la ricerca normale sarebbero scadute
                db.execute("REPLACE INTO pagine VALUES (?, ?, ?)",
                           (u, time.time() - 30 * 86400, zlib.compress(pagine[u].encode())))
    ricerca._cb_richiesta, ricerca.CB_CACHE = sito, os.path.join(work, "disco.sqlite")
    ricerca.cb_pagine.clear()
    ricerca.cb_memoria.clear()
    QSettings(*md.SETTINGS).setValue("ricerca/fonte", "ComicsBox")
    try:
        assert ricerca.cb_cerca_disco("Prova") == [], "disco vuoto"
        urls = list(pagine)
        salva(urls[0], urls[2], urls[3])              # manca la seconda pagina della serie
        assert not ricerca.cb_albi_salvati(urls[0])[1], "serie incompleta"
        salva(urls[1])
        assert ricerca.cb_cerca_disco("Sola 7") == [], "un altro albo della serie non basta"
        assert [r["campi"]["Number"] for r in ricerca.cb_cerca_disco("Sola 5")] == ["5"]
        assert ricerca.cb_cerca_disco("Altra serie 3") == ricerca.cb_cerca_disco(urls[0]) == []

        s = md.SearchDialog("100%_Prova_Cutting_Edge_Volume_2_Prova_2015_10_c2c.cbz", {})
        s.b_cerca.click()
        assert attendi(app, lambda: s.lista.count() == 4), s.lista.count()
        assert s._selezionato()["grezzo"]["url"] == urls[2] and not s.b_sito.isHidden() and s.riquadro_albi.isHidden()
        # la serie: sotto i suoi albi in ordine, già scelto quello del file; il filtro cerca fra loro
        assert s.visibili[1]["grezzo"]["url"] == urls[0], "la serie subito sotto"
        s.lista.setCurrentRow(1)
        assert attendi(app, lambda: s.albi.count() == 4)
        assert [s.albi.item(i).text() for i in (1, 3)] == ["2 - Mass Effect - Aug 2010", "80 - Cutting Edge, vol 2 - Oct 2015"]
        assert s.albi.currentRow() == 3 and s.b_altri_albi.isHidden()
        s.filtro.setText("mass")
        assert s.albi.count() == 2 and s.serie_aperta is not None
        s.filtro.clear()
        s.albi.setCurrentRow(0)
        assert s._selezionato() is s.serie_aperta
        s.albi.setCurrentRow(3)
        assert attendi(app, lambda: s._selezionato().get("dettagli_stato") == "ok")
        s.applica()
        assert (s.scelti["Series"], s.scelti["Number"], s.scelti["Year"]) == ("100% Prova", "80", "2015"), s.scelti
        assert not chiesti, chiesti
        # l'albo del file non è sul disco: in cima la serie, non il # 2 solo perché il nome dice «Volume 2»
        s = md.SearchDialog("100%_Prova_Fuori_Catalogo_Volume_2_c2c.cbz", {})
        s.b_cerca.click()
        assert attendi(app, lambda: s.albi.count() == 4)
        assert s._selezionato()["grezzo"]["url"] == urls[0] and "non è sul disco" in s.stato.text(), s.stato.text()
        s.reject()
        ricerca.cb_ferma.clear()
        # il fumetto dopo, col precedente in memoria: si cerca da solo sul disco, e se non c'è niente il precedente
        # resta nell'elenco ma non è selezionato (si applicherebbe a un altro fumetto)
        solo = ricerca.cb_albi_salvati(urls[0])[0][0]
        for nome, serie, atteso in (("100%_Prova_Cutting_Edge_Volume_2_c2c.cbz", "", urls[2]),
                                    ("100%_Prova_Cutting_Edge_Volume_2_c2c.cbz", "100% Prova", urls[2]),
                                    ("Tutt'altro 7.cbz", "", None)):
            ricerca.cb_memoria.clear()
            ricerca.cb_memoria[solo["grezzo"]["url"]] = dict(solo)
            s = md.SearchDialog(nome, {"Series": serie}, None, "2 di 3")
            attendi(app, lambda: s.lista.count() > 1, 1)
            r = s._selezionato()
            assert (r and r["grezzo"]["url"]) == atteso, (nome, serie, r)
            assert atteso or s.lista.count() == 1
            s.reject()
            ricerca.cb_ferma.clear()
        assert not chiesti, chiesti
        albi = ricerca.cb_albi_salvati(urls[0])[0]
        for testo, numero, atteso in (("100% Prova 2 Altro titolo c2c", "2", "2"), ("100% Prova", "100", None),
                                      ("100% Prova", "2", "2"), ("100% Prova Edge 2", "2", "80")):
            trovato = ricerca.cb_piu_simile(albi, testo, numero)
            assert (trovato and trovato["campi"]["Number"]) == atteso, (testo, trovato)
        # niente sul disco: si va sul sito; e con «Cerca sul sito» sempre
        ricerca.CB_PAUSA, pausa = 0, ricerca.CB_PAUSA
        s = md.SearchDialog("x.cbz", {})
        md.QMessageBox.information, info = (lambda *a: None), md.QMessageBox.information
        try:
            for testo, bottone in (("Altra serie", s.b_cerca), ("100% Prova", s.b_sito)):
                chiesti.clear()
                s.query.setText(testo)
                bottone.click()
                assert attendi(app, s.b_cerca.isEnabled) and "search.php" in chiesti[0], (testo, chiesti)
        finally:
            md.QMessageBox.information, ricerca.CB_PAUSA = info, pausa
        s.reject()
    finally:
        ricerca._cb_richiesta, ricerca.CB_CACHE = vera, cache
        ricerca.cb_pagine.clear()
        ricerca.cb_memoria.clear()
        ricerca._cb_lette.clear()
        ricerca.cb_ferma.clear()
        QSettings(*md.SETTINGS).remove("ricerca/fonte")


def test_ferma_ricerca(app, work, md):
    """«Ferma la ricerca»: ComicsBox esce subito dall'attesa e tiene gli albi già letti, le altre fonti ignorano
    la risposta; mai un avviso, nemmeno chiudendo durante l'attesa. Poi le schede si leggono di nuovo."""
    import threading
    from comicoptimizer import ricerca
    avvisi, vere = [], (ricerca._cb_richiesta, dict(md.FONTI_RICERCA["ComicsBox"]), md.QMessageBox.warning)
    md.QMessageBox.warning = lambda *a: avvisi.append(a[2])

    def rifiuta(_url):
        raise ricerca.ErroreRicerca("troppe", 429)
    ricerca._cb_richiesta = rifiuta
    cache, ricerca.CB_CACHE = ricerca.CB_CACHE, os.path.join(work, "comicsbox.sqlite")   # non quella vera
    albo = {"etichetta": "Prova # 1", "campi": {}, "note": [], "grezzo": {"url": "http://x/albo/P_001"}}

    def cerca(_chiave, query):                        # letta una pagina, la seconda viene rifiutata
        try:
            ricerca.cb_scarica(f"http://x/{query}")
        except ricerca.ErroreRicerca:
            if query == "niente":
                raise
        return [albo]
    md.FONTI_RICERCA["ComicsBox"].update(cerca=cerca, dettagli=None)
    QSettings(*md.SETTINGS).setValue("ricerca/fonte", "ComicsBox")
    try:
        for insisti in (False, True):
            for query, righe in (("niente", 0), ("serie", 1)):
                s = md.SearchDialog("Prova 1", {})
                s.insisti.blockSignals(True)
                s.insisti.setChecked(insisti)
                assert not s.b_ferma.isEnabled()
                s.query.setText(query)
                s.cerca()
                assert s.b_ferma.isEnabled() and not s.b_cerca.isEnabled()
                attendi(app, lambda: False, 0.2)          # ora è nell'attesa di 15 o 30 secondi
                s.b_ferma.click()
                assert attendi(app, s.b_cerca.isEnabled), "si ferma subito"
                assert s.lista.count() == righe and s.stato.text().startswith("Ricerca fermata"), s.stato.text()
                assert not s.b_ferma.isEnabled() and not ricerca.cb_ferma.is_set(), "le schede si leggono di nuovo"
                s.cerca()                                 # chiusa durante l'attesa: niente avviso
                attendi(app, lambda: False, 0.2)
                s.reject()
                attendi(app, lambda: False, 0.3)
        # un'altra fonte: la risposta che arriva dopo non conta
        via = threading.Event()
        md.FONTI_RICERCA["Lenta"] = {**md.FONTI_RICERCA["ComicsBox"], "memoria": None,
                                     "cerca": lambda _k, _q: via.wait(5) and [albo]}
        QSettings(*md.SETTINGS).setValue("ricerca/fonte", "Lenta")
        s = md.SearchDialog("Prova 1", {})
        s.cerca()
        s.b_ferma.click()
        assert s.b_cerca.isEnabled() and s.stato.text() == "Ricerca fermata."
        via.set()
        attendi(app, lambda: False, 0.3)
        assert s.lista.count() == 0 and not avvisi, avvisi
        s.reject()
    finally:
        ricerca._cb_richiesta, md.QMessageBox.warning = vere[0], vere[2]
        md.FONTI_RICERCA["ComicsBox"].update(vere[1])
        md.FONTI_RICERCA.pop("Lenta", None)
        ricerca.cb_ferma.clear()
        ricerca.cb_memoria.clear()
        ricerca.CB_CACHE = cache
        QSettings(*md.SETTINGS).remove("ricerca/fonte")


def test_cerca_autore(app, work, md):
    """«Cerca autore»: nomi → opere → albi della serie; in cima l'opera del fumetto; il nome si ripropone al file dopo."""
    voce = lambda nome, **g: {"etichetta": nome, "copertina": None, "campi": {"Series": nome}, "grezzo": g}
    chiesti = []

    def autori(_k, nome):
        chiesti.append(nome)
        return [{**voce("Pina Penna"), "campi": {}, "autore": True}, {**voce("Ugo Penna"), "campi": {}, "autore": True}]

    def albi(_k, r):
        chiesti.append(r["etichetta"])
        return [{**voce("Verde #1"), "campi": {"Series": "Verde", "Number": "1"}}]
    md.FONTI_RICERCA["Autori"] = {
        "chiave_config": None, "etichetta_chiave": "", "aiuto": "", "url_aiuto": "", "cerca": None, "formatta_titoli": False,
        "query_iniziale": lambda s, n: f"{s} {n}".strip(), "dettagli": lambda _k, r: {"Writer": "Penna"},
        "autori": autori, "opere": lambda _k, a: [voce("Rosso", serie=1), voce("Verde", serie=2)], "albi": albi}
    vero, proposti = md.QInputDialog.getText, []
    md.QInputDialog.getText = lambda *_a, text="": (proposti.append(text) or "penna", True)
    try:
        QSettings(*md.SETTINGS).setValue("ricerca/fonte", "Autori")
        s = md.SearchDialog("Verde", {})
        s.query.setText("Penn")
        s.b_autore.click()
        assert attendi(app, lambda: s.lista.count() == 2) and chiesti == ["penna"] and proposti == ["Penn"]
        assert s.query.text() == s.query_proposta == "Verde", "resta il fumetto, per trovare l'opera più simile"
        assert s.b_applica.text().startswith("Vedi le opere") and "2 autori" in s.stato.text()
        s.applica()                                       # non chiude: apre le opere
        assert attendi(app, lambda: s.serie_aperta is not None) and s.scelti is None
        assert s.visibili[0]["etichetta"] == "Verde" and s.b_applica.text() == "Applica ai campi"
        assert s._selezionato()["campi"]["Number"] == "1", "volume unico: già scelto"
        s.lista.setCurrentRow(1)
        s.lista.setCurrentRow(0)                          # già letta: non si richiede
        assert attendi(app, lambda: s._selezionato().get("dettagli_stato") == "ok") and chiesti == ["penna", "Verde"]
        s.applica()
        assert s.scelti == {"Series": "Verde", "Number": "1", "Writer": "Penna"}, s.scelti
        s = md.SearchDialog("Rosso 5", {})
        s.b_autore.click()
        assert proposti[-1] == "penna", "l'ultimo autore"
        attendi(app, lambda: s.lista.count() == 2)
        s.reject()
        QSettings(*md.SETTINGS).setValue("ricerca/fonte", "Grand Comics Database")
        s = md.SearchDialog("Rosso 5", {})
        assert s.b_autore.isHidden()
        s.reject()
    finally:
        md.QInputDialog.getText = vero
        del md.FONTI_RICERCA["Autori"]
        md.SearchDialog.ultimo_autore = ""
        QSettings(*md.SETTINGS).remove("ricerca/fonte")


def main():
    work = tempfile.mkdtemp(prefix="comicopt_metadata_")
    app = QApplication([])
    try:
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
        from comicoptimizer import history, metadata_dialog as md
        history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")   # non il registro vero
        for prova in (test_finestra, test_altri_formati, test_cartella, test_suwayomi,
                      test_prima_sul_disco, test_ferma_ricerca, test_cerca_autore,   # prima di test_ricerca, che sostituisce SearchDialog.cerca
                      test_ricerca, test_copertina, test_catena_e_cronologia,
                      test_caselle_comicsbox):
            cartella = os.path.join(work, prova.__name__)
            os.makedirs(cartella)
            prova(app, cartella, md)
            print("ok:", prova.__name__)
        print("TUTTO OK")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
