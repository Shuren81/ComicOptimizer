"""Controlli sulle fonti di ricerca, senza rete e senza aprire finestre: python3 -m unittest"""
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.parse
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from comicoptimizer import lingua, ricerca
from bs4 import BeautifulSoup

ricerca.CB_CACHE = os.path.join(tempfile.mkdtemp(), "comicsbox.sqlite")   # mai la cache vera
ricerca.CB_PAUSA = 0                                                       # test veloci (vedi test_pausa_fra_le_richieste)

RISULTATI = """
<a href="/serie/ALTRA">ALTRA DYLAN DOG (X)</a>
<a href="/albo/DD_099">DYLAN DOG # 99 - Prima (Bonelli)</a>
<a href="/albo/DD_100">DYLAN DOG # 100 - Giusto (Bonelli)</a>
<a href="/albo/DD_100">DYLAN DOG # 100 - Giusto (Bonelli)</a>
<a href="/forum/F">DYLAN DOG forum</a>
<a href="/serie/C">x</a>
"""

ALBO = """
<div id="container_cover_cb"><img src="/cover/DD_100.jpg"></div>
<div id="intestazione"><h1>Dylan Dog # 100 <span id="subtitolo_issue">| Giusto</span></h1>
<span id="editore_issue">Bonelli</span><span id="data_issue">Gennaio 1995</span></div>
<div class="alboita_dettagli"><a href="/autore/a">Anna Rossi</a> (script) /
<a href="/autore/b">Bruno Bianchi</a> (art)</div>
<div class="sinossi">Una trama.</div>
"""


def errore_429(*_args, **_kwargs):
    raise ricerca.ErroreRicerca("HTTP 429", codice=429)


class TestComicsBox(unittest.TestCase):

    def setUp(self):
        ricerca.cb_pagine.clear()

    def test_etichetta_albo(self):
        self.assertEqual(
                ricerca.cb_analizza_etichetta("DYLAN DOG # 100 - Il titolo (Sergio Bonelli Editore)"),
                {"Publisher": "Sergio Bonelli Editore", "Series": "DYLAN DOG", "Number": "100", "Title": "Il titolo"},
        )

    def test_etichetta_serie_con_parentesi(self):
        self.assertEqual(
                ricerca.cb_analizza_etichetta("LIBRI (CARTONATI) (Bonelli)"),
                {"Publisher": "Bonelli", "Series": "LIBRI (CARTONATI)"},
        )

    def test_pagina_scarta_doppioni_e_mette_prima_il_numero_cercato(self):
        risultati = ricerca.cb_analizza_pagina(RISULTATI, "dylan dog 100")
        self.assertEqual(len(risultati), 3)
        self.assertEqual(risultati[0]["campi"]["Number"], "100")
        self.assertTrue(risultati[-1]["etichetta"].startswith("ALTRA"))

    def test_scheda_albo(self):
        campi = ricerca.cb_campi_albo(BeautifulSoup(ALBO, "html.parser"))
        self.assertEqual(campi["Series"], "Dylan Dog")
        self.assertEqual(campi["Title"], "Giusto")
        self.assertEqual(campi["Year"], "1995")
        self.assertEqual(campi["Writer"], "Anna Rossi")
        self.assertEqual(campi["Penciller"], "Bruno Bianchi")
        self.assertEqual(campi["Summary"], "Una trama.")
        self.assertEqual(campi["StoryArc"], "", "un titolo qualunque non è una saga")

    def test_saga_per_le_antologie(self):
        for titolo, saga in (("Crisis on Infinite Earths, pt 3", "Crisis on Infinite Earths"),
                             ("The Witcher: La casa di vetro", "The Witcher"), ("The Weird, pt 1", "The Weird"),
                             ("Haunt vol. 2", "Haunt"), ("Storia dell'universo DC", ""), ("Giusto", ""),
                             ("La storia di Dylan Dog", ""), ("Batman n. 12", "Batman"),
                             # volume e numero prima dei due punti: via anche quelli
                             ("Daredevil, vol 2: Cuori nelle tenebre", "Daredevil"),
                             ("Preacher, libro 1: Texas o morte", "Preacher"), ("Zero One 01 vol.3", "Zero One"),
                             ("Amazing Spider-Man 10: Ai confini dello Spider-Verse: Araña", "Amazing Spider-Man"),
                             ("The Amazing Spider-Man (Vol.1) 300", "The Amazing Spider-Man"),
                             ("Thor vol. II: Il ritorno", "Thor"), ("Vol. 1: L'inizio", ""),
                             ("Blade Runner 2019: Los Angeles", "Blade Runner 2019"),
                             ("Elephantmen, 1A: Bestie ferite", "Elephantmen"),
                             ("Aphrodite IX: Rinascita", "Aphrodite IX"), ("Capitan Novo: Il volo", "Capitan Novo")):
            self.assertEqual(ricerca.cb_saga(titolo), saga, titolo)

    def test_saga_solo_se_non_ripete_la_serie(self):
        for titolo, serie, saga in (
                ("The Goon, vol 2: La mia infanzia criminale (a altri racconti pesi)", "100% Panini Comics", "The Goon"),
                ("Conan il Barbaro 4: La fortezza", "Conan il Barbaro", ""),
                ("La terra del loto: Fuga dall'est", "Conan il Barbaro", "La terra del loto"),
                ("Miles Morales: Spider-Man 1 - La prova", "Miles Morales: Spider-Man", ""),
                ("Amazing Spider-Man 1: Zia May", "L'Uomo Ragno/Spider-Man", ""),
                ("Batman: Arkham", "Batman Library", ""), ("Anno IV nr. 5 - Carnevale", "Il Vampiro", "")):
            self.assertEqual(ricerca.cb_saga(titolo, serie), saga, titolo)
        # dalla scheda: la serie è quella della pagina
        pagina = ('<div id="intestazione"><h1>%s #4</h1></div><div id="subtitolo_issue">| Conan il Barbaro 4: La fortezza</div>')
        for serie, saga in (("Conan il Barbaro", ""), ("Panini Fantasy", "Conan il Barbaro")):
            campi = ricerca.cb_campi_albo(ricerca.BeautifulSoup(pagina % serie, "html.parser"))
            self.assertEqual((campi["Series"], campi["StoryArc"]), (serie, saga))

    def test_link_alla_scheda_all_inizio_del_summary(self):
        url = "https://www.comicsbox.it/albo/DD_001"
        risultato = {"grezzo": {"url": url}, "note": [f"Scheda ComicsBox: {url}"]}
        with mock.patch.object(ricerca, "cb_scarica", return_value=ALBO):
            campi = ricerca.cb_dettagli("", risultato)
        self.assertEqual(campi["Summary"], f"{url}\n\nUna trama.")
        self.assertEqual(risultato["note"], [])

        maiuscolo = ALBO.replace("Una trama.", "UNA TRAMA.")
        with mock.patch.object(ricerca, "cb_scarica", return_value=maiuscolo):
            self.assertEqual(ricerca.cb_dettagli("", risultato)["Summary"], f"{url}\n\nUna trama.")

        with mock.patch.object(ricerca, "cb_scarica", return_value="<html></html>"):
            self.assertEqual(ricerca.cb_dettagli("", risultato)["Summary"], url)

    def test_429_riprova_e_poi_si_arrende(self):
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=errore_429) as richiesta, \
                mock.patch.object(ricerca.time, "sleep"), \
                mock.patch.object(ricerca.cb_ferma, "wait", return_value=False) as attesa:
            with self.assertRaises(ricerca.ErroreRicerca):
                ricerca.cb_scarica("http://x/1")
        self.assertEqual(richiesta.call_count, 3)
        self.assertEqual([c.args[0] for c in attesa.call_args_list], [15, 30])

    def test_stessa_pagina_scaricata_una_volta(self):
        with mock.patch.object(ricerca, "richiesta_bytes", return_value=b"ok") as richiesta:
            self.assertEqual(ricerca.cb_scarica("http://x/2"), "ok")
            self.assertEqual(ricerca.cb_scarica("http://x/2"), "ok")
        self.assertEqual(richiesta.call_count, 1)

    def test_cache_su_disco(self):
        with mock.patch.object(ricerca, "richiesta_bytes", return_value=b"salvata") as richiesta:
            ricerca.cb_scarica("http://x/3")
            ricerca.cb_pagine.clear()                     # come riaprire il programma
            self.assertEqual(ricerca.cb_scarica("http://x/3"), "salvata")
            self.assertEqual(richiesta.call_count, 1)
            ricerca.cb_pagine.clear()
            with mock.patch.object(ricerca.time, "time", return_value=ricerca.time.time() + ricerca.CB_SCADENZA + 1):
                ricerca.cb_scarica("http://x/3")          # scaduta: si riscarica
            self.assertEqual(richiesta.call_count, 2)

    def test_pagine_stabili_non_scadono(self):
        """Schede degli albi e pagine piene di una serie restano; prima pagina, ultima incompleta e ricerche scadono."""
        piena = "".join(f'<a href="/albo/FLASH_R_{n:03d}">{n}</a>' for n in range(51, 101))
        corta = "".join(f'<a href="/albo/FLASH_R_{n:03d}">{n}</a>' for n in range(101, 129))
        pagine = {"https://www.comicsbox.it/albo/FLASH_R_004": "<title>Flash # 4</title>",
                  "https://www.comicsbox.it/serie.php?serie=FLASH_R&limite=50": piena,
                  "https://www.comicsbox.it/serie.php?serie=FLASH_R&limite=100": corta,
                  "https://www.comicsbox.it/serie/FLASH_R": piena}
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=lambda url, *_a: pagine[url].encode()) as rb:
            for url in pagine:
                ricerca.cb_scarica(url)
            ricerca.cb_pagine.clear()
            with mock.patch.object(ricerca.time, "time", return_value=ricerca.time.time() + 30 * 24 * 3600):
                for url in pagine:
                    ricerca.cb_scarica(url)
        riscaricate = [c.args[0] for c in rb.call_args_list[len(pagine):]]
        self.assertEqual(riscaricate, ["https://www.comicsbox.it/serie.php?serie=FLASH_R&limite=100",
                                       "https://www.comicsbox.it/serie/FLASH_R"])

    def test_ricerca_scritta_in_modi_diversi(self):
        chiesti = []
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda url: chiesti.append(url) or ""):
            for q in ("Flash 04", "flash 4", "FLASH  4"):
                ricerca.cb_cerca("", q)
        self.assertEqual(len(set(chiesti)), 2, chiesti)   # «flash 4» e «flash»: sempre le stesse due pagine


