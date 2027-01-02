"""Fonti di ricerca online: ComicVine, MyAnimeList e ComicsBox. Nessuna dipendenza dall'interfaccia."""
import difflib
import html
import itertools
import json
import os
import re
import socket
import sqlite3
import ssl
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter

from .config import APP_VERSION
from .comicinfo import normalizza_lingua, pulisci_numero, togli_maiuscole
from .logsetup import LOG_PATH, log
from .lingua import attiva, tr
from .utils import get_natural_sort_key

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


def pulisci_html(testo):
    testo = re.sub(r"(?i)<br\s*/?>|</p>|</li>", "\n", testo)
    testo = re.sub(r"<[^>]+>", "", testo)
    testo = html.unescape(testo)
    testo = re.sub(r"\n{3,}", "\n\n", testo)
    return testo.strip()


USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) CBZInfo/1.0"
# MangaDex chiede ai programmi di presentarsi col proprio nome: a chi si dice «Mozilla» dà una verifica per browser
USER_AGENT_MD = f"ComicOptimizer/{APP_VERSION}"


class ErroreRicerca(Exception):
    def __init__(self, messaggio, codice=None):
        super().__init__(messaggio)
        self.codice = codice


def contesto_ssl():
    # Se c'è certifi uso i suoi certificati (utile nell'AppImage), altrimenti quelli del sistema
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _testo_semplice(testo, massimo=200):
    testo = re.sub(r"<[^>]+>", " ", testo or "")
    return re.sub(r"\s+", " ", testo).strip()[:massimo]


def _messaggio_http(errore):
    # Il server di solito spiega l'errore nel corpo della risposta: lo mostro invece del solo codice
    try:
        corpo = errore.read().decode("utf-8", "replace")
    except Exception:
        return ""
    try:
        dati = json.loads(corpo)
        for chiave in ("message", "error_description", "hint", "error", "detail"):
            if isinstance(dati, dict) and dati.get(chiave):
                return str(dati[chiave])
    except ValueError:
        pass
    return _testo_semplice(corpo)


def richiesta_bytes(url, intestazioni=None, timeout=30, dati=None):
    richiesta = urllib.request.Request(
            url,
            data=dati,
            headers={"User-Agent": USER_AGENT_MD if "mangadex.org/" in url else USER_AGENT, **(intestazioni or {})},
    )
    try:
        with urllib.request.urlopen(richiesta, timeout=timeout, context=contesto_ssl()) as risposta:
            return risposta.read()
    except urllib.error.HTTPError as e:
        dettaglio = _messaggio_http(e)
        raise ErroreRicerca(
                tr("Il server ha risposto con errore HTTP {codice}", codice=e.code) + (f":\n{dettaglio}" if dettaglio else "."),
                codice=e.code,
        )
    except (socket.timeout, TimeoutError):
        raise ErroreRicerca(tr("Il server non ha risposto entro {s} secondi. Riprova tra poco.", s=timeout))
    except urllib.error.URLError as e:
        motivo = getattr(e, "reason", e)
        if isinstance(motivo, (socket.timeout, TimeoutError)):
            raise ErroreRicerca(tr("Il server non ha risposto entro {s} secondi. Riprova tra poco.", s=timeout))
        if isinstance(motivo, ssl.SSLError):
            raise ErroreRicerca(tr("Errore nei certificati di sicurezza (SSL):\n{motivo}", motivo=motivo))
        raise ErroreRicerca(tr("Impossibile contattare il server (controlla la connessione):\n{motivo}", motivo=motivo))


def richiesta_json(url, intestazioni=None, timeout=30, dati=None):
    corpo = richiesta_bytes(url, {"Accept": "application/json", **(intestazioni or {})}, timeout, dati)
    try:
        return json.loads(corpo.decode("utf-8"))
    except ValueError:
        raise ErroreRicerca(
                tr("Il server non ha risposto con dati validi (possibile blocco o manutenzione).\n"
                   "Inizio della risposta: ") + _testo_semplice(corpo.decode("utf-8", "replace"))
        )


def unici(elementi):
    visti = set()
    risultato = []
    for e in elementi:
        if e and e not in visti:
            visti.add(e)
            risultato.append(e)
    return risultato


def parole(testo):
    # Senza accenti e punteggiatura: "Batman: L'ultimo" e "batman - l ultimo" sono le stesse parole
    testo = unicodedata.normalize("NFKD", testo).lower()
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", testo)


def passa_filtro(filtro, etichetta):
    testo = " ".join(parole(etichetta))
    return all(parola in testo for parola in parole(filtro))


# parole che non distinguono una serie da un'altra: "Conan il Barbaro" e "Flash" non pareggiano per un "il"
_VUOTE = {"il", "lo", "la", "i", "gli", "le", "l", "un", "uno", "una", "di", "da", "del", "della", "dei", "delle",
          "e", "ed", "a", "in", "con", "per", "the", "of", "and", "an", "de", "du", "des", "les", "el", "los", "y"}


def parole_utili(testo):
    """Le parole che contano per riconoscere un fumetto: senza quelle tra parentesi, come "(Panini Comics)",
    "(2016)", "[c2c Aule]", uguali in quasi tutti i risultati, e senza articoli e preposizioni."""
    return {p for p in parole(re.sub(r"[(\[].*?[)\]]", " ", testo)) if p not in _VUOTE}


def _correggi(cercate, note):
    """Gli errori di battitura nel nome del file: una parola che non c'è in nessun risultato diventa quella
    quasi uguale che c'è («grafitti» → «graffiti»). Se c'è, non si tocca: «Batman» non diventa «Batwoman»."""
    def corretta(p):
        if p in note or len(p) < 5 or p.isdigit():
            return p
        vicine = [n for n in note if n[0] == p[0] and abs(len(n) - len(p)) <= 1 and not n.isdigit()]
        return next(iter(difflib.get_close_matches(p, vicine, 1, 0.85)), p)
    return {corretta(p) for p in cercate}


def ordina_per_parole(risultati, testo, numero=""):
    """Prima i risultati la cui serie sta tutta nella ricerca, poi chi ha più parole in comune, poi il `numero`
    del fumetto, poi più numeri: cercando "Absolute Superman 25", "Absolute Superman #24" viene prima di
    "Absolute Batman #25"; per "Flash 04", "Flash #4" prima di "Conan il Barbaro #4".
    Fra parentesi può esserci il sottotitolo: "Terminal City (Aerial Graffiti) 1" è "Terminal City: Aerial Graffiti"."""
    risultati = list(risultati)
    note = {p for r in risultati for p in parole(r["etichetta"])}
    cercate = _correggi(parole_utili(testo), note)
    fuori = {p for p in cercate if not p.isdigit()}
    dentro = _correggi({p for p in parole(" ".join(re.findall(r"[(\[](.*?)[)\]]", testo)))
                        if p not in _VUOTE and not p.isdigit()}, note)
    anni_cercati = set(re.findall(r"\b(?:19|20)\d\d\b", testo))   # fra parentesi, ma distinguono Batman (2016) da (2011)

    def chiave(r):
        campi = r.get("campi") or {}
        serie = parole_utili(campi.get("Series") or r["etichetta"].split("#")[0])
        # vale solo se la serie è proprio nome + sottotitolo: «Batman (DC Comics)» non è «DC Comics Presents»
        mie = cercate | dentro if fuori and fuori <= serie else cercate
        comuni = mie & parole_utili(r["etichetta"])
        numeri = sum(p.isdigit() for p in comuni)
        suoi = set(re.findall(r"\b(?:19|20)\d\d\b", r["etichetta"]))
        # l'anno dopo vale meno, ma vale: un albo uscito a novembre 2022 ha in copertina gennaio 2023
        anni = 2 * len(anni_cercati & suoi) + len({str(int(a) + 1) for a in anni_cercati} & suoi)
        return (not (serie and serie <= mie), -(len(comuni) - numeri),
                bool(numero) and campi.get("Number") != numero, -numeri, -anni)
    return sorted(risultati, key=chiave)


def titolo_da_nome(nome):
    """Da "Batman - L'ultimo cavaliere (2020)" a "L'ultimo cavaliere": il sito non trova il nome intero.
    Senza la versione della scansione in fondo: "Flash 04 (Panini) [c2c] 1.0" → "Flash 04"."""
    nome = re.sub(r"[(\[].*?[)\]]", " ", nome.replace("_", " "))
    nome = " ".join(re.sub(r"(\d)\s+\d+\.\d+\s*$", r"\1", nome.strip()).split())
    con_lettere = [p.strip() for p in re.split(r"\s+-\s+", nome) if re.search(r"[^\W\d_]", p)]
    return con_lettere[-1] if con_lettere else nome.strip()


def con_spazi(nome):
    """"Action_Comics_1052" e "Action.Comics.1052.2023" con gli spazi; i punti solo se spazi non ce ne sono («1.0»)."""
    nome = nome.replace("_", " ")
    return nome if " " in nome.strip() else nome.replace(".", " ")


# Il tipo di volume, che le fonti (soprattutto ComicVine) scrivono al posto del titolo. In Format va per esteso: con
# «TPB», «GN» o «Graphic Novel» Kavita mette il volume fra gli speciali e ne ignora il numero.
_TIPI_VOLUME = {"hc": "Hardcover", "hardcover": "Hardcover", "tpb": "Trade Paperback", "tp": "Trade Paperback",
                "tradepaperback": "Trade Paperback", "sc": "Softcover", "softcover": "Softcover",
                "ogn": "Original Graphic Novel", "originalgraphicnovel": "Original Graphic Novel",
                "gn": "", "graphicnovel": ""}


def senza_sigla(campi):
    """I campi col tipo di volume in Format, se il titolo è solo quello: "HC" → Title vuoto e Format "Hardcover".
    Con due tipi ("HC/TPB") non si sa quale sia: Format resta com'è.
    Una raccolta ("Vol. 1: Last Dust of Krypton", numero 1) perde il numero, che è già nel titolo: ha la stessa serie
    degli albi e diventava un altro #001. Il solo "Vol. 1" resta: nei manga il volume è l'albo."""
    raccolta = re.match(r"\s*vol(?:ume|\.)?\s*(\d+)\s*[:–—-]\s*\w", str(campi.get("Title") or ""), re.I)
    if raccolta and pulisci_numero(raccolta[1]) == pulisci_numero(campi.get("Number")):
        return {**campi, "Number": ""}
    pezzi = [re.sub(r"[\s.-]", "", p).lower() for p in str(campi.get("Title") or "").split("/")]
    if not all(p in _TIPI_VOLUME for p in pezzi):
        return campi
    tipi = {_TIPI_VOLUME[p] for p in pezzi}
    formato = campi.get("Format") or (tipi.pop() if len(tipi) == 1 else "")
    return {**campi, "Title": "", "Format": formato}


def numero_dal_nome(nome, campo=""):
    """Il numero del fumetto nel nome del file, fuori dalle parentesi: "Flash 04 (Panini 2020) 1.0" → "4",
    "Conan_v2_19" → "19" ("v2" è il volume, "1.0" la versione). Il `campo` Number vale se è nel nome
    ("Batman 2016 025" col campo 25); un campo che il nome smentisce no. Anni solo se non c'è altro."""
    testo = re.sub(r"[(\[].*?[)\]]", " ", con_spazi(nome))
    numeri = [str(int(n)) for n in re.findall(r"(?<![\w.])#?(\d+)(?![\w.%])", testo)]   # «100% Marvel»: nome
    if campo in numeri or not numeri:
        return campo
    return next((n for n in numeri if not re.fullmatch(r"(19|20)\d\d", n)), numeri[0])


def separa_numero(query):
    m = re.search(r"(?:^|\s)#?\s*(\d+)\s*$", query)
    testo = re.sub(r"\s+#?\s*\d+\s*$", "", query).strip().lower() or query.strip().lower()
    return testo, m.group(1) if m else None


def punti_pertinenza(nome, testo):
    if nome == testo:
        return 0
    if nome.startswith(testo):
        return 1
    if testo in nome:
        return 2
    return 3


# ---------------------------------------------------------------- ComicVine
CV_API = "https://comicvine.gamespot.com/api"
CV_CAMPI_RICERCA = "id,name,issue_number,cover_date,volume,image,api_detail_url"
CV_CAMPI_DETTAGLIO = "associated_images,name,issue_number,cover_date,store_date,description,person_credits,character_credits,team_credits,volume"


def controlla_stato_cv(dati):
    # ComicVine risponde anche con HTTP 200 quando c'è un problema: il vero esito è in status_code
    stato = dati.get("status_code") if isinstance(dati, dict) else None
    if stato not in (None, 1):
        errore = dati.get("error") or tr("errore sconosciuto")
        if stato == 100:
            errore = tr("la chiave API non è valida ({errore})", errore=errore)
        raise ErroreRicerca(tr("{fonte} ha risposto: {errore}", fonte="ComicVine", errore=errore))


def _numero_ordinabile(testo):
    try:
        return float(testo)
    except (TypeError, ValueError):
        return 1e9


