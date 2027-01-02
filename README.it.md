<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.1

**La soluzione definitiva per la gestione, riparazione e ottimizzazione della tua libreria di fumetti digitali.**

Gratuito e open source. Niente pubblicità, niente telemetria: i tuoi fumetti non lasciano mai il tuo computer.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/licenza-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=release&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-funzionalità-principali"><img alt="6 lingue" src="https://img.shields.io/badge/lingue-6-7a3fc0"></a>

**[Download](#-download)** · [Funzionalità](#-funzionalità-principali) · [Schermate](#screenshots) · [Privacy](#️-privacy-e-sicurezza) · [Novità](#-novità)

[English](README.md) · **Italiano** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

</div>

Sviluppato con passione da **Michele** *"Shuren"* **Bancheri**, ComicOptimizer nasce dall'esigenza di trasformare collezioni disordinate e pesanti in librerie fluide, standardizzate e pronte per qualsiasi lettore.

<a id="screenshots"></a>

![Libreria](docs/schermate/it/libreria.png)

<img src="docs/schermate/it/info.png" alt="Info e rinomina" width="49%"> <img src="docs/schermate/it/lavoro.png" alt="Lista di lavoro" width="49%">

### 🆕 Novità

**v4.8: valori a scelta, e le serie col loro anno.** Nelle *Opzioni* la qualità e il lato lungo delle pagine hanno anche *Valore a scelta*, accanto alle voci già pronte. La ricerca online riempie anche *Count* (quanti numeri ha, solo per le serie finite) e, da ComicVine e ComicsBox, *Volume* (l'anno in cui comincia la serie): col nuovo tasto `+Volume`, `<Publisher>/<Series> (<Volume>)` tiene separate le serie con lo stesso nome. Gli avvisi con un elenco di file si leggono meglio, si aprono anche i file `.cbt` e le pagine JPEG XL (`.jxl`), e la finestra si riapre massimizzata se l'hai chiusa così.

**v4.7: una cartella per i volumi unici.** Con `<Series> (<Publisher>)` ogni volume unico aveva una cartella tutta sua. Ora in *Opzioni → Librerie* puoi riempire *Volumi unici*, per esempio `Volumi unici (<Publisher>)`: ci vanno i fumetti senza numero e soli nella loro serie, sia con *Ordina in cartelle* sia con lo spostamento automatico. Quando arriva il secondo della stessa serie, va in una cartella sua. Se resta vuoto non cambia niente. E fino al 6 gennaio la finestra di benvenuto festeggia il Capodanno. 🎆

**v4.6: la ricerca dentro *Info e rinomina*.** La ricerca online non si apre più in una finestra a parte: prende il posto dei campi, con l'elenco dei fumetti sempre a sinistra e le due copertine a destra. Quella del file è verde e quella trovata gialla; se la prendi e accendi *Mettila come copertina principale* diventa verde, e la vecchia dice a che pagina va. *Torna ai campi* chiude solo la ricerca. Le copertine ora si prendono anche per PDF, CBR e cartelle: entrano nel CBZ nuovo con *Salva dati, converti e sposta ▸*. Libreria e Officina ora sono larghe uguali, con una copertina in più per riga. Nelle *Opzioni* scegli se *Mettila come copertina principale* parte accesa o spenta. Quando una fonte dà come titolo solo il tipo di volume (*HC*, *TPB*…), ora va in *Format* e il titolo resta vuoto. I volumi che raccolgono più albi (*Vol. 1: …*) non prendono più il numero di un albo.

**v4.5: copertine alternative.** Nella ricerca online le frecce ◀ ▶ sotto la copertina sfogliano tutte quelle che ComicVine o Metron hanno per l'albo. *Prendi tutte* o *Prendi selezionata* le aggiunge al CBZ quando salvi: dopo la prima pagina, dalla 2 in poi, oppure davanti se accendi *Mettila come copertina principale*. La copertina del fumetto resta sempre. In un fumetto in WebP diventano WebP anche loro. Fra le immagini di ComicVine può esserci anche qualche pagina interna: dai un'occhiata prima di prenderle tutte.

**v4.4: ricerca per ISBN.** Scrivi o incolla l'ISBN di un volume nel campo di ricerca (10 o 13 cifre, con o senza trattini), con qualunque fonte: serie, titolo, editore, anno e autori arrivano da SBN, il catalogo delle biblioteche italiane, e il numero dalle pagine di ComicsBox già sul disco, se l'albo c'è. L'ISBN si salva nel nuovo campo *GTIN*. Vale per i volumi pubblicati in Italia; gli albi da edicola non hanno l'ISBN. Anche la scala di grigi e l'esportazione in EPUB sono molto più veloci. Su ComicsBox puoi incollare anche il link di un autore (`comicsbox.it/autore/…`): la ricerca elenca tutte le sue opere catalogate, con editore e data. Oppure premi *Cerca autore…* e scrivi il nome: funziona su ComicsBox, ComicVine, Metron, AniList, MangaDex e Manga Passion; dove le opere sono serie, poi scegli l'albo. Per lavorare solo sui CBR scegli il filtro *Solo CBR* nella Libreria (vale per la cartella aperta e le sue sottocartelle) o premi *Seleziona CBR* nella lista di lavoro; durante il lavoro il programma mostra a che fumetto è, per esempio [3/120]. Dove il cestino non c'è, come sui dischi di rete (NAS), *Cestina doppioni* può metterli in una cartella *TRASH* dentro la libreria, che il programma non controlla più: la svuoti tu quando vuoi. Lì puoi anche cancellarli per sempre, dopo un controllo della copia che resta. Al primo avvio il programma propone di abilitare la cartella *TRASH* per tutto quello che toglie dove il cestino non c'è (anche gli originali dopo una conversione); si cambia nelle *Opzioni*. Ricordati di svuotarla dopo averla controllata.

**v4.3: ComicsBox cerca prima sul disco.** La ricerca guarda prima le pagine di ComicsBox già salvate sul disco, per serie, titolo e numero dell'albo, anche con una corrispondenza parziale; va sul sito solo se non trova niente, o con *Cerca sul sito*. Scegliendo una serie si apre l'elenco dei suoi albi (numero, titolo, data), con quello più simile al file già selezionato.

**v4.2: conversione in JPG.** *AZIONI → Converti in JPG*, in Libreria e in Officina, porta tutte le pagine in JPG: per i lettori che non aprono il WebP, o per i fumetti con immagini in formati diversi. Usa la qualità e la misura *Leggi su* scelte per il WebP, e le pagine già in JPG si copiano senza perdere qualità.

**v4.1: tema invernale.** Da dicembre a febbraio il programma si veste d'inverno da solo (blu notte, ghiaccio e oro, con la neve sul titolo); dal 1° dicembre al 6 gennaio arrivano anche lucine e cappellini. In *Opzioni → Aspetto* lo puoi tenere tutto l'anno (*Invernale*) o mai (*Classico*). In questa versione anche circa 360 correzioni ai testi delle traduzioni e molti difetti risolti: vedi il [changelog](CHANGELOG.md).

**v4.0: sei lingue.** Oltre che in italiano e inglese, il programma è ora in portoghese brasiliano, spagnolo, francese e tedesco: si sceglie al primo avvio o in *Opzioni → Lingua*. Una traduzione suona male? Apri una segnalazione.

**v4.0: fonti di ricerca per ogni lingua.** *Grand Comics Database* ora cerca prima le edizioni del paese della tua lingua (Italia, USA, Brasile, Spagna, Francia, Germania), con le copertine. Fonti nuove: *MangaDex* (titolo e trama dei manga nella tua lingua, quando ci sono) e *Manga Passion* (manga pubblicati in Germania, volume per volume). Non serve nessuna chiave; per *Grand Comics Database* un account gratuito (*Opzioni → Ricerca online*) alza il limite da 30 richieste all'ora a 2000 al giorno. Senza account sono una decina di albi all'ora: il programma dice fra quanti minuti riprovare, e le serie già cercate restano salvate per un giorno.

**v3.18–3.19: la libreria a colpo d'occhio, ComicsBox più furbo.** Nella griglia della Libreria ogni copertina mostra il numero di pagine, e un bollino verde ✓ segna i fumetti che hanno già le info (ComicInfo.xml): quelli da fare si riconoscono subito. ComicsBox tiene sul disco le pagine lette (schede degli albi e pagine piene delle serie non scadono), distanzia le richieste e dice quando si è fermato a metà; nella finestra di ricerca puoi dirgli di *insistere fino alla fine della serie* e di *scaricare le schede di tutti gli albi*, così poi una serie da 300 albi si applica tutta di fila. Per le serie antologiche (es. 100% Panini) propone la *StoryArc* («The Witcher»), per ritrovare gli albi di una stessa saga. I doppioni mandati nel cestino finiscono nel log e un avviso dice quanti sono.

**v3.17: scala di grigi, librerie, rapporti.** *AZIONI → Converti in scala di grigi* rende in bianco e nero tutte le pagine (per i lettori e-ink), e nelle *Opzioni* le pagine in bianco e nero salvate a colori si possono salvare in scala di grigi, più leggere. *Ordina in cartelle* (tasto destro nella Libreria) ora sposta i fumetti anche in un'altra libreria, con il suo schema di cartelle. Il riepilogo di fine lavoro ha *Salva rapporto…* (un JSON con ogni fumetto e il suo SHA-256). Dalla riga di comando: `--output-dir` lascia intatti gli originali, `--manifest` scrive lo stesso rapporto, e gli archivi rovinati che hanno perso pagine escono con codice 3.

**v3.16: Suwayomi.** Spunta *Suwayomi* su una libreria in *Opzioni → Librerie*: i capitoli che si chiamano solo `Chapter 12` prendono la serie dalla cartella sopra, e all'importazione il programma chiede quando i nomi sembrano capitoli di Suwayomi. Centinaia di fumetti non bloccano più la finestra a fine lavoro.

**v3.15: EPUB e riga di comando.** *Esporta EPUB* crea da ogni CBZ un EPUB pronto per i lettori (Kobo, Kindle, Komga), con serie, autori e verso dei manga, e *Leggi su* ora elenca i Kobo e i Kindle. Su un server, `ComicOptimizer --convert CARTELLA --webp` converte senza finestra (vedi *Utilizzo Rapido*). Su Debian i RAR si leggono con `unar`.

**v3.14: in inglese.** Tutto il programma è anche in inglese: al primo avvio si sceglie la lingua (poi in *Opzioni → Lingua*). All'avvio controlla anche che ci siano 7-Zip, unrar e le librerie che servono, e propone di installarle (su Linux con il gestore pacchetti, o spiega dove scaricarle).

Le versioni precedenti: [CHANGELOG.md](CHANGELOG.md).

### ✨ Funzionalità Principali

***📚 Libreria***

* **La tua collezione nel programma:** una o più librerie (es. fumetti italiani, manga, comics americani), ognuna con il suo nome, la sua cartella e il suo schema delle cartelle. Albero delle cartelle e miniature (anche di tutte le sottocartelle insieme) con il numero di pagine e un bollino verde ✓ sui fumetti che hanno le info, con pagine, Info e rinomina, Azioni, Unisci e Cestina dai pulsanti o dal tasto destro.
* **Controllo della libreria:** doppioni (dentro ogni libreria, anche in cartelle diverse), file danneggiati e fumetti non in WebP. La prima volta legge tutto, poi solo i file nuovi o cambiati; un filtro mostra i problemi di tutta la libreria. Il filtro *Possibili doppioni* trova anche lo stesso fumetto salvato in file diversi (es. JPG e WebP), confrontando l'aspetto di alcune pagine: li mostra e basta. *Non sono doppioni / tieni tutte le copie* (tasto destro) non segna più le copie che vuoi tenere.
* **Cartelle in ordine:** fumetti spostati trascinandoli sull'albero, oppure nelle cartelle costruite dalle info (`<Publisher>/<Series>`), anche in automatico dopo la sistemazione. Mai sovrascritture; gli spostamenti si annullano dalla Cronologia.

***🛠️ Standardizzazione Universale***

* **Conversione Totale:** Importa .pdf, .cbr, .rar, .zip, .cb7, .7z, .cbt ed .epub (a fumetti) e trasformali istantaneamente nello standard .cbz. I file protetti da password o con DRM, e gli EPUB di solo testo, vengono segnalati in un messaggio invece di sparire.
* **Ottimizzazione WebP:** Riduci drasticamente il peso della tua collezione senza sacrificare la qualità visiva. Nelle Opzioni scegli la qualità e il dispositivo su cui leggi: le pagine più grandi del suo schermo vengono rimpicciolite. Converte anche le pagine in JPEG 2000 (`.jp2`) e JPEG XL (`.jxl`), che quasi nessun lettore apre.
* **Sanificazione Archivi:** Eliminazione automatica di file "spazzatura" come .DS_Store, __MACOSX o file temporanei.

### 🧠 Intelligenza e Controllo

* **Analisi Duplicati:** Riconosce come doppioni i file con lo stesso nome (es. .cbr e .cbz) e gli archivi con contenuto identico (stesso numero di pagine e stesse dimensioni delle immagini), anche se hanno nomi diversi. L'analisi parte in automatico quando aggiungi i file.
* **Advanced Editor:** Un editor visuale integrato per riordinare pagine, eliminare scansioni errate o aggiungere nuove immagini a un archivio esistente. Doppio click su una pagina per vederla in grande.
* **Cartelle di immagini:** una cartella che contiene solo immagini (anche in sottocartelle) diventa un unico fumetto, con le pagine in ordine naturale.
* **Unione di fumetti:** più fumetti selezionati diventano un unico CBZ, con nome e destinazione a scelta.
* **Info e rinomina:** metadati e nome di uno o più fumetti in una finestra sola, con ricerca online, anteprima e nessuna sovrascrittura.
* **Integrazione di Sistema:** Duplicati e originali sostituiti finiscono nel cestino di sistema (send2trash, con gio trash come riserva su Linux).
* **Sei lingue:** italiano, inglese, portoghese brasiliano, spagnolo, francese e tedesco; si sceglie al primo avvio e si cambia nelle Opzioni.

### 🔎 Ricerca online: cosa arriva da ogni fonte

<details>
<summary>Apri le tabelle</summary>

| Campo | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | anno d'inizio | anno d'inizio | 1, 2, 3… | – | – | – | – | – |
| Count | – | se finita | se finita | se finita | se noto | se noto | se noto | se finita |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | dal titolo | ✓ | – | – | – | – | – |
| Format | – ² | ✓ in inglese | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + link | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | tedesco |
| Copertine alternative | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year e Summary solo scegliendo un volume, non la serie.<br>
² Se il titolo è solo «HC», «TPB» o simili, diventa *Format*.

| Fonte | Accesso | Passaggi |
| --- | --- | --- |
| ComicVine | chiave gratuita | ricerca, scheda dell'albo, poi la serie (editore e anno d'inizio) |
| ComicsBox | libero | legge le pagine del sito: ricerca, albo, poi la serie (Volume, Count, Format) |
| Metron | account gratuito | ricerca, scheda dell'albo, poi la serie (Count) |
| Grand Comics Database | libero (30 richieste all'ora), o account gratuito | ricerca della serie, elenco dei suoi albi (Count, senza ristampe), scheda e copertina |
| MyAnimeList | Client ID gratuito | una sola richiesta |
| AniList, MangaDex | libero | una sola richiesta |
| Manga Passion | libero | ricerca dell'edizione, elenco dei volumi, trama del volume |

* **Count** si riempie solo quando la fonte dice quanti numeri ha la serie alla fine. ComicVine non dice se una serie è finita, quindi da lì niente Count.
* **Volume:** ComicVine dà l'anno dell'edizione originale, ComicsBox quello dell'edizione italiana, Metron un numero progressivo. Se lo usi nei nomi delle cartelle, per ogni serie conviene usare sempre la stessa fonte.
* **ComicsBox:** almeno 4 secondi fra una richiesta e l'altra. Le pagine restano sul disco, e la ricerca guarda prima lì.
* **MyAnimeList, AniList e MangaDex** conoscono la serie, non i singoli volumi: il numero resta quello del tuo file.
* **Lingua:** Grand Comics Database cerca prima le edizioni del paese della tua lingua; MangaDex dà titolo e trama nella tua lingua, quando ci sono.
* **ISBN:** se scrivi un ISBN si usa SBN (il catalogo delle biblioteche italiane), qualunque fonte sia scelta. Dà Series, Number, Title, Year, Publisher, autori, lingua e GTIN, senza copertina né trama. Quello che manca si prende dalle pagine di ComicsBox già sul disco, se l'albo c'è.

</details>

### 📥 Download

La versione per Windows si scarica dalla pagina [Releases](https://github.com/Shuren81/ComicOptimizer/releases).

#### 🪟 Windows

Scarica lo zip **ComicOptimizer-…-windows.zip**, estrai TUTTA la cartella e avvia `ComicOptimizer.exe`. 7-Zip è già incluso, non serve installare nulla.

*Aggiorna app* scarica la versione nuova, la controlla, sostituisce la cartella del programma e lo riavvia (dalla 4.4 in poi: da una versione più vecchia, scarica ancora una volta lo zip a mano). I tuoi file nella cartella restano, e se qualcosa va storto torna la versione di prima. Se la cartella non si può scrivere (es. *Programmi*), apre la pagina di download.

Al primo avvio Windows può mostrare l'avviso "Windows ha protetto il PC" perché l'eseguibile non è firmato: clicca **Ulteriori informazioni → Esegui comunque**.

Il log su Windows si trova in `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

La versione per Windows viene compilata automaticamente da GitHub Actions (`.github/workflows/build.yml`) ad ogni nuova Release.

#### 🐧 Linux (AppImage)

Scarica l'AppImage dalla pagina [Releases](https://github.com/Shuren81/ComicOptimizer/releases) (oppure compilala in locale con `bash tools/build_appimage.sh`, vedi sotto). Si aggiorna da sola con il pulsante *Aggiorna app*. Per avviarla:

```bash
./ComicOptimizer-*.AppImage
```

Per leggere i RAR servono `p7zip-full` e `unrar`: all'avvio il programma propone di installarli. Su Debian, dove `unrar` sta in non-free, installa invece `unar` (libero, legge anche i RAR5).

Il log dell'AppImage si trova in `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Scarica il `.dmg` dalla [versione 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2), l'ultima per Mac: `arm64` per Apple Silicon (M1 e successivi), `x86_64` per Intel. Aprilo e trascina l'app in *Applicazioni*.

L'app non è firmata, quindi la prima volta macOS la blocca: apri **Impostazioni di Sistema → Privacy e sicurezza** e premi **Apri comunque** (fino a macOS 14 basta **clic destro → Apri**).

**Non tutte le release hanno la versione per Mac.** Ne esce una nuova solo con funzioni nuove o correzioni importanti, non per le correzioni che riguardano solo Windows o Linux. Se nell'ultima release il `.dmg` non c'è, usa la versione indicata qui.
Su Mac *Aggiorna app* cerca l'ultima release che ha il `.dmg` per il tuo processore e ne apre la pagina.

Su Mac il log è in `~/Library/Logs/ComicOptimizer`.

### 📦 Installazione e Requisiti (Linux / da sorgente)

Per far partire il programma servono solo PyQt6 e Pillow, dalla cartella del progetto:

```bash
pip install -r requirements.txt
```

(oppure solo `pip install PyQt6 Pillow`). A ogni avvio il programma controlla il resto: se mancano 7-Zip o unrar (per leggere gli archivi e i RAR) o le librerie Python `pymupdf`, `send2trash`, `beautifulsoup4` e `pillow-jxl-plugin`, propone di installarli (su Linux con apt, dnf o pacman, chiedendo la password), altrimenti spiega come fare. Si può anche da *Opzioni → Programmi esterni*. A mano su Ubuntu/Mint:

```bash
sudo apt install p7zip-full unrar      # Debian: unar al posto di unrar
```

### 🛠️ Utilizzo Rapido

* **Avvio:** esegui `python3 main.py` dalla cartella del progetto.
* **Libreria:** la finestra si apre sulla tua libreria (le librerie si aggiungono in *Opzioni*, il menu in alto le alterna). A sinistra l'albero delle cartelle, a destra le miniature; *⌂ Tutta la libreria* torna alla cartella principale. Selezione classica: un click sceglie solo quel fumetto, Ctrl+click aggiunge o toglie, Shift+click un intervallo, trascinando sul vuoto si fa un riquadro; doppio click per le pagine; *📂 Apri cartella* (o il tasto destro) la apre nel gestore file. *AZIONI* (Ripara/Converti CBZ, Converti WebP, Sistema tutti in libreria, Cestina doppioni) lavora sui selezionati, o su tutti i fumetti mostrati. Trascina i fumetti su una cartella dell'albero per spostarli. In *Opzioni*, *Controlla ora* rifà il controllo rapido (file interi, doppioni, WebP, ComicInfo) e *Controllo completo* legge anche ogni pagina; il menu dei filtri mostra i problemi (i doppioni accanto al file che si tiene). Il campo *Cerca per nome* filtra quello che vedi; dalla cartella principale cerca in tutta la libreria.
* **Opzioni:** cartella e schema delle cartelle della libreria, spostamento automatico, qualità WebP, "Leggi su" (riduzione delle pagine per il tuo dispositivo), ricompressione dei WebP, originali cancellati o nel cestino, processi, schema di rinomina, controllo all'avvio e dimensione delle miniature.
* **Importazione:** trascina i tuoi file o cartelle in un punto qualsiasi della finestra: si apre *Info e rinomina* con tutti i fumetti della lista di lavoro (anche quelli trascinati prima, uno alla volta): scrivi le info, rinomina, poi *Salva dati, converti e sposta ▸* li converte (in CBZ o in WebP), li sposta nella libreria e li toglie dalla lista; *Avanti* invece mostra la lista di lavoro senza convertire (reimportando file già in lista si riapre comunque Info e rinomina). Tornando alla Libreria la lista resta: il pulsante *OFFICINA (N)* ci riporta. La X nella lista di lavoro torna alla Libreria; nella Libreria chiude tutto il programma, chiedendo prima delle modifiche non salvate e dei lavori in corso (*← LIBRERIA* torna alla libreria, che ricompare da sola quando la lista si svuota). I file con estensioni non supportate non vengono importati. Una cartella di sole immagini diventa un fumetto: le pagine seguono l'ordine naturale, prima le immagini della cartella e poi quelle delle sottocartelle (se ci sono entrambe, l'app chiede se le immagini sciolte vanno prima o dopo). Nelle cartelle miste (immagini più archivi o PDF) vengono importati solo gli archivi.
* **Analisi:** viene effettuata in automatico. Ogni fumetto mostra il suo stato: da sistemare, ok, riparato, convertito, duplicato o danneggiato.
* **Selezione:** clicca sulle card per selezionarle, oppure trascina il mouse sulla griglia per selezionarne tante con un riquadro (con Ctrl il riquadro le toglie; vicino al bordo la griglia scorre da sola). Shift+click seleziona un intervallo, "Seleziona tutto" o `Ctrl+A` le seleziona tutte; con una selezione il pulsante diventa "Deseleziona tutto" (o `Esc`). Con una selezione compaiono "Rinomina", "Sposta in libreria" e "Cestina", con almeno due fumetti anche "Unisci"; "AZIONI" (Ripara/Converti CBZ, Converti WebP, Sistema tutti in libreria, Cestina doppioni) lavora sui selezionati, o su tutti i fumetti idonei della lista. Il tasto destro su una card mostra le stesse azioni.
* **Solo convertire o unire:** nella Libreria, *OFFICINA ▸* apre la lista di lavoro, anche vuota: i fumetti trascinati lì non passano da *Info e rinomina* e sono pronti da convertire o unire (come il vecchio ComicOptimizer).
* **Unione:** "Unisci" parte dall'ordine naturale del nome; trascina i fumetti nell'elenco per cambiarlo (il primo dà la copertina); una spunta sceglie di chi tenere le info, e col mouse sopra un fumetto le vedi. Scegli nome e destinazione, poi "Unisci" o "Unisci e converti" (WebP). Gli originali vanno nel cestino solo dopo la verifica del nuovo CBZ.
* **Ottimizzazione:** scegli se riparare i file (uniformare i numeri di pagina e convertire in .CBZ) o convertire le pagine in WebP per risparmiare spazio (o in JPG, se il tuo lettore non apre il WebP).
* **Ordinamento pagine:** per ogni file è possibile modificare l'ordine delle pagine, aggiungerne di nuove e/o rimuoverne. I numeri di pagina vengono adeguati. Doppio click su una pagina per vederla in grande (frecce ← → o pulsanti ◀ ▶ per scorrere, Esc per chiudere). Le nuove pagine caricate vengono inserite in fondo: **ricordati di spostarle manualmente nella posizione preferita**.
* **Info e rinomina:** doppio click sul nome nella card, tasto `F2` o il pulsante "INFO E RINOMINA". Cambia i campi (con più file selezionati, un campo vuoto non si tocca), oppure cerca online. Lo schema costruisce il nome dai campi: i bottoni aggiungono e tolgono i segnaposto. "Salva metadati" scrive il ComicInfo.xml; un CBR, un PDF o una cartella diventano CBZ. Le rinomine si annullano dalla cronologia.
* **Ricerca di più fumetti di fila:** con *Applica da solo…* acceso, se un solo risultato ha la serie e il numero del file le info si applicano e si passa al prossimo; si ferma solo sui casi dubbi.
* **YACReader non mostra le info?** YACReader legge il ComicInfo.xml solo quando un fumetto entra nella sua libreria, e solo se nelle sue impostazioni è accesa l'importazione delle info da ComicInfo.xml. Accendila e fai rileggere le info (o togli e riaggiungi il fumetto).
* **Esporta EPUB:** in *AZIONI* o col tasto destro, un EPUB di ogni CBZ nella cartella che scegli, per i lettori (Kobo, Kindle con Send to Kindle, Komga che li manda al Kobo). Le pagine WebP diventano JPEG; *Opzioni → EPUB per i lettori* ha cartella fissa, misura delle pagine, scala di grigi e una sottocartella per serie. Per i fumetti senza info chiede se scriverle prima. Il CBZ resta com'è.
* **Riga di comando (Linux):** senza finestra, per server e cron:
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /fumetti/nuovi --webp --side 1448 --quality 85
  ```
  `--jpg` al posto di `--webp` converte in JPG. Senza nessuno dei due i fumetti si riparano soltanto in CBZ. Gli originali vanno nel cestino dopo la verifica del fumetto nuovo; dove il cestino non c'è (spesso sui server) restano come `.bak`, a meno di aggiungere `--delete-originals`. Con `--output-dir CARTELLA` i file nuovi vanno lì (con le stesse sottocartelle) e gli originali non si toccano; `--manifest FILE.json` scrive un rapporto di ogni fumetto (esito, pagine, dimensione, SHA-256); `--grayscale` salva in scala di grigi le pagine in bianco e nero. `--help` elenca tutto. Codice di uscita: 0 tutto bene, 1 qualche errore, 2 niente da fare, 3 alcuni archivi rovinati hanno perso pagine (originali conservati).
* **Log:** il pulsante "Log" (o il tasto `L`) apre la finestra del log, con filtro per livello, ricerca e pulsante "Salva".

### 🧩 Struttura del progetto

```
main.py                   punto di avvio
comicoptimizer/
  config.py               versione, costanti, percorsi (APP_VERSION si cambia qui)
  logsetup.py             log su file, console e finestra di log
  utils.py                cestino, 7z/unrar, nomi, cartelle temporanee, formattazione
  doppioni.py             possibili doppioni (JPG e WebP), copie da tenere
  pdf.py                  supporto PDF (PyMuPDF)
  archives.py             lettura, controllo ed estrazione degli archivi
  images.py               preparazione e conversione delle pagine (WebP...)
  cbz.py                  creazione e verifica dei CBZ, ComicInfo.xml
  epub_export.py          CBZ → EPUB per i lettori (Esporta EPUB)
  cli.py                  riga di comando (--convert), senza finestra
  workers.py              thread di lavoro (importazione, analisi, elaborazione...)
  style.py                foglio di stile (QSS)
  dialogs.py              finestra di log, interruzione, unione, cronologia, widget generici
  metadata_dialog.py      finestra Info e rinomina, ricerca online
  comicinfo.py            lettura e scrittura del ComicInfo.xml, nomi dagli schemi
  ricerca.py              fonti di ricerca: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 card di un fumetto nella griglia
  editor.py               editor avanzato delle pagine
  library.py              Libreria: albero, miniature, controllo, spostamenti nelle cartelle
  opzioni.py              finestra Opzioni (librerie, conversione WebP, Info e rinomina)
  aggiorna.py             controllo della versione su GitHub e aggiornamento dell'AppImage
  main_window.py          finestra principale
  app.py                  avvio dell'applicazione Qt, scelta della lingua al primo avvio
  lingua.py               lingua dell'interfaccia: tr(), l'elenco delle lingue
  en.py, pt_br.py, es.py, fr.py, de.py   le traduzioni, un file per lingua
tests/                    test automatici, uno per area (venv/bin/python tests/test_library.py, test_processing.py, ...)
tools/make_banner.py      genera il banner (comicoptimizer_banner.png)
tools/make_drop_art.py    genera il disegno della lista vuota (comicoptimizer_drop.png)
tools/make_inverno.py     genera i disegni del tema invernale
tools/build_appimage.sh   compila l'AppImage in locale
tools/build_windows.ps1   compila l'exe per Windows in locale
tools/build_macos.sh      compila l'app per macOS (DMG) su un Mac
.github/workflows/        compilazione automatica per Windows, alla pubblicazione di una Release
```

**Compilare in locale** (senza GitHub):

* **AppImage (Linux):** dalla cartella del progetto, con il `venv` già pronto: `bash tools/build_appimage.sh`. La prima volta scarica `appimagetool`. Il risultato è `ComicOptimizer-v<versione>-x86_64.AppImage`. Un'AppImage compilata su un sistema recente parte solo su sistemi uguali o più recenti.
* **Windows:** serve un PC Windows con Python 3.12 (da python.org, con "Add python.exe to PATH") e 7-Zip (da 7-zip.org). Da PowerShell nella cartella del progetto: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. Il risultato è `ComicOptimizer-v<versione>-windows.zip` (l'exe è anche in `dist\ComicOptimizer`).

* **macOS:** serve un Mac con Python 3.12 (installer da python.org) e 7-Zip per macOS: scarica da [7-zip.org](https://www.7-zip.org/download.html) l'archivio "macOS" ed estrailo in `tools/7zip-mac/` (devono esserci `7zz` e `License.txt`; 7-Zip legge anche i RAR, `unrar` non serve). Dal Terminale nella cartella del progetto: `bash tools/build_macos.sh`. Il risultato è `ComicOptimizer-v<versione>-macos-<arm64|x86_64>.dmg`: l'app funziona sui Mac con lo stesso processore (Apple Silicon o Intel) di quello che l'ha compilata. Non è firmata: su un altro Mac, la prima volta macOS la blocca: apri **Impostazioni di Sistema → Privacy e sicurezza** e premi **Apri comunque** (fino a macOS 14 basta **tasto destro → Apri**). Il log è in `~/Library/Logs/ComicOptimizer`.

Lo script per Windows usa le stesse opzioni della compilazione automatica su GitHub (`.github/workflows/build.yml`).

### 🛡️ Privacy e Sicurezza

**100% Locale:** Nessun dato o immagine viene caricato su server esterni. Tutto avviene sul tuo PC. Prima eccezione, solo se la usi tu: la *Ricerca online* (finestra Info e rinomina) invia alla fonte scelta (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex o Manga Passion) **il testo che vedi e confermi**, con la tua chiave API o il tuo account se la fonte li chiede, e ne scarica schede e copertine (le pagine di ComicsBox restano in una cache locale, `comicsbox.sqlite` accanto al log: schede degli albi e pagine piene delle serie per sempre, ricerche e pagina più recente di una serie per un giorno; anche le serie di Grand Comics Database restano lì un giorno). Mai i file né il percorso. Seconda eccezione, sempre a tua scelta: dopo un errore il programma può proporti di mandare il log allo sviluppatore (a un suo bot Telegram; ci sono i nomi di fumetti e cartelle, mai i fumetti, e la cartella personale diventa `~`). Parte solo se premi *Invia*, e con *Mostra cosa invio* vedi prima tutto il contenuto. Si spegne in *Opzioni → Log*. Terza eccezione: *Aggiorna app*, quando lo premi, chiede a GitHub qual è l'ultima versione, e ciò che manca al programma si scarica solo se accetti di installarlo. A parte questi casi, l'app non usa Internet. Se cerchi per ISBN, si invia solo l'ISBN, a SBN (`opac.sbn.it`), il catalogo delle biblioteche italiane.

**Resilienza:** Se interrompi un'operazione, i tuoi file originali rimangono intatti: vengono spostati nel cestino solo dopo che il nuovo archivio è stato creato e verificato. Se il cestino non è disponibile (per esempio su un disco di rete) l'originale resta al suo posto: nulla viene cancellato definitivamente, a meno che tu non lo scelga nelle Opzioni (e anche allora solo dopo la verifica del nuovo CBZ). Le cartelle temporanee vengono sempre ripulite.

### ✍️ Note dell'Autore

"ComicOptimizer nasce per mettere ordine nel caos digitale. 

Un ringraziamento speciale a mia moglie, la scrittrice [Keyla Damaer](https://keyladamaer.com/), per il suo supporto costante."

### 🤖 Ringraziamenti all'IA

Questo progetto è stato scritto con l'aiuto dell'intelligenza artificiale, e non c'è niente da nascondere:

* **Gemini** ha accompagnato le prime versioni, rispondendo alle domande esistenziali sul codice alle tre di notte.
* **Claude** (Anthropic) ha scritto, riscritto e testato buona parte del codice dalla 2.6 in poi: correzioni, conversione WebP su più core, PDF più veloci, nuova interfaccia, versioni per Windows e Linux e la divisione in moduli. Ha anche cancellato senza lamentarsi una funzione intera, quando abbiamo cambiato idea.

Le idee, le decisioni e i collaudi sono di Michele: l'IA scrive il codice e ogni tanto da qualche suggerimento.

### ☕ Sostieni il progetto

ComicOptimizer è gratis. Se ti è utile puoi sostenerlo con [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) o [Ko-fi](https://ko-fi.com/shuren81).

### 📜 Licenza

[GNU GPL versione 3](LICENSE): puoi usare, studiare, modificare e ridistribuire ComicOptimizer, con la stessa licenza. È offerto così com'è, senza garanzie.

***Creato con ❤️ per i collezionisti di fumetti.***