class TestComicsBoxLink(unittest.TestCase):
    def test_link_incollato(self):
        """Link di una scheda copiato dal browser: si apre solo quella, senza ricerca."""
        chiesti = []
        pagina = "<html><title>L'UOMO RAGNO # 831 - Un nuovo giorno (Panini Comics) :: ComicsBox</title></html>"
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda url: chiesti.append(url) or pagina):
            for link in ("https://www.comicsbox.it/albo/UR_SM_831", "comicsbox.it/albo/UR_SM_831#trama"):
                chiesti.clear()
                risultati = ricerca.cb_cerca("", link)
                self.assertEqual(chiesti, ["https://www.comicsbox.it/albo/UR_SM_831"])
                self.assertEqual(len(risultati), 1)
                self.assertEqual(risultati[0]["grezzo"]["url"], "https://www.comicsbox.it/albo/UR_SM_831")
                self.assertEqual(risultati[0]["campi"]["Number"], "831")
                self.assertEqual(risultati[0]["campi"]["Publisher"], "Panini Comics")

    def test_link_di_serie(self):
        """Link di una serie: tutti i suoi albi, e la finestra mette in cima quello col numero del file."""
        serie = ("<html><title>DARK UNIVERSE (Panini Comics) :: ComicsBox</title>"
                 '<a href="/albo/DARKUNI_R_001">DARK UNIVERSE # 1</a><a href="/albo/DARKUNI_R_002">DARK UNIVERSE # 2</a>'
                 '<a href="/albo/ALTRO_001">ALTRO # 1</a></html>')
        with mock.patch.object(ricerca, "cb_scarica", return_value=serie):
            risultati = ricerca.cb_cerca("", "https://www.comicsbox.it/serie/DARKUNI_R")
        url = [r["grezzo"]["url"] for r in risultati]
        self.assertIn("https://www.comicsbox.it/albo/DARKUNI_R_002", url)
        self.assertNotIn("https://www.comicsbox.it/albo/ALTRO_001", url)
        primo = ricerca.ordina_per_parole(risultati, "Dark Universe 2 (2024)")[0]
        self.assertEqual(primo["grezzo"]["url"], "https://www.comicsbox.it/albo/DARKUNI_R_002")
        self.assertEqual(primo["campi"]["Publisher"], "Panini Comics")
        # nome con tanti numeri (2, 2013, 7, 1): in cima il numero del fumetto, non il primo trovato
        nome = "Dark Universe 2 Mondo putrido Lion 2013 7 c2c DCP Italia 1 0"
        self.assertEqual(ricerca.ordina_per_parole(risultati, nome)[0]["campi"].get("Number"), "1")  # prima
        self.assertEqual(ricerca.ordina_per_parole(risultati, nome, "2")[0]["campi"].get("Number"), "2")


    def test_link_di_serie_su_piu_pagine(self):
        """Serie con più di 50 albi: si leggono anche le pagine dopo la prima (limite=50, 100…)."""
        pagine = {"https://www.comicsbox.it/serie/MVNWCOL_P":
                  '<a href="/albo/MVNWCOL_P_001">MARVEL # 1</a>'
                  "<a href='/serie.php?serie=MVNWCOL_P&limite=50'>2</a>"
                  "<a href='/serie.php?serie=MVNWCOL_P&limite=100'>Last</a>",
                  "https://www.comicsbox.it/serie.php?serie=MVNWCOL_P&limite=50": '<a href="/albo/MVNWCOL_P_051">MARVEL # 51</a>',
                  "https://www.comicsbox.it/serie.php?serie=MVNWCOL_P&limite=100": '<a href="/albo/MVNWCOL_P_101">MARVEL # 101</a>'}
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda url: pagine[url]):
            risultati = ricerca.cb_cerca("", "https://www.comicsbox.it/serie/MVNWCOL_P")
        numeri = sorted(r["campi"].get("Number") for r in risultati if "/albo/" in r["grezzo"]["url"])
        self.assertEqual(numeri, ["1", "101", "51"])
        self.assertEqual(ricerca.cb_pagine_serie, {"fatte": 3, "totale": 3, "codice": "MVNWCOL_P"})   # per il riquadro della finestra
        # una ricerca normale legge solo la prima pagina della serie (limite di richieste del sito)
        chiesti = []
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda url: chiesti.append(url) or
                               ('<a href="/serie/MVNWCOL_P">MARVEL</a>' if "search.php" in url else pagine.get(url, ""))):
            ricerca.cb_cerca("", "Marvel")
        self.assertFalse([u for u in chiesti if "limite=" in u], chiesti)
        # ComicsBox rifiuta la seconda pagina: gli albi letti restano, la finestra sa che la serie è incompleta
        def rifiuta(url):
            if "limite=50" in url:
                raise ricerca.ErroreRicerca("troppe richieste", 429)
            return pagine[url]
        with mock.patch.object(ricerca, "cb_scarica", side_effect=rifiuta):
            risultati = ricerca.cb_cerca("", "https://www.comicsbox.it/serie/MVNWCOL_P")
        self.assertEqual([r["campi"].get("Number") for r in risultati if "/albo/" in r["grezzo"]["url"]], ["1"])
        self.assertEqual(ricerca.cb_pagine_serie, {"fatte": 1, "totale": 3, "codice": "MVNWCOL_P", "interrotta": True})

    def test_insisti_fino_alla_fine(self):
        """Con «Insisti» non ci si arrende: 30 s, 45 s, 30 s… finché risponde; chiudere la finestra ferma."""
        risposte = [None, None, None, b"finalmente"]     # None: rifiuto (429)

        def sito(*_a):
            r = risposte.pop(0)
            return r if r else errore_429()
        attese = []
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=sito), \
                mock.patch.object(ricerca.cb_ferma, "wait", side_effect=attese.append):
            self.assertEqual(ricerca.cb_scarica("http://x/insisti", insisti=True), "finalmente")
        self.assertEqual(attese, [30, 45, 30])
        # casella accesa mentre aspetta: da lì in poi insiste
        risposte[:] = [None, None, None, None, b"finalmente"]
        attese.clear()

        def aspetta(secondi):
            attese.append(secondi)
            if len(attese) == 2:
                ricerca.cb_insisti.set()
        try:
            with mock.patch.object(ricerca, "richiesta_bytes", side_effect=sito), \
                    mock.patch.object(ricerca.cb_ferma, "wait", side_effect=aspetta):
                self.assertEqual(ricerca.cb_scarica("http://x/insisti3"), "finalmente")
        finally:
            ricerca.cb_insisti.clear()
        self.assertEqual(attese, [15, 30, 30, 45])
        # finestra chiusa durante l'attesa, e subito aperta quella del prossimo fumetto: la richiesta vecchia smette
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=errore_429) as richiesta, \
                mock.patch.object(ricerca.cb_ferma, "wait", return_value=True):
            with self.assertRaises(ricerca.ErroreRicerca):
                ricerca.cb_scarica("http://x/insisti4", insisti=True)
        self.assertEqual(richiesta.call_count, 1)
        # fermato (finestra chiusa): niente altre richieste
        ricerca.cb_ferma.set()
        try:
            with mock.patch.object(ricerca, "richiesta_bytes", side_effect=errore_429) as richiesta:
                with self.assertRaises(ricerca.ErroreRicerca):
                    ricerca.cb_scarica("http://x/insisti2", insisti=True)
            self.assertEqual(richiesta.call_count, 0)
        finally:
            ricerca.cb_ferma.clear()

    def test_scarica_tutte_le_schede(self):
        """Le schede una alla volta: una mancante (404) non ferma le altre, quelle già salvate non costano."""
        chiesti = []

        def sito(url, *_a):
            chiesti.append(url)
            if url.endswith("_002"):
                raise ricerca.ErroreRicerca("non trovata", 404)
            return b"scheda"
        urls = [f"http://x/albo/S_{n:03d}" for n in (1, 2, 3)]
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=sito):
            self.assertEqual(ricerca.cb_scarica_schede(urls), 3)
            ricerca.cb_pagine.clear()                     # riaperto: dal disco
            self.assertEqual(ricerca.cb_scarica_schede(urls), 3)
        self.assertEqual(chiesti, urls + [urls[1]], "solo la mancante si richiede")
        self.assertEqual(ricerca.cb_schede, {"fatte": 3, "totale": 3})
        ricerca.cb_ferma.set()                            # Stop: non parte nemmeno
        try:
            self.assertEqual(ricerca.cb_scarica_schede(["http://x/albo/S_009"]), 0)
        finally:
            ricerca.cb_ferma.clear()

    def test_pausa_fra_le_richieste(self):
        """Fra due richieste al sito almeno CB_PAUSA secondi; dalla cache nessuna attesa."""
        attese = []
        with mock.patch.object(ricerca, "CB_PAUSA", 4), mock.patch.object(ricerca, "richiesta_bytes", return_value=b"x"), \
                mock.patch.object(ricerca.time, "monotonic", return_value=1000.0), \
                mock.patch.object(ricerca.time, "sleep", side_effect=attese.append):
            ricerca._cb_ultima[0] = 0.0
            ricerca.cb_scarica("http://x/pausa1")
            ricerca.cb_scarica("http://x/pausa2")
            ricerca.cb_scarica("http://x/pausa1")              # già letta: niente richiesta, niente attesa
        ricerca._cb_ultima[0] = 0.0     # l'orologio finto segnava 1000 s: a PC appena acceso gli altri test aspettavano
        self.assertEqual(attese, [4.0])


