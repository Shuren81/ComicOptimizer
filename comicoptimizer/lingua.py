"""Lingua dell'interfaccia: i testi nel codice sono in italiano e fanno da chiave; en.py ha le traduzioni.

La lingua si sceglie al primo avvio (app.py) e poi nelle Opzioni; cambia al riavvio. Senza carica()
(es. nei test) resta l'italiano. Il log resta sempre in italiano: si scrive con log.*, non con tr().
I testi si traducono quando si mostrano, mai in costanti a livello di modulo (si calcolerebbero prima
della scelta della lingua).
"""

from .en import EN

LINGUE = {"it": "Italiano", "en": "English"}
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
    """'it' se il sistema è in italiano, altrimenti 'en' (la scelta proposta al primo avvio)."""
    from PyQt6.QtCore import QLocale
    return "it" if QLocale.system().name().startswith("it") else "en"


def tr(testo, **valori):
    """Il testo nella lingua scelta; con `valori` riempie i {segnaposto} (es. tr("{n} file", n=3))."""
    if _attiva == "en":
        testo = EN.get(testo, testo)
    return testo.format(**valori) if valori else testo
