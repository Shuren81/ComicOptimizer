"""Test delle lingue: ogni tr("…") ha la sua traduzione, con gli stessi {segnaposto}, e le finestre in
ogni lingua non mostrano testi italiani. Uso:

    QT_QPA_PLATFORM=offscreen venv/bin/python tests/test_lingua.py
"""
import ast
import os
import re
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from comicoptimizer import lingua
from comicoptimizer.en import EN

CARTELLA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comicoptimizer")


def segnaposto(testo):
    return {campo for _, campo, _, _ in string.Formatter().parse(testo) if campo}


def test_tradotti():
    mancanti, diversi = [], []
    for nome in sorted(os.listdir(CARTELLA)):
        if not nome.endswith(".py") or nome in ("en.py", "pt_br.py", "es.py", "fr.py", "de.py"):
            continue
        albero = ast.parse(open(os.path.join(CARTELLA, nome), encoding="utf-8").read())
        for n in ast.walk(albero):
            if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "tr" and n.args \
                    and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                testo = n.args[0].value
                if testo not in EN:
                    mancanti.append(f"{nome}:{n.lineno}: {testo[:70]!r}")
                elif segnaposto(testo) != segnaposto(EN[testo]):
                    diversi.append(f"{nome}:{n.lineno}: {testo[:70]!r}")
    assert not mancanti, "senza traduzione:\n" + "\n".join(mancanti)
    assert not diversi, "segnaposto diversi:\n" + "\n".join(diversi)
    assert set(lingua.TESTI) == set(lingua.LINGUE)
    for codice, testi in lingua.TESTI.items():
        if codice == "it":
            continue
        assert set(testi) == set(EN), (codice, set(testi) ^ set(EN))
        for it, altro in testi.items():
            assert segnaposto(it) == segnaposto(altro), (codice, it)
            assert not re.search(r"&(?!\w+;)", altro), (codice, it)   # su un pulsante Qt la & sparisce
            tag = re.compile(r"</?(?:b|i|a|br)\b[^>]*>")
            assert sorted(tag.findall(it)) == sorted(tag.findall(altro)), (codice, it)
            assert it[:1].isspace() == altro[:1].isspace() and it[-1:].isspace() == altro[-1:].isspace(), (codice, it)


def test_readme():
    """Un README per lingua: stessa versione, stesse sezioni, link e schermate che esistono."""
    from comicoptimizer.config import APP_VERSION
    radice = os.path.dirname(CARTELLA)
    nomi = ["README.md"] + [f"README.{c}.md" for c in ("it", "pt-BR", "es", "fr", "de")]
    sezioni = {}
    for nome in nomi:
        testo = open(os.path.join(radice, nome), encoding="utf-8").read()
        assert f"### 📚 ComicOptimizer v{APP_VERSION}\n" in testo, nome
        titoli = re.findall(r"^(#+) (\S+) (.+)$", testo, re.M)
        sezioni[nome] = [(livello, icona) for livello, icona, _t in titoli]
        # le ancore come le fa GitHub: via emoji e punteggiatura (ma non il selettore U+FE0F di alcune emoji)
        ancore = {"#" + re.sub(r"[^\w\ufe0f\- ]", "", f"{i} {t}".lower()).replace(" ", "-") for _l, i, t in titoli}
        ancore |= {"#" + i for i in re.findall(r'<a id="([^"]+)"', testo)}
        link = re.findall(r"\]\(([^)]+)\)", testo) + re.findall(r'(?:src|href)="([^"]+)"', testo)
        for l in link:
            assert l.startswith("http") or l in ancore or os.path.exists(os.path.join(radice, l)), (nome, l)
        assert all(f"({altro})" in testo for altro in nomi if altro != nome), nome
    assert all(s == sezioni["README.md"] for s in sezioni.values()), sezioni


def test_brasiliano_non_europeo():
    """Il glossario: parole del portoghese europeo che in Brasile non si usano."""
    europeo = re.compile(r"\b(ficheiros?|ecrãs?|guardar|aplicaç(ão|ões)|telemóvel|registo|banda desenhada|utilizador)\b"
                         r"|\ba (carregar|procurar|verificar|extrair)\b(?=…|\.\.\.)", re.I)
    trovati = [t for t in lingua.TESTI["pt_BR"].values() if europeo.search(t)]
    assert not trovati, trovati


def test_tr():
    assert lingua.tr("Spostati {n} fumetti.", n=3) == "Spostati 3 fumetti."
    lingua.imposta("en")
    try:
        assert lingua.tr("Spostati {n} fumetti.", n=3) == "Moved 3 comics."
        assert lingua.tr("testo che non c'è") == "testo che non c'è"
        lingua.imposta("de")
        assert lingua.tr("Spostati {n} fumetti.", n=3) == "3 Comics verschoben."
        tolto = lingua.TESTI["de"].pop("Annulla")       # non tradotto: in inglese, non in italiano
        try:
            assert lingua.tr("Annulla") == "Cancel"
        finally:
            lingua.TESTI["de"]["Annulla"] = tolto
        lingua.imposta("it")
        assert lingua.tr("Annulla [rinomina]") == "Annulla"
    finally:
        lingua.imposta("it")


# parole che nelle altre lingue non ci sono (tranne quelle in COMUNI)
ITALIANO = re.compile(r"\b(il|della|delle|nel|nella|sono|non|una|gli|anche|questo|cartella|fumett[io]|lavorando|"
                      r"pagine|copertina|nessun[ao]?|libreria|cestino|rinomina|salva|sposta|chiudi|annulla|cerca)\b", re.I)