class TestComicsBoxRiprova(unittest.TestCase):
    """Il sito cerca solo serie e numero: senza risultati si riprova con meno parole."""

    def test_taglia_dopo_il_numero(self):
        chiesti = []
        albo = '<a href="/albo/123">ABSOLUTE BATMAN # 1 - Un nuovo inizio! (Panini Comics)</a>'

        def sito(url):
            chiesti.append(urllib.parse.unquote(url.split("stringa=")[1].split("&")[0]))
            return albo if chiesti[-1] == "absolute batman 1" else "<html></html>"
        with mock.patch.object(ricerca, "cb_scarica", side_effect=sito):
            risultati = ricerca.cb_cerca("", "Absolute Batman 1 Un Nuovo Inizio")
        self.assertEqual(chiesti, ["absolute batman 1 un nuovo inizio", "absolute batman 1"])
        self.assertEqual(risultati[0]["campi"]["Series"], "ABSOLUTE BATMAN")
        chiesti.clear()
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda url: chiesti.append(url) or ""):
            self.assertEqual(ricerca.cb_cerca("", "Absolute Batman 1 Un Nuovo Inizio"), [])
        self.assertEqual(len(chiesti), 3, "intera, fino al numero, sola serie: poi basta")


class TestComicsBoxSerie(unittest.TestCase):
    """Il sito trova la serie: si aggiungono tutti i suoi albi, quello col numero cercato in cima."""

    def test_albi_della_serie(self):
        ricerca_html = ('<a href="/serie/ABSBATITA">ABSOLUTE BATMAN (Panini Comics)</a>'
                        '<a href="/albo/DCABSCOLL_006">ABSOLUTE DC COLLECTION # 6 - Absolute Batman 2 (Panini Comics)</a>')
        serie_html = "".join(f'<a href="/albo/ABSBATITA_{n:03d}">{n}</a>'
                             f'<a href="/albo/ABSBATITA_{n:03d}">Absolute Batman # {n}</a>' for n in range(1, 12))
        serie_html += '<a href="/albo/ALTRA_001">Altra serie # 1</a>'
        # come il sito vero: "Absolute Batman 2" non trova niente, "Absolute Batman" trova la serie
        pagine = {"stringa=absolute%20batman%202": "", "search.php": ricerca_html, "serie/ABSBATITA": serie_html,
                  "albo/ABSBATITA_002": "<title>Absolute Batman # 2 :: ComicsBox</title>"}
        with mock.patch.object(ricerca, "cb_scarica",
                               side_effect=lambda url: next(v for k, v in pagine.items() if k in url)):
            risultati = ricerca.cb_cerca("", "Absolute Batman 2")
        etichette = [r["etichetta"] for r in risultati]
        self.assertEqual(etichette[0], "Absolute Batman # 2", etichette)
        self.assertIn("Absolute Batman # 10", etichette)            # il testo lungo, non "10"
        self.assertEqual(sum(e.startswith("Absolute Batman #") for e in etichette), 11)
        self.assertNotIn("Altra serie # 1", etichette)
        self.assertEqual(risultati[0]["campi"]["Publisher"], "Panini Comics")

    def test_numero_diretto_nella_serie_giusta(self):
        """L'Uomo Ragno/Spider-Man # 831: la serie ha più parole del nome, l'albo si apre da /albo/UR_SM_831."""
        ricerca_html = ('<a href="/serie/UR_C1">L&#039;UOMO RAGNO (Editoriale Corno)</a>'
                        '<a href="/serie/UR_SM">L&#039;UOMO RAGNO/SPIDER-MAN (Panini Comics)</a>')
        chiesti = []

        def sito(url):
            chiesti.append(url)
            if "albo/UR_C1_831" in url:
                raise ricerca.ErroreRicerca("HTTP 404", 404)
            if "albo/UR_SM_831" in url:
                return "<title>L&#039;Uomo Ragno/Spider-Man # 831 - Amazing Spider-Man 31 :: ComicsBox</title>"
            return "" if "831" in url else ricerca_html
        with mock.patch.object(ricerca, "cb_scarica", side_effect=sito):
            risultati = ricerca.cb_cerca("", "L'Uomo Ragno 831 Amazing Spider Man 31 webp")
        self.assertEqual(risultati[0]["grezzo"]["url"], "https://www.comicsbox.it/albo/UR_SM_831")
        self.assertEqual(risultati[0]["campi"]["Number"], "831")
        self.assertEqual(risultati[0]["campi"]["Publisher"], "Panini Comics")
        self.assertFalse(any("UR_C1_831" in u for u in chiesti), "Spider-Man ha più parole: provata per prima")
        self.assertEqual(ricerca.cb_albo_diretto([], "Batman 31A"), None)

    def test_serie_bloccata_restano_i_risultati(self):
        def sito(url):
            if "serie/" in url:
                raise ricerca.ErroreRicerca("ComicsBox limita le richieste", 429)
            return '<a href="/serie/ABSBATITA">ABSOLUTE BATMAN (Panini Comics)</a>'
        with mock.patch.object(ricerca, "cb_scarica", side_effect=sito):
            risultati = ricerca.cb_cerca("", "Absolute Batman")
        self.assertEqual([r["etichetta"] for r in risultati], ["ABSOLUTE BATMAN (Panini Comics)"])