def numero_e_anno(query):
    """("Batman", "7", "2026") da "Batman 7 (2026)", "Batman #007 2026" o "Supergirl 010 (2026) (Digital)";
    None senza numero e anno. Quello che c'è dopo l'anno non conta."""
    m = re.match(r"^\s*(.+?)\s+#?0*(\d+)\b[\s\-–]*\(?((?:19|20)\d\d)\b", query)
    return (m.group(1).strip(), m.group(2), m.group(3)) if m else None


def serie_e_numero(query):
    """(serie, numero o "", anno o "") dal nome di un file, senza quello che le fonti non capiscono: parentesi,
    «(of 6)», «v1» davanti al numero. "Action Comics v1 1052 (of 1060) (2023)" → ("Action Comics", "1052", "2023")."""
    testo = re.sub(r"(?i)(?<=\d)\s*\(?\s*of\s+\d+\)?", " ", query)
    testo = re.sub(r"(?i)\bv\d+\s+(?=#?\d)", "", testo)
    fuori = lambda t: " ".join(re.sub(r"[(\[].*?[)\]]", " ", t).replace("#", " ").split())
    precisa = numero_e_anno(testo)
    if precisa and fuori(precisa[0]):
        return fuori(precisa[0]), precisa[1], precisa[2]
    serie, numero = separa_numero(fuori(testo) or testo)
    anno = re.search(r"[(\[]((?:19|20)\d\d)\b", testo)
    return serie, pulisci_numero(numero) if numero else "", anno[1] if anno else ""


def senza_titolo(query):
    """"Action Comics 1052 House of Metallo (2023)" → "Action Comics 1052 (2023)"; "" se dopo il numero non c'è un titolo.
    Solo come secondo tentativo: "Fantastic 4 Full Circle" è un nome intero."""
    m = re.match(r"([^(\[]*?[^\W\d][^(\[]*?\s#?\d+)\s+[^\W\d][^(\[]*", query)
    return f"{m[1]} {query[m.end():]}".strip() if m else ""


def _cv_risultati(items, testo, numero_cercato):
    risultati = []
    for item in items:
        volume = (item.get("volume") or {}).get("name") or "Senza Serie"
        numero = str(item.get("issue_number") or "")
        nome = item.get("name") or ""
        data = item.get("cover_date") or ""
        anno = data.split("-")[0] if data else ""
        immagini = item.get("image") or {}
        copertina = immagini.get("medium_url") or immagini.get("small_url") or immagini.get("thumb_url")

        nome_vol = volume.lower()
        punti = punti_pertinenza(nome_vol, testo)
        fuori_numero = 0 if (numero_cercato and numero == numero_cercato) else 1

        etichetta = f"{volume} #{numero}" + (f" - {nome}" if nome else "") + (f" ({anno})" if anno else "")
        risultati.append({
                "ordine": (punti, fuori_numero, nome_vol, _numero_ordinabile(numero)),
                "etichetta": etichetta,
                "copertina": copertina,
                "campi": {"Series": volume, "Number": numero, "Title": nome, "Year": anno},
                "grezzo": item,
        })
    risultati.sort(key=lambda r: r["ordine"])
    return risultati


def _cv_per_numero(chiave, serie, numero, anno):
    """Gli albi con quel numero usciti quell'anno, delle sole serie che contengono le parole cercate.
    La ricerca libera di ComicVine con "Batman 7 (2026)" tira fuori riviste giapponesi "No. 7, 2026"."""
    cercate, items = set(parole(serie)), []
    for offset in (0, 100, 200):                       # numeri molto comuni: fino a 300 albi di quell'anno
        url = (f"{CV_API}/issues/?api_key={urllib.parse.quote(chiave)}&format=json&limit=100&offset={offset}"
               f"&field_list={CV_CAMPI_RICERCA}&filter=issue_number:{numero},cover_date:{anno}-01-01|{anno}-12-31")
        dati = richiesta_json(url, timeout=45)
        controlla_stato_cv(dati)
        pagina = dati.get("results") or []
        items += [i for i in pagina if cercate <= set(parole((i.get("volume") or {}).get("name") or ""))]
        if offset + len(pagina) >= (dati.get("number_of_total_results") or 0):
            break
    return _cv_risultati(items, serie.lower(), numero)


def _cv_per_serie(chiave, serie, numero):
    """L'albo con quel numero in tutte le serie col nome cercato, di ogni anno: la ricerca libera di ComicVine non
    guarda il numero, e «Action Comics 1052» fra i suoi 50 risultati non c'era."""
    for _ in range(2):                                 # la seconda col nome corretto: «Acton» → «Action»
        volumi = _cv_json(chiave, "search", resources="volume", query=serie, limit=100, field_list="id,name")
        nomi = [set(parole(v.get("name") or "")) for v in volumi]
        cercate = set(parole(serie))
        corrette = _correggi(cercate, set().union(*nomi))
        if corrette == cercate:
            break
        serie = " ".join(sorted(corrette))
    codici = [str(v["id"]) for v, nome in zip(volumi, nomi) if cercate and cercate <= nome]
    return _cv_risultati(_cv_json(chiave, "issues", limit=100, field_list=CV_CAMPI_RICERCA,
                                  filter=f"volume:{'|'.join(codici)},issue_number:{numero}"), serie.lower(), numero) if codici else []


def cv_cerca(chiave, query):
    serie, numero, anno = serie_e_numero(query)
    if numero and anno:
        for a in (anno, str(int(anno) + 1)):      # ComicVine data col mese di copertina: dicembre 2026 è «2027»
            risultati = _cv_per_numero(chiave, serie, numero, a)
            proprio_quella = lambda r: parole(r["campi"]["Series"]) == parole(serie)
            if not any(map(proprio_quella, risultati)):
                # i n. 1 di un anno sono più di 300: «Batman 1 (2016)» e «Absolute Batman 1 (2024)» restavano fuori
                giusti = [r for r in _cv_per_serie(chiave, serie, numero) if proprio_quella(r)]
                risultati = next(filter(None, ([r for r in giusti if r["campi"]["Year"] == str(int(a) + piu)]
                                               for piu in (0, 1))), risultati)
            if risultati:
                return risultati
    if numero:
        risultati = _cv_per_serie(chiave, serie, numero)
        if risultati:
            return risultati
    testo, numero_cercato = separa_numero(query)
    url = (
            f"{CV_API}/search/?api_key={urllib.parse.quote(chiave)}&format=json&resources=issue&limit=50"
            f"&field_list={CV_CAMPI_RICERCA}&query={urllib.parse.quote(query)}"
    )
    dati = richiesta_json(url, timeout=45)
    controlla_stato_cv(dati)
    return _cv_risultati(dati.get("results") or [], testo, numero_cercato)


def _autori(chiave, nome, voci, opere):
    """`voci`: [(nome, di dove, grezzo)] trovate dalla fonte. Un autore solo: subito le sue `opere`; se no l'elenco."""
    cercate = set(parole(nome))                       # «geoff johns» trova anche «Harold Johns»: solo se manca quello vero
    voci = [v for v in voci if cercate <= set(parole(v[0]))] or voci
    autori = [{"etichetta": n + (f" ({dove})" if dove else ""), "copertina": None, "campi": {}, "grezzo": grezzo,
               "autore": True} for n, dove, grezzo in voci]
    return opere(chiave, autori[0]) if len(autori) == 1 else autori


def _cv_json(chiave, percorso, **parametri):
    dati = richiesta_json(f"{CV_API}/{percorso}/?" + urllib.parse.urlencode(
        {"api_key": chiave, "format": "json", **parametri}), timeout=45)
    controlla_stato_cv(dati)
    return dati.get("results") or []


def _cv_per_id(chiave, percorso, codici, campi):
    """Le schede di tanti codici insieme: 100 per richiesta."""
    codici = list(codici)
    return [voce for i in range(0, len(codici), 100) for voce in _cv_json(
        chiave, percorso, limit=100, field_list=campi, filter="id:" + "|".join(map(str, codici[i:i + 100])))]


def cv_cerca_autore(chiave, nome):
    persone = _cv_json(chiave, "search", resources="person", query=nome, limit=50, field_list="id,name,country")
    return _autori(chiave, nome, [(p.get("name") or "", p.get("country"), p) for p in persone], cv_opere)


def cv_opere(chiave, autore):
    """Le serie a cui ha lavorato; gli albi di una serie li legge cv_albi quando la scegli."""
    persona = _cv_json(chiave, f"person/4040-{autore['grezzo']['id']}", field_list="volume_credits,issues") or {}
    suoi = {a["id"] for a in persona.get("issues") or []}
    serie = _cv_per_id(chiave, "volumes", dict.fromkeys(v["id"] for v in persona.get("volume_credits") or []),
                       "id,name,start_year,publisher,image")
    risultati = []
    for v in serie:
        editore = (v.get("publisher") or {}).get("name") or ""
        fra_parentesi = ", ".join(filter(None, (editore, v.get("start_year"))))
        risultati.append({"etichetta": (v.get("name") or "") + (f" ({fra_parentesi})" if fra_parentesi else ""),
                          "copertina": (v.get("image") or {}).get("medium_url"),
                          "campi": {"Series": v.get("name") or "", "Publisher": editore, "Volume": str(v.get("start_year") or "")},
                          "grezzo": {"serie": v["id"], "suoi": suoi}})
    return sorted(risultati, key=lambda r: get_natural_sort_key(r["etichetta"]))


def cv_albi(chiave, serie):
    """Gli albi della serie fatti dall'autore (tutti, se ComicVine non dice quali)."""
    volume = _cv_json(chiave, f"volume/4050-{serie['grezzo']['serie']}", field_list="issues") or {}
    tutti = [a["id"] for a in volume.get("issues") or []]
    codici = [c for c in tutti if c in serie["grezzo"]["suoi"]] or tutti
    albi = _cv_risultati(_cv_per_id(chiave, "issues", codici, CV_CAMPI_RICERCA), "", "")
    for a in albi:
        a["campi"]["Publisher"] = serie["campi"]["Publisher"]
    return albi


def pulisci_descrizione_cv(testo):
    testo = re.split(r"(?i)<h[2-4][^>]*>\s*list of covers", testo or "")[0]
    testo = re.sub(r"(?is)<table.*?</table>", "", testo)
    return pulisci_html(testo)


def cv_dettagli(chiave, risultato):
    """Seconda richiesta, solo per l'albo scelto: autori, trama, personaggi, squadre ed editore."""
    url_albo = risultato["grezzo"].get("api_detail_url")
    if not url_albo:
        return {}
    dati = richiesta_json(
            f"{url_albo}?api_key={urllib.parse.quote(chiave)}&format=json&field_list={CV_CAMPI_DETTAGLIO}",
            timeout=45,
    )
    controlla_stato_cv(dati)
    albo = dati.get("results") or {}
    # copertine alternative, ma anche pagine d'anteprima: ComicVine non le distingue
    risultato["alternative"] = unici([i.get("original_url") for i in albo.get("associated_images") or []])

    scrittori, disegnatori = [], []
    for persona in albo.get("person_credits") or []:
        ruolo = (persona.get("role") or "").lower()
        nome = persona.get("name") or ""
        if "writer" in ruolo:
            scrittori.append(nome)
        if "penciler" in ruolo or "artist" in ruolo:
            disegnatori.append(nome)

    campi = {
            "Writer": ", ".join(unici(scrittori)),
            "Penciller": ", ".join(unici(disegnatori)),
            "Summary": pulisci_descrizione_cv(albo.get("description")),
            "Characters": ", ".join(unici([c.get("name") for c in albo.get("character_credits") or []])[:25]),
            "Teams": ", ".join(unici([t.get("name") for t in albo.get("team_credits") or []])[:15]),
    }

    # Editore e Volume (l'anno d'inizio) stanno nella collana. Niente Count: `count_of_issues` è quanti numeri ci
    # sono oggi, e ComicVine non dice se la serie è finita. Richiesta facoltativa, se fallisce si va avanti senza
    url_volume = (albo.get("volume") or {}).get("api_detail_url")
    if url_volume:
        try:
            d2 = richiesta_json(
                    f"{url_volume}?api_key={urllib.parse.quote(chiave)}&format=json&field_list=publisher,start_year",
                    timeout=45,
            )
            controlla_stato_cv(d2)
            collana = d2.get("results") or {}
            campi.update(Volume=str(collana.get("start_year") or ""),
                         Publisher=(collana.get("publisher") or {}).get("name") or "")
        except ErroreRicerca:
            pass
    return campi


# ---------------------------------------------------------------- MyAnimeList
MAL_API = "https://api.myanimelist.net/v2"
MAL_CAMPI = (
        "alternative_titles,start_date,synopsis,media_type,status,num_volumes,num_chapters,"
        "authors{first_name,last_name},serialization{name}"
)