COMUNI = {"pt_BR": {"salva"}, "es": {"una"}, "fr": {"il", "non"}}


def testi_visibili(w):
    from PyQt6.QtWidgets import (QAbstractButton, QComboBox, QGroupBox, QLabel, QLineEdit, QTabWidget,
                                 QWidget)
    testi = []
    for x in [w] + w.findChildren(QWidget):
        testi.append(x.toolTip())
        if isinstance(x, (QLabel, QAbstractButton)):
            testi.append(x.text())
        if isinstance(x, QGroupBox):
            testi.append(x.title())
        if isinstance(x, QLineEdit):
            testi.append(x.placeholderText())
        if isinstance(x, QComboBox):
            testi += [x.itemText(i) for i in range(x.count())]
        if isinstance(x, QTabWidget):
            testi += [x.tabText(i) for i in range(x.count())]
    testi.append(w.windowTitle())
    return [re.sub(r"<[^>]+>", " ", t) for t in testi if t]


def test_finestre_nelle_altre_lingue():
    for codice in lingua.LINGUE:
        if codice != "it":
            finestre_in(codice)


def finestre_in(codice):
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    lingua.imposta(codice)
    try:
        from comicoptimizer.main_window import MainWindow
        from comicoptimizer.metadata_dialog import MetadataDialog
        from comicoptimizer.opzioni import Opzioni
        from comicoptimizer.metadata_dialog import ConfermaRinomina, SearchDialog
        from comicoptimizer.dialogs import Benvenuto, HistoryDialog, LogWindow, MergeDialog, StopDialog
        w = MainWindow()
        finestre = [w, MetadataDialog([], w), Opzioni(w.library), Benvenuto(w), SearchDialog("x", {}, w),
                    ConfermaRinomina([("a", "b")], w), LogWindow(w), StopDialog(w), MergeDialog(["a", "b"], w),
                    HistoryDialog(w, lambda *_: None)]
        italiano = sorted({t for f in finestre for t in testi_visibili(f)
                           if {p.lower() for p in ITALIANO.findall(t)} - COMUNI.get(codice, set())})
        # dalla ricerca: Opzioni aperte sulla scheda «Ricerca online», che in inglese ha un altro nome (era un crash)
        aperta = []
        vero_exec, Opzioni.exec = Opzioni.__dict__.get("exec"), lambda d: aperta.append(d.schede.tabText(d.schede.currentIndex())) or 0
        try:
            w.library.options(scheda="Ricerca online")
        finally:
            if vero_exec is None:
                del Opzioni.exec
            else:
                Opzioni.exec = vero_exec
        assert aperta == [lingua.tr("Ricerca online")], aperta
        for f in finestre[1:]:
            f.close()
        w._closing = True
        w.close()
        app.processEvents()
    finally:
        lingua.imposta("it")
    assert not italiano, f"{codice}: testi ancora in italiano:\n" + "\n".join(italiano)


def test_scelta_lingua():
    """Primo avvio: la lingua del sistema è già evidenziata, un click sceglie. Nelle Opzioni si salva
    «lingua» e si propone il riavvio."""
    from PyQt6.QtCore import QLocale, QSettings
    from PyQt6.QtWidgets import QApplication, QMessageBox, QPushButton
    from comicoptimizer import opzioni
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.dialogs import ScegliLingua
    from comicoptimizer.main_window import MainWindow
    QApplication.instance() or QApplication(sys.argv)
    vera = QLocale.system
    try:
        for sistema, attesa in (("pt_BR", "pt_BR"), ("pt_PT", "pt_BR"), ("de_AT", "de"), ("it_CH", "it"), ("ja_JP", "en")):
            QLocale.system = staticmethod(lambda s=sistema: QLocale(s))
            assert lingua.lingua_di_sistema() == attesa, sistema
    finally:
        QLocale.system = vera
    d = ScegliLingua("en")
    pulsanti = {b.text(): b for b in d.findChildren(QPushButton)}
    assert pulsanti["English"].isDefault() and not pulsanti["Italiano"].isDefault()
    pulsanti["Italiano"].click()
    assert d.scelta == "it" and d.result() == d.DialogCode.Accepted

    domande, vero_exec, vero_popen = [], QMessageBox.exec, opzioni.subprocess.Popen
    QMessageBox.exec = lambda box: domande.append(box.text()) or 0
    opzioni.subprocess.Popen = lambda *a, **k: domande.append("riavviato")
    try:
        w = MainWindow()
        o = opzioni.Opzioni(w.library)
        o.lingua.setCurrentIndex(o.lingua.findData("en"))
        o.accept()
        assert QSettings(*SETTINGS).value("lingua") == "en"
        assert len(domande) == 1 and "Riavviare ora?" in domande[0], domande   # «Più tardi»: niente riavvio
        w._closing = True
        w.close()
    finally:
        QMessageBox.exec, opzioni.subprocess.Popen = vero_exec, vero_popen


if __name__ == "__main__":
    import tempfile
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    with tempfile.TemporaryDirectory() as work:      # mai le impostazioni vere
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, work)
        test_tr()
        test_tradotti()
        test_readme()
        test_brasiliano_non_europeo()
        test_finestre_nelle_altre_lingue()
        test_scelta_lingua()
    print("OK")