class TestGcdMetron(unittest.TestCase):

    def setUp(self):
        self.lingua = lingua.attiva()
        lingua.imposta("it")
        ricerca.CB_CACHE = os.path.join(tempfile.mkdtemp(), "comicsbox.sqlite")   # ogni test con la sua cache

    def tearDown(self):
        lingua.imposta(self.lingua)

    @staticmethod
    def _gcd(chiamate, paesi=("it", "de")):
        """Finto comics.org: tre serie nel paese chiesto (o in tutti), gli albi di ognuna."""
        def risponde(url, *_a):
            chiamate.append(url)
            if "v2/series/" in url:
                paese = re.search(r"country=(\w+)", url)
                if paese and paese.group(1) not in paesi:
                    return {"results": []}
                return {"results": [
                    {"id": 1, "name": "Dylan Dog Color Fest", "country": "it", "year_began": 2007, "issue_count": 50},
                    {"id": 2, "name": "Dylan Dog", "country": "it", "year_began": 1980, "issue_count": 4},
                    {"id": 3, "name": "Dylan Dog", "country": "it", "year_began": 1986, "issue_count": 400,
                     "publisher": {"name": "Sergio Bonelli Editore"}}]}
            if "series/3/" in url:
                return {"issue_descriptors": ["99", "100 - La storia di Dylan Dog", "100 [variante]"],
                        "active_issues": ["http://g/99", "http://g/100", "http://g/100v"]}
            return {"issue_descriptors": ["1"], "active_issues": ["http://g/altro1"]}
        return risponde

    def test_gcd_paese_della_lingua(self):
        chiamate = []
        with mock.patch.object(ricerca, "richiesta_json", side_effect=self._gcd(chiamate)):
            risultati = ricerca.gcd_cerca("", "Dylan Dog 100 (1995)")
            self.assertIn("search=dylan+dog&country=it", chiamate[0])
            self.assertIn("series/3/", chiamate[1])               # la serie lunga prima di quella da 4 albi
            quante = len(chiamate)
            ricerca.gcd_cerca("", "Dylan Dog 99")                 # stessa serie: tutto dalla cache
            self.assertEqual(len(chiamate), quante)
            lingua.imposta("fr")                                  # niente in Francia: si cerca in tutti i paesi
            self.assertTrue(ricerca.gcd_cerca("", "Dylan Dog"))
            self.assertIn("country=fr", chiamate[-2])
            self.assertNotIn("country=", chiamate[-1])
        self.assertEqual([r["grezzo"]["url"] for r in risultati], ["http://g/100"])
        self.assertEqual(risultati[0]["campi"]["Title"], "La storia di Dylan Dog")
        self.assertEqual(risultati[0]["campi"]["Count"], "")      # in corso: niente
        albo = {"series_name": "Dylan Dog (1986 series)", "number": "100 (170)", "key_date": "1995-01-00",
                "indicia_publisher": "Sergio Bonelli Editore", "cover_url": "http://g/c.jpg?verify=1", "story_set": [
                    {"type": "cover", "pencils": "Angelo Stano (signed)"},
                    {"type": "comic story", "title": "La storia di Dylan Dog", "script": "Tiziano Sclavi (credited); Ralph Kruhm (credited) (Übersetzung)",
                     "pencils": "Angelo Stano; ?", "characters": "Dylan Dog; Groucho [Marx]", "synopsis": "Trama."}]}
        with mock.patch.object(ricerca, "richiesta_json", return_value=albo):
            campi = ricerca.gcd_dettagli("", risultati[0])
        self.assertEqual((campi["Series"], campi["Year"], campi["Writer"], campi["Penciller"], campi["Characters"]),
                         ("Dylan Dog", "1995", "Tiziano Sclavi", "Angelo Stano", "Dylan Dog, Groucho"))
        self.assertEqual(risultati[0]["copertina"], "http://g/c.jpg?verify=1")
        self.assertEqual((campi["Publisher"], campi["Number"]), ("Sergio Bonelli Editore", "100"))

    def test_gcd_count_solo_se_finita(self):
        serie = {"id": 1, "name": "Watchmen", "country": "us", "year_began": 1986, "issue_count": 4}
        albi = {"issue_descriptors": ["1", "1 [2nd Printing]", "2", "3", "[nn]"], "active_issues": list("abcde")}
        for fine, quanti in ((1987, "3"), (None, "")):            # le ristampe non contano
            sito = lambda url, *_a: albi if "series/1/" in url else {"results": [{**serie, "year_ended": fine}]}
            with mock.patch.object(ricerca, "richiesta_json", side_effect=sito), \
                    mock.patch.object(ricerca, "_cb_cache", return_value=None):
                self.assertEqual(ricerca.gcd_cerca("", "Watchmen 2")[0]["campi"]["Count"], quanti)

    def test_gcd_limite_richieste(self):
        rifiuto = ricerca.ErroreRicerca("HTTP 429:\nRequest was throttled. Expected available in 1500 seconds.", codice=429)
        with mock.patch.object(ricerca, "richiesta_json", side_effect=rifiuto):
            with self.assertRaises(ricerca.ErroreRicerca) as e:
                ricerca.gcd_cerca("", "Dylan Dog 1")
        self.assertIn("26 minuti", str(e.exception))
        self.assertIn("account gratuito", str(e.exception))

    def test_gcd_titolo_con_i_due_punti(self):
        """Il sito cerca alla lettera: dal nome del file «Constantine The Hellblazer» si trova «Constantine: The Hellblazer»."""
        serie = [{"id": 1, "name": "John Constantine, Hellblazer: Highwater", "country": "it", "issue_count": 1},
                 {"id": 2, "name": "Constantine", "country": "us", "issue_count": 23},
                 {"id": 3, "name": "Constantine: The Hellblazer", "country": "us", "issue_count": 13}]
        def sito(url, *_a):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            return {"results": [s for s in serie if q["search"][0] in s["name"].lower()
                                and q.get("country", [s["country"]])[0] == s["country"]]}
        with mock.patch.object(ricerca, "richiesta_json", side_effect=sito):
            trovate = ricerca.gcd_cerca("", "Constantine The Hellblazer")
        self.assertEqual([r["grezzo"]["id"] for r in trovate], [3, 1])

    def test_gcd_search_guasto(self):
        sito = self._gcd([])
        def guasto(url, *_a):
            if "search=" in url:
                raise ricerca.ErroreRicerca("HTTP 500", codice=500)
            return sito(url)
        with mock.patch.object(ricerca, "richiesta_json", side_effect=guasto):
            self.assertEqual(ricerca.gcd_cerca("", "Dylan Dog 100")[0]["grezzo"]["url"], "http://g/100")

    def test_gcd_account_facoltativo(self):
        self.assertTrue(ricerca.FONTI_RICERCA["Grand Comics Database"]["chiave_facoltativa"])
        visti = []
        def sito(url, intestazioni=None, *_a):
            visti.append((intestazioni or {}).get("Authorization"))
            return self._gcd([])(url)
        with mock.patch.object(ricerca, "richiesta_json", side_effect=sito):
            r = ricerca.gcd_cerca("io:segreta", "Dylan Dog 100")[0]
            ricerca.gcd_dettagli("io:segreta", r)
            self.assertEqual(set(visti), {"Basic aW86c2VncmV0YQ=="})    # tutte le richieste, copertina compresa
            visti.clear()
            ricerca.gcd_dettagli("", r)
            self.assertEqual(set(visti), {None})
            with self.assertRaises(ricerca.ErroreRicerca):
                ricerca.gcd_dettagli("solo-un-token", r)
        with mock.patch.object(ricerca, "richiesta_json", side_effect=ricerca.ErroreRicerca("HTTP 401", codice=401)):
            with self.assertRaises(ricerca.ErroreRicerca) as e:
                ricerca.gcd_cerca("io:sbagliata", "Batman")
        self.assertIn("non riconosce", str(e.exception))

    def test_metron_accesso_e_campi(self):
        elenco = {"results": [{"id": 7, "issue": "Batman (2016) #1", "number": "1", "cover_date": "2016-08-01",
                               "image": "http://m/c.jpg", "series": {"name": "Batman", "volume": 3}}]}
        with mock.patch.object(ricerca, "richiesta_json", return_value=elenco) as rj:
            risultati = ricerca.mt_cerca("io:segreta", "Batman #001")
        url, intestazioni = rj.call_args.args
        self.assertIn("series_name=batman", url)
        self.assertIn("number=1", url)
        self.assertEqual(intestazioni["Authorization"], "Basic aW86c2VncmV0YQ==")
        self.assertEqual(ricerca._mt_intestazioni("tok")["Authorization"], "Bearer tok")
        self.assertEqual(risultati[0]["campi"], {"Series": "Batman", "Number": "1", "Volume": "3", "Year": "2016"})
        albo = {"title": "", "name": ["I Am Gotham, Part One"], "publisher": {"name": "DC Comics"}, "desc": "Trama",
                "credits": [{"creator": "Tom King", "role": [{"name": "Writer"}]},
                            {"creator": "David Finch", "role": [{"name": "Penciller"}, {"name": "Cover"}]}],
                "characters": [{"name": "Batman"}], "teams": [], "arcs": [{"name": "I Am Gotham"}],
                "variants": [{"name": "Virgin", "image": "http://m/v.jpg"}, {"name": "Senza", "image": None}]}
        with mock.patch.object(ricerca, "richiesta_json", return_value=albo):
            campi = ricerca.mt_dettagli("io:segreta", risultati[0])
        self.assertEqual((campi["Title"], campi["Writer"], campi["Penciller"], campi["StoryArc"]),
                         ("I Am Gotham, Part One", "Tom King", "David Finch", "I Am Gotham"))
        self.assertEqual(risultati[0]["alternative"], ["http://m/v.jpg"])
        albo["series"] = {"id": 5}                    # i numeri della serie: seconda richiesta, facoltativa
        for serie, quanti in (({"issue_count": 85, "status": "Completed"}, "85"), ({"issue_count": 9, "status": "Ongoing"}, ""),
                              (ricerca.ErroreRicerca("HTTP 429", codice=429), "")):
            with mock.patch.object(ricerca, "richiesta_json", side_effect=[albo, serie]):
                campi = ricerca.mt_dettagli("io:segreta", risultati[0])
            self.assertEqual((campi["Count"], campi["Writer"]), (quanti, "Tom King"))

    @unittest.skipIf(ricerca.BeautifulSoup is None, "manca beautifulsoup4")
    @unittest.skipIf(ricerca.BeautifulSoup is None, "manca beautifulsoup4")
    def test_comicsbox_formato_in_inglese(self):
        for formato, atteso in (("brossurato", "Softcover"), ("Cartonato, 17x26 cm", "Hardcover"), ("spillato gigante", "Single Issue"),
                                ("tascabile, 13x17,5", "Digest"), ("box-cofanetto", ""), ("italiano", ""), ("", "")):
            pagina = f"<div id='info_dettagli1'>numeri rilasciati: 1-10 formato: {formato} nazione: Italia tipologia: cartonato</div>"
            self.assertEqual(ricerca._cb_formato(ricerca.BeautifulSoup(pagina, "html.parser")), atteso, formato)

    def test_comicsbox_count_dell_albo(self):
        """Dalla pagina della serie, solo se è finita; se il sito rifiuta restano gli altri dati, senza aspettare."""
        albo = {"etichetta": "", "campi": {}, "note": [], "grezzo": {"url": ricerca.CB_SITO + "albo/EX_IMP_001"}}
        pagina = "<div id='intestazione'><h1>Ex Machina #1</h1></div>"
        serie = "<div id='info_dettagli1'>anno inizio serie: 2006 numeri rilasciati: %s numeri catalogati: 10 formato: brossurato nazione: Italia</div>"
        rifiuto = ricerca.ErroreRicerca("HTTP 429", codice=429)
        for risposta, quanti in ((serie % "1-10", "10"), (serie % "1-in corso", ""), (rifiuto, "")):
            chiesti = []
            def sito(url):
                chiesti.append(url)
                if isinstance(risposta, Exception):
                    raise risposta
                return risposta
            with mock.patch.object(ricerca, "cb_salvata", side_effect=lambda u: pagina if "/albo/" in u else None), \
                    mock.patch.object(ricerca, "_cb_cache", return_value=None), \
                    mock.patch.object(ricerca, "cb_pagine", {}), \
                    mock.patch.object(ricerca, "_cb_richiesta", side_effect=sito), \
                    mock.patch.object(ricerca.cb_ferma, "wait", side_effect=AssertionError("non si aspetta")):
                ricerca.cb_insisti.set()                  # nemmeno con «Insisti» acceso
                try:
                    campi = ricerca.cb_dettagli("", dict(albo))
                finally:
                    ricerca.cb_insisti.clear()
                self.assertEqual((campi["Series"], campi["Count"], campi["Format"], campi["Volume"]),
                                 ("Ex Machina", quanti, *(("", "") if risposta is rifiuto else ("Softcover", "2006"))))
                self.assertEqual(chiesti, [ricerca.CB_SITO + "serie/EX_IMP"])
                ricerca.cb_dettagli("", dict(albo), scarica=False)   # da SBN: mai sul sito
                self.assertEqual(len(chiesti), 1)


class TestMangaTradotti(unittest.TestCase):

    def setUp(self):
        self.lingua = lingua.attiva()

    def tearDown(self):
        lingua.imposta(self.lingua)

    def test_mangadex_titolo_e_trama_nella_lingua(self):
        voce = {"id": "abc", "attributes": {
                    "title": {"ja-ro": "Shingeki no Kyojin"}, "year": 2009, "lastVolume": "34", "tags": [],
                    "altTitles": [{"en": "Attack on Titan"}, {"de": "Angriff auf Titan"}, {"fr": "L'attaque des titans"}],
                    "description": {"en": "Plot", "fr": "Eren rêve.\n\n---\n**Links:**\n- [Wiki](http://w)"}},
                "relationships": [{"type": "author", "attributes": {"name": "Isayama Hajime (諫山創)"}},
                                  {"type": "cover_art", "attributes": {"fileName": "c.jpg"}}]}
        with mock.patch.object(ricerca, "richiesta_json", return_value={"data": [voce]}):
            lingua.imposta("fr")
            campi = ricerca.md_cerca("", "L'Attaque des Titans")[0]["campi"]
            self.assertEqual((campi["Series"], campi["Summary"], campi["Writer"], campi["Count"]),
                             ("L'attaque des titans", "Eren rêve.", "Isayama Hajime", "34"))
            lingua.imposta("de")                       # titolo tradotto dagli utenti: vince quello cercato
            r = ricerca.md_cerca("", "Attack on Titan")[0]
            self.assertEqual((r["campi"]["Series"], r["campi"]["Summary"]), ("Attack on Titan", "Plot"))
            self.assertEqual(r["copertina"], "https://uploads.mangadex.org/covers/abc/c.jpg.512.jpg")

    def test_mangadex_col_nome_del_programma(self):
        with mock.patch.object(ricerca.urllib.request, "urlopen", side_effect=TimeoutError) as apre:
            for url in ("https://api.mangadex.org/manga", "https://www.comics.org/api/"):
                with self.assertRaises(ricerca.ErroreRicerca):
                    ricerca.richiesta_bytes(url)
        nomi = [c.args[0].get_header("User-agent") for c in apre.call_args_list]
        self.assertTrue(nomi[0].startswith("ComicOptimizer/") and nomi[1].startswith("Mozilla/"), nomi)

    def test_manga_passion_volume(self):
        autori = [{"contributor": {"name": "Eiichiro Oda"}, "role": n} for n in (0, 1)]
        edizioni = [{"id": 9, "title": "One Piece (eBook)", "format": 5, "numVolumes": 113, "publishers": [], "sources": []},
                    {"id": 87, "title": "One Piece", "format": 0, "numVolumes": 113, "cover": "http://m/s.jpg",
                     "publishers": [{"name": "Carlsen Manga!"}], "sources": [{"contributors": autori}]}]
        pieni = [{"id": n, "number": n, "year": 2001} for n in range(1, 100)]
        def risponde(url, *_a):
            if "editions?" in url:
                return edizioni
            if "/volumes/500" in url:
                return {"description": "<p>Ruffy…</p>"}
            if "page=1" in url:
                return [{"id": 400, "number": 101, "lastNumber": 112}] + pieni
            return [{"id": 400, "number": 101, "lastNumber": 112}, {"id": 500, "number": 101, "title": "Titel", "year": 2022}]
        with mock.patch.object(ricerca, "richiesta_json", side_effect=risponde):
            trovati = ricerca.mp_cerca("", "One Piece 101")
            r = trovati[0]
            self.assertEqual(r["grezzo"]["volume"], 500)          # seconda pagina, e non il cofanetto 101-112
            self.assertEqual((r["campi"]["Series"], r["campi"]["Number"], r["campi"]["Title"], r["campi"]["Year"],
                              r["campi"]["Publisher"], r["campi"]["Writer"]),
                             ("One Piece", "101", "Titel", "2022", "Carlsen Manga!", "Eiichiro Oda"))
            self.assertEqual(ricerca.mp_dettagli("", r), {"Summary": "Ruffy…"})
            self.assertEqual(len(ricerca.mp_cerca("", "One Piece")), 1)   # l'eBook è un doppione
            for stato, quanti in ((1, ""), (2, "113")):           # in corso: 113 sono i volumi usciti finora
                edizioni[1]["status"] = stato
                self.assertEqual(ricerca.mp_cerca("", "One Piece")[0]["campi"]["Count"], quanti)