def mal_cerca(client_id, query):
    if len(query.strip()) < 3:
        raise ErroreRicerca(tr("MyAnimeList richiede almeno 3 caratteri nella ricerca."))
    url = (
            f"{MAL_API}/manga?q={urllib.parse.quote(query.strip())}&limit=25"
            f"&fields={urllib.parse.quote(MAL_CAMPI, safe=',{}_')}"
    )
    try:
        dati = richiesta_json(url, {"X-MAL-CLIENT-ID": client_id}, timeout=25)
    except ErroreRicerca as e:
        if e.codice in (401, 403):
            raise ErroreRicerca(tr("MyAnimeList ha rifiutato il Client ID. Controlla di averlo copiato per intero."), e.codice)
        raise
    if isinstance(dati, dict) and dati.get("error") and "data" not in dati:
        raise ErroreRicerca(tr("{fonte} ha risposto: {errore}", fonte="MyAnimeList", errore=dati.get('message') or dati.get('error')))

    risultati = []
    for voce in dati.get("data") or []:
        nodo = voce.get("node") or {}
        titolo = nodo.get("title") or tr("Senza titolo")
        inglese = (nodo.get("alternative_titles") or {}).get("en") or ""
        anno = (nodo.get("start_date") or "")[:4]
        tipo = nodo.get("media_type") or ""
        volumi = nodo.get("num_volumes") or 0

        scrittori, disegnatori = [], []
        for autore in nodo.get("authors") or []:
            persona = autore.get("node") or {}
            nome = f"{persona.get('first_name') or ''} {persona.get('last_name') or ''}".strip()
            ruolo = (autore.get("role") or "").lower()
            if not nome:
                continue
            if "story" in ruolo:
                scrittori.append(nome)
            if "art" in ruolo:
                disegnatori.append(nome)

        sinossi = re.sub(r"\s*\[Written by MAL Rewrite\]\s*$", "", nodo.get("synopsis") or "").strip()
        immagine = nodo.get("main_picture") or {}

        dettagli_etichetta = [x for x in (tipo, anno, f"{volumi} vol." if volumi else "") if x]
        etichetta = titolo
        if inglese and inglese.lower() != titolo.lower():
            etichetta += f" / {inglese}"
        if dettagli_etichetta:
            etichetta += " (" + ", ".join(dettagli_etichetta) + ")"

        note = []
        if inglese and inglese.lower() != titolo.lower():
            note.append(tr("Titolo inglese: {titolo}", titolo=inglese))
        magazine = unici([((x.get("node") or {}).get("name")) for x in nodo.get("serialization") or []])
        if magazine:
            note.append(tr("Pubblicato su: ") + ", ".join(magazine))

        risultati.append({
                "etichetta": etichetta,
                "copertina": immagine.get("large") or immagine.get("medium"),
                "campi": {
                        "Series": titolo,
                        "Year": anno,
                        "Count": str(volumi) if volumi else "",
                        "Writer": ", ".join(unici(scrittori)),
                        "Penciller": ", ".join(unici(disegnatori)),
                        "Summary": sinossi,
                },
                "note": note,
                "grezzo": nodo,
        })
    return risultati


# ---------------------------------------------------------------- AniList
AL_API = "https://graphql.anilist.co"
AL_CAMPI = """
            id
            title { romaji english }
            format
            startDate { year }
            volumes
            coverImage { extraLarge large }
            genres
            description(asHtml: false)
            staff(perPage: 8) { edges { role node { name { full } } } }
            characters(perPage: 25, sort: [ROLE, RELEVANCE]) { nodes { name { full } } }
"""
AL_QUERY = """query($q: String) {
    Page(perPage: 20) {
        media(search: $q, type: MANGA, sort: SEARCH_MATCH) {""" + AL_CAMPI + """}
    }
}"""
AL_AUTORI = "query($q: String) { Page(perPage: 25) { staff(search: $q) { id name { full } } } }"
AL_OPERE = """query($id: Int, $pagina: Int) {
    Staff(id: $id) {
        staffMedia(type: MANGA, page: $pagina, perPage: 25, sort: POPULARITY_DESC) {
            pageInfo { hasNextPage }
            nodes {""" + AL_CAMPI + """}
        }
    }
}"""


def al_pulisci_trama(testo):
    testo = re.sub(r"~!.*?!~", "", testo or "", flags=re.S)  # spoiler nascosti
    testo = re.sub(r"\(Source:[^)]*\)", "", testo, flags=re.I)
    return pulisci_html(testo)


def al_risultato(voce):
    titoli = voce.get("title") or {}
    romaji = titoli.get("romaji") or ""
    titolo = titoli.get("english") or romaji or tr("Senza titolo")
    anno = str((voce.get("startDate") or {}).get("year") or "")
    volumi = voce.get("volumes") or 0

    scrittori, disegnatori = [], []
    for collaboratore in (voce.get("staff") or {}).get("edges") or []:
        ruolo = (collaboratore.get("role") or "").lower()
        nome = ((collaboratore.get("node") or {}).get("name") or {}).get("full") or ""
        if "touch" in ruolo or "assistant" in ruolo:
            continue
        if re.search(r"\bstory\b", ruolo):
            scrittori.append(nome)
        if re.search(r"\bart\b", ruolo):
            disegnatori.append(nome)
    personaggi = [((c.get("name") or {}).get("full")) for c in (voce.get("characters") or {}).get("nodes") or []]

    dettagli_etichetta = [x for x in (voce.get("format") or "", anno, f"{volumi} vol." if volumi else "") if x]
    diverso = romaji and romaji.lower() != titolo.lower()
    etichetta = titolo + (f" / {romaji}" if diverso else "")
    if dettagli_etichetta:
        etichetta += " (" + ", ".join(dettagli_etichetta) + ")"

    note = [tr("Titolo originale: {titolo}", titolo=romaji)] if diverso else []
    if voce.get("genres"):
        note.append(tr("Generi: ") + ", ".join(voce["genres"]))
    copertine = voce.get("coverImage") or {}
    return {
            "etichetta": etichetta,
            "copertina": copertine.get("extraLarge") or copertine.get("large"),
            "campi": {
                    "Series": titolo,
                    "Year": anno,
                    "Count": str(volumi) if volumi else "",
                    "Writer": ", ".join(unici(scrittori)),
                    "Penciller": ", ".join(unici(disegnatori)),
                    "Characters": ", ".join(unici(personaggi)),
                    "Summary": al_pulisci_trama(voce.get("description")),
            },
            "note": note,
    }


def _al_json(query, **variabili):
    corpo = json.dumps({"query": query, "variables": variabili}).encode("utf-8")
    dati = richiesta_json(AL_API, {"Content-Type": "application/json"}, 25, corpo)
    if dati.get("errors"):
        raise ErroreRicerca(tr("{fonte} ha risposto: {errore}", fonte="AniList",
                                errore=dati['errors'][0].get('message') or tr('errore sconosciuto')))
    return dati.get("data") or {}


def al_cerca(_chiave, query):
    return [al_risultato(voce) for voce in (_al_json(AL_QUERY, q=query.strip()).get("Page") or {}).get("media") or []]


def al_cerca_autore(chiave, nome):
    persone = (_al_json(AL_AUTORI, q=nome).get("Page") or {}).get("staff") or []
    return _autori(chiave, nome, [(p["name"]["full"], "", p) for p in persone], al_opere)


def al_opere(_chiave, autore):
    opere = {}                                        # un'opera compare una volta per ogni ruolo
    for pagina in range(1, 21):                       # al massimo 500 opere
        trovate = (_al_json(AL_OPERE, id=autore["grezzo"]["id"], pagina=pagina).get("Staff") or {}).get("staffMedia") or {}
        opere.update((voce["id"], voce) for voce in trovate.get("nodes") or [])
        if not (trovate.get("pageInfo") or {}).get("hasNextPage"):
            break
    return [al_risultato(voce) for voce in opere.values()]


# ---------------------------------------------------------------- ComicsBox
CB_SITO = "https://www.comicsbox.it/"
CB_INTESTAZIONI = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/119.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
}


cb_blocco = threading.Lock()
cb_pagine = {}
cb_memoria = {}  # tutti i risultati trovati finché il programma è aperto, per riusarli sui file dopo
cb_pagine_serie = {}  # link di una serie: {"fatte", "totale"} pagine di albi lette, lo mostra la finestra di ricerca;
#                       "interrotta" se ComicsBox ha rifiutato le altre


CB_CACHE = os.path.join(os.path.dirname(os.path.abspath(LOG_PATH)), "comicsbox.sqlite")
CB_SCADENZA = 24 * 3600   # ricerche, prima e ultima pagina di una serie: possono avere numeri nuovi
CB_PER_PAGINA = 50        # albi in una pagina di una serie; quelle piene non cambiano più


def cb_stabile(url, pagina):
    """Una scheda di un albo, o una pagina piena di una serie dopo la prima: non cambiano più, non scadono.
    Gli albi sono in ordine crescente, i numeri nuovi finiscono nell'ultima pagina (incompleta)."""
    if "/albo/" in url or "albo.php" in url:
        return True
    codice = re.search(r"serie\.php\?serie=([^&]+)&(?:amp;)?limite=", url)
    return bool(codice) and len(set(re.findall(rf"/albo/{re.escape(codice.group(1))}_\w+", pagina))) >= CB_PER_PAGINA


def _cb_cache(url, pagina=None, scaduta=False):
    """Legge (o salva) una pagina dalla cache su disco (`scaduta`: anche se è vecchia); se il file non si apre si va avanti senza."""
    try:
        with sqlite3.connect(CB_CACHE) as db:
            db.execute("CREATE TABLE IF NOT EXISTS pagine (url TEXT PRIMARY KEY, quando REAL, html BLOB)")
            if pagina is not None:
                db.execute("REPLACE INTO pagine VALUES (?, ?, ?)", (url, time.time(), zlib.compress(pagina.encode())))
                return pagina
            riga = db.execute("SELECT html, quando FROM pagine WHERE url = ?", (url,)).fetchone()
            if not riga:
                return None
            salvata = zlib.decompress(riga[0]).decode()
            return salvata if scaduta or riga[1] > time.time() - CB_SCADENZA or cb_stabile(url, salvata) else None
    except (sqlite3.Error, zlib.error) as e:
        log.warning(f"Ricerca online: cache non disponibile ({e})")
        return None


CB_PAUSA = 4              # secondi fra due richieste al sito: troppo ravvicinate rispondono 429
_cb_ultima = [0.0]


def _cb_richiesta(url):
    attesa = _cb_ultima[0] + CB_PAUSA - time.monotonic()
    if attesa > 0:
        time.sleep(attesa)
    try:
        return richiesta_bytes(url, CB_INTESTAZIONI).decode("utf-8", "ignore")
    finally:
        _cb_ultima[0] = time.monotonic()


CB_ATTESE_INSISTI = (30, 45)  # «Insisti»: dopo ogni rifiuto si aspetta 30 s, poi 45, poi 30…
cb_insisti = threading.Event()  # acceso dalla finestra di ricerca (casella «Insisti fino alla fine della serie»)
cb_ferma = threading.Event()    # chiudere la finestra (o i pulsanti per fermare) interrompe attese e download
cb_attesa = {}                  # {"fino": monotonic, "url"}: la finestra mostra «riprovo fra 30 s»


def cb_scarica(url, insisti=None, attese=(15, 30)):
    # ComicsBox risponde 429 già dopo poche ricerche ravvicinate: una richiesta alla volta,
    # mai due volte la stessa pagina (anche fra un avvio e l'altro) e attesa prima di arrendersi.
    # Con `insisti` (o la casella) non ci si arrende: 30 s, 45 s, 30 s… finché risponde o si ferma
    with cb_blocco:
        if url not in cb_pagine and (salvata := _cb_cache(url)) is not None:
            cb_pagine[url] = salvata
        if url not in cb_pagine:
            attese_insisti, attese = itertools.cycle(CB_ATTESE_INSISTI), iter(attese)
            while True:
                if cb_ferma.is_set():
                    raise ErroreRicerca(tr("Download fermato."), 429)
                try:
                    cb_pagine[url] = _cb_richiesta(url)
                    break
                except ErroreRicerca as e:
                    if e.codice != 429:
                        raise
                    # a ogni rifiuto: la casella si può accendere mentre si aspetta
                    ancora = cb_insisti.is_set() if insisti is None else insisti
                    attesa = next(attese_insisti if ancora else attese, None)
                    if attesa is None:
                        raise ErroreRicerca(tr("ComicsBox limita le richieste troppo ravvicinate. Riprova tra un minuto."), 429)
                    log.info(f"ComicsBox ha rifiutato, riprovo fra {attesa} s: {url}")
                    cb_attesa.update(fino=time.monotonic() + attesa, url=url)
                    try:
                        fermato = cb_ferma.wait(attesa)
                    finally:
                        cb_attesa.clear()
                    if fermato:                       # anche se la finestra del prossimo fumetto l'ha già rispento
                        raise ErroreRicerca(tr("Download fermato."), 429)
            _cb_cache(url, cb_pagine[url])
        return cb_pagine[url]


cb_schede = {}  # «Scarica le schede di tutti gli albi»: {"fatte", "totale"} per la finestra


