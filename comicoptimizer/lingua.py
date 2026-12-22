"""Lingua dell'interfaccia: i testi nel codice sono in italiano e fanno da chiave; le traduzioni sono in un
file per lingua (en.py, pt_br.py, es.py, fr.py, de.py). Quello che manca in una lingua si vede in inglese.
Lingua nuova: il suo file, una voce in LINGUE e una in TESTI (test_lingua.py controlla il resto).

La lingua si sceglie al primo avvio (app.py) e poi nelle Opzioni; cambia al riavvio. Senza carica()
(es. nei test) resta l'italiano. Il log resta sempre in italiano: si scrive con log.*, non con tr().
I testi si traducono quando si mostrano, mai in costanti a livello di modulo (si calcolerebbero prima
della scelta della lingua).
"""

from .de import DE
from .en import EN
from .es import ES
from .fr import FR
from .pt_br import PT_BR

LINGUE = {"it": "Italiano", "en": "English", "pt_BR": "Português (Brasil)", "es": "Español",
          "fr": "Français", "de": "Deutsch"}
# «Annulla» in italiano è una parola sola, nelle altre lingue annullare una rinomina ne ha una sua (Undo)
IT = {"Annulla [rinomina]": "Annulla"}
TESTI = {"it": IT, "en": EN, "pt_BR": PT_BR, "es": ES, "fr": FR, "de": DE}
_attiva = "it"


def carica():
    """La lingua salvata nelle impostazioni, "" se non è mai stata scelta (primo avvio)."""
    from PyQt6.QtCore import QSettings
    from .config import SETTINGS
    scelta = QSettings(*SETTINGS).value("lingua", "", type=str)
    if scelta in LINGUE:
        imposta(scelta)
    return scelta if scelta in LINGUE else ""


def salva(codice):
    from PyQt6.QtCore import QSettings
    from .config import SETTINGS
    QSettings(*SETTINGS).setValue("lingua", codice)


def imposta(codice):
    global _attiva
    _attiva = codice


def attiva():
    return _attiva


def lingua_di_sistema():
    """La lingua del sistema se il programma ce l'ha, altrimenti 'en' (la scelta proposta al primo avvio)."""
    from PyQt6.QtCore import QLocale
    sistema = QLocale.system().name()[:2]             # "pt_PT" → anche a lui il brasiliano, non l'inglese
    return next((codice for codice in LINGUE if codice[:2] == sistema), "en")


def traduci_qt(app):
    """I pulsanti e le finestre di Qt (Sì, No, Annulla, scelta dei file) nella lingua scelta."""
    from PyQt6.QtCore import QLibraryInfo, QTranslator
    t = QTranslator(app)
    if t.load(f"qtbase_{_attiva}", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(t)


def tr(testo, **valori):
    """Il testo nella lingua scelta; con `valori` riempie i {segnaposto} (es. tr("{n} file", n=3))."""
    testo = TESTI[_attiva].get(testo) or (testo if _attiva == "it" else EN.get(testo, testo))
    return testo.format(**valori) if valori else testo