class TestAniList(unittest.TestCase):

    VOCE = {
            "title": {"romaji": "Sensha Isu: TANK CHAIR", "english": "Tank Chair"},
            "format": "MANGA",
            "startDate": {"year": 2022},
            "volumes": None,
            "coverImage": {"extraLarge": None, "large": "http://x/c.jpg"},
            "genres": ["Action"],
            "description": "Trama.<br><br>~!Segreto!~\n(Source: Sito)",
            "staff": {"edges": [
                    {"role": "Story & Art (vols 1-41)", "node": {"name": {"full": "Anna"}}},
                    {"role": "Story", "node": {"name": {"full": "Bruno"}}},
                    {"role": "Touch-up Art & Lettering", "node": {"name": {"full": "Carlo"}}},
                    {"role": "Translator (Spanish)", "node": {"name": {"full": "Dario"}}},
            ]},
            "characters": {"nodes": [{"name": {"full": "Nagi"}}, {"name": {"full": "Nagi"}}, {"name": {"full": "Shizuka"}}]},
    }

    def test_campi(self):
        campi = ricerca.al_risultato(self.VOCE)["campi"]
        self.assertEqual(campi["Series"], "Tank Chair")
        self.assertEqual(campi["Year"], "2022")
        self.assertEqual(campi["Count"], "")
        self.assertEqual(campi["Writer"], "Anna, Bruno")
        self.assertEqual(campi["Penciller"], "Anna")
        self.assertEqual(campi["Characters"], "Nagi, Shizuka")
        self.assertEqual(campi["Summary"], "Trama.")

    def test_campi_mancanti_non_rompono(self):
        risultato = ricerca.al_risultato({"title": None, "staff": None, "characters": None})
        self.assertEqual(risultato["campi"]["Series"], "Senza titolo")

    def test_errore_del_server_visibile(self):
        with mock.patch.object(ricerca, "richiesta_json", return_value={"errors": [{"message": "No"}]}):
            with self.assertRaisesRegex(ricerca.ErroreRicerca, "No"):
                ricerca.al_cerca("", "x")


class TestRicercaPerTitolo(unittest.TestCase):

    def test_titolo_da_nome(self):
        casi = {
                "Batman - L'ultimo cavaliere sulla terra": "L'ultimo cavaliere sulla terra",
                "Batman_-_Hush_(2020)_[Digital]": "Hush",
                "Dylan Dog - 100": "Dylan Dog",
                "Dylan Dog 100": "Dylan Dog 100",
                "Spider-Man": "Spider-Man",
                "100": "100",
        }
        for da, a in casi.items():
            self.assertEqual(ricerca.titolo_da_nome(da), a)

    def test_filtro_ignora_ordine_punteggiatura_e_accenti(self):
        etichetta = "DC BLACK LABEL # 1 - Batman: L'ultimo cavaliere sulla Terra (Panini)"
        self.assertTrue(ricerca.passa_filtro("terra batman ultimo", etichetta))
        self.assertTrue(ricerca.passa_filtro("Batman - L'ultimo cavali", etichetta))
        self.assertTrue(ricerca.passa_filtro("", etichetta))
        self.assertFalse(ricerca.passa_filtro("batman hush", etichetta))
        self.assertTrue(ricerca.passa_filtro("citta", "La Città"))

    def test_ordine_serie_prima_senza_parentesi(self):
        """Link della serie Flash con gli albi di Conan rimasti in memoria: "Flash 04" vuole Flash #4 in cima,
        anche con numero e titolo di Flash #1 rimasti nei campi ("il" pareggiava Conan il Barbaro)."""
        def albo(serie, n, extra=" (Panini Comics)"):
            et = f"{serie} # {n}{extra}"
            return {"etichetta": et, "campi": ricerca.cb_analizza_etichetta(et)}
        risultati = ([albo("CONAN IL BARBARO", n) for n in (1, 4, 9, 17)]
                     + [albo("Flash", n, "") for n in (1, 4, 9, 17)] + [albo("ABSOLUTE FLASH", 4)])
        nome = "Flash 04 (Panini 2020-09-17) [c2c Aule] 1.0"
        numero = ricerca.numero_dal_nome(nome, "1")
        self.assertEqual(numero, "4")
        testo = f"{nome} Flash 1 Il ritorno dei Nemici!"
        ordinati = [r["etichetta"] for r in ricerca.ordina_per_parole(risultati, testo, numero)]
        self.assertEqual(ordinati[:4], ["Flash # 4", "Flash # 1", "Flash # 9", "Flash # 17"])
        self.assertTrue(all("CONAN" in e for e in ordinati[-4:]))
        # l'editore fra parentesi non fa vincere un'altra serie; l'anno sì, a parità: Batman (2016) prima di (2011)
        self.assertEqual(ricerca.parole_utili("Batman (DC Comics) [c2c] il"), {"batman"})
        cv = [{"etichetta": e, "campi": {}} for e in ("Batman #25 (2011)", "Batman #25 (2016)")]
        self.assertEqual(ricerca.ordina_per_parole(cv, "Batman 025 (2016)", "25")[0]["etichetta"], "Batman #25 (2016)")
        # numero: "v2" è il volume, gli anni solo se non c'è altro, il campo vale se il nome lo contiene
        self.assertEqual(ricerca.numero_dal_nome("Conan_il_barbaro_v2_19_01_Panini_2023"), "19")
        self.assertEqual(ricerca.numero_dal_nome("Batman 2016 025", "25"), "25")
        self.assertEqual(ricerca.numero_dal_nome("100% Marvel 157 Marvel Season One Dottor Strange"), "157")
        self.assertEqual(ricerca.numero_dal_nome("Spider-Man 2099 01"), "1")
        self.assertEqual(ricerca.numero_dal_nome("Senza numero", "7"), "7")
        self.assertEqual(ricerca.titolo_da_nome(nome), "Flash 04")

    def test_sottotitolo_fra_parentesi_ed_errori_di_battitura(self):
        def albi(serie, n):
            return [{"etichetta": f"{serie} #{i} (1997)", "campi": {"Series": serie, "Number": str(i)}} for i in range(1, n)]
        risultati = albi("Terminal City", 10) + albi("Terminal City: Aerial Graffiti", 6)
        primo = lambda testo, n: ricerca.ordina_per_parole(risultati, testo, n)[0]["etichetta"]
        for testo in ("Terminal City (Aerial Grafitti) 4", "Terminal City Aerial Grafitti 4", "Terminal City (Aerial Graffiti) 4"):
            self.assertEqual(primo(testo, "4"), "Terminal City: Aerial Graffiti #4 (1997)", testo)
        self.assertEqual(primo("Terminal City 4", "4"), "Terminal City #4 (1997)")
        self.assertEqual(primo("Terminal City 4 (DC - Vertigo)", "4"), "Terminal City #4 (1997)")
        # una parola giusta non si «corregge», e l'editore fra parentesi non è una serie
        risultati = albi("Batwoman", 3) + albi("DC Comics Presents", 3) + albi("Batman", 3)
        self.assertEqual(primo("Batman 2 (DC Comics)", "2"), "Batman #2 (1997)")

    def test_ordine_per_parole_in_comune_senza_scartare(self):
        risultati = [{"etichetta": e} for e in ("Altro albo", "Batman: Hush (DC)", "Batman: L'ultimo cavaliere (DC)")]
        ordinati = ricerca.ordina_per_parole(risultati, "Batman - L'ultimo cavaliere")
        self.assertEqual([r["etichetta"] for r in ordinati], ["Batman: L'ultimo cavaliere (DC)", "Batman: Hush (DC)", "Altro albo"])
        # il numero conta dopo il nome: senza "Superman #25" fra i risultati, prima gli altri Superman
        risultati = [{"etichetta": "Absolute Batman #25 - The Zoo (2026)"},
                     {"etichetta": "Absolute Superman #24 - Kansas (2026)"}]
        ordinati = ricerca.ordina_per_parole(risultati, "absolute superman 25")
        self.assertEqual(ordinati[0]["etichetta"], "Absolute Superman #24 - Kansas (2026)")
        risultati.append({"etichetta": "Absolute Superman #25 - Sol (2026)"})
        ordinati = ricerca.ordina_per_parole(risultati, "absolute superman 25")
        self.assertEqual([r["etichetta"].split(" - ")[0] for r in ordinati],
                         ["Absolute Superman #25", "Absolute Superman #24", "Absolute Batman #25"])