def cb_scarica_schede(urls):
    """Le schede di tutti gli albi, una alla volta e insistendo; quelle già salvate non costano niente.
    Si ferma con cb_ferma; restituisce quante sono state lette."""
    cb_schede.update(fatte=0, totale=len(urls))
    for n, url in enumerate(urls):
        if cb_ferma.is_set():
            break
        try:
            cb_scarica(url, insisti=True)
        except ErroreRicerca as e:
            if cb_ferma.is_set():
                break
            log.warning(f"ComicsBox: scheda non letta {url}: {e}")   # es. 404: si va avanti
        cb_schede["fatte"] = n + 1
    return cb_schede["fatte"]


def cb_analizza_etichetta(testo):
    """Es. "DYLAN DOG # 100 - La storia di Dylan Dog (Sergio Bonelli Editore)"."""
    campi = {}
    m = re.search(r"\s*\(([^()]*)\)$", testo)
    if m:
        campi["Publisher"] = m.group(1).strip()
        testo = testo[:m.start()]
    m = re.match(r"(.*?)\s*#\s*(\S*)(?:\s*-\s*(.*))?$", testo)
    if m:
        campi["Series"] = m.group(1)
        campi["Number"] = m.group(2).rstrip("*")
        campi["Title"] = m.group(3) or ""
    else:
        campi["Series"] = testo
    return campi


def cb_analizza_pagina(pagina, query, solo=None):
    """I collegamenti a serie e albi di una pagina (`solo`: quelli che contengono questo pezzo di indirizzo).
    Di ogni indirizzo il testo più lungo: in una serie l'albo ha "2" e "Absolute Batman # 2".
    Nell'elenco di una serie titolo e data dell'albo sono nelle celle accanto: "# 380", "Cutting Edge, vol 2", "Oct 2015"."""
    titoli, date = {}, {}
    for a in BeautifulSoup(pagina, "html.parser").find_all("a", href=True):
        href = a["href"]
        if not any(k in href for k in ("/serie/", "/albo/", "serie.php", "albo.php")) or (solo and solo not in href):
            continue
        url = href if href.startswith("http") else CB_SITO + href.lstrip("/")
        titolo = a.get_text(strip=True)
        if "/albo/" in href and "#" in titolo and (riga := a.find_parent("tr")):
            celle = [c.get_text(" ", strip=True) for c in riga.find_all("td", recursive=False)]
            if len(celle) >= 4 and re.search(r"\b\d{4}$", celle[3]):
                titolo += f" - {celle[2]}" if celle[2] else ""
                date[url] = celle[3]
        if len(titolo) > len(titoli.get(url, "")):
            titoli[url] = titolo
    risultati = [_cb_risultato(url, titolo, date.get(url, "")) for url, titolo in titoli.items() if len(titolo) >= 2]
    return cb_ordina(risultati, query)


def _cb_risultato(url, titolo, data=""):
    campi = cb_analizza_etichetta(titolo)
    if data:
        campi["Year"] = data[-4:]
    return {"etichetta": f"{titolo} ({data})" if data else titolo, "copertina": None, "campi": campi,
            "note": [f"Scheda ComicsBox: {url}"], "grezzo": {"url": url, "data": data}}


def cb_opere_autore(pagina):
    """Gli albi della bibliografia di un autore, ognuno una volta: dopo ogni link ci sono editore e data,
    «, Bao Publishing (Ott 2020)». Nell'etichetta resta l'editore, per distinguere le ristampe."""
    opere, serie, voce = {}, "", ""                   # serie: quella di «DC Omnibus # 22, 36»; voce: «Ristampa:», …
    for nodo in BeautifulSoup(pagina, "html.parser").select("em, a[href*='/serie/'], a[href*='/albo/']"):
        titolo = nodo.get_text(" ", strip=True)
        if nodo.name == "em":
            # originale straniero uscito anche in Italia: si tiene solo l'edizione italiana
            voce = titolo if (li := nodo.find_parent("li")) and "Pubblicazione italiana" in li.get_text() else ""
            continue
        if "/serie/" in nodo["href"]:
            serie = titolo
            continue
        url = urllib.parse.urljoin(CB_SITO, nodo["href"])
        if voce.startswith("Prima pubblicazione"):
            continue
        dopo = ""
        for vicino in nodo.next_siblings:
            if vicino.name in ("a", "br"):
                break
            dopo += vicino.get_text()
        titolo = f"{serie} # {titolo}" if titolo.isdigit() else re.sub(r"^(.+) - \1$", r"\1", titolo)
        # «Rw Lion (Dic 2016/Dic 2019)»: le date sono degli albi in fila, questo è l'ultimo
        m = re.match(r"\s*,\s*(.*?)\s*\((?:[^()]*/)?((?:\w+ )?\d{4})\)", " ".join(dopo.split()))
        # in fondo ci sono le copertine, senza data: ACCA_001B è una variante di ACCA_001
        if not m and re.sub(r"(_\d+)[A-Z]$", r"\1", url) in opere:
            continue
        if titolo and (url not in opere or m and not opere[url]["grezzo"]["data"]):
            opere[url] = _cb_risultato(url, f"{titolo} ({m[1]})" if m and m[1] else titolo, m[2] if m else "")
    return list(opere.values())


# ---- ricerca nelle pagine già salvate sul disco, senza andare sul sito
CB_MASSIMO_DISCO = 50     # albi mostrati da una ricerca sul disco; gli altri si vedono scegliendo la serie
_cb_lette = {}            # indirizzo → (quando, codice della serie, risultati, ultima pagina): si rileggono solo le nuove
_CB_GENERICHE = {"vol", "volume", "parte", "pt", "n", "nr"}


def cb_salvata(url):
    """La pagina già letta, di qualunque età, o None: per i dettagli va bene anche quella di ieri."""
    return cb_pagine.get(url) or _cb_cache(url, scaduta=True)


def _cb_leggi_salvata(url, pagina):
    if "/autore/" in url:
        return "", cb_opere_autore(pagina), 0
    m = re.search(r"<title>(.*?)</title>", pagina, re.S | re.I)
    titolo = " ".join(html.unescape(m.group(1)).split(" :: ")[0].split()) if m else ""
    if "/albo/" in url:
        codice = url.rsplit("/", 1)[-1].rsplit("_", 1)[0]
        return codice, [_cb_risultato(url, titolo)] if "#" in titolo else [], 0
    codice = re.search(r"/serie/([^/?&]+)|serie=([^&]+)", url)
    codice = (codice.group(1) or codice.group(2)) if codice else ""
    ultima = max(map(int, re.findall(rf"serie\.php\?serie={re.escape(codice)}&(?:amp;)?limite=(\d+)", pagina)), default=0)
    serie = [_cb_risultato(f"{CB_SITO}serie/{codice}", titolo)] if titolo else []
    return codice, serie + cb_analizza_pagina(pagina, "", solo=f"/albo/{codice}_"), ultima


def cb_archivio():
    """Tutto quello che c'è sul disco: {codice: {"serie": risultato o None, "albi": {url: risultato}, "completa"}}."""
    if BeautifulSoup is None:
        return {}
    try:
        with sqlite3.connect(CB_CACHE) as db:
            db.execute("CREATE TABLE IF NOT EXISTS pagine (url TEXT PRIMARY KEY, quando REAL, html BLOB)")
            salvate = dict(db.execute("SELECT url, quando FROM pagine WHERE url LIKE '%/albo/%' OR url LIKE '%/serie/%' "
                                      "OR url LIKE '%/serie.php?%' OR url LIKE '%/autore/%'"))
            for url in [u for u, quando in salvate.items() if _cb_lette.get(u, (None,))[0] != quando]:
                (blob,) = db.execute("SELECT html FROM pagine WHERE url = ?", (url,)).fetchone()
                _cb_lette[url] = (salvate[url], *_cb_leggi_salvata(url, zlib.decompress(blob).decode()))
    except (sqlite3.Error, zlib.error) as e:
        log.warning(f"Ricerca online: cache non disponibile ({e})")
        return {}
    archivio, ultime = {}, {}
    # prima gli elenchi delle serie e degli autori (hanno anche la data), poi le schede degli albi
    for url in sorted(salvate, key=lambda u: ("/albo/" in u, "/autore/" in u)):
        _quando, codice, risultati, ultima = _cb_lette[url]
        if "/autore/" in url:                         # albi di tante serie diverse
            for r in risultati:
                codice = r["grezzo"]["url"].rsplit("/", 1)[-1].rsplit("_", 1)[0]
                archivio.setdefault(codice, {"serie": None, "albi": {}, "completa": False})["albi"] \
                    .setdefault(r["grezzo"]["url"], r)
            continue
        voce = archivio.setdefault(codice, {"serie": None, "albi": {}, "completa": False})
        ultime[codice] = max(ultima, ultime.get(codice, 0))
        for r in risultati:
            if "/serie/" in r["grezzo"]["url"]:
                voce["serie"] = voce["serie"] or r
            else:
                voce["albi"].setdefault(r["grezzo"]["url"], r)
    for codice, voce in archivio.items():
        voce["completa"] = f"{CB_SITO}serie/{codice}" in salvate and all(
            f"{CB_SITO}serie.php?serie={codice}&limite={n}" in salvate
            for n in range(CB_PER_PAGINA, ultime.get(codice, 0) + 1, CB_PER_PAGINA))
    return archivio


def _cb_copia(r):
    return {**r, "campi": dict(r["campi"]), "note": list(r["note"])}   # la finestra ci scrive dentro i dettagli


def cb_albi_salvati(url):
    """Gli albi di una serie che sono già sul disco, in ordine di numero, e se ci sono tutti."""
    voce = cb_archivio().get(url.rstrip("/").rsplit("/", 1)[-1])
    if not voce:
        return [], False
    albi = sorted(voce["albi"].values(), key=lambda r: get_natural_sort_key(r["campi"].get("Number", "")))
    return [_cb_copia(r) for r in albi], voce["completa"]


def _cb_corrisponde(albo, testo, numero):
    """Se l'albo è proprio quello del `testo`: almeno metà del titolo in comune, o il numero subito dopo la serie.
    In «100% Panini Comics Cutting Edge Volume 2» il 2 è del titolo: non vuol dire «100% Panini Comics # 2»."""
    serie = parole(albo["campi"].get("Series", ""))
    titolo = {p for p in parole_utili(albo["campi"].get("Title", "")) - set(serie) - _CB_GENERICHE if not p.isdigit()}
    if titolo and 2 * len(titolo & parole_utili(testo)) >= len(titolo):
        return True
    if not titolo and not albo["campi"].get("Number"):   # volume unico: tutto il nome
        return bool(parole_utili(" ".join(serie))) and parole_utili(" ".join(serie)) <= parole_utili(testo)
    numero = numero.lower()
    if not numero or albo["campi"].get("Number", "").lower() != numero:
        return False
    resto = parole(re.sub(r"[(\[].*?[)\]]", " ", testo))
    for p in serie:
        if p in resto:
            resto.remove(p)
    if numero in resto:
        resto = resto[:resto.index(numero)]
    elif numero in serie:                             # «100% Panini Comics»: il 100 è del nome
        return False
    return all(p.isdigit() or p in _VUOTE or p in _CB_GENERICHE for p in resto)


def titolo_nel_nome(r, nome):
    """Se il nome del file dice proprio quell'albo anche col numero di una collana diversa: «100% Panini Comics -
    Red Sonja 7 Rinascita» è «100% Panini Comics # 34 - Red Sonja, vol 7: Rinascita». Ci devono essere tutta la
    serie e tutto il titolo (almeno due parole), volume compreso; se il titolo non ha numeri, quello dell'albo.
    L'anno, se c'è, non deve smentirlo."""
    campi, nome = r["campi"], re.sub(r"\b0+(\d)", r"\1", nome.replace("_", " "))
    nel_nome, numero = parole_utili(nome), numero_dal_nome(nome)
    serie = parole_utili(campi.get("Series", ""))
    titolo = parole_utili(campi.get("Title", "")) - _CB_GENERICHE
    # un anno che è nel titolo («Deadly Class 7: 1988») non è quello di uscita
    anni, anno = set(re.findall(r"\b(?:19|20)\d\d\b", nome)) - titolo, campi.get("Year", "")
    # «Cap 2 vol 2» ha due volte il 2: «Cap 3 vol 2» è un altro albo; e il 100 di «100% Panini» non è quello del titolo
    numeri = lambda testo: Counter(p for p in parole(testo) if p.isdigit())
    return bool(serie) and serie | titolo <= nel_nome and numeri(f"{campi['Series']} {campi.get('Title', '')}") <= numeri(nome) and sum(not p.isdigit() for p in titolo - serie) >= 2 \
        and (not numero or any(p.isdigit() for p in titolo) or campi.get("Number") in nel_nome - serie) \
        and (not anni or not anno.isdigit() or any(abs(int(a) - int(anno)) <= 1 for a in anni))


def cb_piu_simile(albi, testo, numero=""):
    """Fra gli albi quello del `testo` (nome del file o ricerca), o None se non c'è: meglio niente che uno sbagliato."""
    return next(iter(ordina_per_parole([a for a in albi if _cb_corrisponde(a, testo, numero)], testo, numero)), None)


def cb_cerca_disco(query):
    """Le serie e gli albi già salvati che corrispondono, anche in parte; [] se non ce n'è (o se è un link).
    Corrisponde la serie col nome tutto nella ricerca, e l'albo che ha tutte le parole cercate, o il cui titolo
    (almeno due parole) è tutto nella ricerca."""
    cercate = parole_utili(query)
    if not cercate or "comicsbox.it/" in query:
        return []
    numero = numero_dal_nome(query)
    serie, albi = [], []
    for voce in cb_archivio().values():
        sua = voce["serie"]
        # «L'Uomo Ragno/Spider-Man»: basta uno dei due nomi
        nome = sua["campi"]["Series"] if sua else next((a["campi"]["Series"] for a in voce["albi"].values()), "")
        nella_ricerca = any(p and p <= cercate for p in map(parole_utili, [nome, *nome.split("/")]))
        if sua and (nella_ricerca or cercate <= parole_utili(nome)):
            serie.append(sua)
            albi += voce["albi"].values()
            continue
        for a in voce["albi"].values():
            # volume unico («Kobane Calling»): il titolo è il nome della serie
            unico = a["campi"]["Series"] if not a["campi"].get("Number") else ""
            titolo = parole_utili(a["campi"].get("Title") or unico) - _CB_GENERICHE
            parole_titolo = {p for p in titolo if not p.isdigit()}
            if (cercate <= parole_utili(a["etichetta"]) or len(parole_titolo) >= 2 and titolo <= cercate
                    # albo salvato da solo, senza l'elenco della serie: vale solo se è proprio quel numero
                    or nella_ricerca and numero and a["campi"].get("Number") == numero):
                albi.append(a)
    trovati = serie + ordina_per_parole(albi, query, numero)[:CB_MASSIMO_DISCO]
    return [_cb_copia(r) for r in ordina_per_parole(trovati, query, numero)]


def cb_ordina(risultati, query):
    testo, numero = separa_numero(query)

    def ordine(r):
        fuori_numero = 0 if numero and r["campi"].get("Number") == pulisci_numero(numero) else 1
        return (punti_pertinenza(r["campi"]["Series"].lower(), testo), fuori_numero)
    return sorted(risultati, key=ordine)


def cb_da_link(url):
    """Link di una scheda copiato dal browser: solo quella scheda, la serie con i suoi albi o le opere di un autore
    (i dati completi li legge cb_dettagli)."""
    url = CB_SITO + re.sub(r"^(https?://)?(www\.)?comicsbox\.it/", "", url).split("#")[0]
    cb_pagine_serie.clear()
    if "/autore/" in url:
        return cb_opere_autore(cb_scarica(url))
    titolo = BeautifulSoup(cb_scarica(url), "html.parser").title
    etichetta = titolo.get_text(strip=True).split(" :: ")[0] if titolo else url
    risultati = [{"etichetta": etichetta, "copertina": None, "campi": cb_analizza_etichetta(etichetta),
                  "note": [f"Scheda ComicsBox: {url}"], "grezzo": {"url": url}}]
    # link di una serie: anche tutti i suoi albi; la finestra mette in cima quello col numero del file
    return cb_con_albi(risultati, "", tutte_le_pagine=True) if "/serie/" in url else risultati


def cb_cerca_autore(_chiave, nome):
    """La ricerca «Autore» del sito: gli autori con quel nome; se è uno solo, subito le sue opere."""
    if BeautifulSoup is None:
        raise ErroreRicerca(tr("Libreria 'beautifulsoup4' non installata. Esegui: pip install beautifulsoup4"))
    if "comicsbox.it/" in nome:                       # incollato il link invece del nome
        return cb_da_link(nome)
    uguale = " ".join(nome.lower().split())
    pagina = cb_scarica(f"{CB_SITO}search.php?stringa={urllib.parse.quote(uguale)}&criterio=autore")
    # uno solo: il sito rimanda alla sua pagina, window.location.href="\/autore\/rech_zerocalcare_michele"
    unico = re.search(r'location\.href\s*=\s*"([^"]*autore[^"]+)"', pagina)
    if unico:
        return cb_opere(_chiave, {"grezzo": {"url": urllib.parse.urljoin(CB_SITO, unico[1].replace("\\/", "/"))}})
    autori = {urllib.parse.urljoin(CB_SITO, a["href"]): a.get_text(" ", strip=True)
              for a in BeautifulSoup(pagina, "html.parser").select("a[href*='/autore/']")}
    cercate = set(parole(nome))                       # «johns» trova anche i Johnson: prima i Johns
    return sorted(({"etichetta": n, "copertina": None, "campi": {}, "grezzo": {"url": u}, "autore": True}
                   for u, n in autori.items() if n), key=lambda r: not cercate <= set(parole(r["etichetta"])))


def cb_opere(_chiave, autore):
    return cb_da_link(autore["grezzo"]["url"])


def cb_cerca(_chiave, query):
    if BeautifulSoup is None:
        raise ErroreRicerca(tr("Libreria 'beautifulsoup4' non installata. Esegui: pip install beautifulsoup4"))
    if re.match(r"(https?://)?(www\.)?comicsbox\.it/\S", query.strip()):
        return cb_da_link(query.strip())
    # il sito cerca solo nome della serie e numero: "Absolute Batman 1 Un nuovo inizio" non trova niente,
    # "Absolute Batman 1" sì. Senza risultati si riprova tagliando dopo il numero, poi con la sola serie
    numero = re.match(r"^(.*?\d+)\b", query)
    prove = [query] + ([numero.group(1)] if numero else []) + [re.sub(r"\s*#?\d+.*$", "", query)]
    for testo in dict.fromkeys(t.strip() for t in prove if t.strip()):   # senza doppioni, in ordine
        # «Flash 04», «flash 4» e «FLASH  4» sono la stessa richiesta: una sola pagina in cache
        uguale = " ".join(re.sub(r"\b0+(\d)", r"\1", testo).lower().split())
        risultati = cb_analizza_pagina(
            cb_scarica(f"{CB_SITO}search.php?stringa={urllib.parse.quote(uguale)}&criterio=ita"), testo)
        if risultati:   # in ordine col numero cercato, anche se l'ha trovata la ricerca della sola serie
            return cb_con_albi(risultati, numero.group(1) if numero else query, query)
    return []


def cb_albo_diretto(serie, nome):
    """Il numero si apre direttamente: /serie/UR_SM -> /albo/UR_SM_831. Si prova nelle 3 serie
    con più parole del nome del file ("Amazing Spider Man" sceglie L'Uomo Ragno/Spider-Man)."""
    fino_al_numero = re.match(r"^(.*?\d+)\b", nome)
    numero = fino_al_numero and separa_numero(fino_al_numero.group(1))[1]
    if not numero:   # "31A", "1/2": indirizzo non prevedibile
        return None
    cercate = set(parole(nome))
    serie = sorted(serie, key=lambda r: -len(cercate & set(parole(r["etichetta"]))))
    for s in serie[:3]:
        url = s["grezzo"]["url"].replace("/serie/", "/albo/").rstrip("/") + "_" + numero.zfill(3)
        try:
            titolo = BeautifulSoup(cb_scarica(url), "html.parser").title
        except ErroreRicerca as e:
            if e.codice == 404:   # questa serie non ha quel numero
                continue
            log.warning(f"ComicsBox: {url} non letto: {e}")
            break
        if titolo:
            etichetta = titolo.get_text(strip=True).split(" :: ")[0]
            campi = cb_analizza_etichetta(etichetta)
            campi.setdefault("Publisher", s["campi"].get("Publisher", ""))
            return {"etichetta": etichetta, "copertina": None, "campi": campi,
                    "note": [f"Scheda ComicsBox: {url}"], "grezzo": {"url": url}}
    return None


def cb_con_albi(risultati, query, nome="", tutte_le_pagine=False):
    """Il sito trova soprattutto le serie: delle prime due si aggiungono gli albi della prima pagina
    (Absolute Batman #1, #2…): solo due pagine in più, per non far scattare il limite di richieste di ComicsBox.
    `tutte_le_pagine` (link di una serie incollato): anche le pagine dopo, 50 albi l'una."""
    serie_trovate = [r for r in risultati if "/serie/" in r["grezzo"]["url"]]
    diretto = cb_albo_diretto(serie_trovate, nome) if serie_trovate else None
    visti = {r["grezzo"]["url"] for r in risultati + ([diretto] if diretto else [])}
    for serie in serie_trovate[:2]:
        codice = serie["grezzo"]["url"].rstrip("/").rsplit("/", 1)[-1]
        indirizzi = [serie["grezzo"]["url"]]
        for fatte, indirizzo in enumerate(indirizzi):   # si allunga leggendo la prima pagina
            try:
                pagina = cb_scarica(indirizzo)
            except ErroreRicerca as e:                # troppe richieste: intanto i risultati già trovati
                log.warning(f"ComicsBox: albi di '{serie['etichetta']}' non letti: {e}")
                if tutte_le_pagine:                   # la finestra avvisa che la serie è incompleta
                    cb_pagine_serie.update(fatte=fatte, totale=max(len(indirizzi), fatte + 1), interrotta=True)
                break
            if tutte_le_pagine and indirizzo is indirizzi[0]:
                # la prima pagina ha i link alle altre, fino a «Last»: serie.php?serie=CODICE&limite=750
                ultima = max(map(int, re.findall(rf"serie\.php\?serie={re.escape(codice)}&(?:amp;)?limite=(\d+)",
                                                 pagina)), default=0)
                indirizzi += [f"{CB_SITO}serie.php?serie={codice}&limite={n}" for n in range(50, ultima + 1, 50)]
            if tutte_le_pagine:
                cb_pagine_serie.update(fatte=fatte + 1, totale=len(indirizzi), codice=codice)
            for albo in cb_analizza_pagina(pagina, query, solo=f"/albo/{codice}_"):
                if albo["grezzo"]["url"] not in visti:
                    visti.add(albo["grezzo"]["url"])
                    albo["campi"].setdefault("Publisher", serie["campi"].get("Publisher", ""))
                    risultati.append(albo)
        else:
            continue
        break                                         # pagina non letta: niente altre richieste
    if not diretto:
        return cb_ordina(risultati, query)
    return [diretto] + cb_ordina([r for r in risultati if r["grezzo"]["url"] != diretto["grezzo"]["url"]], query)


def cb_testo(zuppa, selettore):
    elemento = zuppa.select_one(selettore)
    return elemento.get_text(" ", strip=True) if elemento else ""


def cb_copertina(zuppa, selettore):
    elemento = zuppa.select_one(selettore)
    return CB_SITO + elemento["src"].lstrip("/") if elemento and elemento.get("src") else None


_CB_PARTE = r"\b(?:pt|parte|part|vol|volume|nr|n|no|libro|book|cap|capitolo)\b\.?\s*"
# in fondo al nome: «vol 1», «, libro 2», «(Vol.1) 300», «II n 11», « 12», «1 di 5». Un anno («Blade Runner 2019») resta
_CB_NUMERO = re.compile(r"[\s,.\-–(#]*(?:" + _CB_PARTE + r"(?:\d+|[ivx]+\b)|(?<=[\s#])(?!(?:19|20)\d\d\b)\d+[ab]?)"
                        r"(?:\s*(?:di|of|/|-)\s*\d+)?[\s)]*$", re.IGNORECASE)


def _parole(testo):
    return set(re.findall(r"\w+", testo.lower()))


def cb_saga(titolo, serie=""):
    """La saga di un albo di una serie antologica, da proporre in StoryArc: «Crisis on Infinite Earths, pt 3»
    → «Crisis on Infinite Earths», «Daredevil, vol 2: Cuori nelle tenebre» → «Daredevil», senza volume né
    numero. "" se il titolo non ha segni di saga (pt/parte/vol./n. con un numero, o «:»): un titolo
    qualunque non è una saga. "" anche se è solo il nome della `serie` ripetuto («Conan il Barbaro 4: …»
    in «Conan il Barbaro») o la sua numerazione («Anno IV nr. 5»)."""
    m = (re.match(r"(.+?)\s*:\s+\S", titolo)
         or re.match(r"(.+?)[\s,.\-–(]*" + _CB_PARTE + r"\d+\b", titolo, re.IGNORECASE))
    saga = m.group(1) if m else ""
    while (corta := _CB_NUMERO.sub("", saga)) != saga:   # anche due: «Zero One 01 vol.3»
        saga = corta
    saga = saga.strip(" ,.-–")
    parole = _parole(saga)
    if parole <= _parole(serie) or any(p and p <= parole for p in map(_parole, serie.split("/"))) \
            or re.match(r"(?:anno|serie)\s+[ivx\d]+\b", saga, re.IGNORECASE):
        return ""
    return saga