class TestComicVine(unittest.TestCase):
    """Con numero e anno: gli albi di quell'anno con quel numero, delle sole serie con le parole cercate."""

    def _albo(self, serie, numero="7", data="2026-03-01"):
        return {"volume": {"name": serie}, "issue_number": numero, "name": "", "cover_date": data, "image": {}}

    def test_numero_e_anno(self):
        self.assertEqual(ricerca.numero_e_anno("Batman 7 (2026)"), ("Batman", "7", "2026"))
        self.assertEqual(ricerca.numero_e_anno("Supergirl 010 (2026) (Digital)"), ("Supergirl", "10", "2026"))
        self.assertEqual(ricerca.numero_e_anno("Spider-Man 2099 3 (2020)"), ("Spider-Man 2099", "3", "2020"))
        self.assertIsNone(ricerca.numero_e_anno("Absolute Superman 25"))

    def test_albi_di_quell_anno(self):
        chiesti = []
        risposta = {"status_code": 1, "number_of_total_results": 3, "results": [
            self._albo("Afternoon", "7"), self._albo("Batman"), self._albo("Absolute Batman")]}
        with mock.patch.object(ricerca, "richiesta_json", side_effect=lambda url, **k: (chiesti.append(url), risposta)[1]):
            risultati = ricerca.cv_cerca("k", "Batman 7 (2026)")
        self.assertEqual(len(chiesti), 1)
        self.assertIn("/issues/", chiesti[0])
        self.assertIn("filter=issue_number:7,cover_date:2026-01-01|2026-12-31", chiesti[0])
        self.assertEqual([r["etichetta"] for r in risultati], ["Batman #7 (2026)", "Absolute Batman #7 (2026)"])

    def test_anno_di_copertina_dopo(self):
        # ComicVine data col mese di copertina: «Breakout 8 (2026)» per lui è del 2027
        chiesti = []
        vuota = {"status_code": 1, "number_of_total_results": 0, "results": []}
        dopo = {"status_code": 1, "number_of_total_results": 1, "results": [self._albo("Breakout", "8", "2027-01-01")]}
        with mock.patch.object(ricerca, "richiesta_json",
                               side_effect=lambda url, **k: (chiesti.append(url), dopo if "2027-01-01|" in url else vuota)[1]):
            risultati = ricerca.cv_cerca("k", "Breakout 008 (2026) (digital)")
        self.assertEqual(len(chiesti), 3)             # l'anno, le serie con quel nome (nessuna), l'anno dopo
        self.assertEqual(risultati[0]["etichetta"], "Breakout #8 (2027)")

    def test_niente_per_numero_ricerca_libera(self):
        chiesti = []
        vuota = {"status_code": 1, "number_of_total_results": 0, "results": []}
        libera = {"status_code": 1, "results": [self._albo("Batman", "7", "2017-01-01")]}
        with mock.patch.object(ricerca, "richiesta_json",
                               side_effect=lambda url, **k: (chiesti.append(url), vuota if "/issues/" in url else libera)[1]):
            risultati = ricerca.cv_cerca("k", "Batman 7 (2026)")
        # anno e anno dopo, ognuno con le serie con quel nome (nessuna), poi ancora le serie, libera
        self.assertEqual(["/issues/" in u for u in chiesti], [True, False, True, False, False, False])
        self.assertIn("resources=volume", chiesti[1])
        self.assertEqual(risultati[0]["etichetta"], "Batman #7 (2017)")

    def _sito(self, volumi, albi, dell_anno=()):
        """ComicVine finto: le serie, gli albi col numero in quelle serie, gli albi di un anno."""
        self.chiesti = []

        def risposta(url, **_k):
            url = urllib.parse.unquote_plus(url)
            self.chiesti.append(url)
            voci = volumi if "resources=volume" in url else albi if "filter=volume:" in url else \
                dell_anno if "/issues/" in url else self.fail("ricerca libera: " + url)
            return {"status_code": 1, "number_of_total_results": len(voci), "results": list(voci)}
        return mock.patch.object(ricerca, "richiesta_json", side_effect=risposta)

    def test_numero_senza_anno(self):
        """La ricerca libera non guarda il numero: si cercano le serie, poi il loro albo con quel numero."""
        volumi = [{"id": 1, "name": "Action Comics"}, {"id": 2, "name": "Detective Comics"}, {"id": 3, "name": "Action Comics"}]
        for nome in ("Action Comics 1052 (Webrip) (The Last Kryptonian DCP)", "Acton Comics 1052"):
            with self._sito(volumi, [self._albo("Action Comics", "1052", "2023-04-01")]):
                risultati = ricerca.cv_cerca("k", nome)
            self.assertEqual([r["etichetta"] for r in risultati], ["Action Comics #1052 (2023)"], nome)
            self.assertIn("filter=volume:1|3,issue_number:1052", self.chiesti[-1])

    def test_numero_uno_di_un_anno(self):
        """I n. 1 di un anno sono troppi: se la serie giusta non c'è, si passa dalle serie, e conta l'anno."""
        with self._sito([{"id": 1, "name": "Batman"}],
                        [self._albo("Batman", "1", "1940-04-01"), self._albo("Batman", "1", "2016-08-01")],
                        [self._albo("Batman '66", "1", "2016-01-01")]):
            risultati = ricerca.cv_cerca("k", "Batman 1 (2016) (Webrip)")
        self.assertEqual([r["etichetta"] for r in risultati], ["Batman #1 (2016)"])
        with self._sito([{"id": 1, "name": "Batman"}], [self._albo("Batman", "1", "2016-08-01"), self._albo("Batman", "1", "2017-01-01")]):
            risultati = ricerca.cv_cerca("k", "Batman 1 (2016)")       # fra i primi 300 dell'anno nessun Batman
        self.assertEqual([r["etichetta"] for r in risultati], ["Batman #1 (2016)"])


class TestNumero(unittest.TestCase):

    def test_serie_e_numero(self):
        for nome, atteso in {
                "Action Comics 1052 (Webrip) (The Last Kryptonian DCP)": ("action comics", "1052", ""),
                "Action Comics (2023) 1052 (Webrip)": ("action comics", "1052", "2023"),
                "Action Comics 1052 2023 Webrip The Last Kryptonian DCP": ("Action Comics", "1052", "2023"),
                "(The Last Kryptonian DCP) Action Comics #1052": ("action comics", "1052", ""),
                "Action Comics v1 1052 (of 1060) (2023) (digital)": ("Action Comics", "1052", "2023"),
                "Action Comics 1052 (2023 01) (Digital) [c2c]": ("Action Comics", "1052", "2023"),
                "Saga 1 of 6": ("saga", "1", ""), "Spider-Man 2099 1 (1992)": ("Spider-Man 2099", "1", "1992"),
                "Conan v2": ("conan v2", "", ""), "(Solo parentesi)": ("(solo parentesi)", "", "")}.items():
            self.assertEqual(ricerca.serie_e_numero(nome), atteso, nome)
        self.assertEqual(ricerca.numero_dal_nome("Action.Comics.1052.2023.Webrip"), "1052")
        self.assertEqual(ricerca.senza_titolo("Action Comics 1052 House of Metallo (2023)"), "Action Comics 1052 (2023)")
        self.assertEqual(ricerca.senza_titolo("Action Comics 1052 (2023)"), "")

    def test_anno_di_copertina_dopo_nell_ordine(self):
        serie = [{"etichetta": f"Fantastic Four ({a}) #1", "campi": {"Series": "Fantastic Four", "Number": "1"}} for a in (1961, 2023, 2022)]
        primo = lambda voci: ricerca.ordina_per_parole(voci, "Fantastic Four 1 (2022)", "1")[0]["etichetta"]
        self.assertEqual(primo(serie), "Fantastic Four (2022) #1")
        self.assertEqual(primo(serie[:2]), "Fantastic Four (2023) #1")

    def test_gcd_serie_giusta(self):
        """Con l'anno la serie in corso allora; col «The» che nel nome del file non c'è; mai una troppo corta."""
        nomi = {1: ("Action Comics", 1938, 864), 2: ("Action Comics", 2011, 120), 3: ("Hero", 2018, 50), 4: ("The Hero", 1963, 441)}
        aperte = []

        def risposta(url, *_a):
            if "/series/?" in url:
                cerca = urllib.parse.parse_qs(url.split("?")[1])["search"][0]
                return {"results": [{"id": i, "name": n, "year_began": a, "issue_count": c, "country": "us"}
                                    for i, (n, a, c) in nomi.items() if n.lower().startswith(cerca)]}
            aperte.append(int(url.split("/series/")[1].split("/")[0]))
            return {"issue_descriptors": ["1052" if aperte[-1] == 2 else "300"], "active_issues": ["u"]}
        with mock.patch.object(ricerca, "_gcd_json", side_effect=risposta):
            for nome, serie in (("Action Comics 1052 (2023)", 2), ("Action Comics 1052", 2), ("Hero 300", 4)):
                aperte.clear()
                self.assertTrue(ricerca.gcd_cerca("", nome)[0]["campi"].get("Number"), nome)
                self.assertEqual(aperte[0], serie, nome)

    def test_metron_titolo_dopo_il_numero(self):
        chiesti = []
        albo = {"id": 1, "issue": "Action Comics (2016) #1052", "number": "1052", "series": {"name": "Action Comics"}}
        with mock.patch.object(ricerca, "richiesta_json", side_effect=lambda url, *_a: (
                chiesti.append(url), {"results": [albo] if "series_name=action+comics&" in url else []})[1]):
            risultati = ricerca.mt_cerca("k", "Action Comics 1052 House of Metallo (2023)")
        self.assertEqual((len(chiesti), len(risultati)), (2, 1))

    def test_separa_numero(self):
        self.assertEqual(ricerca.separa_numero("Dylan Dog #100"), ("dylan dog", "100"))
        self.assertEqual(ricerca.separa_numero("Dylan Dog"), ("dylan dog", None))


AUTORE = """<title>Penna (Pina) :: ComicsBox</title><ul>
<li><strong>Una storia</strong><br><em>Prima pubblicazione: </em> <a href='/albo/ROSSOBLU_001'>Rosso e Blu - Rosso e Blu</a>, Prova
 Editore <span>(Nov 2012)</span><br><em>Ristampa:</em> <a href='/albo/COLLANA_003'>Collana # 3 - Rosso E Blu</a>, Prova Editore (Nov 2025); <a href='/albo/ROSSOBLUN_001'>Rosso e Blu (n.ed.)</a>, Prova Editore (Ott 2026)</li>
<li><strong>Un'altra</strong><br><em>Prima pubblicazione: </em> <a href='/albo/ROSSOBLU_001'>Rosso e Blu - Rosso e Blu</a>, Prova Editore <span>(Nov 2012)</span></li>
<li><strong>Hero</strong><br><em>Prima pubblicazione: </em> <a href='/albo/HEROUSA_008'>The Hero # 8</a>, US Comics <span>(Mar 2011)</span><br>
<em>Pubblicazione italiana:</em> <a href='/serie/OMNI_R'>Omnibus</a> # <a href='/albo/OMNI_R_022'>22</a>, <a href='/albo/OMNI_R_036'>36</a>, Leone (Dic 2016/Dic 2019)</li>
</ul><div>Cover</div><ul><li><a href="/albo/ROSSOBLU_001">Rosso e Blu # 1</a></li><li><a href="/albo/ROSSOBLU_001B">Rosso e Blu # 1</a></li>
<li><a href="/albo/FINE_001">La fine # 1</a></li></ul>"""


class Autore(unittest.TestCase):
    def test_link_di_un_autore(self):
        """Le opere una volta sola, con editore e data; poi si ritrovano sul disco anche riaprendo il programma."""
        link = "https://www.comicsbox.it/autore/penna_pina"
        with mock.patch.object(ricerca, "richiesta_bytes", return_value=AUTORE.encode()) as richiesta:
            opere = ricerca.cb_cerca("", link)
            self.assertEqual(richiesta.call_count, 1, "una pagina sola")
        self.assertEqual([r["etichetta"] for r in opere], [
            "Rosso e Blu (Prova Editore) (Nov 2012)", "Collana # 3 - Rosso E Blu (Prova Editore) (Nov 2025)",
            "Rosso e Blu (n.ed.) (Prova Editore) (Ott 2026)", "Omnibus # 22", "Omnibus # 36 (Leone) (Dic 2019)", "La fine # 1"])
        self.assertEqual(opere[1]["campi"], {"Series": "Collana", "Number": "3", "Title": "Rosso E Blu",
                                             "Publisher": "Prova Editore", "Year": "2025"})
        self.assertEqual(opere[2]["campi"]["Series"], "Rosso e Blu (n.ed.)")
        self.assertFalse(ricerca.cb_pagine_serie, "«Scarica le schede» resta solo per le serie")
        ricerca.cb_pagine.clear()                         # programma riaperto: dal disco, senza il sito
        nome = "Penna - Rosso e Blu (2012)"
        with mock.patch.object(ricerca, "richiesta_bytes", side_effect=AssertionError("va sul sito")):
            trovati = ricerca.cb_cerca_disco(nome)
        self.assertEqual(ricerca.cb_piu_simile(trovati, nome)["grezzo"]["url"], "https://www.comicsbox.it/albo/ROSSOBLU_001")
        self.assertIsNone(ricerca.cb_piu_simile(opere[:1], "Penna - Rosso (2012)"), "volume unico: serve tutto il nome")
        self.assertFalse(ricerca.cb_cerca_disco("The Hero 8"), "l'originale straniero no")


    def test_cerca_autore_comicsbox(self):
        """Un nome solo: il sito rimanda alla pagina dell'autore. Più nomi: l'elenco, prima chi ha proprio quel cognome."""
        pagine = {"stringa=penna%20pina&criterio=autore": '<script>window.location.href="\\/autore\\/penna_pina2";</script>',
                  "/autore/penna_pina2": AUTORE,
                  "stringa=penna&criterio=autore": '<a href="/autore/pennac_ugo">UGO PENNAC</a><a href="/autore/penna_pina2">PINA PENNA</a>'}
        with mock.patch.object(ricerca, "cb_scarica", side_effect=lambda u: next(p for k, p in pagine.items() if u.endswith(k))):
            self.assertEqual(len(ricerca.cb_cerca_autore("", "Penna  Pina")), 6, "subito le opere")
            autori = ricerca.cb_cerca_autore("", "penna")
            self.assertEqual([(a["etichetta"], a["autore"]) for a in autori], [("PINA PENNA", True), ("UGO PENNAC", True)])
            self.assertEqual(len(ricerca.cb_opere("", autori[0])), 6)
            self.assertEqual(len(ricerca.cb_cerca_autore("", "https://www.comicsbox.it/autore/penna_pina2")), 6, "link al posto del nome")

    def test_cerca_autore_comicvine(self):
        """Autore → serie (100 per richiesta) → solo gli albi suoi, in ordine di numero."""
        chieste = []

        def sito(url, *_a, **_k):
            percorso = url.split("/api/")[1].split("/?")[0]
            par = {k: v[0] for k, v in ricerca.urllib.parse.parse_qs(url.split("?", 1)[1]).items()}
            codici = [int(c) for c in par.get("filter", "id:")[3:].split("|") if c]
            chieste.append((percorso, len(codici)))
            return {"status_code": 1, "results": {
                "search": [{"id": 7, "name": "Pina Penna", "country": "Italy"}, {"id": 8, "name": "Pina Rossi", "country": None}]
                if par.get("query") == "pina" else [{"id": 7, "name": "Pina Penna", "country": "Italy"}, {"id": 9, "name": "Ugo Penna"}],
                "person/4040-7": {"volume_credits": [{"id": n} for n in range(1, 131)], "issues": [{"id": 12}, {"id": 10}]},
                "volumes": [{"id": c, "name": f"Serie {c}", "start_year": "2016", "publisher": {"name": "Prova"}, "image": None}
                            for c in codici],
                "volume/4050-3": {"issues": [{"id": 10}, {"id": 11}, {"id": 12}]},
                "issues": [{"id": c, "issue_number": str(c), "name": None, "cover_date": "2017-01-01", "volume": {"name": "Serie 3"}}
                           for c in codici][::-1]}[percorso]}
        with mock.patch.object(ricerca, "richiesta_json", side_effect=sito):
            self.assertEqual([a["etichetta"] for a in ricerca.cv_cerca_autore("k", "pina")], ["Pina Penna (Italy)", "Pina Rossi"])
            serie = ricerca.cv_cerca_autore("k", "Pina Penna")      # «Ugo Penna» non è lei: subito le serie
            self.assertEqual(chieste[-3:], [("person/4040-7", 0), ("volumes", 100), ("volumes", 30)])
            self.assertEqual((len(serie), serie[2]["etichetta"]), (130, "Serie 3 (Prova, 2016)"))
            albi = ricerca.cv_albi("k", serie[2])
        self.assertEqual([(a["campi"]["Number"], a["campi"]["Publisher"]) for a in albi], [("10", "Prova"), ("12", "Prova")])


    def test_cerca_autore_altre_fonti(self):
        """Metron, AniList, MangaDex e Manga Passion: un autore solo → subito le opere, lette per intero anche su più pagine."""
        def sito(url, _intestazioni=None, _timeout=30, dati=None):
            par = {k: v[0] for k, v in ricerca.urllib.parse.parse_qs(url.partition("?")[2]).items()}
            if "metron" in url:
                self.assertEqual(par.get("creator_id", "7"), "7")
                if "/creator/" in url:
                    return {"results": [{"id": 7, "name": "Pina Penna"}]}
                if "/series/" in url:
                    n = int(par["page"])
                    return {"results": [{"id": n, "series": f"Hero ({1986 + n})", "volume": n}], "next": n < 2 and "altra"}
                self.assertTrue(par.get("series_id") == "2" or (par.get("series_name"), par.get("number")) == ("hero", "5"), par)
                return {"results": [{"id": 50, "issue": "Hero (1988) #5", "number": "5", "cover_date": "1989-01-01",
                                     "series": {"name": "Hero", "volume": 2}}]}
            if "anilist" in url:
                richiesta = json.loads(dati)
                if "staff(search" in richiesta["query"]:
                    return {"data": {"Page": {"staff": [{"id": 7, "name": {"full": "Penna Pina"}}, {"id": 8, "name": {"full": "Ugo"}}]}}}
                n = richiesta["variables"]["pagina"]
                return {"data": {"Staff": {"staffMedia": {"pageInfo": {"hasNextPage": n < 2}, "nodes": [
                    {"id": i, "title": {"romaji": f"Manga {i}"}} for i in (n, 9)]}}}}
            if "mangadex" in url:
                if "/author" in url:
                    return {"data": [{"id": "abc", "attributes": {"name": "Pina Penna"}}]}
                self.assertEqual(par["authorOrArtist"], "abc")
                return {"total": 150, "data": [{"id": "m", "attributes": {"title": {"en": f"Manga {par['offset']}"}}}]}
            if "contributors?" in url:
                return [{"id": 7, "name": "Pina Penna"}]
            if "/volumes?" in url:
                return [{"id": 1, "number": 1, "title": "Uno", "year": 2003}, {"id": 2, "number": 1, "lastNumber": 3}, {"id": 3}]
            self.assertEqual(par["sources.contributors.contributor.id"], "7")
            return [{"id": 4, "title": "Rot", "numVolumes": 2, "publishers": [{"name": "Prova"}]}]
        with mock.patch.object(ricerca, "richiesta_json", side_effect=sito):
            serie = ricerca.mt_cerca_autore("u:p", "pina penna")
            self.assertEqual([(r["etichetta"], r["campi"]["Series"]) for r in serie], [("Hero (1987)", "Hero"), ("Hero (1988)", "Hero")])
            self.assertEqual([a["etichetta"] for a in ricerca.mt_albi("u:p", serie[1])], ["Hero (1988) #5"])
            self.assertEqual(ricerca.mt_albo_autore("u:p", serie[0], "The Hero 5 (1989)", "5")[0]["campi"]["Number"], "5")
            self.assertEqual([r["campi"]["Series"] for r in ricerca.al_cerca_autore("", "Pina Penna")],
                             ["Manga 1", "Manga 9", "Manga 2"], "ognuna una volta")
            self.assertEqual([r["campi"]["Series"] for r in ricerca.md_cerca_autore("", "Penna")], ["Manga 0", "Manga 100"])
            (rot,) = ricerca.mp_cerca_autore("", "Penna")
            self.assertEqual([a["etichetta"] for a in ricerca.mp_albi("", rot)], ["Rot #1 - Uno (Prova, 2003)", "Rot (Prova)"])
        # dove compare il pulsante
        self.assertEqual({n for n, f in ricerca.FONTI_RICERCA.items() if "autori" in f},
                         {"ComicVine", "ComicsBox", "Metron", "AniList", "MangaDex", "Manga Passion"})