def cb_campi_albo(zuppa):
    scrittori, disegnatori = [], []
    for a in zuppa.select(".alboita_dettagli a[href^='/autore/']"):
        ruolo = str(a.next_sibling or "").lower()
        nome = a.get_text(strip=True)
        if re.search(r"script|stor|test|sogg|sceneg|writer", ruolo):
            scrittori.append(nome)
        if re.search(r"\bart|pencil|disegn", ruolo):
            disegnatori.append(nome)
    anno = re.search(r"\d{4}", cb_testo(zuppa, "#data_issue"))
    titolo = cb_testo(zuppa, "#subtitolo_issue").lstrip("| ") or cb_testo(zuppa, ".titolo_storia")
    serie = cb_testo(zuppa, "#intestazione h1").split("#")[0].strip()
    return {
            "Series": serie,
            "Title": titolo,
            "StoryArc": cb_saga(titolo, serie),
            "Year": anno.group() if anno else "",
            "Publisher": cb_testo(zuppa, "#editore_issue"),
            "Writer": ", ".join(unici(scrittori)),
            "Penciller": ", ".join(unici(disegnatori)),
            "Summary": "\n\n".join(s.get_text(" ", strip=True) for s in zuppa.select(".sinossi")),
    }


def _cb_quanti(zuppa):
    """Quanti numeri ha la serie, dalla sua pagina: «1 - 14»; niente se è «1-in corso»."""
    numeri = re.search(r"numeri rilasciati:\s*\d+\s*-\s*(\d+)", cb_testo(zuppa, "#info_dettagli1"))
    return numeri.group(1) if numeri else ""


# «formato» di ComicsBox → i nomi inglesi del campo Format (YACReader, ComicRack). «italiano» (Bonelli) non ne ha uno;
# il cofanetto resta fuori: con «Box Set» Kavita lo mette fra gli speciali e ne ignora il numero
_CB_FORMATI = {"brossurat": "Softcover", "cartonat": "Hardcover", "spillat": "Single Issue", "tascabil": "Digest"}


def _cb_formato(zuppa):
    """«cartonato, 17x26 cm» → «Hardcover»; vuoto se non si riconosce."""
    formato = re.search(r"formato:(.*?)(?:nazione:|tipologia:|$)", cb_testo(zuppa, "#info_dettagli1"), re.S)
    testo = formato.group(1).lower() if formato else ""
    return next((inglese for radice, inglese in _CB_FORMATI.items() if radice in testo), "")


def _cb_dati_serie(zuppa):
    """Quello che la pagina di una serie dice di tutti i suoi albi. Volume è l'anno d'inizio, come da ComicVine."""
    inizio = re.search(r"anno inizio serie:\s*(\d{4})", cb_testo(zuppa, "#info_dettagli1"))
    return {"Volume": inizio.group(1) if inizio else "", "Count": _cb_quanti(zuppa), "Format": _cb_formato(zuppa)}


def _cb_pagina_serie(albo, scarica):
    """La pagina della serie di un albo: una richiesta sola per serie, poi resta sul disco. È facoltativa: se il sito
    rifiuta non si aspetta, e si resta senza."""
    url = f"{CB_SITO}serie/{albo.rstrip('/').rsplit('/', 1)[-1].rsplit('_', 1)[0]}"
    salvata = cb_salvata(url)
    if salvata or not scarica or "/albo/" not in albo:
        return salvata or ""
    try:
        return cb_scarica(url, insisti=False, attese=())
    except ErroreRicerca as e:
        log.warning(f"ComicsBox: pagina della serie non letta {url}: {e}")
        return ""


def cb_dettagli(_chiave, risultato, scarica=True):
    """Apre la scheda scelta solo quando la selezioni, per non consumare il limite di richieste."""
    url = risultato["grezzo"]["url"]
    zuppa = BeautifulSoup(cb_salvata(url) or cb_scarica(url), "html.parser")
    risultato["note"].clear()  # il link ora è nel Summary: in anteprima si vedrebbe due volte
    if "/albo/" in url or "albo.php" in url:
        risultato["copertina"] = cb_copertina(zuppa, "#container_cover_cb img")
        campi = cb_campi_albo(zuppa)
        campi.update(_cb_dati_serie(BeautifulSoup(_cb_pagina_serie(url, scarica), "html.parser")))
        # Con il link davanti una trama tutta maiuscola non verrebbe più riconosciuta come tale
        trama = togli_maiuscole("Summary", campi["Summary"])
        campi["Summary"] = f"{url}\n\n{trama}" if trama else url
        return campi

    risultato["copertina"] = cb_copertina(zuppa, "#container_cover_serie img")
    dati = _cb_dati_serie(zuppa)
    if dati["Volume"]:
        risultato["note"].append(tr("Serie iniziata nel {anno}", anno=dati["Volume"]))
    titolo = zuppa.title.get_text(strip=True).split(" :: ")[0] if zuppa.title else ""
    return {"Series": titolo, **dati, "Summary": url}


# ---------------------------------------------------------------- Grand Comics Database
GCD_API = "https://www.comics.org/api/"
GCD_PAESI = {"it": "it", "en": "us", "pt_BR": "br", "es": "es", "fr": "fr", "de": "de"}   # lingua → edizioni cercate
GCD_SERIE_APERTE = 3      # serie di cui si legge l'elenco degli albi a ogni ricerca: le richieste all'ora sono poche


def _gcd_nomi(testo):
    """"Scott Snyder (credited); Nick Dragotta [as DRAGoTTA]" → ["Scott Snyder", "Nick Dragotta"], senza traduttori."""
    nomi = (re.sub(r"\s*[(\[].*?[)\]]", "", n).strip(" ?") for n in (testo or "").split(";")
            if not re.search(r"\([^)]*(bersetz|transl|trad)", n, re.I))
    return [n for n in nomi if n and n.lower() != "none"]


def _gcd_json(url, chiave="", in_cache=True):
    """Senza account le richieste sono 30 all'ora: serie ed elenchi degli albi restano salvati un giorno.
    `chiave` è "utente:password": il token del sito vale solo per la versione 2 dell'API, qui servono tutte e due."""
    salvata = _cb_cache(url) if in_cache else None
    if salvata:
        return json.loads(salvata)
    if chiave and ":" not in chiave:
        raise ErroreRicerca(tr("Per Grand Comics Database scrivi utente e password nelle Opzioni, o lascia vuoti i due campi."))
    try:
        dati = richiesta_json(url, _mt_intestazioni(chiave) if chiave else None)
    except ErroreRicerca as e:
        if chiave and e.codice == 401:
            raise ErroreRicerca(tr("Grand Comics Database non riconosce utente o password: controllali nelle Opzioni."),
                                codice=401)
        if e.codice != 429:
            raise
        secondi = re.search(r"(\d+) sec", str(e))
        consiglio = "" if chiave else "\n" + tr("Con un account gratuito (Opzioni → Ricerca online) il limite è molto più alto.")
        raise ErroreRicerca(tr("Grand Comics Database accetta poche richieste all'ora: riprova fra {n} minuti. "
                               "Le serie già cercate restano salvate per un giorno.",
                               n=int(secondi.group(1)) // 60 + 1 if secondi else 60) + consiglio, codice=429)
    if in_cache:
        _cb_cache(url, json.dumps(dati))
    return dati


def gcd_cerca(chiave, query):
    """API aperte (comics.org/api): le serie uscite nel paese della lingua scelta, o in tutti se lì non ce ne sono.
    Con un numero, delle serie più simili l'albo con quel numero (la prima copertina, non le varianti)."""
    testo, numero, anno = serie_e_numero(query)
    testo = testo.lower()

    def elenco_serie(testo, **filtri):
        try:                                          # «search»: prima le serie col nome uguale
            return _gcd_json(f"{GCD_API}v2/series/?" + urllib.parse.urlencode({"format": "json", "search": testo, **filtri}),
                             chiave).get("results") or []
        except ErroreRicerca as e:
            if (e.codice or 0) < 500:
                raise                                 # il sito avverte che «search» a volte non va: «name» è più grezzo
            return _gcd_json(f"{GCD_API}v2/series/?" + urllib.parse.urlencode({"format": "json", "name": testo, **filtri}),
                             chiave).get("results") or []

    paese = {"country": GCD_PAESI[attiva()]}
    trovate = elenco_serie(testo, **paese) or elenco_serie(testo)
    cercate = parole_utili(testo)
    if not trovate and len(cercate) > 1:
        # il sito cerca il testo alla lettera, e nei nomi dei file mancano i due punti («Constantine: The Hellblazer»):
        # si cerca la parola più lunga e si tengono le serie che hanno tutte le altre
        parola = max((p for p in parole(testo) if p in cercate), key=len)
        for filtri in (paese, {}):
            trovate += [s for s in elenco_serie(parola, page_size=200, **filtri)
                        if cercate <= parole_utili(s["name"]) and s not in trovate]
            if any(parole_utili(s["name"]) <= cercate for s in trovate):
                break                                 # c'è proprio quella
    if numero and trovate and not testo.startswith("the ") and not any(
            parole_utili(s["name"]) == cercate and (s.get("issue_count") or 0) >= int(numero) for s in trovate):
        # nessuna arriva a quel numero: forse nel nome del file manca il «The» («The Amazing Spider-Man»)
        trovate += [s for s in elenco_serie(f"the {testo.split()[0]}", page_size=200, **paese)
                    if cercate <= parole_utili(s["name"]) and s not in trovate]
    if not trovate and senza_titolo(query):
        return gcd_cerca(chiave, senza_titolo(query))
    serie = []
    for s in trovate:
        editore = (s.get("publisher") or {}).get("name") or ""
        luogo = ", ".join(x for x in (editore, str(s.get("year_began") or "?"), (s.get("country") or "").upper()) if x)
        serie.append({"etichetta": f"{s['name']} ({luogo})", "copertina": None, "note": [],
                      "campi": {"Series": s["name"], "Year": str(s.get("year_began") or ""), "Publisher": editore},
                      "grezzo": {"id": s["id"], "luogo": luogo, "albi": s.get("issue_count") or 0,
                                 "finita": bool(s.get("year_ended"))}})

    def adatta(r):
        """Fra serie con lo stesso nome: con l'anno, l'ultima cominciata prima; se no quelle abbastanza lunghe da
        avere il numero, e poi le più recenti (Action Comics del 2016 comincia dal 957)."""
        inizio, corta = int(r["campi"]["Year"] or 0), bool(numero) and r["grezzo"]["albi"] < int(numero)
        if anno:                                      # il n. 1 è di una serie cominciata allora, o in copertina l'anno dopo
            primo = numero == "1"
            return inizio > int(anno) + primo, primo and inizio != int(anno), -inizio
        return corta, -inizio if corta else 0
    serie = ordina_per_parole(sorted(serie, key=adatta), query)
    if not numero:
        return serie
    albi = []
    for r in serie[:GCD_SERIE_APERTE]:
        elenco = _gcd_json(f"{GCD_API}series/{r['grezzo']['id']}/?format=json", chiave)
        # solo per le serie finite, e senza le ristampe («1 [2nd Printing]»), che `issue_count` conta
        numeri = {d.split(" ")[0] for d in elenco.get("issue_descriptors") or [] if d[:1].isdigit()}
        quanti = str(len(numeri)) if numeri and r["grezzo"]["finita"] else ""
        for descrittore, url in zip(elenco.get("issue_descriptors") or [], elenco.get("active_issues") or []):
            n = descrittore.split(" ")[0]
            if pulisci_numero(n) == numero:
                nome = r["campi"]["Series"]
                albi.append({"etichetta": f"{nome} #{descrittore} ({r['grezzo']['luogo']})", "copertina": None, "note": [],
                             "campi": {"Series": nome, "Number": n, "Publisher": r["campi"]["Publisher"],
                                       "Count": quanti, "Title": descrittore.partition(" - ")[2].split(" [")[0]},
                             "grezzo": {"url": url}})
                break
    return albi or serie


def gcd_dettagli(chiave, risultato):
    url = risultato["grezzo"].get("url")
    if not url:
        return {}
    albo = _gcd_json(url, chiave, in_cache=False)
    try:   # il link di questa scheda non si scarica (403): quello buono, a tempo, lo dà la versione 2
        risultato["copertina"] = _gcd_json(re.sub(r"/api/issue/", "/api/v2/issues/", url), chiave,
                                           in_cache=False).get("cover_url")
    except ErroreRicerca as e:
        log.warning(f"Grand Comics Database: copertina non trovata ({e})")
    storie = albo.get("story_set") or []
    # le storie a fumetti, non copertina, pubblicità e anteprime di altri albi
    racconti = [st for st in storie if st.get("type") == "comic story"] or storie
    data = (albo.get("key_date") or "").split("-")
    return {
            "Series": re.sub(r"\s*\(\d{4} series\)$", "", albo.get("series_name") or ""),
            "Number": (albo.get("number") or "").split(" (")[0],   # "5 (70)": fra parentesi la numerazione di prima
            "Title": albo.get("title") or next((st["title"] for st in racconti if st.get("title")), ""),
            "Year": data[0] if data and data[0] != "0000" else "",
            "Publisher": risultato["campi"].get("Publisher") or albo.get("indicia_publisher") or "",
            "Writer": ", ".join(unici(n for st in racconti for n in _gcd_nomi(st.get("script"))))[:500],
            "Penciller": ", ".join(unici(n for st in racconti for n in _gcd_nomi(st.get("pencils"))))[:500],
            "Characters": ", ".join(unici(n for st in racconti for n in _gcd_nomi(st.get("characters")))[:25]),
            "Summary": "\n\n".join(st["synopsis"] for st in racconti if st.get("synopsis")),
    }


# ---------------------------------------------------------------- Metron
METRON_API = "https://metron.cloud/api/"


def _mt_intestazioni(chiave):
    """"utente:password" (account gratuito su metron.cloud) oppure un token dell'API."""
    if ":" in chiave:
        import base64
        return {"Authorization": "Basic " + base64.b64encode(chiave.encode()).decode()}
    return {"Authorization": f"Bearer {chiave}"}


def mt_cerca(chiave, query):
    testo, numero, _anno = serie_e_numero(query)
    parametri = {"series_name": testo.lower(), **({"number": numero} if numero else {})}
    dati = richiesta_json(f"{METRON_API}issue/?{urllib.parse.urlencode(parametri)}", _mt_intestazioni(chiave))
    if not dati.get("results") and senza_titolo(query):
        return mt_cerca(chiave, senza_titolo(query))
    return ordina_per_parole(_mt_risultati(dati.get("results") or []), query)


def _mt_risultati(albi):
    risultati = []
    for albo in albi:
        serie = albo.get("series") or {}
        anno = (albo.get("cover_date") or "")[:4]
        risultati.append({
                "etichetta": albo.get("issue") or f"{serie.get('name', '')} #{albo.get('number', '')}",
                "copertina": albo.get("image") or None,
                "note": [],
                "campi": {"Series": serie.get("name") or "", "Number": str(albo.get("number") or ""),
                          "Volume": str(serie.get("volume") or ""), "Year": anno},
                "grezzo": {"id": albo.get("id")},
        })
    return risultati


def _mt_tutti(chiave, percorso, **parametri):
    """Tutte le pagine di un elenco (100 voci l'una, al massimo 20)."""
    voci = []
    for pagina in range(1, 21):
        dati = richiesta_json(f"{METRON_API}{percorso}/?{urllib.parse.urlencode({**parametri, 'page': pagina})}",
                              _mt_intestazioni(chiave))
        voci += dati.get("results") or []
        if not dati.get("next"):
            break
    return voci


def mt_cerca_autore(chiave, nome):
    return _autori(chiave, nome, [(p["name"], "", p) for p in _mt_tutti(chiave, "creator", name=nome)], mt_opere)


def mt_opere(chiave, autore):
    codice = autore["grezzo"]["id"]
    return [{"etichetta": s["series"], "copertina": None, "note": [],
             "campi": {"Series": re.sub(r"\s*\(\d{4}\)$", "", s["series"]), "Volume": str(s.get("volume") or "")},
             "grezzo": {"serie": s["id"], "autore": codice}} for s in _mt_tutti(chiave, "series", creator_id=codice)]


def mt_albi(chiave, serie):
    return _mt_risultati(_mt_tutti(chiave, "issue", creator_id=serie["grezzo"]["autore"], series_id=serie["grezzo"]["serie"]))


def mt_albo_autore(chiave, opera, query, numero):
    """Gli albi dell'autore di `opera` con la serie e il numero del file: Johns + «flash» + 165 → Flash (1987) #165."""
    serie = " ".join(p for p in parole(separa_numero(re.sub(r"\(.*?\)", " ", query))[0]) if p not in _VUOTE)
    return _mt_risultati(_mt_tutti(chiave, "issue", creator_id=opera["grezzo"]["autore"], series_name=serie, number=numero))


def mt_dettagli(chiave, risultato):
    albo = richiesta_json(f"{METRON_API}issue/{risultato['grezzo']['id']}/", _mt_intestazioni(chiave))
    risultato["copertina"] = albo.get("image") or risultato.get("copertina")
    risultato["alternative"] = unici([v.get("image") for v in albo.get("variants") or []])
    ruoli = {"Writer": [], "Penciller": []}
    for credito in albo.get("credits") or []:
        nomi_ruoli = " ".join((r.get("name") or "").lower() for r in credito.get("role") or [])
        if "writer" in nomi_ruoli or "script" in nomi_ruoli or "story" in nomi_ruoli:
            ruoli["Writer"].append(credito.get("creator") or "")
        if "pencil" in nomi_ruoli or "artist" in nomi_ruoli:
            ruoli["Penciller"].append(credito.get("creator") or "")
    quanti = ""                                       # sta nella serie: richiesta facoltativa, come per ComicVine
    if (albo.get("series") or {}).get("id"):
        try:
            serie = richiesta_json(f"{METRON_API}series/{albo['series']['id']}/", _mt_intestazioni(chiave))
            if serie.get("status") in ("Completed", "Cancelled"):   # in corso: cambierebbe a ogni albo nuovo
                quanti = str(serie.get("issue_count") or "")
        except ErroreRicerca:
            pass
    return {
            "Count": quanti,
            "Title": albo.get("title") or ", ".join(albo.get("name") or []),
            "Publisher": (albo.get("publisher") or {}).get("name") or "",
            "Summary": albo.get("desc") or "",
            "Writer": ", ".join(unici(ruoli["Writer"])),
            "Penciller": ", ".join(unici(ruoli["Penciller"])),
            "Characters": ", ".join(unici([c.get("name") for c in albo.get("characters") or []])[:25]),
            "Teams": ", ".join(unici([t.get("name") for t in albo.get("teams") or []])[:15]),
            "StoryArc": ", ".join(unici([a.get("name") for a in albo.get("arcs") or []])),
    }


# ---------------------------------------------------------------- MangaDex
MD_API = "https://api.mangadex.org/manga"
MD_COPERTINE = "https://uploads.mangadex.org/covers"
MD_LINGUE = {"it": ("it",), "en": ("en",), "pt_BR": ("pt-br", "pt"), "es": ("es", "es-la"), "fr": ("fr",), "de": ("de",)}


def md_trama(testo):
    """Senza i link in fondo ("---\\n**Links:** …") e senza i segni del Markdown."""
    testo = re.split(r"\n\s*(?:-{3,}|_{3,}|\*\*\s*links?)", testo or "", flags=re.I)[0]
    testo = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", testo)
    return pulisci_html(testo.replace("**", ""))


def md_risultato(voce, query):
    a, lingue = voce["attributes"], MD_LINGUE[attiva()]
    altri = [(codice, titolo) for t in a.get("altTitles") or [] for codice, titolo in t.items()]
    principale = next(iter((a.get("title") or {}).values()), "") or tr("Senza titolo")
    tradotti = [titolo for lingua in lingue for codice, titolo in altri if codice == lingua]
    # i titoli tradotti sono messi dagli utenti («One Piece» in tedesco: «Ein Stück»): vale quello più simile alla ricerca
    titoli = unici(tradotti + [principale] + [titolo for codice, titolo in altri if codice == "en"])
    cercate = parole_utili(query)
    titolo = max(titoli, key=lambda t: (len(cercate & parole_utili(t)), -len(parole_utili(t) - cercate))
                 if cercate & parole_utili(t) else (0, 0))
    trame = a.get("description") or {}
    trama = next((trame[c] for c in (*lingue, "en") if trame.get(c)), "")

    persone = {"author": [], "artist": []}
    copertina = None
    for r in voce.get("relationships") or []:
        dati = r.get("attributes") or {}
        if r["type"] in persone and dati.get("name"):
            persone[r["type"]].append(re.sub(r"\s*\(.*?\)", "", dati["name"]).strip())
        elif r["type"] == "cover_art" and dati.get("fileName"):
            copertina = f"{MD_COPERTINE}/{voce['id']}/{dati['fileName']}.512.jpg"
    anno, volumi = str(a.get("year") or ""), (a.get("lastVolume") or "").strip("0") and a["lastVolume"]
    dettagli = ", ".join(x for x in (anno, f"{volumi} vol." if volumi else "") if x)
    diverso = principale.lower() != titolo.lower()
    note = [tr("Titolo originale: {titolo}", titolo=principale)] if diverso else []
    generi = [next(iter(t["attributes"]["name"].values()), "") for t in a.get("tags") or []
              if t["attributes"].get("group") == "genre"]
    if generi:
        note.append(tr("Generi: ") + ", ".join(generi))
    return {
            "etichetta": titolo + (f" / {principale}" if diverso else "") + (f" ({dettagli})" if dettagli else ""),
            "copertina": copertina,
            "campi": {
                    "Series": titolo,
                    "Year": anno,
                    "Count": volumi if volumi.isdigit() else "",
                    "Writer": ", ".join(unici(persone["author"])),
                    "Penciller": ", ".join(unici(persone["artist"])),
                    "Summary": md_trama(trama),
            },
            "note": note,
    }


def md_cerca(_chiave, query):
    parametri = [("title", query.strip()), ("limit", 20), ("order[relevance]", "desc"),
                 *(("includes[]", x) for x in ("author", "artist", "cover_art"))]
    dati = richiesta_json(f"{MD_API}?{urllib.parse.urlencode(parametri)}")
    return [md_risultato(voce, query) for voce in dati.get("data") or []]


def md_cerca_autore(chiave, nome):
    dati = richiesta_json(f"{MD_API[:-len('manga')]}author?{urllib.parse.urlencode({'name': nome, 'limit': 50})}")
    return _autori(chiave, nome, [(p["attributes"]["name"], "", p) for p in dati.get("data") or []], md_opere)


def md_opere(_chiave, autore):
    voci = []
    for da in range(0, 500, 100):
        parametri = [("authorOrArtist", autore["grezzo"]["id"]), ("limit", 100), ("offset", da), ("order[followedCount]", "desc"),
                     *(("includes[]", x) for x in ("author", "artist", "cover_art"))]
        dati = richiesta_json(f"{MD_API}?{urllib.parse.urlencode(parametri)}")
        voci += dati.get("data") or []
        if da + 100 >= (dati.get("total") or 0):
            break
    return [md_risultato(voce, "") for voce in voci]


# ---------------------------------------------------------------- Manga Passion
MP_API = "https://api.manga-passion.de/"
MP_PER_PAGINA = 100       # il massimo che il sito dà in una volta
MP_EBOOK = 5              # il formato delle edizioni digitali
MP_FINITA = 2             # «status» di un'edizione conclusa; 1: in corso


def _mp_autori(edizione, ruolo):
    return ", ".join(unici(c["contributor"]["name"] for fonte in edizione.get("sources") or []
                           for c in fonte.get("contributors") or [] if c.get("role") == ruolo))


def _mp_volumi(edizione):
    volumi, pagina = [], 1
    while True:
        parametri = urllib.parse.urlencode({"itemsPerPage": MP_PER_PAGINA, "page": pagina, "order[number]": "asc"})
        nuovi = richiesta_json(f"{MP_API}editions/{edizione['id']}/volumes?{parametri}")
        volumi += nuovi
        if len(nuovi) < MP_PER_PAGINA or pagina >= 5:
            return volumi
        pagina += 1


def mp_cerca(_chiave, query):
    """Edizioni tedesche dei manga. Con un numero, i volumi con quel numero delle due edizioni più simili."""
    testo, numero = separa_numero(re.sub(r"\(.*?\)", " ", query).replace("#", " ").strip())
    numero = pulisci_numero(numero) if numero else ""
    parametri = urllib.parse.urlencode({"title": testo, "itemsPerPage": 30, "order[titleLength]": "asc"})
    serie = ordina_per_parole(_mp_serie(richiesta_json(f"{MP_API}editions?{parametri}")), testo)
    if not numero:
        return serie
    trovati = []
    for r in serie[:2]:
        trovati += [a for a in mp_albi("", r) if a["campi"]["Number"] == numero][:1]
    return trovati or serie


def _mp_serie(edizioni):
    serie = []
    for e in sorted(edizioni, key=lambda e: e.get("format") == MP_EBOOK):
        editore = ", ".join(p["name"] for p in e.get("publishers") or [])
        titolo, volumi = re.sub(r"\s*\(eBook\)$", "", e["title"].strip()), e.get("numVolumes") or 0
        if e.get("format") == MP_EBOOK and any(r["campi"]["Series"] == titolo for r in serie):
            continue                                  # c'è già l'edizione di carta: stessi volumi
        dettagli = ", ".join(x for x in (editore, f"{volumi} vol." if volumi else "") if x)
        serie.append({"etichetta": f"{titolo} ({dettagli})" if dettagli else titolo, "copertina": e.get("cover"), "note": [],
                      "campi": {"Series": titolo, "Publisher": editore, "LanguageISO": "de",
                                "Count": str(volumi) if volumi and e.get("status") == MP_FINITA else "",
                                "Writer": _mp_autori(e, 0), "Penciller": _mp_autori(e, 1)},
                      "grezzo": {"id": e["id"]}})
    return serie


def mp_albi(_chiave, r):
    """I volumi di un'edizione, senza i cofanetti ("1-12")."""
    albi = []
    for v in _mp_volumi(r["grezzo"]):
        if v.get("lastNumber"):
            continue
        numero = pulisci_numero(str(v["number"])) if v.get("number") is not None else ""
        anno, titolo = str(v.get("year") or ""), (v.get("title") or "").strip()
        albi.append({"etichetta": r["campi"]["Series"] + (f" #{numero}" if numero else "") + (f" - {titolo}" if titolo else "")
                     + f" ({', '.join(x for x in (r['campi']['Publisher'], anno) if x)})",
                     "copertina": v.get("cover") or r["copertina"], "note": [],
                     "campi": {**r["campi"], "Number": numero, "Title": titolo, "Year": anno},
                     "grezzo": {"volume": v["id"]}})
    return albi


def mp_cerca_autore(chiave, nome):
    persone = richiesta_json(f"{MP_API}contributors?{urllib.parse.urlencode({'name': nome, 'itemsPerPage': 50})}")
    return _autori(chiave, nome, [(p["name"], "", p) for p in persone], mp_opere)


def mp_opere(_chiave, autore):
    edizioni = []
    for pagina in range(1, 6):
        parametri = urllib.parse.urlencode({"sources.contributors.contributor.id": autore["grezzo"]["id"],
                                            "itemsPerPage": MP_PER_PAGINA, "page": pagina})
        nuove = richiesta_json(f"{MP_API}editions?{parametri}")
        edizioni += nuove
        if len(nuove) < MP_PER_PAGINA:
            break
    serie = _mp_serie(edizioni)
    for r in serie:
        r["grezzo"]["serie"] = r["grezzo"]["id"]      # scegliendola la finestra apre i suoi volumi
    return serie


def mp_dettagli(_chiave, risultato):
    volume = risultato["grezzo"].get("volume")
    if not volume:
        return {}
    return {"Summary": pulisci_html(richiesta_json(f"{MP_API}volumes/{volume}").get("description") or "")}


# ---------------------------------------------------------------- SBN, il catalogo delle biblioteche italiane: per ISBN
SBN_API = "https://opac.sbn.it/opacmobilegw/"
SBN_SCHEDE = 5            # schede aperte per un ISBN: più biblioteche possono averlo catalogato in modo diverso


def isbn_da_testo(testo):
    """Le 13 cifre se il testo è un ISBN giusto (con o senza trattini, anche a 10 cifre), se no ""."""
    cifre = re.sub(r"[\s\-–]", "", re.sub(r"(?i)^\s*isbn(?:-1[03])?\s*:?", "", testo)).upper()
    controllo = lambda c: str(-sum(int(n) * (3 if i % 2 else 1) for i, n in enumerate(c)) % 10)
    if re.fullmatch(r"97[89][0-9]{10}", cifre):
        return cifre if controllo(cifre[:12]) == cifre[12] else ""
    if re.fullmatch(r"[0-9]{9}[0-9X]", cifre) and \
            sum((10 - i) * (10 if n == "X" else int(n)) for i, n in enumerate(cifre)) % 11 == 0:
        return "978" + cifre[:9] + controllo("978" + cifre[:9])
    return ""


def isbn_sbagliato(testo):
    """Il testo voleva essere un ISBN, ma una cifra è sbagliata, manca o è di troppo."""
    cifre = re.sub(r"[\s\-–]", "", re.sub(r"(?i)^\s*isbn(?:-1[03])?\s*:?", "", testo))
    con_nome = re.match(r"(?i)\s*isbn", testo) and re.fullmatch(r"[0-9]+[Xx]?", cifre)
    return bool(con_nome or re.fullmatch(r"97[89][0-9]{9,11}|[0-9]{9}[0-9Xx]", cifre)) and not isbn_da_testo(testo)


def _sbn_campi(scheda, isbn):
    intero = " ".join(re.sub(r"[\x80-\x9f]", "", scheda.get("titolo") or "").split())   # segni degli articoli
    titolo, _, resto = re.sub(r"\s*/\s+", " / ", intero).partition(" / ")
    titolo = re.split(r"\.?\s+- ", titolo)[0].strip() if not resto else titolo.strip()
    numero = ""
    # «1: I guerrieri…», «[2] Dragon Ball…», «1»; ma «300» è un titolo
    if m := re.match(r"\[(\d+)\]\s*|(\d{1,3})\s*:\s*|(\d{1,2})$", titolo):
        numero, titolo = next(g for g in m.groups() if g), titolo[m.end():]
    serie, _, della_collana = (scheda.get("collezione") or "").partition(" ; ")   # «Le avventure di Asterix ; 30»
    if della_collana.strip().isdigit():
        numero = della_collana.strip()
    # nelle schede vecchie editore e anno stanno in fondo al titolo
    edito = next(filter(None, (re.search(r"[^:]\s:\s([^:,/]+),\s*[^\d,]{0,2}(\d{4})", t)
                               for t in (scheda.get("pubblicazione") or "", resto or intero))), None)
    scrittori, disegnatori = [], []
    for voce in scheda.get("nomi") or []:
        ruolo, nome = re.match(r"(?:\[(.*?)\])?\s*(.*)", voce).groups()
        elenco = scrittori if re.search(r"(?i)scenegg|autore|sogg|test", ruolo or "") else \
            disegnatori if re.search(r"(?i)disegn|illustr", ruolo or "") else None
        if elenco is not None:
            elenco.append(_sbn_nome(nome))
    if not scrittori and scheda.get("autorePrincipale"):
        scrittori.append(_sbn_nome(scheda["autorePrincipale"]))
    return {"Series": serie.strip(), "Number": pulisci_numero(numero), "Title": titolo[:1].upper() + titolo[1:],
            "Year": edito.group(2) if edito else "", "Publisher": edito.group(1).strip() if edito else "",
            "Writer": ", ".join(unici(scrittori)), "Penciller": ", ".join(unici(disegnatori)),
            "LanguageISO": normalizza_lingua(scheda.get("linguaPubblicazione") or "") or "", "GTIN": isbn}


def _sbn_nome(nome):
    """«Kennedy, Mike <sceneggiatore>» → «Mike Kennedy»."""
    cognome, _, resto = re.sub(r"\s*<.*?>", "", nome).strip().partition(", ")
    return f"{resto} {cognome}".strip()


def _sbn_dal_disco(risultato):
    """SBN spesso non ha serie e numero: se l'albo è fra le pagine di ComicsBox già salvate si prendono da lì."""
    campi = risultato["campi"]
    testo = f"{campi['Series']} {campi['Title']}".strip()
    if not parole_utili(campi["Title"]):
        return
    albi = [r for r in cb_cerca_disco(testo) if "/albo/" in r["grezzo"]["url"]
            and abs(int(r["campi"].get("Year") or campi["Year"] or 0) - int(campi["Year"] or r["campi"].get("Year") or 0)) <= 1]
    albo = cb_piu_simile(albi, testo)
    if albo is None:
        return
    url = albo["grezzo"]["url"]
    if cb_salvata(url):                               # mai sul sito: solo se la scheda è già qui
        albo["campi"].update({c: v for c, v in cb_dettagli("", albo, scarica=False).items() if v})
        risultato["copertina"] = albo["copertina"]
    campi.update({c: v for c, v in albo["campi"].items() if v and (c in ("Series", "Number") or not campi.get(c))})
    risultato["note"].append(tr("Serie e numero da ComicsBox: {url}", url=url))


def sbn_cerca(isbn):
    """I volumi con quell'ISBN. Niente copertine: SBN le prende da un altro sito con una chiave sua."""
    chiedi = lambda cosa, **valori: richiesta_json(f"{SBN_API}{cosa}.json?" + urllib.parse.urlencode(valori),
                                                   {"User-Agent": USER_AGENT_MD})
    risultati = []
    for breve in (chiedi("search", isbn=isbn).get("briefRecords") or [])[:SBN_SCHEDE]:
        campi = _sbn_campi(chiedi("full", bid=breve["codiceIdentificativo"].replace("\\", "")), isbn)
        r = {"copertina": None, "campi": campi, "note": [], "grezzo": {}, "dettagli_stato": "ok"}
        _sbn_dal_disco(r)
        nome = " ".join(filter(None, (campi["Series"], campi["Number"] and f"#{campi['Number']}")))
        edito = ", ".join(filter(None, (campi["Publisher"], campi["Year"])))
        r["etichetta"] = (" - ".join(filter(None, (nome, campi["Title"]))) or isbn) + (f" ({edito})" if edito else "")
        if not any(r["campi"] == altro["campi"] for altro in risultati):
            risultati.append(r)
    return sorted(risultati, key=lambda r: -sum(map(bool, r["campi"].values())))   # prima la scheda più completa


# ---------------------------------------------------------------- elenco delle fonti
FONTI_RICERCA = {
        "ComicVine": {
                "chiave_config": "comicvine_api_key",
                "etichetta_chiave": "API Key ComicVine:",
                "aiuto": "Chiave gratuita su comicvine.gamespot.com/api",
                "url_aiuto": "https://comicvine.gamespot.com/api/",
                "cerca": cv_cerca,
                "autori": cv_cerca_autore,           # nome → autori, o le opere se l'autore è uno solo
                "opere": cv_opere,                   # autore scelto → le sue opere
                "albi": cv_albi,                     # serie di un autore → i suoi albi
                "dettagli": cv_dettagli,
                "query_iniziale": lambda serie, numero: f"{serie} {numero}".strip(),
                "formatta_titoli": True,
        },
        "MyAnimeList": {
                "chiave_config": "mal_client_id",
                "etichetta_chiave": "Client ID MyAnimeList:",
                "aiuto": "Si crea su myanimelist.net/apiconfig (Create ID)",
                "url_aiuto": "https://myanimelist.net/apiconfig",
                "cerca": mal_cerca,
                "dettagli": None,
                "query_iniziale": lambda serie, numero: serie.strip(),
                "formatta_titoli": False,
        },
        "AniList": {
                "chiave_config": None,
                "etichetta_chiave": "Chiave (non serve):",
                "aiuto": "Manga: trama in inglese, autori e personaggi",
                "url_aiuto": "https://anilist.co",
                "cerca": al_cerca,
                "autori": al_cerca_autore,
                "opere": al_opere,
                "dettagli": None,
                "query_iniziale": lambda serie, numero: serie.strip(),
                "formatta_titoli": False,
        },
        "ComicsBox": {
                "chiave_config": None,
                "etichetta_chiave": "Chiave (non serve):",
                "aiuto": "Fumetti pubblicati in Italia: comicsbox.it (puoi anche incollare il link di un albo, di una serie o di un autore)",
                "url_aiuto": CB_SITO,
                "cerca": cb_cerca,
                "autori": cb_cerca_autore,
                "opere": cb_opere,
                "dettagli": cb_dettagli,
                "query_iniziale": lambda serie, numero: f"{serie} {numero}".strip(),
                "formatta_titoli": False,
                "memoria": cb_memoria,
                "disco": cb_cerca_disco,              # si guarda prima qui, il sito solo se non c'è niente
        },
        "Metron": {
                "chiave_config": "metron_accesso",
                "account": True,
                "etichetta_chiave": "Metron (utente e password):",
                "aiuto": "Account gratuito su metron.cloud (se usi un token, scrivilo solo nel campo Password)",
                "url_aiuto": "https://metron.cloud/accounts/signup/",
                "cerca": mt_cerca,
                "dettagli": mt_dettagli,
                "autori": mt_cerca_autore,
                "opere": mt_opere,
                "albi": mt_albi,
                "albo_autore": mt_albo_autore,       # serie e numero del file fra gli albi dell'autore
                "query_iniziale": lambda serie, numero: f"{serie} {numero}".strip(),
                "formatta_titoli": True,
        },
        "Grand Comics Database": {
                "chiave_config": "gcd_accesso",
                "chiave_facoltativa": True,
                "account": True,
                "aiuto": "Database internazionale: prima le edizioni del paese della tua lingua (comics.org). Con un account "
                         "gratuito 2000 richieste al giorno invece di 30 all'ora",
                "url_aiuto": "https://www.comics.org/accounts/register/",
                "cerca": gcd_cerca,
                "dettagli": gcd_dettagli,
                "query_iniziale": lambda serie, numero: f"{serie} {numero}".strip(),
                "formatta_titoli": False,
        },
        "MangaDex": {
                "chiave_config": None,
                "etichetta_chiave": "Chiave (non serve):",
                "aiuto": "Manga: titolo e trama nella tua lingua, quando ci sono (mangadex.org)",
                "url_aiuto": "https://mangadex.org",
                "cerca": md_cerca,
                "autori": md_cerca_autore,
                "opere": md_opere,
                "dettagli": None,
                "query_iniziale": lambda serie, numero: serie.strip(),
                "formatta_titoli": False,
        },
        "Manga Passion": {
                "chiave_config": None,
                "etichetta_chiave": "Chiave (non serve):",
                "aiuto": "Manga pubblicati in Germania, volume per volume (manga-passion.de)",
                "url_aiuto": "https://www.manga-passion.de",
                "cerca": mp_cerca,
                "autori": mp_cerca_autore,
                "opere": mp_opere,
                "albi": mp_albi,
                "dettagli": mp_dettagli,
                "query_iniziale": lambda serie, numero: f"{serie} {numero}".strip(),
                "formatta_titoli": False,
        },
}
FONTE_PREDEFINITA = "ComicVine"