class TitoloNelNome(unittest.TestCase):
    def test_titolo_nel_nome(self):
        albo = {"campi": {"Series": "100% Prova Comics", "Number": "34", "Title": "Red Nova, vol 7: Rinascita", "Year": "2011"}}
        for nome, atteso in (("100% Prova Comics - Red Nova 7 Rinascita+", True),
                             ("100%_Prova_Comics_Red_Nova_07_Rinascita_Prova_2011_05_c2c", True),
                             ("100% Prova Comics - Red Nova 8 Rinascita", False),      # un altro volume
                             ("100% Prova Comics - Red Nova Rinascita", False),        # quale volume?
                             ("100% Prova Comics - Red Nova 7", False),                # titolo a metà
                             ("Red Nova 7 Rinascita", False),                          # un'altra collana?
                             ("100% Prova Comics - Red Nova 7 Rinascita (2019)", False)):   # ristampa
            self.assertEqual(ricerca.titolo_nel_nome(albo, nome), atteso, nome)
        def hd(numero, titolo, anno):
            return {"campi": {"Series": "Prova Comics 100% HD", "Number": numero, "Title": titolo, "Year": anno}}
        for uno, nome, atteso in (
                (hd("29", "Strano Frutto", "2017"), "100_ Prova Comics HD 29 - Strano Frutto (Prova 2017-10-26)", True),   # «_» per «%»
                (hd("29", "Strano Frutto", "2017"), "100_ Prova Comics HD 30 - Strano Frutto (Prova 2017-10-26)", False),
                (hd("100", "Strano Frutto", "2017"), "100% Prova Comics HD 29 - Strano Frutto", False),   # il 100 è della serie
                (hd("52", "Classe Nera, vol 7: 1988. Come sangue", "2019"), "100%_Prova_Comics_HD_52_Classe_Nera_7_1988_Come_sangue", True),
                (hd("45", "Poteri, Cap 2 vol 2: Titani", "2011"), "Prova Comics 100% HD - Poteri, Cap 2 vol 2: Titani", True),
                (hd("45", "Poteri, Cap 2 vol 2: Titani", "2011"), "Prova Comics 100% HD - Poteri, Cap 3 vol 2: Titani", False),
                (hd("500", "Croce +100 - Mimo", "2019"), "Prova Comics 100% HD - Croce +101 - Mimo", False),
                (hd("33", "Sette Eterni, vol 1: Il dio", "2017"), "100%_Prova_Comics_HD_32_Sette_Eterni_1_Il_Dio", True)):   # numerato diverso
            self.assertEqual(ricerca.titolo_nel_nome(uno, nome), atteso, nome)
        self.assertFalse(ricerca.titolo_nel_nome({"campi": {"Series": "Nova", "Number": "1", "Title": "Fine"}}, "Nova 1 Fine"))
        self.assertFalse(ricerca.titolo_nel_nome({"campi": {"Series": "Nova", "Title": ""}}, "Nova 1"))


class Sbn(unittest.TestCase):
    def test_isbn_da_testo(self):
        for testo in ("9788891237705", "978-88-912-3770-5", "ISBN: 978 88 912 3770 5", "8891237701"):
            self.assertEqual(ricerca.isbn_da_testo(testo), "9788891237705", testo)
        for testo in ("9788891237706", "Flash 04", "Batman 2016 025", "8891237708", "", "ISBN"):
            self.assertEqual(ricerca.isbn_da_testo(testo), "", testo)

    def test_isbn_sbagliato(self):
        for testo in ("9788891237706", "978-88-912-3770", "97888912377055", "8891237708", "ISBN 12345"):
            self.assertTrue(ricerca.isbn_sbagliato(testo), testo)
        for testo in ("9788891237705", "8891237701", "Flash 04", "Batman 2016 025", "300", "2001", "9771234567003", "ISBN", ""):
            self.assertFalse(ricerca.isbn_sbagliato(testo), testo)

    def test_campi_dalle_schede(self):
        campi = lambda **scheda: ricerca._sbn_campi(scheda, "9788891237705")
        c = campi(titolo="Star Courier. Nebula : la rotta / Ada Rossi, storia", collezione="100% Prova ; 12",
                  pubblicazione="Modena : Prova Comics, ©2018", linguaPubblicazione="ITALIANO", autorePrincipale="Rossi, Ada",
                  nomi=["[Sceneggiatore]  Rossi, Ada <sceneggiatore>", "[Disegnatore]  Chen, Bo", "[Traduttore]  Neri, Leo"])
        self.assertEqual(c, {"Series": "100% Prova", "Number": "12", "Title": "Star Courier. Nebula : la rotta",
                             "Year": "2018", "Publisher": "Prova Comics", "Writer": "Ada Rossi", "Penciller": "Bo Chen",
                             "LanguageISO": "it", "GTIN": "9788891237705"})
        # schede fatte in altro modo: articolo segnato, numero davanti, editore in fondo al titolo, nomi senza ruolo
        c = campi(titolo="\x881: I \x89guerrieri / Ada Rossi", nomi=["Rossi, Ada"], autorePrincipale="Rossi, Ada")
        self.assertEqual((c["Number"], c["Title"], c["Writer"], c["Year"]), ("1", "I guerrieri", "Ada Rossi", ""))
        c = campi(titolo="\x88[2] \x89Star Courier: la rotta/ [storia: Ada Rossi] - Ed. italiana - Bosco (PG) : Prova, 2017 - volumi 2",
                  pubblicazione="volumi 1")
        self.assertEqual((c["Number"], c["Title"], c["Publisher"], c["Year"]), ("2", "Star Courier: la rotta", "Prova", "2017"))
        self.assertEqual((campi(titolo="300 / Ada Rossi")["Title"], campi(titolo="300 / Ada Rossi")["Number"]), ("300", ""))
        self.assertEqual(campi()["GTIN"], "9788891237705")            # scheda vuota: niente errori

    def test_cerca_e_completa_dal_disco(self):
        schede = {"search": {"briefRecords": [{"codiceIdentificativo": "IT\\ICCU\\X\\1"}]},
                  "full": {"titolo": "Star Courier : la rotta / Ada Rossi", "pubblicazione": "Modena : Prova, 2018"}}
        chiesti = []

        def finta(url, *_a):
            chiesti.append(url)
            return schede[url.split("/")[-1].split(".")[0]]
        albo = ricerca._cb_risultato(ricerca.CB_SITO + "albo/P_7", "100% PROVA # 7 - Star Courier: la rotta (Prova)", "01/2018")
        for su_disco, atteso in (([], ("", "")), ([albo], ("100% PROVA", "7"))):
            with mock.patch.object(ricerca, "richiesta_json", finta), \
                    mock.patch.object(ricerca, "cb_cerca_disco", lambda _q: [ricerca._cb_copia(a) for a in su_disco]), \
                    mock.patch.object(ricerca, "cb_salvata", lambda _u: None), \
                    mock.patch.object(ricerca, "cb_scarica", side_effect=AssertionError("mai sul sito")):
                (r,) = ricerca.sbn_cerca("9788891237705")
            self.assertEqual((r["campi"]["Series"], r["campi"]["Number"]), atteso)
            self.assertEqual((r["campi"]["Title"], r["campi"]["Year"]), ("Star Courier : la rotta", "2018"))
        self.assertIn("bid=ITICCUX1", chiesti[1])


class TestSenzaSigla(unittest.TestCase):
    def test_tipo_di_volume_nel_titolo(self):
        for titolo, formato in (("HC", "Hardcover"), ("tpb", "Trade Paperback"), ("Trade Paperback", "Trade Paperback"),
                                ("SC", "Softcover"), ("OGN", "Original Graphic Novel"), ("GN", ""), ("Graphic Novel", ""),
                                ("HC/TPB", ""), ("HC / Hardcover", "Hardcover")):
            r = ricerca.senza_sigla({"Series": "Prova", "Title": titolo})
            self.assertEqual((r["Series"], r["Title"], r["Format"]), ("Prova", "", formato), titolo)
        self.assertEqual(ricerca.senza_sigla({"Title": "HC", "Format": "Omnibus"})["Format"], "Omnibus")

    def test_raccolta_senza_numero(self):
        for titolo, numero, atteso in (("Vol. 1: Last Dust of Krypton", "1", ""), ("Volume 02 - Prova", "2", ""),
                                       ("Vol. 1", "1", "1"), ("Volume 3", "3", "3"),      # manga: il volume è l'albo
                                       ("Volume 6 - Il nostro gioco", "27", "27"), ("Volpe 1: x", "1", "1")):
            r = ricerca.senza_sigla({"Series": "Prova", "Number": numero, "Title": titolo})
            self.assertEqual((r["Number"], r["Title"]), (atteso, titolo))

    def test_titoli_veri_intatti(self):
        for titolo in ("HC Andersen", "Book One HC", "Il mondo", "Fate/Zero", "", None):
            self.assertEqual(ricerca.senza_sigla({"Title": titolo}), {"Title": titolo})
        self.assertEqual(ricerca.senza_sigla({"Series": "Prova"}), {"Series": "Prova"})


if __name__ == "__main__":
    unittest.main()
