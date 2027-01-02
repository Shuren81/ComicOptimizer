# Changelog

From 3.14 every entry is in English and in Italian. · Dalla 3.14 ogni voce è in inglese e in italiano.

## [4.8.1] — 2027-01-02

- **JPEG XL pages (`.jxl`) on Windows and Mac:** in 4.8.0 they did not open, because of a library that had just been updated. Now they do. On Linux (AppImage) they already worked.

- **Pagine JPEG XL (`.jxl`) su Windows e Mac:** nella 4.8.0 non si aprivano, per colpa di una libreria appena aggiornata. Ora si aprono. Su Linux (AppImage) funzionavano già.

## [4.8.0] — 2027-01-02

- **Custom values:** in *Options*, the quality and the long side (*Read on*, and *Scale pages down* for EPUBs) have a last entry, *Custom value*, where you type the number you want. The ready-made choices stay.
- **Series year and number of issues:** ComicVine and ComicsBox now also fill in *Volume* (the year the series started). Grand Comics Database, Metron and ComicsBox fill in *Count* (how many issues the series has), only when they say the series has ended: for an ongoing one the number would change with every new issue. The same now goes for Manga Passion, which also gave the volumes published so far. ComicVine doesn't say whether a series has ended, so no *Count* from there. On ComicsBox both come from the page of the series, which is read only once per series.
- **Format from ComicsBox:** the format in the page of the series goes into *Format*, in English, as comic readers expect: *Softcover* (brossurato), *Hardcover* (cartonato), *Single Issue* (spillato), *Digest* (tascabile).
- **`+Volume` button for the folders:** in *Options → Libraries*. `<Publisher>/<Series> (<Volume>)` gives `Image/Assorted Crisis Events (2025)`, and series with the same name no longer share a folder. Without a *Volume* the brackets disappear.
- **Messages that are easier to read:** in every message with a list of files each one has its own line, with the name in bold, and after eight it says how many more there are. *Rename* explains once what is missing, instead of repeating it for every file; after a move you see the library once and then the folders.
- **`.cbt` files and JPEG XL pages (`.jxl`):** they open, are repaired and converted like the others. Almost no comic reader opens `.jxl`, so *Convert to WebP* always converts these pages.
- **Maximized window:** if you close it maximized, it opens maximized.
- **Windows, maximize button:** it was greyed out and the window could not be maximized. Now the button and a double click on the title bar work.
- **Windows, read-only files:** *Save metadata* failed with *Permission denied* on comics marked as read-only, even though renaming them worked. Now the info is saved.

- **Valori a scelta:** nelle *Opzioni* la qualità e il lato lungo (*Leggi su*, e *Riduci le pagine* per gli EPUB) hanno in fondo *Valore a scelta*, dove scrivi il numero che vuoi. Le voci già pronte restano.
- **Anno della serie e quanti numeri ha:** ComicVine e ComicsBox ora riempiono anche *Volume* (l'anno in cui comincia la serie). Grand Comics Database, Metron e ComicsBox riempiono *Count* (quanti numeri ha la serie), solo quando dicono che la serie è finita: per una in corso il numero cambierebbe a ogni nuovo albo. Ora vale anche per Manga Passion, che dava anche i volumi usciti finora. ComicVine non dice se una serie è finita, quindi da lì niente *Count*. Su ComicsBox arrivano tutti e due dalla pagina della serie, che si legge una volta sola per serie.
- **Formato da ComicsBox:** il formato scritto nella pagina della serie va in *Format*, in inglese, come si aspettano i lettori di fumetti: *Softcover* (brossurato), *Hardcover* (cartonato), *Single Issue* (spillato), *Digest* (tascabile).
- **Tasto `+Volume` per le cartelle:** in *Opzioni → Librerie*. `<Publisher>/<Series> (<Volume>)` dà `Image/Assorted Crisis Events (2025)`, e le serie con lo stesso nome non finiscono più nella stessa cartella. Senza *Volume* le parentesi spariscono.
- **Avvisi che si leggono meglio:** in tutti gli avvisi con un elenco di file ognuno ha la sua riga, col nome in grassetto, e dopo otto dice quanti altri ce ne sono. *Rinomina* spiega una volta sola cosa manca, invece di ripeterlo per ogni file; dopo uno spostamento si vede la libreria una volta e poi le cartelle.
- **File `.cbt` e pagine JPEG XL (`.jxl`):** si aprono, si riparano e si convertono come gli altri. Quasi nessun lettore di fumetti apre i `.jxl`, quindi *Converti WebP* converte sempre queste pagine.
- **Finestra massimizzata:** se la chiudi massimizzata, si riapre massimizzata.
- **Windows, tasto Massimizza:** era spento e la finestra non si poteva ingrandire. Ora funzionano il tasto e il doppio clic sulla barra del titolo.
- **Windows, file di sola lettura:** *Salva metadati* falliva con *Permission denied* sui fumetti segnati come di sola lettura, anche se rinominarli funzionava. Ora le info si salvano.

## [4.7.2] — 2027-01-01

- **JPEG 2000 pages (`.jp2`):** comics with pages in this rare format had no cover, and converting them said there were no images. Now they open like the others: cover, *Pages*, repair and conversion. Almost no comic reader opens `.jp2`, so *Convert to WebP* always converts these pages, even when the WebP is larger; *Repair* leaves them as they are.
- **AVIF pages:** the cover and the pages in *Pages* stayed empty. Now you can see them.
- **Other names:** pages ending in `.jfif` or `.jpe` (normal JPGs; Windows sometimes saves pictures this way) and in `.j2k`, `.jpx`, `.jpf` or `.j2c` (JPEG 2000) are recognized too. In the new CBZ, `.jfif` and `.jpe` become `.jpg`.

- **Pagine JPEG 2000 (`.jp2`):** i fumetti con le pagine in questo formato raro non avevano la copertina, e convertendoli il programma diceva che non c'erano immagini. Ora si aprono come gli altri: copertina, *Pagine*, riparazione e conversione. Quasi nessun lettore di fumetti apre i `.jp2`, quindi *Converti WebP* converte sempre queste pagine, anche quando il WebP pesa di più; *Ripara* le lascia come sono.
- **Pagine AVIF:** la copertina e le pagine in *Pagine* restavano vuote. Ora si vedono.
- **Altri nomi:** si riconoscono anche le pagine che finiscono in `.jfif` o `.jpe` (normali JPG; a volte Windows salva così le immagini) e in `.j2k`, `.jpx`, `.jpf` o `.j2c` (JPEG 2000). Nel CBZ nuovo `.jfif` e `.jpe` diventano `.jpg`.

## [4.7.1] — 2027-01-01

- **Windows and network drives, files in use:** sometimes a conversion failed with *The process cannot access the file because it is being used by another process*, because something else (an antivirus, the network drive) was still holding the new file. Now the program keeps trying for about ten seconds.
- **Originals that wouldn't go away:** with *delete the originals* turned on, read-only files on Windows stayed on the disk. Now they are deleted like the others.
- **The final message tells you:** if some originals could not be trashed or deleted, for example because the network drive doesn't allow it, it says how many are still there. Before, it was only in the log.

- **Windows e dischi di rete, file occupati:** a volte una conversione falliva con *Impossibile accedere al file. Il file è utilizzato da un altro processo*, perché qualcos'altro (un antivirus, il disco di rete) teneva ancora aperto il file nuovo. Ora il programma insiste per una decina di secondi.
- **Originali che non se ne andavano:** con *cancella gli originali* acceso, su Windows i file di sola lettura restavano sul disco. Ora si cancellano come gli altri.
- **Il messaggio finale lo dice:** se alcuni originali non si possono cestinare o cancellare, per esempio perché il disco di rete non lo permette, dice quanti sono rimasti. Prima era scritto solo nel log.

## [4.7.0] — 2026-12-30

- **One folder for one-shots:** with a schema like `<Series> (<Publisher>)`, every one-shot ended up alone in its own folder. Each library now has a second, optional schema in *Options → Libraries → One-shots*, e.g. `One-shots (<Publisher>)`. Comics with no number that are alone in their series go there, with *Sort into folders* and with automatic moves. If the series has other comics, it keeps its own folder. When a second one arrives it goes to the series folder; sort the first one again and it follows. Empty, everything works as before.
- **New Year welcome window:** until 6 January, with fireworks, a toast and *Happy 2027 to everyone!*; then the usual one comes back by itself.
- **Very large libraries:** with tens of thousands of comics the library check got slower and slower, and closing the program meanwhile froze the window for 15 seconds. In a test with 85,000 comics the check is now over ten times faster, and closing is immediate.
- **Damaged files, honest count:** a comic rescued from a damaged file could say *24/24 pages* even with a page that can't be read. Now only the good pages count (*23/24*).

- **Una cartella per i volumi unici:** con uno schema come `<Series> (<Publisher>)` ogni volume unico finiva da solo in una cartella sua. Ora ogni libreria ha un secondo schema, facoltativo, in *Opzioni → Librerie → Volumi unici*, per esempio `Volumi unici (<Publisher>)`. Ci vanno i fumetti senza numero e soli nella loro serie, con *Ordina in cartelle* e con lo spostamento automatico. Se la serie ha altri fumetti, resta nella sua cartella. Quando arriva il secondo, va nella cartella della serie; riordina il primo e lo segue. Vuoto, tutto funziona come prima.
- **Finestra di benvenuto di Capodanno:** fino al 6 gennaio, con fuochi d'artificio, brindisi e *Happy 2027 to everyone!*; poi torna da sola quella di sempre.
- **Librerie molto grandi:** con decine di migliaia di fumetti il controllo della libreria diventava sempre più lento, e chiudere il programma intanto bloccava la finestra per 15 secondi. In una prova con 85.000 fumetti il controllo è ora più di dieci volte più veloce, e la chiusura è immediata.
- **File rovinati, conteggio giusto:** un fumetto recuperato da un file rovinato poteva dire *24/24 pagine* anche con una pagina illeggibile. Ora contano solo le pagine buone (*23/24*).

## [4.6.3] — 2026-12-30

- **Online search, collected volumes:** *Absolute Superman Vol. 1: Last Dust of Krypton* has the same series as the single issues, and ComicVine numbers it 1, so it became another `#001` next to the real first issue. Now the number stays only in the title: `Absolute Superman (2025) - Vol. 1 - Last Dust Of Krypton.cbz`. It applies when the title is *Vol. N* followed by a name; plain *Vol. 1* or *Volume 1*, as in many manga, keeps its number. To fix the ones you have, search for them again.
- **Sort into folders says where:** the final message lists the folders the comics went to, and explains why you may still see them in the Library (subfolders, search or filter). If they are already in the right place, it says so.

- **Ricerca online, volumi che raccolgono più albi:** *Absolute Superman Vol. 1: Last Dust of Krypton* ha la stessa serie degli albi e su ComicVine è il numero 1, quindi diventava un altro `#001` accanto al vero primo albo. Ora il numero resta solo nel titolo: `Absolute Superman (2025) - Vol. 1 - Last Dust Of Krypton.cbz`. Vale quando il titolo è *Vol. N* seguito da un nome; il solo *Vol. 1* o *Volume 1*, come in molti manga, tiene il numero. Per sistemare quelli che hai già, rifai la ricerca.
- **Ordina in cartelle dice dove:** il messaggio finale elenca le cartelle in cui sono finiti i fumetti, e spiega perché magari li vedi ancora nella Libreria (sottocartelle, ricerca o filtro). Se sono già al posto giusto, lo dice.

## [4.6.2] — 2026-12-29

- **Online search, *HC* and *TPB* are no longer titles:** for many American books the sources (mostly ComicVine) give only the type of volume as the title, so files were named `… - #001 - HC.cbz`. Now the type goes into *Format* in full (*Hardcover*, *Trade Paperback*, *Softcover*, *Original Graphic Novel*) and the title stays empty. *GN* and double types such as *HC/TPB* are just removed from the title. Real titles and a *Format* you already filled in are not touched. If a comic already has *HC* as its title, searching for it again fixes it.
- **Online search on several comics:** when it ends, all the comics you had selected are selected again, ready to save and rename. Before, only the last one was.

- **Ricerca online, *HC* e *TPB* non sono più titoli:** per molti volumi americani le fonti (soprattutto ComicVine) danno come titolo solo il tipo di volume, e i file si chiamavano `… - #001 - HC.cbz`. Ora il tipo va in *Format* per esteso (*Hardcover*, *Trade Paperback*, *Softcover*, *Original Graphic Novel*) e il titolo resta vuoto. *GN* e i tipi doppi come *HC/TPB* si tolgono dal titolo e basta. I titoli veri e un *Format* già scritto non si toccano. Se un fumetto ha già *HC* come titolo, basta rifare la ricerca per sistemarlo.
- **Ricerca online su più fumetti:** alla fine sono di nuovo selezionati tutti i fumetti di prima, pronti da salvare e rinominare. Prima restava selezionato solo l'ultimo.

## [4.6.1] — 2026-12-29

- **Possible duplicates:** the new *Possible duplicates* filter in the Library finds the same comic saved in different files, for example one in JPG and one already converted to WebP, or made smaller. It compares how a few inside pages look, so extra covers at the front don't matter. The first time it reads every comic of the open library (you can stop and resume), then only the new ones. They are only shown: *Trash duplicates* never touches them. Comics whose info gives a different number, publisher or language are left out; PDFs are not compared. A different scan can be missed, and two editions with the same drawings but no info can look like duplicates.
- **A notice when you add a comic you may already have:** once you have used that filter in a library, comics you add are compared with it, and the program tells you which ones look like something already there.
- **Not duplicates / keep all the copies:** right-click the comics marked as duplicates, certain or possible, when they aren't, or when you want to keep every copy. They are no longer marked and *Trash duplicates* leaves them alone, also after renaming or moving them; a new copy is still reported. *Mark as duplicates again* undoes the choice.
- **Trash duplicates asks less:** it no longer asks every time whether to use the trash or the *TRASH* folder. You confirm once and the duplicates go to the trash. Where there is no trash (NAS, network drives) they go to the *TRASH* folder if you enabled it in *Options*; otherwise the program asks what to do.
- **Options, new *Trash* section:** the two choices about the trash (delete the originals, use the *TRASH* folder) were hidden among the conversion ones.
- **Every library on its own:** duplicates are looked for only inside each library. Before, the same comic in two libraries was marked as a duplicate, and *Trash duplicates* could remove it from one of them.
- **Online search, your text stays:** what you type in the search field now stays the same when you change source. If you don't touch it, each source still gets its own suggestion; empty the field and change source to get it back.
- **Wrong ISBN:** if a digit is wrong or missing, the program now tells you instead of searching for it as plain text.
- ***Use as main cover* follows an option:** in *Options → Info and rename* you choose whether it starts on or off. The checkbox under the cover counts only for that comic: it no longer remembers the last state.
- **Fixed:** in very narrow windows an empty strip could be left next to the covers in the Library.

- **Possibili doppioni:** il nuovo filtro *Possibili doppioni* della Libreria trova lo stesso fumetto salvato in file diversi, per esempio uno in JPG e uno già convertito in WebP, o rimpicciolito. Confronta l'aspetto di alcune pagine interne, quindi le copertine aggiunte davanti non contano. La prima volta legge tutti i fumetti della libreria aperta (si può fermare e riprendere), poi solo quelli nuovi. Li mostra e basta: *Cestina doppioni* non li tocca mai. Restano fuori i fumetti con numero, editore o lingua diversi nelle info; i PDF non si confrontano. Una scansione diversa può sfuggire, e due edizioni con gli stessi disegni ma senza info possono sembrare doppioni.
- **Un avviso quando aggiungi un fumetto che forse hai già:** dopo aver usato quel filtro in una libreria, i fumetti che aggiungi si confrontano con lei, e il programma ti dice quali somigliano a uno che c'è già.
- **Non sono doppioni / tieni tutte le copie:** tasto destro sui fumetti segnati come doppioni, certi o possibili, quando non lo sono o quando vuoi tenerli tutti. Non sono più segnate e *Cestina doppioni* non le tocca, anche dopo averle rinominate o spostate; una copia nuova si segnala ancora. *Segnala di nuovo i doppioni* annulla la scelta.
- **Cestina doppioni chiede meno:** non chiede più ogni volta se usare il cestino o la cartella *TRASH*. Confermi una volta e i doppioni vanno nel cestino. Dove il cestino non c'è (NAS, dischi di rete) vanno nella cartella *TRASH*, se l'hai abilitata nelle *Opzioni*; se no il programma chiede cosa fare.
- **Opzioni, nuovo riquadro *Cestino*:** le due scelte sul cestino (cancellare gli originali, usare la cartella *TRASH*) erano nascoste fra quelle della conversione.
- **Ogni libreria per conto suo:** i doppioni si cercano solo dentro ogni libreria. Prima lo stesso fumetto in due librerie risultava doppione, e *Cestina doppioni* poteva toglierlo da una delle due.
- **Ricerca online, il tuo testo resta:** quello che scrivi nel campo di ricerca ora resta uguale quando cambi fonte. Se non lo tocchi, ogni fonte ha ancora la sua proposta; svuota il campo e cambia fonte per riaverla.
- **ISBN sbagliato:** se una cifra è sbagliata o manca, ora il programma te lo dice invece di cercarlo come testo normale.
- ***Mettila come copertina principale* segue un'opzione:** in *Opzioni → Info e rinomina* scegli se parte accesa o spenta. La casella sotto la copertina vale solo per quel fumetto: non ricorda più l'ultimo stato.
- **Corretto:** nelle finestre molto strette poteva restare una striscia vuota accanto alle copertine della Libreria.

## [4.6.0] — 2026-12-28

- **Online search inside *Info and rename*:** it no longer opens in a separate window, it takes the place of the fields. On the left the list of comics stays in view, on the right you see both covers: the file's one (green) and the one found (yellow). If you take it and turn on *Use as main cover* it becomes green, and the file's one turns grey and says which page it moves to. *Back to the fields* (or Esc) closes only the search. Everything adapts to small monitors.
- **Covers for PDFs, CBRs and folders too:** they wait together with the info and go into the new CBZ with *Save info, convert and move ▸*, from page 2 on or in front. Before, they were dropped.
- **Library and Workshop with the same width:** the window no longer changes width between the two, or with few comics. It is a little wider: one more cover per row in the Library (9 with medium thumbnails), up to 8 comics per row in the Workshop. On smaller screens it uses the room there is. In the Library the window height is no longer locked, so you can also resize it.

- **Ricerca online dentro *Info e rinomina*:** non si apre più in una finestra a parte, prende il posto dei campi. A sinistra resta l'elenco dei fumetti, a destra si vedono tutte e due le copertine: quella del file (verde) e quella trovata (gialla). Se la prendi e accendi *Mettila come copertina principale* diventa verde, e quella del file diventa grigia e dice a che pagina va. *Torna ai campi* (o Esc) chiude solo la ricerca. Tutto si adatta ai monitor piccoli.
- **Copertine anche per PDF, CBR e cartelle:** aspettano insieme alle info ed entrano nel CBZ nuovo con *Salva dati, converti e sposta ▸*, dalla pagina 2 in poi o davanti. Prima andavano perse.
- **Libreria e Officina larghe uguali:** la finestra non cambia più larghezza fra le due, né con pochi fumetti. È un po' più larga: una copertina in più per riga nella Libreria (9 con le miniature medie), fino a 8 fumetti per riga in Officina. Sugli schermi più piccoli usa lo spazio che c'è. Nella Libreria l'altezza della finestra non è più bloccata: puoi anche ridimensionarla.

## [4.5.0] — 2026-12-28

- **Alternate covers from ComicVine and Metron:** in the online search, arrows under the cover browse all the images the source has for the issue; which source has more depends on the issue (Metron has 74 for *Absolute Batman* 1, ComicVine none). *Take all* or *Take selected* adds them when you save (CBZ only); press again to remove them. They go after the first page, from page 2 on; with *Use as main cover* the one you are viewing becomes the first page. The comic's own cover always stays. ComicVine doesn't tell covers from inside pages, so have a look before taking them all. *Take selected* and *Use as main cover* work with every source that has a cover, and replace the old *Also use the cover* checkbox. With *Apply automatically…* on, the program moves to the next comic before you can choose the covers: a note under the checkbox now says so.
- **Fixed:** a cover you added now comes first even in comics whose pages start with `000.jpg`, and it is no longer lost if you rename the file before saving. An image that didn't download properly never ends up in the comic.
- **Fixed (ComicVine):** with the year in the search, a no. 1 could be missing, or a later edition could come up instead: "Absolute Batman 1 (2024)" gave the 2025 volumes.
- **Welcome window:** the checkbox is now called *Show at every startup*. If you turn it off, the window still comes back after an update and once every 6 to 12 starts. Its picture no longer has Italian text: it is the same for every language.
- **Safer covers:** covers are added to a copy, checked before it replaces the comic: if the program is killed or the network drive disconnects halfway, your comic is still whole. In a comic already in WebP the new covers are converted to WebP too, with the quality and size chosen in *Options*.
- **Bigger covers in the online search:** the cover takes much more room and grows with the window, which now opens taller. The help line under the source is no longer cut off.
- **Clearer message after *Save* in *Pages*:** it now says the comic was saved with the edited pages, not "repaired".
- **Fixed (Windows), USB sticks and memory cards:** they usually have no trash, and Windows could delete for good, without saying so, what the program moved to it. Now they work like network drives: the file goes to the *TRASH* folder, if you enabled it, or stays where it is.
- **Fixed (Windows):** *Move to trash* on a folder of the Library's tree gave the trash a path it couldn't find, and went through only on the second try.
- **Fixed, log sent to the developer:** your user name is now also hidden in the paths of external drives on Linux (`/media/<name>`), and the window always shows the whole error.
- **Fixed:** closing the program during *Export EPUB* no longer leaves a half-written file; moving a folder to the trash no longer takes the Library back to the start when the open folder has a similar name.

- **Copertine alternative da ComicVine e Metron:** nella ricerca online le frecce sotto la copertina sfogliano tutte le immagini che la fonte ha per l'albo; chi ne ha di più dipende dall'albo (per *Absolute Batman* 1 Metron ne ha 74, ComicVine nessuna). *Prendi tutte* o *Prendi selezionata* le aggiunge quando salvi (solo CBZ); premi di nuovo per toglierle. Vanno dopo la prima pagina, dalla 2 in poi; con *Mettila come copertina principale* quella che stai vedendo diventa la prima pagina. La copertina del fumetto resta sempre. ComicVine non distingue le copertine dalle pagine interne: dai un'occhiata prima di prenderle tutte. *Prendi selezionata* e *Mettila come copertina principale* valgono per ogni fonte che ha la copertina, e sostituiscono la vecchia casella *Prendi anche la copertina*. Con *Applica da solo…* accesa il programma passa al fumetto dopo prima che tu possa scegliere le copertine: ora lo dice un avviso sotto la casella.
- **Corretto:** la copertina aggiunta ora viene prima anche nei fumetti con le pagine che iniziano da `000.jpg`, e non si perde più se rinomini il file prima di salvare. Un'immagine scaricata male non finisce mai nel fumetto.
- **Corretto (ComicVine):** con l'anno nella ricerca un numero 1 poteva mancare, o al suo posto usciva un'edizione successiva: «Absolute Batman 1 (2024)» dava i volumi del 2025.
- **Finestra di benvenuto:** la casella ora si chiama *Mostra a ogni avvio*. Se la spegni, la finestra torna comunque dopo un aggiornamento e una volta ogni 6-12 avvii. L'immagine non ha più il testo in italiano: è uguale per tutte le lingue.
- **Copertine più sicure:** le copertine si aggiungono a una copia, controllata prima che prenda il posto del fumetto: se il programma viene chiuso di colpo o il disco di rete si stacca a metà, il fumetto resta intero. In un fumetto già in WebP anche le copertine nuove diventano WebP, con la qualità e la dimensione scelte nelle *Opzioni*.
- **Copertine più grandi nella ricerca online:** la copertina ha molto più spazio e cresce con la finestra, che ora si apre più alta. La riga di aiuto sotto la fonte non è più tagliata.
- **Messaggio più chiaro dopo *Salva* in *Pagine*:** ora dice che il fumetto è stato salvato con le pagine modificate, non «riparato».
- **Corretto (Windows), chiavette USB e schede di memoria:** di solito non hanno il cestino, e Windows poteva cancellare per sempre, senza dirlo, quello che il programma ci metteva. Ora valgono come i dischi di rete: il file va nella cartella *TRASH*, se l'hai abilitata, o resta dov'è.
- **Corretto (Windows):** *Sposta nel cestino* su una cartella dell'albero della Libreria dava al cestino un percorso che non trovava, e riusciva solo al secondo tentativo.
- **Corretto, log mandato allo sviluppatore:** il tuo nome utente è nascosto anche nei percorsi dei dischi esterni di Linux (`/media/<nome>`), e la finestra mostra sempre l'errore intero.
- **Corretto:** chiudere il programma durante *Esporta EPUB* non lascia più un file a metà; mettere una cartella nel cestino non riporta più la Libreria all'inizio se quella aperta ha un nome simile.

## [4.4.1] — 2026-12-26

- **Duplicates in a TRASH folder:** *Trash duplicates* can also move them to a *TRASH* folder inside the library, with the same subfolders. The program no longer checks that folder, you empty it whenever you like, and the History undoes the move. It also works on network drives (NAS) on Windows, which have no trash: there you can also delete the duplicates forever, and before each one the program checks that the copy that stays is intact, has no fewer pages and is not the same file. At the first start the program offers to enable the folder for everything it removes where there is no trash, also the originals after a conversion (then in *Options*). Remember to empty it after checking it.

- **Doppioni in una cartella TRASH:** *Cestina doppioni* può anche spostarli in una cartella *TRASH* dentro la libreria, con le stesse sottocartelle. Il programma non la controlla più, la svuoti tu quando vuoi, e la Cronologia annulla lo spostamento. Funziona anche sui dischi di rete (NAS) di Windows, che non hanno il cestino: lì i doppioni si possono anche cancellare per sempre, e prima di ognuno il programma controlla che la copia che resta sia integra, non abbia meno pagine e non sia lo stesso file. Al primo avvio il programma propone di abilitare la cartella per tutto quello che toglie dove il cestino non c'è, anche gli originali dopo una conversione (poi nelle *Opzioni*). Ricordati di svuotarla dopo averla controllata.

## [4.4.0] — 2026-12-26

- **Search by ISBN:** type or paste the ISBN of a volume in the search field (10 or 13 digits, with or without hyphens), whatever source is selected. Series, title, publisher, year and authors come from SBN, the catalog of Italian libraries; series and number from the ComicsBox pages already on disk, when the comic is there. Books published in Italy only: newsstand issues have no ISBN.
- **Search author…** (ComicsBox, ComicVine, Metron, AniList, MangaDex and Manga Passion): type a name and choose among the author's works; if more than one author matches, choose who first. On ComicVine and Metron you get the series, then only the issues made by that author; on Manga Passion the edition, then the volume. On Metron, if the file name has series and number, that issue is found at once. The work most like your file is on top, and the last name is proposed again for the next comic.
- **ComicsBox, author links:** paste the link of an author (`comicsbox.it/autore/…`) in the search to get all the works ComicsBox lists, once each, with publisher and date; the one most like your file is on top. It takes one request, the next comics in a row reuse the list, and the works stay on disk for later searches by title. Foreign originals also published in Italy show only the Italian edition.
- **Only the CBR files:** the new *CBR only* filter in the Library shows the CBR and RAR files of the open folder and its subfolders, so *Actions* applies only to them. In the work list, when there are other formats too, *Select CBR* picks just those.
- **How far along it is:** with more than one comic, the progress message starts with the comic it is on, for example "[3/120]".
- **New *GTIN* field** in *Info and rename*: it holds the ISBN, in the standard ComicInfo.xml field.
- **Windows, *Update app* does it all:** it downloads the new version, checks it, replaces the program folder and restarts it. Your own files in the folder stay; if something goes wrong the previous version comes back. It works from this version on: to get here from an older one, download the zip by hand once more.
- **Mac, *Update app*:** it now looks for the latest release that has the `.dmg` for your processor, instead of announcing versions that didn't come out for Mac.
- **Fixed, *Apply automatically…*:** it now also works with issues of a line, whose number isn't in the file name: "100% Panini Comics - Red Sonja 7 Rinascita" is recognized as no. 34 of the line, by its whole title and volume, even when the file numbers the line differently. When in doubt it still stops and you choose.
- **Fixed (ComicsBox), *Keep trying…*:** the option was on but didn't count from the second comic on, when results come from the disk: the issue's details gave up after a few refusals. Now it always counts, the preview shows how many seconds are left, and choosing the issue again retries. The countdown also shows during a search.
- **Fixed, order of the results:** a subtitle in brackets now counts, and so does a small typo: for "Terminal City (Aerial Grafitti) 1" the first result is "Terminal City: Aerial Graffiti #1", not the issues of the main series.
- **Fixed, file names full of extras:** on ComicVine an issue is now found by series and number even without the year ("Action Comics 1052" gave 50 results, none of them right), and "Batman 001 (2016)" gives that Batman first. On Metron and Grand Comics Database too, dots instead of spaces, "(of 06)", "v1", dates such as "(2023-01)" and a title after the number no longer get in the way; Grand Comics Database picks the series that was running in that year.
- **Fixed (Windows):** after 2 MB the log stopped being written, so long jobs (thousands of comics) left no trace of how they ended. The log sent to the developer now also covers the part just archived.
- **Fixed:** the window no longer gets wider and narrower for an instant when the Library is refreshed, for example after moving comics.

- **Ricerca per ISBN:** scrivi o incolla l'ISBN di un volume nel campo di ricerca (10 o 13 cifre, con o senza trattini), con qualunque fonte. Serie, titolo, editore, anno e autori arrivano da SBN, il catalogo delle biblioteche italiane; serie e numero dalle pagine di ComicsBox già sul disco, se l'albo c'è. Solo volumi pubblicati in Italia: gli albi da edicola non hanno l'ISBN.
- **Cerca autore…** (ComicsBox, ComicVine, Metron, AniList, MangaDex e Manga Passion): scrivi un nome e scegli fra le opere dell'autore; se gli autori trovati sono più di uno, prima scegli chi. Su ComicVine e Metron compaiono le serie, poi solo gli albi fatti da quell'autore; su Manga Passion l'edizione, poi il volume. Su Metron, se il nome del file ha serie e numero, trova subito quell'albo. In cima c'è l'opera più simile al tuo file, e al fumetto dopo l'ultimo nome è già proposto.
- **ComicsBox, link degli autori:** incolla nella ricerca il link di un autore (`comicsbox.it/autore/…`) per avere tutte le opere catalogate da ComicsBox, una volta sola, con editore e data; in cima quella che somiglia di più al tuo file. Basta una richiesta, i fumetti dopo riusano l'elenco, e le opere restano sul disco per le ricerche per titolo. Degli originali stranieri usciti anche in Italia resta solo l'edizione italiana.
- **Solo i CBR:** il nuovo filtro *Solo CBR* della Libreria mostra i CBR e i RAR della cartella aperta e delle sue sottocartelle, così le *Azioni* valgono solo per loro. Nella lista di lavoro, se ci sono anche altri formati, *Seleziona CBR* sceglie solo quelli.
- **A che punto è:** con più di un fumetto, il messaggio di avanzamento comincia con il fumetto a cui è arrivato, per esempio «[3/120]».
- **Nuovo campo *GTIN*** in *Info e rinomina*: contiene l'ISBN, nel campo standard di ComicInfo.xml.
- **Windows, *Aggiorna app* fa tutto da solo:** scarica la versione nuova, la controlla, sostituisce la cartella del programma e lo riavvia. I tuoi file nella cartella restano; se qualcosa va storto torna la versione di prima. Vale da questa versione in poi: per arrivarci da una più vecchia, scarica ancora una volta lo zip a mano.
- **Mac, *Aggiorna app*:** ora cerca l'ultima release che ha il `.dmg` per il tuo processore, invece di annunciare versioni non uscite per Mac.
- **Corretto, *Applica da solo*:** ora funziona anche con gli albi di una collana, che nel nome del file non hanno il numero vero: «100% Panini Comics - Red Sonja 7 Rinascita» è riconosciuto come il n. 34 della collana, dal titolo intero e dal volume, anche se il file numera la collana in un altro modo. Nel dubbio si ferma ancora e scegli tu.
- **Corretto (ComicsBox), *Insisti fino alla fine…*:** l'opzione era accesa ma dal secondo fumetto in poi, coi risultati dal disco, non contava: i dettagli dell'albo si arrendevano dopo pochi rifiuti. Ora vale sempre, l'anteprima dice fra quanti secondi riprova, e riscegliendo l'albo si riprova. Il conto alla rovescia si vede anche durante una ricerca.
- **Corretto, ordine dei risultati:** ora conta anche il sottotitolo fra parentesi, e un piccolo errore di battitura non pesa: per «Terminal City (Aerial Grafitti) 1» il primo risultato è «Terminal City: Aerial Graffiti #1», non gli albi della serie principale.
- **Corretto, nomi di file pieni di aggiunte:** su ComicVine l'albo si trova da serie e numero anche senza l'anno («Action Comics 1052» dava 50 risultati, nessuno giusto), e «Batman 001 (2016)» dà per primo quel Batman. Anche su Metron e Grand Comics Database i punti al posto degli spazi, «(of 06)», «v1», le date come «(2023-01)» e un titolo dopo il numero non danno più fastidio; Grand Comics Database sceglie la serie in corso in quell'anno.
- **Corretto (Windows):** superati i 2 MB il log smetteva di essere scritto, e dei lavori lunghi (migliaia di fumetti) non si sapeva come erano finiti. Il log inviato allo sviluppatore ora comprende anche la parte appena archiviata.
- **Corretto:** la finestra non si allarga e si stringe più per un attimo quando la Libreria si aggiorna, per esempio dopo aver spostato dei fumetti.

## [4.3.2] — 2026-12-26

- **Faster:** *Convert to grayscale* now prepares several pages at once, like WebP and JPG already did: about 6 times faster on a 16-core PC with WebP pages. The same goes for the *grayscale* option when repairing. The pages come out identical.
- **Faster:** *Export EPUB* also works on several pages at once, about twice as fast with WebP pages.

- **Più veloce:** *Converti in scala di grigi* ora prepara più pagine insieme, come già facevano WebP e JPG: circa 6 volte più veloce su un PC con 16 core e pagine WebP. Vale anche per l'opzione *scala di grigi* quando si ripara. Le pagine escono identiche.
- **Più veloce:** anche *Esporta EPUB* lavora su più pagine insieme, circa il doppio più veloce con le pagine WebP.

## [4.3.1] — 2026-12-26

- **Fixed (ComicsBox):** with several comics in a row, the search proposed the previous comic for the next one. Now each comic is looked up on disk by itself, without going to the website, and an old result that has nothing to do with it is no longer selected.
- **ComicsBox, more precise:** the disk search uses the whole file name, year included, even when it is written with underscores.

- **Corretto (ComicsBox):** con più fumetti di fila, la ricerca riproponeva al fumetto dopo quello precedente. Ora ogni fumetto si cerca da solo sul disco, senza andare sul sito, e un vecchio risultato che non c'entra non è più selezionato.
- **ComicsBox, più preciso:** la ricerca sul disco usa tutto il nome del file, anno compreso, anche se è scritto con i trattini bassi.

## [4.3.0] — 2026-12-26

- **ComicsBox, disk first:** the search looks first in the ComicsBox pages already saved on disk (however old), by series, issue title and number, even with a partial match. The website is contacted only if nothing is found, or with the new *Search the website* button.
- **ComicsBox, choose the issue:** selecting a series opens the list of its saved issues with number, title and date; the one most like the file is already selected, and *Filter the results* works there too. If the issue is not on disk it says so instead of selecting a random one, and *Read all issues from the website* gets the missing ones.
- **ComicsBox, titles:** the issues of a series now show their title and date, not just the number (`100% Panini Comics # 380 - Cutting Edge, vol 2`).

- **ComicsBox, prima il disco:** la ricerca guarda prima le pagine di ComicsBox già salvate sul disco (di qualunque età), per serie, titolo e numero dell'albo, anche con una corrispondenza parziale. Va sul sito solo se non trova niente, o con il nuovo pulsante *Cerca sul sito*.
- **ComicsBox, scelta del numero:** selezionando una serie si apre l'elenco dei suoi albi salvati con numero, titolo e data; il più simile al file è già selezionato, e *Filtra i risultati* vale anche lì. Se l'albo del file non è sul disco lo dice, invece di selezionarne uno a caso, e *Leggi tutti i numeri dal sito* scarica quelli che mancano.
- **ComicsBox, titoli:** gli albi di una serie ora mostrano titolo e data, non solo il numero (`100% Panini Comics # 380 - Cutting Edge, vol 2`).

## [4.2.5] — 2026-12-25

- **Fixed (Windows):** opening a subfolder of the library, its comics could lose the green ✓ for the info, their status and the duplicate mark: the same folder was written in two ways (`C:/…` and `C:\…`).
- **Tests:** they now all run on Windows too, at every release.

- **Corretto (Windows):** aprendo una sottocartella della libreria, i suoi fumetti potevano perdere il bollino verde ✓ delle info, lo stato e il segno di doppione: la stessa cartella era scritta in due modi (`C:/…` e `C:\…`).
- **Test:** ora girano tutti anche su Windows, a ogni release.

## [4.2.4] — 2026-12-25

- **Fixed:** repairing or converting a `.cbz` in place, if the new file could not take the name of the old one (on Windows, an antivirus holding it open), could lose both when *delete the originals* was on. Now the old file is replaced in a single step; with the trash, the new comic is kept and a message says where it is.
- **Fixed:** PDF pages whose image is stored rotated or upside down came out crooked in the CBZ.
- **Fixed:** two different comics with the same file name (*Batman 001* of 1940 and of 2011) in the same folder were marked as duplicates. If their info differs in series, number, year, volume or publisher, they no longer are.
- **Fixed:** stopping a full check of the library could mark a healthy CBR as damaged, and so could a very large one on a slow or network disk. Now they stay «not checked».
- **Fixed:** a file name such as `Vol 1²3.cbz` could stop the whole list from opening; pages whose name starts with `@` or `-` had no cover.
- **Faster:** with thousands of comics the Library no longer freezes at every search or filter: the covers after the first ones arrive a few at a time.
- **Clearer:** in *Info and rename*, the *after* and *up to* boxes of *Extract from filename* are on their own row, wide enough to read, and the column with the file names is wider. The window also opens taller, when the screen allows it.
- **Cleaner:** thumbnails not used for 90 days are removed; the *What's new* button opens this page.

- **Corretto:** riparando o convertendo un `.cbz` sul posto, se il file nuovo non riusciva a prendere il nome del vecchio (su Windows, un antivirus che lo tiene aperto), con *cancella gli originali* acceso si potevano perdere tutti e due. Ora il vecchio si sostituisce in un colpo solo; con il cestino, il fumetto nuovo resta e un messaggio dice dov'è.
- **Corretto:** le pagine dei PDF con l'immagine salvata coricata o capovolta uscivano storte nel CBZ.
- **Corretto:** due fumetti diversi con lo stesso nome (*Batman 001* del 1940 e del 2011) nella stessa cartella risultavano doppioni. Se le info dicono serie, numero, anno, volume o editore diversi, non più.
- **Corretto:** fermare il controllo completo della libreria poteva segnare come danneggiato un CBR sano, e così uno molto grande su un disco lento o di rete. Ora restano «non controllati».
- **Corretto:** un nome come `Vol 1²3.cbz` poteva impedire di aprire tutto l'elenco; le pagine col nome che inizia con `@` o `-` restavano senza copertina.
- **Più veloce:** con migliaia di fumetti la Libreria non si blocca più a ogni ricerca o filtro: le copertine dopo le prime arrivano un po' alla volta.
- **Più chiaro:** in *Info e rinomina*, le caselle *dopo* e *fino a* di *Estrazione dal nome* hanno una riga loro e si leggono, e la colonna con i nomi dei file è più larga. La finestra si apre anche più alta, se lo schermo lo permette.
- **Più pulito:** le miniature non usate da 90 giorni si tolgono; il pulsante *Novità* apre questa pagina.

## [4.2.3] — 2026-12-24

- **Fixed (Windows):** with WinRAR installed, a CBR with accented letters in its folders or pages could have no cover and show the «send the log» window. The page list now comes from the included 7-Zip, which reads those names correctly.
- **Fixed (Windows):** choosing a folder or a file no longer fills the log with thousands of false «fatal exception» lines.

- **Corretto (Windows):** con WinRAR installato, un CBR con lettere accentate nelle cartelle o nelle pagine poteva restare senza copertina e far comparire la finestra per inviare il log. L'elenco delle pagine ora lo legge il 7-Zip incluso, che capisce quei nomi.
- **Corretto (Windows):** scegliendo una cartella o un file il log non si riempie più di migliaia di false righe «fatal exception».

## [4.2.2] — 2026-12-24

- **Fixed:** *Save info, convert and move*, with a comic that was already fine and no library to move it to, closed the window and removed the comic from the list without a word. Now a message says that there was nothing to convert and that the comic stayed in its folder, with a button to open the Options; the comic stays in the list, and moves right away if you create the library and turn on moving.

- **Corretto:** *Salva dati, converti e sposta*, con un fumetto già a posto e nessuna libreria dove spostarlo, chiudeva la finestra e toglieva il fumetto dalla lista senza dire niente. Ora un avviso spiega che non c'era niente da convertire e che il fumetto è rimasto nella sua cartella, con un pulsante per aprire le Opzioni; il fumetto resta nella lista, e si sposta subito se crei la libreria e accendi lo spostamento.

## [4.2.1] — 2026-12-24

- **Fixed:** on Windows, on macOS and on Linux without `lsar`, a CBR or CBZ cut short by an interrupted download was rejected as unreadable. Now it can be imported, and *Repair* recovers the pages that are left, as it already did elsewhere.

- **Corretto:** su Windows, su macOS e su Linux senza `lsar`, un CBR o CBZ troncato da un download interrotto veniva scartato come illeggibile. Ora si importa, e *Ripara* recupera le pagine rimaste, come già succedeva altrove.

## [4.2.0] — 2026-12-24

- **New:** *Convert to JPG* in *ACTIONS* and in the right-click menu, in the Library and in the Workshop, next to *Convert to WebP*: one format for all the pages, for readers that can't open WebP or comics with mixed image formats. Same quality, *Read on* size and grayscale as WebP; pages already in JPG are copied as they are. These comics then count as converted: they go back to WebP only if you select them and choose *Convert to WebP*.
- **New:** `--jpg` on the command line.
- **macOS:** the app can now be built on GitHub, by hand (*Actions → macOS*).

- **Nuovo:** *Converti in JPG* in *AZIONI* e nel menu del tasto destro, in Libreria e in Officina, vicino a *Converti WebP*: un formato solo per tutte le pagine, per i lettori che non aprono il WebP o per i fumetti con immagini in formati diversi. Stessa qualità, misura *Leggi su* e scala di grigi del WebP; le pagine già in JPG si copiano come sono. Questi fumetti poi contano come convertiti: tornano in WebP solo se li selezioni e scegli *Converti WebP*.
- **Nuovo:** `--jpg` da riga di comando.
- **macOS:** l'app si può compilare su GitHub, a mano (*Actions → macOS*).

## [4.1.1] — 2026-12-23

- **Fixed:** the *StoryArc* suggested by ComicsBox no longer includes the volume or the number: «Daredevil, vol 2: …» and «Amazing Spider-Man 10: …» become «Daredevil» and «Amazing Spider-Man». It is suggested only when it says something more than the series: «The Goon» in *100% Panini Comics* yes, «Conan il Barbaro» in *Conan il Barbaro* no.
- **New:** *Stop the search* button under *Search*, for all the sources. On ComicsBox the issues already read stay in the list.
- **Fixed:** closing the search window while ComicsBox was making it wait no longer shows the «Download stopped» error.

- **Corretto:** lo *StoryArc* proposto da ComicsBox non ha più il volume né il numero: «Daredevil, vol 2: …» e «Amazing Spider-Man 10: …» diventano «Daredevil» e «Amazing Spider-Man». Viene proposto solo quando dice qualcosa in più della serie: «The Goon» in *100% Panini Comics* sì, «Conan il Barbaro» in *Conan il Barbaro* no.
- **Nuovo:** pulsante *Ferma la ricerca* sotto *Cerca*, per tutte le fonti. Su ComicsBox gli albi già letti restano nell'elenco.
- **Corretto:** chiudendo la ricerca mentre ComicsBox faceva aspettare non compare più l'errore «Download fermato».

## [4.1.0] — 2026-12-23

- **New:** **winter theme**, on by itself from December to February: midnight blue, ice and gold, with snow on the title, the empty Library and the empty list. From December 1 to January 6 it also has the lights and the Santa hats. In *Options → Appearance* you can keep it all year (*Winter*) or never (*Classic*); the change shows at the next start.
- **Improved:** all the texts were reviewed in English, Brazilian Portuguese, Spanish, French and German: about 360 corrections, with more natural sentences, consistent terms and shorter buttons.
- **Fixed:** the notice before the full check named a button that does not exist («Stop check»): it is «Stop».
- The log sent to the developer has date, time and version in its file name.
- **Fixed:** in the page editor, deleting a page while the thumbnails were loading caused an endless error.
- **Fixed:** photos with a rotation written in their EXIF data came out sideways after the conversion (WebP, grayscale, EPUB).
- **Fixed, command line:** permanent deletion chosen in the *Options* also applied without `--delete-originals`; unreadable or missing files now end with exit code 1 and are in the report; `--output-dir` keeps the subfolders with relative paths too, can be inside the source folder, and a comic already done is no longer copied again at every run.
- **Fixed:** an unexpected error during a check left it «in progress» until the restart; the program no longer closes while it is saving a comic or moving files, and the windows wait while files are being moved.

- **Nuovo:** **tema invernale**, che si accende da solo da dicembre a febbraio: blu notte, ghiaccio e oro, con la neve sul titolo, sulla Libreria vuota e sulla lista vuota. Dal 1° dicembre al 6 gennaio ha anche lucine e cappellini. In *Opzioni → Aspetto* si può tenere tutto l'anno (*Invernale*) o mai (*Classico*); il cambio si vede dal prossimo avvio.
- **Migliorato:** riletti tutti i testi in inglese, portoghese brasiliano, spagnolo, francese e tedesco: circa 360 correzioni, con frasi più naturali, termini coerenti e pulsanti più corti.
- **Corretto:** l'avviso prima del controllo completo nominava un pulsante che non esiste («Ferma controllo»): si chiama «Ferma».
- Il log inviato allo sviluppatore ha data, ora e versione nel nome del file.
- **Corretto:** nell'editor delle pagine, togliere una pagina mentre si caricavano le miniature dava un errore senza fine.
- **Corretto:** le foto con la rotazione scritta nei dati EXIF uscivano girate dalla conversione (WebP, scala di grigi, EPUB).
- **Corretto, riga di comando:** la cancellazione definitiva scelta nelle *Opzioni* valeva anche senza `--delete-originals`; i file illeggibili o inesistenti ora danno codice di uscita 1 e sono nel rapporto; `--output-dir` tiene le sottocartelle anche con percorsi relativi, può stare dentro la cartella di partenza, e un fumetto già fatto non viene più copiato di nuovo a ogni lancio.
- **Corretto:** un errore imprevisto durante un controllo lo lasciava «in corso» fino al riavvio; il programma non si chiude più mentre salva un fumetto o sposta dei file, e durante gli spostamenti le finestre aspettano.

## [4.0.0] — 2026-12-22

- **New:** the program is also in **Brazilian Portuguese, Spanish, French and German**, besides Italian and English. The language is chosen at the first start (the system's one is already highlighted) and later in *Options → Language*; a text missing in a language is shown in English.
- **New:** the standard buttons and windows (Yes, No, Cancel, choosing files) follow the chosen language too.
- **New:** in the online search *Grand Comics Database* looks for the editions of your language's country (Italy, USA, Brazil, Spain, France, Germany), and in every country when there are none; translators no longer end up among the writers, and the publisher is the usual name («Panini Deutschland», not the legal one). The series already searched stay saved for a day, because the site limits the requests: 30 an hour, or 2000 a day with a free account (user and password in *Options → Online search*, optional). *Metron* now has two separate fields too. The hints inside empty fields are now readable.
- **New source:** *MangaDex*, manga title and plot in your language, when available. No key.
- **New source:** *Manga Passion*, manga published in Germany, volume by volume. No key.
- **Fixed:** Grand Comics Database covers were not shown, and with common names (e.g. Batman) only the first 50 series in alphabetical order were searched.
- The README is in all six languages too, with up-to-date screenshots.
- The *Language* field in *Info and rename* also accepts «Português», «Español», «Français» and «Deutsch».
- **Fixed:** in English, the button in the *Rename history* said «Cancel» instead of «Undo»; «No cover» in *Info and rename* was still in Italian.

- **Nuovo:** il programma è anche in **portoghese brasiliano, spagnolo, francese e tedesco**, oltre a italiano e inglese. La lingua si sceglie al primo avvio (quella del sistema è già evidenziata) e poi in *Opzioni → Lingua*; un testo che manca in una lingua si vede in inglese.
- **Nuovo:** anche i pulsanti e le finestre standard (Sì, No, Annulla, scelta dei file) seguono la lingua scelta.
- **Nuovo:** nella ricerca online *Grand Comics Database* cerca le edizioni del paese della tua lingua (Italia, USA, Brasile, Spagna, Francia, Germania), e in tutti i paesi quando lì non ce ne sono; i traduttori non finiscono più fra gli sceneggiatori, e l'editore è il nome comune («Panini Deutschland», non la ragione sociale). Le serie già cercate restano salvate per un giorno, perché il sito limita le richieste: 30 all'ora, o 2000 al giorno con un account gratuito (utente e password in *Opzioni → Ricerca online*, facoltativi). Anche *Metron* ora ha i due campi separati. I suggerimenti dentro i campi vuoti ora si leggono.
- **Fonte nuova:** *MangaDex*, titolo e trama dei manga nella tua lingua, quando ci sono. Senza chiave.
- **Fonte nuova:** *Manga Passion*, manga pubblicati in Germania, volume per volume. Senza chiave.
- **Corretto:** le copertine di Grand Comics Database non si vedevano, e con i nomi comuni (es. Batman) si cercava solo fra le prime 50 serie in ordine alfabetico.
- Anche il README è in tutte e sei le lingue, con le schermate aggiornate.
- Il campo *Lingua* in *Info e rinomina* accetta anche «Português», «Español», «Français» e «Deutsch».
- **Corretto:** in inglese il pulsante della *Cronologia rinomine* diceva «Cancel» invece di «Undo»; «Nessuna copertina» in *Info e rinomina* restava in italiano.

## [3.19.0] — 2026-12-21

- **New:** *Keep trying until the whole series is read* in the ComicsBox search: when the site refuses, the program waits 30 seconds, then 45, then 30… and tries again until the series is complete, instead of giving up after two attempts. The series box shows «trying again in N s». It stops when you close the search window.
- **New:** *Also download the page of every issue in the series*: after a series pasted as a link, the page of each issue (creators, plot) is downloaded and saved, with the same waits, so applying the info to the whole series afterwards is immediate. Progress «Issue pages 37 of 190» with a *Stop* button; it goes on only while the search window is open and resumes from the missing pages next time.
- Both boxes are shown only for ComicsBox and remembered; the first time you turn one on, a warning explains the risks (a long time, and ComicsBox could block your address for a while), with *Don't show this warning again*.
- **Fixed:** in English, *Search* with a source whose key is missing (e.g. ComicVine) crashed instead of opening *Options → Online search*.
- **Fixed:** in English the end-of-work summary still showed a few Italian words: «(generale)», «… esiste già» and the pages of a recovered comic («12/30 pagine»).

- **Nuovo:** *Insisti fino alla fine della serie* nella ricerca su ComicsBox: quando il sito rifiuta, il programma aspetta 30 secondi, poi 45, poi 30… e riprova finché la serie non è completa, invece di arrendersi dopo due tentativi. Il riquadro della serie mostra «riprovo fra N s». Si ferma chiudendo la finestra di ricerca.
- **Nuovo:** *Scarica anche le schede di tutti gli albi della serie*: dopo una serie incollata come link si scarica e si salva la scheda di ogni albo (autori, trama), con le stesse attese, così poi applicare le info a tutta la serie è immediato. Avanzamento «Schede 37 di 190» con il pulsante *Stop*; va avanti solo con la finestra di ricerca aperta e la volta dopo riparte dalle schede mancanti.
- Le due caselle si vedono solo con ComicsBox e restano ricordate; la prima volta che se ne accende una, un avviso spiega i rischi (tanto tempo, e ComicsBox potrebbe bloccare il tuo indirizzo per un po'), con *Non mostrare più questo avviso*.
- **Corretto:** in inglese, *Cerca* con una fonte senza chiave (es. ComicVine) andava in crash invece di aprire *Opzioni → Ricerca online*.
- **Corretto:** in inglese il riepilogo di fine lavoro mostrava ancora qualche parola italiana: «(generale)», «… esiste già» e le pagine di un fumetto recuperato («12/30 pagine»).

## [3.18.1] — 2026-12-21

- **Fixed:** with a ComicsBox series link, when the site refused the next pages the window showed only the first 50 issues without saying why. Now it says how many pages of the series were read and to press *Search* again in a minute: the pages already read stay saved.
- **Changed:** ComicsBox requests are spaced a few seconds apart, so long series are refused less often.
- **Fixed:** a number followed by «%» in the file name is not the issue number: «100% Marvel 157» puts issue 157 first, not 100.

- **Corretto:** con il link di una serie di ComicsBox, quando il sito rifiutava le pagine dopo la prima la finestra mostrava solo i primi 50 albi senza dire perché. Ora dice quante pagine della serie sono state lette e di ripremere *Cerca* fra un minuto: le pagine già lette restano salvate.
- **Cambiato:** le richieste a ComicsBox sono distanziate di qualche secondo, così le serie lunghe vengono rifiutate meno spesso.
- **Corretto:** un numero seguito da «%» nel nome del file non è il numero dell'albo: «100% Marvel 157» mette in cima il 157, non il 100.

## [3.18.0] — 2026-12-20

- **New:** the Library grid shows the page count on every cover («N PAGES»), like the WORKSHOP cards. Pages are counted once per file in the background and saved, so archives are not opened again.
- **New:** ComicsBox suggests the *StoryArc* of an issue from its subtitle, for anthology series where different stories share one numbering: «Crisis on Infinite Earths, pt 3» → «Crisis on Infinite Earths», «The Witcher: …» → «The Witcher». Only when the subtitle looks like a saga (pt/part/vol./no. with a number, or a colon); you can always change it.
- **New:** *Trash duplicates* writes in the log every duplicate moved to the trash, with the copy that is kept, and at the end says how many went to the trash (they can be restored from there).
- **Changed:** ComicsBox pages that no longer change (issue pages, full pages of a series) stay saved on disk without expiry; only searches, the first page and the last, incomplete page of a series are checked again after a day, to find new issues. A 300-issue series pasted as a link costs 2 requests instead of 7 or more. Searches typed differently («Flash 04», «flash 4») reuse the same saved page.

- **Nuovo:** la griglia della Libreria mostra il numero di pagine su ogni copertina («N PAGINE»), come le card di OFFICINA. Le pagine si contano una volta per file, in sottofondo, e si salvano: gli archivi non si riaprono.
- **Nuovo:** ComicsBox propone la *StoryArc* di un albo dal suo sottotitolo, per le serie antologiche dove storie diverse condividono la numerazione: «Crisis on Infinite Earths, pt 3» → «Crisis on Infinite Earths», «The Witcher: …» → «The Witcher». Solo quando il sottotitolo sembra una saga (pt/parte/vol./n. con un numero, o i due punti); si può sempre cambiare.
- **Nuovo:** *Cestina doppioni* scrive nel log ogni doppione mandato nel cestino, con la copia che resta, e alla fine dice quanti sono finiti nel cestino (si recuperano da lì).
- **Cambiato:** le pagine di ComicsBox che non cambiano più (schede degli albi, pagine piene di una serie) restano salvate sul disco senza scadenza; dopo un giorno si ricontrollano solo le ricerche, la prima pagina e l'ultima, incompleta, di una serie, per trovare i numeri nuovi. Una serie da 300 albi incollata come link costa 2 richieste invece di 7 o più. Le ricerche scritte in modo diverso («Flash 04», «flash 4») riusano la stessa pagina salvata.

## [3.17.2] — 2026-12-19

- **Changed:** *Info and rename* opened on comics already in a library shows *Save info and convert ▸*: those comics are not moved, so the button no longer says «and move».

- **Cambiato:** *Info e rinomina* aperta su fumetti già in una libreria mostra *Salva dati e converti ▸*: quei fumetti non si spostano, quindi il pulsante non dice più «e sposta».

## [3.17.1] — 2026-12-19

- **New:** in the Library grid, comics that have their info (ComicInfo.xml) show a green ✓ badge in the top right corner of the cover, so the ones still to do stand out at a glance. The others say «without info (ComicInfo)» in their tooltip. Comics not yet checked and damaged ones have no badge.
- **Changed:** when an online search fails, the log now records the source, the search and the error shown in the warning.

- **Nuovo:** nella griglia della Libreria i fumetti che hanno le info (ComicInfo.xml) mostrano un bollino verde ✓ in alto a destra della copertina: quelli ancora da fare si riconoscono a colpo d'occhio. Gli altri lo dicono nel tooltip: «senza info (ComicInfo)». I fumetti non ancora controllati e quelli danneggiati non hanno il bollino.
- **Cambiato:** quando una ricerca online non riesce, il log ora scrive la fonte, la ricerca e l'errore mostrato nell'avviso.

## [3.17.0] — 2026-12-19

- **New:** *ACTIONS → Convert to grayscale* (Library, work list, card menu): every page of the chosen comics becomes black and white, color pages too, for e-ink readers. Each page keeps its format; same safety rules as *Repair* (new CBZ checked, then the original to the trash); nothing is moved into the library.
- **New:** *Options → Save black-and-white pages in grayscale (lighter), also when repairing*, off by default: pages saved in color that are really gray (as many manga scans) are stored in grayscale, when that makes them lighter. Pages with any color stay as they are.
- **New:** *Sort into folders* (the Library button and right click), *MOVE TO LIBRARY* in the work list and *ACTIONS → Put them all in the library* become a menu when there is more than one library: the open one first, then the others. Comics go into the chosen library, in the folders of its own pattern; undo from the History. Automatic moving is unchanged.
- **New:** conversions write their settings in the CBZ's ZIP comment, which readers don't show (quality, page size, grayscale). *Convert to WebP* and *Convert to grayscale* skip a comic already done with the same settings, or with a lower quality or a smaller size (doing it again would only lose quality), and the summary says how many. Comics converted before 3.17 have no settings: they are skipped only if all their pages are WebP within the chosen size and *Recompress* is off; with *Recompress* on they are recompressed as before.
- **New:** *Save report…* in the end-of-work summary: a JSON with totals and, for every comic, original, new file, result, pages expected and written, size and SHA-256.
- **New (command line):** `--output-dir FOLDER` writes the new CBZ files there, with the same subfolders, and leaves the originals untouched (no trash, no .bak). `--manifest FILE.json` writes the same report as the window, first to FILE.json.part and then renamed. `--grayscale` stores black-and-white pages in grayscale. A damaged archive that loses pages is saved as a new CBZ (NAME_1.cbz if the name is taken), its original stays where it is, and the run ends with exit code 3.
- **Fixed:** *Options* opened on a smaller second monitor was taller than the screen, with the title bar out of reach. Now it is never taller than the screen it opens on, and the rest scrolls.
- **Changed:** the *Save info and Convert ▸* button in *Info and rename* is now *Save info, convert and move ▸*: it also moves the comics into the open library (if *Options → Libraries* allows it). The option is now *«Save info, convert and move» puts the comics into the open library*.

- **Nuovo:** *AZIONI → Converti in scala di grigi* (Libreria, lista di lavoro, menu della card): tutte le pagine dei fumetti scelti diventano in bianco e nero, anche quelle a colori, per i lettori e-ink. Ogni pagina mantiene il suo formato; stesse garanzie di *Ripara* (CBZ nuovo verificato, poi l'originale nel cestino); niente spostamenti nella libreria.
- **Nuovo:** *Opzioni → Salva in scala di grigi le pagine in bianco e nero (più leggere), anche riparando*, spenta di base: le pagine salvate a colori ma in realtà grigie (come molte scansioni di manga) si salvano in scala di grigi, quando pesano meno. Le pagine con un po' di colore restano come sono.
- **Nuovo:** *Ordina in cartelle* (pulsante e tasto destro nella Libreria), *SPOSTA IN LIBRERIA* nella lista di lavoro e *AZIONI → Sistema tutti in libreria* diventano un menu quando le librerie sono più di una: prima quella aperta, poi le altre. I fumetti vanno nella libreria scelta, nelle cartelle del suo schema; si annulla dalla Cronologia. Lo spostamento automatico non cambia.
- **Nuovo:** le conversioni scrivono i loro parametri nel commento dello ZIP del CBZ, che i lettori non mostrano (qualità, misura delle pagine, scala di grigi). *Converti WebP* e *Converti in scala di grigi* saltano un fumetto già fatto con gli stessi parametri, o con una qualità più bassa o una misura più piccola (rifarlo toglierebbe solo qualità), e il riepilogo dice quanti. I fumetti convertiti prima della 3.17 non hanno i parametri: si saltano solo se le pagine sono tutte WebP entro la misura scelta e *Ricomprimi* è spento; con *Ricomprimi* acceso si ricomprimono come prima.
- **Nuovo:** *Salva rapporto…* nel riepilogo di fine lavoro: un JSON con i totali e, per ogni fumetto, originale, file nuovo, esito, pagine attese e scritte, dimensione e SHA-256.
- **Nuovo (riga di comando):** `--output-dir CARTELLA` scrive lì i CBZ nuovi, con le stesse sottocartelle, e lascia intatti gli originali (niente cestino, niente .bak). `--manifest FILE.json` scrive lo stesso rapporto della finestra, prima in FILE.json.part e poi rinominato. `--grayscale` salva in scala di grigi le pagine in bianco e nero. Un archivio rovinato che perde pagine si salva come CBZ nuovo (NOME_1.cbz se il nome è preso), il suo originale resta dov'è, e il comando esce con codice 3.
- **Corretto:** le *Opzioni* aperte su un secondo monitor più piccolo erano più alte dello schermo, con la barra del titolo irraggiungibile. Ora non superano mai l'altezza dello schermo su cui si aprono, e il resto scorre.
- **Cambiato:** il pulsante *Salva dati e Converti ▸* di *Info e rinomina* ora si chiama *Salva dati, converti e sposta ▸*: sposta anche i fumetti nella libreria aperta (se *Opzioni → Librerie* lo permette). L'opzione ora è *«Salva dati, converti e sposta» mette i fumetti nella libreria aperta*.

## [3.16.2] — 2026-12-19

- **Fixed:** online search results were sometimes sorted badly: with a whole series pasted as a link and another series still in memory, *Conan the Barbarian #1* could rank above *Flash #4* for «Flash 04». Now the series comes first (a result whose series is all in the file name or in the Series field), then the comic's number, taken from the file name even if the Number field holds another one. Words in brackets, like «(Panini Comics)», and articles and prepositions («il», «di», «the», «of»…) no longer count: this applies to every source, ComicVine included. The year still breaks ties.
- **Changed:** the search box starts without the scan version: «Flash 04 (Panini) [c2c] 1.0» searches «Flash 04». The log records, at DEBUG level, what each search was sorted by.

- **Corretto:** i risultati della ricerca online a volte erano ordinati male: con una serie intera incollata come link e un'altra serie ancora in memoria, *Conan il Barbaro #1* poteva finire sopra *Flash #4* per «Flash 04». Ora conta prima la serie (un risultato la cui serie sta tutta nel nome del file o nel campo Series), poi il numero del fumetto, preso dal nome del file anche se nel campo Number ce n'è un altro. Non contano più le parole tra parentesi, come «(Panini Comics)», né articoli e preposizioni («il», «di», «the», «of»…): vale per tutte le fonti, ComicVine compreso. L'anno decide ancora a parità.
- **Cambiato:** la casella di ricerca parte senza la versione della scansione: «Flash 04 (Panini) [c2c] 1.0» cerca «Flash 04». Il log registra, a livello DEBUG, con cosa è stata ordinata ogni ricerca.

## [3.16.1] — 2026-12-18

- **Fixed:** *Repair* and *Convert to WebP* from the work list moved the comics into the open library when *Options → Libraries* had automatic moving on: you wanted to convert, and they ended up in the library. Now comics move to the library only after *Save info and Convert* (the option is renamed *After «Save info and Convert», move the comics into the open library*); after a plain conversion they stay where they are, and the summary says so.
- **Changed:** the Library button *WORK ▸* is now *WORKSHOP ▸*: it opens the work list, where comics are repaired, converted and renamed before going into the library.
- **Changed:** on the comic cards of the work list, *Fix* is now *Actions*: it opens the same menu as the right click, for that comic only (repair, convert, info, EPUB…), instead of the repair-or-convert question. *Dupe* is now *Duplicate*.

- **Corretto:** *Ripara* e *Converti WebP* dalla lista di lavoro spostavano i fumetti nella libreria aperta quando in *Opzioni → Librerie* lo spostamento automatico era acceso: volevi convertire e finivano in libreria. Ora i fumetti si spostano nella libreria solo dopo *Salva dati e Converti* (l'opzione si chiama *Dopo «Salva dati e Converti», sposta i fumetti nella libreria aperta*); dopo una conversione semplice restano dove sono, e il riepilogo lo dice.
- **Cambiato:** il pulsante *LAVORO ▸* della Libreria ora si chiama *OFFICINA ▸*: apre la lista di lavoro, dove i fumetti si riparano, si convertono e si rinominano prima di entrare in libreria.
- **Cambiato:** sulle card della lista di lavoro *Fix* ora è *Azioni*: apre lo stesso menu del tasto destro, solo per quel fumetto (ripara, converti, info, EPUB…), invece della domanda ripara o converti. *Dupe* ora è *Doppione*.

## [3.16.0] — 2026-12-18

- **New:** **Suwayomi** libraries. In *Options → Libraries* each library has a *Suwayomi* box: there, chapters named only by chapter or volume (`Chapter 12`, `TCB Scans_Chapter 1100`, `Vol.3 Ch.12 - Title`) take the series from the folder above (`<source>/<series>/<chapter>`), and number, volume and title from the name. *Info and rename* shows them as changes to save. On import the program asks when the names look like Suwayomi chapters and the open library isn't a Suwayomi one (it offers to switch, or to create one in Options, keeping the comics in the work list), and warns when normal comics would end up in a Suwayomi library (*Don't ask again for this library*).
- **Fixed:** with hundreds of comics the window froze after the bar reached 100% at the end of *Save info and Convert* (about 25 seconds with 300 comics, minutes with 1000): every converted comic left the list redrawing the whole grid. Now they leave all together, with one redraw; the same for *Remove from the list* and the trash. Comics that leave the list are no longer re-read during the work (fewer stutters on slow disks).
- **New:** after *Save info and Convert*, if moving to the library is off, the summary says the comics stayed in their folders.

- **Nuovo:** librerie **Suwayomi**. In *Opzioni → Librerie* ogni libreria ha la casella *Suwayomi*: lì i capitoli con solo capitolo o volume nel nome (`Chapter 12`, `TCB Scans_Chapter 1100`, `Vol.3 Ch.12 - Titolo`) prendono la serie dalla cartella sopra (`<sorgente>/<serie>/<capitolo>`), e numero, volume e titolo dal nome. *Info e rinomina* li mostra come modifiche da salvare. All'importazione il programma chiede quando i nomi sembrano capitoli di Suwayomi e la libreria aperta non è Suwayomi (propone di cambiarla, o di crearne una nelle Opzioni tenendo i fumetti nella lista di lavoro), e avvisa quando fumetti normali finirebbero in una libreria Suwayomi (*Non chiedere più per questa libreria*).
- **Corretto:** con centinaia di fumetti la finestra si bloccava dopo la barra al 100% alla fine di *Salva dati e Converti* (circa 25 secondi con 300 fumetti, minuti con 1000): ogni fumetto convertito usciva dalla lista ridisegnando tutta la griglia. Ora escono tutti insieme, con un ridisegno solo; lo stesso per *Togli dalla lista* e il cestino. I fumetti che escono dalla lista non si rileggono più durante il lavoro (meno scatti sui dischi lenti).
- **Nuovo:** dopo *Salva dati e Converti*, se lo spostamento nella libreria è spento, il riepilogo dice che i fumetti sono rimasti nelle loro cartelle.

## [3.15.0] — 2026-12-17

- **New:** **Export EPUB** (in *ACTIONS* and the right-click menu): a fixed-layout EPUB 3 of each CBZ, in a folder you choose, for e-readers (Kobo, Kindle with Send to Kindle, Komga sending to Kobo). Series and number, authors and summary come from the ComicInfo, manga read right to left, WebP pages become JPEG (many readers can't show WebP),. Comics without series, volume or title: it asks whether to write it first (*Info and rename*) or use the file name. The CBZ stays as it is; the EPUB is re-read before it's handed over and never overwrites a file. In *Options → EPUB for e-readers*: a fixed folder (off by default: then it no longer asks where to save), how much to scale the pages down, grayscale pages for black-and-white e-readers, one subfolder per series (Komga).
- **New:** e-readers in *Options → Read on*: Kindle Scribe, Kobo Elipsa, Kobo Libra and Sage, Kindle Paperwhite, Kindle Colorsoft, Kobo Clara, Kindle.
- **New:** **command line**, without the window, for servers and cron: `ComicOptimizer --convert FOLDER [--webp] [--side 1448] [--quality 85] [--delete-originals]`. Same engine as the window (new comic verified, then the original to the trash, or `.bak` where there is no trash); the options given there apply only to that run. Exit code 0 all fine, 1 some errors, 2 nothing to do. `--help` explains everything, with examples (in English). On Linux (AppImage or source); the Windows exe has no console.
- **Fixed:** on **Debian** CBR files could not be opened: `unrar` is in non-free (off by default), so installing it failed, and Debian's 7-Zip has no RAR support. Now the program installs `unar` instead (free, reads RAR5 too) and uses it to list, test and extract RAR files when unrar and 7-Zip can't. Fedora also gets `unar`, since `unrar` is only in RPM Fusion there. On Fedora 7-Zip is now installed as `7zip` (from Fedora 44 `p7zip` no longer exists), and the program also finds 7-Zip when it is called `7zz`.

- **Nuovo:** **Esporta EPUB** (in *AZIONI* e nel tasto destro): un EPUB 3 a impaginazione fissa di ogni CBZ, nella cartella che scegli, per i lettori (Kobo, Kindle con Send to Kindle, Komga che li manda al Kobo). Serie e numero, autori e trama vengono dal ComicInfo, i manga si sfogliano da destra, le pagine WebP diventano JPEG (molti lettori non leggono il WebP). Per i fumetti senza serie, volume o titolo chiede se scriverle prima (*Info e rinomina*) o usare il nome del file. Il CBZ resta com'è; l'EPUB si rilegge prima di consegnarlo e non sovrascrive mai un file. In *Opzioni → EPUB per i lettori*: una cartella fissa (spenta di partenza: allora non chiede più dove salvare), quanto rimpicciolire le pagine, pagine in scala di grigi per i lettori in bianco e nero, una sottocartella per serie (Komga).
- **Nuovo:** i lettori e-ink in *Opzioni → Leggi su*: Kindle Scribe, Kobo Elipsa, Kobo Libra e Sage, Kindle Paperwhite, Kindle Colorsoft, Kobo Clara, Kindle.
- **Nuovo:** **riga di comando**, senza finestra, per server e cron: `ComicOptimizer --convert CARTELLA [--webp] [--side 1448] [--quality 85] [--delete-originals]`. Stesso motore della finestra (fumetto nuovo verificato, poi l'originale nel cestino, o `.bak` dove il cestino non c'è); le opzioni date lì valgono solo per quel lancio. Codice di uscita 0 tutto bene, 1 qualche errore, 2 niente da fare. `--help` spiega tutto, con esempi (in inglese). Su Linux (AppImage o sorgente); l'exe di Windows non ha la console.
- **Corretto:** su **Debian** i CBR non si aprivano: `unrar` sta in non-free (spento di partenza), quindi l'installazione falliva, e il 7-Zip di Debian non legge i RAR. Ora il programma installa invece `unar` (libero, legge anche i RAR5) e lo usa per elencare, controllare ed estrarre i RAR quando unrar e 7-Zip non ce la fanno. Anche su Fedora si installa `unar`, perché lì `unrar` c'è solo con RPM Fusion. Su Fedora 7-Zip si installa come `7zip` (da Fedora 44 `p7zip` non c'è più), e il programma trova 7-Zip anche quando si chiama `7zz`.

## [3.14.2] — 2026-12-16

- **Fixed:** in the online search (ComicVine, Metron, GCD) the comic with the file's number is at the top again: with names like «Breakout 008 (2026) (digital)» the results stayed in the source's order.
- **New:** when searching several comics in a row, *Apply automatically when only one result has the file's series and number* (off by default, remembered): the info is applied and the next comic starts; on doubtful cases it stops and you choose.
- **Changed:** ComicVine dates comics by their cover month, so a December 2026 comic is «2027» there: when the exact search for number and year finds nothing, it tries the following year before the free search.
- **New:** *Info and rename* opened after an import also has *Close*, next to a slightly smaller *Save info and Convert ▸*: it goes back to the Library (the work list stays), while *Next ▸* shows the work list.
- **Docs:** README note for YACReader, which shows the info only if importing ComicInfo.xml is on in its settings.

- **Corretto:** nella ricerca online (ComicVine, Metron, GCD) l'albo col numero del file torna in cima: con nomi come «Breakout 008 (2026) (digital)» i risultati restavano nell'ordine della fonte.
- **Nuovo:** cercando più fumetti di fila, *Applica da solo quando un solo risultato ha serie e numero del file* (spento di partenza, ricordato): le info si applicano e si passa al prossimo; nei casi dubbi si ferma e scegli tu.
- **Cambiato:** ComicVine data gli albi col mese di copertina, e un fumetto di dicembre 2026 per lui è «2027»: se la ricerca esatta per numero e anno non trova niente, prova l'anno dopo prima della ricerca libera.
- **Nuovo:** *Info e rinomina* aperta dopo un'importazione ha anche *Chiudi*, accanto a *Salva dati e Converti ▸* un po' più stretto: torna alla Libreria (la lista di lavoro resta), mentre *Avanti ▸* mostra la lista di lavoro.
- **Documenti:** nota nel README per YACReader, che mostra le info solo se nelle sue impostazioni è accesa l'importazione del ComicInfo.xml.

## [3.14.1] — 2026-12-14

- **New:** in *Merge comics* you can drag the comics in the list to change their order; the merge follows the order you see (the first one gives the cover). The proposed name is the first comic's, and follows it when you move them (unless you have typed your own). A tick, one only, chooses whose info to keep (the first by default); hovering a comic shows its filled-in info, without the summary.
- **New:** the *WORK ▸* button in the Library is always there and opens the work list, empty too. Comics dropped there skip *Info and rename*: for comics you only want to convert or merge, like the old ComicOptimizer. Back in the Library, dropped comics open *Info and rename* as before.

- **Nuovo:** in *Unisci fumetti* si trascinano i fumetti nell'elenco per cambiarne l'ordine; l'unione segue l'ordine che vedi (il primo dà la copertina). Il nome proposto è quello del primo, e lo segue quando li sposti (se non l'hai scritto tu). Una spunta, una sola, sceglie di chi tenere le info (di serie il primo); col mouse sopra un fumetto si vedono le sue info riempite, senza la trama.
- **Nuovo:** il pulsante *LAVORO ▸* nella Libreria c'è sempre e apre la lista di lavoro, anche vuota. I fumetti trascinati lì non passano da *Info e rinomina*: per quelli da convertire o unire e basta, come il vecchio ComicOptimizer. Tornati alla Libreria, i fumetti trascinati aprono *Info e rinomina* come prima.

## [3.14.0] — 2026-12-11

- **New:** ComicOptimizer is now also in **English**. At the first start, before anything else, a window asks for the language (the system's one is suggested); later you change it in *Options → Language*, and the program offers to restart. The log stays in Italian.
- **New:** at startup the program checks that **7-Zip, unrar and the Python libraries** it needs are installed. If something is missing it offers to install it (on Linux with apt, dnf or pacman, asking for the password; the libraries with pip), otherwise it explains how and opens the 7-Zip site.
- **New:** after the first error of a session the program offers to **send the log to the developer** (to a Telegram bot: you don't need Telegram). You can add a note and see exactly what is sent; your home folder becomes `~`. It also works from the log window (*Send to the developer*) and can be turned off in *Options → Log*. Only in the builds that include the bot.
- **Changed:** *Keep log* is now on by default: after a crash the log is still there (and can be sent). It stays at most 8 MB.
- **Fixed:** a crash when closing the program, after the log line «ComicOptimizer chiuso» (rare before, frequent with *Keep log* on). Nothing was lost, but the system recorded a crash.
- **Docs:** README in English (`README.md`) and in Italian (`README.it.md`); the Windows zip has `README-WINDOWS.txt` next to `LEGGIMI-WINDOWS.txt`.

- **Nuovo:** ComicOptimizer è anche in **inglese**. Al primo avvio, prima di tutto, una finestra chiede la lingua (propone quella del sistema); poi si cambia in *Opzioni → Lingua*, e il programma propone di riavviarsi. Il log resta in italiano.
- **Nuovo:** all'avvio il programma controlla che ci siano **7-Zip, unrar e le librerie Python** che servono. Se manca qualcosa propone di installarlo (su Linux con apt, dnf o pacman, chiedendo la password; le librerie con pip), altrimenti spiega come fare e apre il sito di 7-Zip.
- **Nuovo:** al primo errore di una sessione il programma propone di **mandare il log allo sviluppatore** (a un bot Telegram: non serve avere Telegram). Puoi aggiungere una nota e vedere esattamente cosa parte; la tua cartella personale diventa `~`. Si invia anche dalla finestra del log (*Invia allo sviluppatore*) e si spegne in *Opzioni → Log*. Solo nelle build che hanno il bot.
- **Cambiato:** *Mantieni log* ora è acceso di partenza: dopo un crash il log c'è ancora (e si può mandare). Resta al massimo di 8 MB.
- **Corretto:** un crash alla chiusura del programma, dopo la riga «ComicOptimizer chiuso» del log (raro prima, frequente con *Mantieni log* acceso). Non si perdeva niente, ma il sistema registrava un crash.
- **Documenti:** README in inglese (`README.md`) e in italiano (`README.it.md`); nello zip per Windows c'è `README-WINDOWS.txt` accanto a `LEGGIMI-WINDOWS.txt`.

## [3.13.9] — 2026-12-10

- **Nuovo:** all'avvio una finestra di **benvenuto** con cos'è ComicOptimizer, il link a GitHub, la licenza e i pulsanti per una donazione (GitHub Sponsors, PayPal, Ko-fi). Non blocca il programma e si riapre dal pulsante **Info e donazioni** in fondo alla finestra. Dalla sesta volta che si apre compare la casella *Mostra all'avvio* per spegnerlo.
- **Nuovo:** ComicsBox, incollando il link di una **serie lunga** (più di 50 albi) compare un riquadro che dice quante pagine ha la serie e quale sta leggendo, con una barra che avanza: l'attesa dipende dal sito, che accetta poche richieste alla volta. Sparisce da solo a fine lettura.
- **Licenza:** ComicOptimizer è ora distribuito con la **GNU GPL versione 3** (file `LICENSE`).

## [3.13.8] — 2026-12-10

- **Corretto:** ComicsBox, incollando il **link di una serie con più di 50 albi** (es. `comicsbox.it/serie/MVNWCOL_P`) si trovavano solo gli albi della prima pagina. Ora si leggono anche le pagine successive del sito (`limite=50`, `100`…), fino all'ultima. La prima volta, con serie molto lunghe, può volerci qualche secondo in più: ComicsBox non accetta tante richieste ravvicinate. Poi le pagine restano in memoria per due settimane.

## [3.13.7] — 2026-12-04

- **Corretto:** spostando una **cartella su un altro disco**, se la cancellazione della cartella di partenza si fermava a metà (un file aperto in un altro programma, una sottocartella senza permessi), il programma toglieva anche la copia nuova: i fumetti già cancellati dalla partenza erano persi per sempre. Ora la copia intera resta, insieme a quello che è rimasto nella partenza.
- **Migliorato:** una sola regola per riconoscere il formato vero di un file (ZIP, RAR, 7z, PDF), usata da elenco delle pagine, controlli, estrazione e miniature: prima era ripetuta in sette punti.
- **Migliorato:** importando file CB7/7z, l'indice dell'archivio si legge una volta sola invece di due.
- **Corretto (Windows):** un fumetto già nella libreria con il percorso scritto con maiuscole diverse non viene più considerato fuori dalla libreria.

## [3.13.6] — 2026-11-30

- **Corretto:** nella Libreria si può di nuovo **spostare trascinando sull'albero delle cartelle**: i fumetti della griglia (non si potevano trascinare) e le cartelle dell'albero (il trascinamento non spostava niente). Prima chiede conferma, si annulla dalla Cronologia, anche verso un altro disco, e non sovrascrive mai. I file trascinati da fuori dal programma, come prima, vanno nella lista di lavoro.
- **Corretto:** *Cestina doppioni* poteva provare a cestinare due volte lo stesso file, con l'errore «non spostato nel cestino» anche se era già nel cestino. Succedeva quando un doppione era a sua volta la copia da tenere di un altro doppione (es. `Nome_1.cbz` doppione di `Nome.cbz`, e `Nome (Digital).cbz` doppione di `Nome_1.cbz`): nel filtro *Doppioni* compariva in due gruppi. Ora compare una volta sola.
- **Corretto:** il log scriveva «File saltato: X → CONVERTITO» per i fumetti convertiti che tenevano lo stesso nome. Ora scrive «File completato».

## [3.13.5] — 2026-11-30

- **Nuovo:** ComicsBox, incollando il **link di una serie** (es. `comicsbox.it/serie/DARKUNI_R`) *Cerca* trova anche tutti i suoi albi, con in cima quello col numero del file. Restano in memoria: con più fumetti della stessa serie, *Applica* passa al successivo e lo trova già in cima, senza nuove ricerche.
- **Corretto:** fra gli albi della stessa serie, in cima non andava sempre quello del fumetto: con un nome pieno di numeri («Dark_Universe_03_…_2_Lion_2013_07_…_1_0») vinceva il #1. Ora conta il numero del fumetto (il campo *Number*, se no il primo numero del nome).

## [3.13.4] — 2026-11-29

- **Nuovo:** nella Ricerca online con ComicsBox si può **incollare il link di una scheda** (copiato dal browser, es. `comicsbox.it/albo/…`) nella casella di ricerca: *Cerca* apre direttamente quella scheda, con autori, anno, editore, trama e copertina, pronta per *Applica*.
- **Corretto:** *Salva dati e Converti* con *In WebP* acceso riconvertiva anche i fumetti già in WebP (lavoro lungo per pochi MB risparmiati). Ora, come *Converti WebP* nella lista di lavoro, quelli già convertiti vanno direttamente nella libreria.

## [3.13.3] — 2026-11-29

- **Nuovo:** *Aggiorna app* mostra quanto è stato scaricato (MB e percentuale) e ha il pulsante **Annulla**, che ferma il download e toglie il file a metà.
- **Nuovo:** a download finito si sceglie: **Aggiorna e riavvia**, **Aggiorna, riavvio dopo** oppure **Annulla aggiornamento**, che toglie il file scaricato e lascia la versione in uso com'era. La versione in uso si sostituisce solo dopo la scelta.

## [3.13.2] — 2026-11-29

- **Corretto:** *Aggiorna app* restava premibile durante il download della nuova AppImage: premuto di nuovo partiva un secondo download sullo stesso file, e alla fine compariva «Aggiornamento non riuscito: … .AppImage.nuova» anche se l'aggiornamento era riuscito. Ora il pulsante resta spento («Scarico…») finché il download non finisce.

## [3.13.1] — 2026-11-29

- **Corretto:** a fine *Salva dati e Converti* le schede dei fumetti tolti dalla lista di lavoro potevano restare aperte come piccole finestre separate (anche su un altro monitor).
- **Corretto:** il programma poteva andare in crash subito dopo la chiusura («Errore di segmentazione» dopo «ComicOptimizer chiuso»), soprattutto dopo aver importato file e aperto *Info e rinomina*. Succedeva dalla 3.12.6: gli oggetti dell'interfaccia rimasti da eliminare venivano eliminati quando l'interfaccia era già spenta. Ora si eliminano prima.
- **Corretto:** nella Ricerca online su più fumetti con ComicsBox, *Applica ai campi e vai al prossimo* rifaceva la ricerca da capo invece di usare i risultati già trovati (e il sito, che limita le richieste, faceva aspettare). Ora dal secondo fumetto si vedono subito i risultati già trovati, i più simili in cima; *Cerca* resta per quando il fumetto non c'è.
- **Cambiato:** dopo ogni importazione *Info e rinomina* si apre con **tutta la lista di lavoro**, non solo con gli ultimi file trascinati: fumetti importati uno alla volta finiscono nello stesso giro di *Salva dati e Converti*.

## [3.13.0] — 2026-11-28

- **Nuovo: Salva dati e Converti ▸** in *Info e rinomina*, con l'interruttore *In WebP* (verde quando è acceso): salva le info non ancora salvate, poi per ogni fumetto una conversione sola (CBZ o WebP) con le info e il nome scelti, poi lo spostamento nella libreria; i fumetti sistemati escono dalla lista di lavoro. Un CBZ già a posto (senza WebP) si sposta e basta.
- **Cambiato:** salvando le info di file non CBZ (CBR, PDF, cartelle) la finestra non si chiude più e non parte la conversione: le info restano in attesa di *Salva dati e Converti*, e intanto si può rinominare. Chiudendo senza convertire il programma lo chiede.
- **Corretto:** trascinando cartelle dentro l'albero della Libreria per spostarle, si apriva *Info e rinomina* come per dei file nuovi. Ora solo i file trascinati da fuori dal programma vengono importati.

## [3.12.7] — 2026-11-28

- **Corretto:** nella Ricerca online, se la serie era già scritta nelle info, la casella di ricerca conteneva solo la serie («Green Arrow»): il numero e l'anno del nome del file si perdevano e ComicVine non trovava l'albo preciso. Ora la ricerca parte da «Green Arrow 18 (2025)». Se nelle info c'è un numero diverso, vale quello.

## [3.12.6] — 2026-11-24

- **Corretto:** il programma poteva chiudersi di colpo a fine lavoro (per esempio dopo aver tolto una pagina) o dopo gli spostamenti, mentre la Libreria si ricontrollava: la pulizia della memoria di Python partiva nel thread della Libreria e distruggeva lì pezzi dell'interfaccia. Ora la fa solo l'interfaccia.
- **Corretto:** spostando l'ultimo fumetto rimasto in Scaricati, Scrivania, Documenti, Immagini o nella cartella home, quella cartella finiva nel cestino. Ora le cartelle di sistema e la radice di un disco restano sempre (anche su Windows, dove le maiuscole nei percorsi non contano).
- **Corretto:** riparando un archivio rovinato preparato apposta, una pagina con un nome come «../file» poteva far cancellare un file fuori dalla cartella temporanea.
- **Corretto:** uno spostamento verso un altro disco interrotto a metà (disco pieno o staccato) lasciava nella libreria una copia rotta: ora si toglie, e l'originale resta dov'era.
- **Più veloce:** la Libreria non rallenta più mentre arrivano le copertine nuove (prima, con migliaia di fumetti, ogni copertina scorreva tutta la griglia).

## [3.12.5] — 2026-11-23

- **Cambiato: selezione classica** nella Libreria, nella lista di lavoro e in Pagine: un click sceglie solo quello cliccato (sul vuoto toglie la selezione), **Ctrl+click** aggiunge o toglie, **Shift+click** seleziona un intervallo, trascinando si fa un riquadro (con Ctrl si aggiunge alla selezione).

## [3.12.4] — 2026-11-23

- **Corretto:** nella Libreria le scritte sotto le copertine erano ad altezze diverse e a volte tagliate (copertine di proporzioni diverse): ora ogni copertina ha lo stesso spazio, appoggiata in basso.
- **Corretto:** il crash dopo gli spostamenti, all'avviso «Spostati N fumetti», continuava: era il lampeggio degli avvisi, che è stato tolto.
- **Cambiato:** le finestre di avviso hanno lo sfondo **blu notte** e il bordo azzurro, diverse dalle finestre del programma: non si confondono.

## [3.12.3] — 2026-11-23

- **Corretto:** le copie «Nome_1.cbz», che rinomina e spostamento creano quando «Nome.cbz» c'è già, ora sono riconosciute come **doppioni** anche se le pagine sono diverse (uscite diverse dello stesso numero). Si tiene quella senza «_1».

## [3.12.2] — 2026-11-23

- **Nuovo:** in **Opzioni → Log** la casella **Log dettagliato** (spenta di serie): il log registra le finestre aperte e chiuse, i pulsanti e le voci di menu usati, così dopo un crash si vede cosa si stava facendo. Sempre nel log, anche senza la casella: sistema e versioni all'avvio, gli avvisi di Qt e gli errori nei processi in sottofondo.
- **Corretto:** il crash dopo gli spostamenti, all'avviso «Spostati N fumetti», non era risolto nella 3.12.1: ora il lampeggio è una cornice sovrapposta e l'avviso non viene più ridisegnato.
- **Cambiato:** il bordo colorato e il lampeggio sono solo sulle finestre di avviso (messaggi con OK), non più su Info e rinomina, Opzioni e le altre finestre.

## [3.12.1] — 2026-11-23

- **Corretto:** il programma poteva chiudersi di colpo (crash) subito dopo uno spostamento, alla chiusura di una finestra: l'evidenziazione dei popup ridisegnava la finestra mentre veniva distrutta.

## [3.12.0] — 2026-11-23

- **Nuovo:** le **Opzioni** sono divise in due schede. In **Ricerca online** ci sono tutte le fonti: cosa trova ognuna, la sua chiave (ComicVine, MyAnimeList, Metron) da inserire una volta sola e **Apri il sito** per registrarsi o consultarla. Le chiavi restano leggibili solo dal tuo utente.
- **Cambiato:** nella finestra **Ricerca online** non c'è più il campo della chiave: accanto a «Fonte» una **✔ verde** dice che la fonte è pronta (chiave inserita nelle Opzioni, o non serve), una **✘ rossa** che manca. In quel caso **Inserisci la chiave…** (o Cerca) apre le Opzioni direttamente sulla scheda Ricerca online.
- **Nuovo: due fonti per la Ricerca online.**
  - **Grand Comics Database** (comics.org): database internazionale, senza chiave. Con un numero trova l'albo in ogni serie con quel nome, le edizioni italiane per prime (es. «Dylan Dog 100»); selezionandolo arrivano autori, personaggi, editore e copertina.
  - **Metron** (metron.cloud): serve un account gratuito; nel campo della chiave si scrive `utente:password` (o un token).
  - League of Comic Geeks non c'è: il sito blocca i programmi con un controllo anti-bot.
- **Nuovo:** nella Ricerca online la casella **Prendi anche la copertina** (spenta di serie): salvando, la copertina della fonte diventa la prima pagina del CBZ; quella del fumetto resta come seconda.
- **Nuovo:** in **Pagine** un click seleziona le pagine (bordo azzurro) e il tasto destro ha **Esporta immagini…**, che le copia in una cartella a scelta senza sovrascrivere niente.
- **Più veloce:** **Pagine** si apre subito anche con fumetti enormi: le miniature si caricano poche alla volta, già rimpicciolite, mentre un fumetto animato sfoglia le pagine. Prima Linux poteva dire che il programma non rispondeva.
- **Nuovo:** le finestre di dialogo attive hanno il **bordo colorato** e, quando compaiono, **lampeggiano** un attimo (e la barra delle applicazioni le segnala): i popup non passano più inosservati. La barra del titolo la disegna il sistema e non cambia colore.

## [3.11.17] — 2026-11-17

- **Nuovo:** nelle **Opzioni**, la riga **Programmi esterni** mostra se ci sono 7z, unrar e le librerie del programma. Se manca qualcosa, **Installa mancanti** lo installa: su Linux con apt, dnf o pacman (il sistema chiede la password), dal codice sorgente con pip. Su Windows e Mac indica dove scaricare 7-Zip.
- **Nuovo:** **Ripara/Converti CBZ** recupera i fumetti rovinati invece di saltarli: da un archivio troncato (download interrotto) o con una pagina rovinata tiene le pagine che si leggono, anche l'ultima troncata a metà. Nel log e nel riepilogo il fumetto compare come **RECUPERATO** con il numero di pagine; l'originale va nel cestino come sempre. Con *Converti WebP* un fumetto rovinato si salta ancora.
- **Nuovo:** dopo aver spostato dei fumetti (nella libreria o fra le sue cartelle), la cartella di partenza rimasta vuota va nel cestino. Dentro la libreria si cestinano anche le cartelle sopra rimaste vuote (es. «DC Comics» dopo «Batman»), mai la cartella della libreria; fuori dalla libreria solo la cartella del fumetto, mai quelle sopra (es. Download). Una cartella con dentro qualcos'altro, anche un file nascosto, resta.

## [3.11.16] — 2026-11-17

- **Corretto:** ComicsBox non trovava i numeri oltre il 50 delle serie lunghe e sceglieva la serie sbagliata: cercando «L'Uomo Ragno 831 Amazing Spider Man 31» apriva le serie della Corno. Ora il numero si apre direttamente dalla serie (`/serie/UR_SM` → `/albo/UR_SM_831`), provando le 3 serie con più parole in comune col nome del file, e va in cima ai risultati.
- **Log:** un fumetto spostato nella libreria senza cambiare nome compare come «Spostato in <cartella>», non più come «Rinominato» con due nomi uguali.
- **Più veloce:** le pagine di ComicsBox restano sul disco per 14 giorni (`comicsbox.sqlite`, accanto al log): cercare di nuovo una serie già vista non contatta il sito e non fa scattare il suo limite di richieste.

## [3.11.15] — 2026-11-16

- **Corretto:** convertendo in WebP una pagina già molto compressa (o già WebP, con «Ricomprimi»), la pagina convertita poteva pesare più dell'originale: un fumetto è passato da 45 a 127 MB. Ora quella pagina resta com'era, e il fumetto non cresce più. Fanno eccezione le pagine rimpicciolite apposta con «Leggi su». Il fumetto risulta comunque convertito.

## [3.11.14] — 2026-11-16

- **Corretto:** a volte, alla fine di un controllo della libreria (dopo «Controlla ora», o dopo una rinomina con *Info e rinomina* aperta), il programma si chiudeva di colpo: «QThread: Destroyed while thread is still running». Il programma eliminava il thread del controllo mentre stava ancora finendo. Ora i thread restano in vita finché non hanno finito davvero (anche quelli delle miniature e dei lavori).

## [3.11.13] — 2026-11-16

- **Cambiato:** salvando le info di file non CBZ (CBR, PDF, cartelle) l'avviso spiega che le info si scrivono solo convertendoli in CBZ e che la finestra si chiude, e propone **Converti in CBZ e salva**, **Non salvarli (perdi le modifiche)** (la finestra resta aperta, i CBZ si salvano comunque) o **Annulla**.

## [3.11.12] — 2026-11-16

- **Corretto:** su ComicsBox «Absolute Batman 2» (e in genere ogni albo dopo il primo) non si trovava, e cercando solo la serie comparivano 3-4 risultati: il sito restituisce soprattutto la scheda della **serie**, non i suoi albi. Ora il programma apre le prime due serie trovate e ne elenca **tutti gli albi**, con quello del numero cercato in cima. Se ComicsBox blocca le richieste troppo ravvicinate, si vedono comunque i risultati già trovati.

## [3.11.11] — 2026-11-16

- **Cambiato:** la X della finestra, nella lista di lavoro, torna alla Libreria (la lista resta, con *LAVORO (N)*); nella Libreria chiude il programma.
- **Nuovo:** in *Annulla rinomina* ogni file ha una casella: si ripristinano solo quelli spuntati, o tutti se non ne è spuntato nessuno (il pulsante dice «Ripristina N» o «Ripristina tutti»).
- **Corretto:** su ComicsBox «Absolute Batman 1 Un Nuovo Inizio» non trovava niente, perché il sito cerca solo serie e numero. Senza risultati il programma riprova da solo con il testo fino al numero («Absolute Batman 1»), poi con la sola serie.

## [3.11.10] — 2026-11-16

- **Corretto:** chiudendo la finestra principale con la X mentre era aperta *Info e rinomina* (o la ricerca, o le Opzioni), il programma restava aperto. Ora la X chiude tutto: prima chiede delle modifiche non salvate (rispondendo No resta tutto aperto) e, se c'è un lavoro in corso, se interromperlo.
- **Corretto:** reimportando fumetti già presenti nella lista di lavoro si apriva il Lavoro invece di *Info e rinomina*: ora si riapre *Info e rinomina* con i fumetti trascinati, nuovi o già in lista.
- **Nuovo:** tornando alla Libreria la lista di lavoro non sparisce più nel nulla: il pulsante **LAVORO (N) ▸** dice quanti fumetti ci sono e riporta alla lista.

## [3.11.9] — 2026-11-15

- **Corretto:** le sigle nei titoli tutti maiuscoli non vengono più rovinate: «DC K.O.» e «JSA» restano così (prima diventavano «Dc K.o.» e «Jsa»), e le sigle coi punti (S.H.I.E.L.D.) restano maiuscole anche in un titolo lungo. I titoli «urlati» come «BATMAN AND ROBIN» diventano ancora «Batman And Robin».

## [3.11.8] — 2026-11-15

- **Corretto:** su ComicVine le serie dal nome comune (Batman, Superman, Supergirl…) non si trovavano: la ricerca libera con «Batman 7 (2026)» restituiva decine di riviste «No. 7, 2026». Ora, se la ricerca contiene numero e anno, il programma chiede a ComicVine gli albi con quel numero usciti quell'anno e tiene solo le serie con le parole cercate (Batman #7, Absolute Batman #7…). Se non ne trova, fa la ricerca libera di prima.

## [3.11.7] — 2026-11-15

- **Cambiato:** nella ricerca online il primo risultato (il più simile) è già selezionato, con dettagli e copertina: se è quello giusto basta premere *Applica*.

## [3.11.6] — 2026-11-15

- **Cambiato:** se il programma si chiude per un errore interno (di Qt, non di Python), il log registra il punto del codice in cui è successo: serve a trovare la chiusura improvvisa dopo «Controlla ora» nelle Opzioni.

## [3.11.5] — 2026-11-14

- **Corretto:** mentre si spostano dei fumetti (Sposta in libreria, Ordina in cartelle, Sistema tutti in libreria, spostamento automatico, annullamento dalla Cronologia) il programma risulta occupato: non si può far partire un altro lavoro, una conversione o il cestino, sugli stessi file.
- **Tolto:** il pulsante PULISCI DUPLICATI della lista di lavoro: fa la stessa cosa di AZIONI → Cestina doppioni.
- **Cambiato:** nella finestra del pulsante «Fix» di una card, «Solo Ripara» si chiama **Ripara/Converti CBZ**, come in AZIONI.

## [3.11.4] — 2026-11-14

- **Nuovo:** nella colonna delle cartelle della Libreria, passando col mouse su una cartella compare il suo nome intero (nella colonna i nomi lunghi sono tagliati).

## [3.11.3] — 2026-11-14

- **Cambiato:** nei menu AZIONI (Libreria, lista di lavoro e tasto destro) le voci si chiamano **Ripara/Converti CBZ** e **Converti WebP**.
- **Nuovo:** voce **Sistema tutti in libreria**: sposta i fumetti (i selezionati, o tutti) nelle cartelle dello schema della libreria aperta, come *Ordina in cartelle*, dopo la conferma con l'elenco; si annulla dalla Cronologia.

## [3.11.2] — 2026-11-14

- **Corretto:** nell'ordine dei risultati della ricerca online il numero contava quanto una parola del nome: cercando «Absolute Superman 25», se l'albo 25 non c'era fra i risultati, «Absolute Batman #25» finiva prima degli altri Absolute Superman. Ora contano prima le parole del nome, poi il numero.

## [3.11.1] — 2026-11-14

- **Corretto:** con il disegno della Libreria vuota (es. all'avvio, se la cartella principale non ha fumetti sciolti) la finestra non prendeva le sue misure: era più bassa e tornava il tasto per massimizzarla.

## [3.11.0] — 2026-11-14

- **Cambiato:** **prima le info, poi il lavoro**: i fumetti trascinati nella finestra aprono subito *Info e rinomina* con i soli fumetti importati (le info servono per spostarli nella libreria dopo la conversione). Il pulsante **Avanti ▸ Lista di lavoro** porta alla lista, dove si convertono o si uniscono.
- **Nuovo:** in *Info e rinomina* il pulsante **Chiudi**, accanto a *Rinomina selezionati*: chiede conferma se ci sono modifiche non salvate.
- **Nuovo:** **ricerca online con più fumetti selezionati**, uno alla volta: *Applica ai campi e vai al prossimo* passa al fumetto successivo (la lista e la copertina lo seguono, la ricerca parte da sola), **Salta ▸** lo lascia com'è, **Chiudi** smette senza importare. *Chiudi* c'è anche nella ricerca di un fumetto solo.
- **Corretto:** la ricerca online ignora gli zeri davanti al numero: «Green Lantern 040 (2026)» cerca «Green Lantern 40», non più il 4, il 5…
- **Nuovo:** la Libreria senza fumetti da mostrare ha il disegno e due righe su cosa fare.
- **Corretto:** chiudendo *Info e rinomina* (o la ricerca) mentre si leggeva una copertina o si cercava online, il programma poteva andare in crash.

## [3.10.5] — 2026-11-14

- **Cambiato:** anche nella lista di lavoro SISTEMA diventa il menu **AZIONI**, come nella Libreria: Ripara, Converti in WebP e Cestina doppioni, sui selezionati o (senza selezione) su tutti i fumetti idonei, con il numero di ognuno. Le stesse voci sono nel tasto destro.
- **Corretto:** spostando dei fumetti (Sposta in libreria, Ordina in cartelle, spostamento automatico) non si vedeva niente: ora c'è l'avanzamento («Spostamento: 3/20 — nome») e alla fine un messaggio con quanti fumetti sono stati spostati.

## [3.10.4] — 2026-11-14

- **Corretto:** nella Libreria un click su un fumetto già selezionato lo deseleziona: un click semplice aggiunge o toglie quel fumetto, come nella lista di lavoro (Shift+click seleziona un intervallo).
- **Cambiato:** SISTEMA diventa il menu **AZIONI**: Ripara, Converti in WebP e **Cestina doppioni**, sui selezionati o su tutti i fumetti mostrati, con il numero di fumetti di ogni voce. Con il filtro Doppioni si eliminano le copie da lì (resta quella con le info). Le stesse voci sono nel tasto destro.
- **Cambiato:** «Controlla» e «Completo» passano nelle **Opzioni** («Controlla ora», «Controllo completo…»); nella barra resta l'avanzamento con **■ Ferma**, solo durante il controllo. Il campo di ricerca prende tutto lo spazio libero.
- **Cambiato:** al posto del percorso della cartella, il pulsante **📂 Apri cartella** (e le voci del tasto destro sull'albero e sulle miniature) la apre nel gestore file.

## [3.10.3] — 2026-11-13

- **Corretto:** dalla 3.10.1, con più monitor, la finestra si apriva sempre sul secondo: all'apertura veniva «riportata dentro lo schermo» prima che il sistema scegliesse dove metterla. Ora all'apertura decide il sistema, come prima; la finestra rientra nello schermo solo quando la sposti o cambia monitor.

## [3.10.2] — 2026-11-13

- **Corretto:** nella Libreria **SISTEMA** senza fumetti selezionati non faceva niente: ora lavora su tutti i fumetti mostrati. Con dei fumetti selezionati diventa **SISTEMA N**.
- **Corretto:** nella Libreria mancava il pulsante **SELEZIONA TUTTO / DESELEZIONA TUTTO**, come nella lista di lavoro.

## [3.10.1] — 2026-11-13

- **Corretto:** spostando la finestra su un monitor più basso, la barra del titolo finiva fuori dallo schermo: ora l'altezza tiene conto della barra e la finestra viene riportata tutta dentro il monitor.

## [3.10.0] — 2026-11-13

- **Cambiato:** il controllo della libreria è **rapido**: non legge le pagine, verifica che ogni archivio si apra e sia intero (trova i download interrotti e i file che non sono archivi), i doppioni, i fumetti da convertire in WebP e se c'è il ComicInfo.xml. Sulla libreria di prova: circa 90 ms a fumetto, minuti invece di ore. Niente più avviso all'avvio.
- **Nuovo:** pulsante **Completo**: il controllo di prima, che legge ogni pagina (trova anche una pagina rovinata in un file intero). Avvisa che dura ore, si ferma e riprende, e su un disco a piatti legge un file alla volta (leggerne 6 insieme fa saltare la testina).
- **Nuovo:** filtro **Senza info (ComicInfo)**: i fumetti sani senza ComicInfo.xml.
- **Corretto:** con più monitor la finestra prende le misure da quello in cui si trova (prima sempre dal principale, e su un secondo monitor più piccolo usciva dallo schermo) e si ridimensiona se la sposti.

## [3.9.1] — 2026-11-13

- **Corretto:** fra due doppioni si tiene la copia con le info (ComicInfo.xml), di solito quella già sistemata e rinominata: prima si teneva il nome più corto, e «Cestina doppioni» avrebbe spostato nel cestino proprio i fumetti sistemati.
- **Corretto:** avviando il programma con il disco della libreria staccato, l'indice non perde più i suoi fumetti: al ricollegamento non serve rifare il controllo completo.
- **Cambiato:** il primo controllo non blocca più la finestra all'avvio per cercare i fumetti di una libreria nuova, e parte subito anche con decine di migliaia di file.
- **Cambiato:** nel log, a ogni controllo della libreria, una riga col numero di doppioni invece dell'elenco completo.
- **Interno:** la finestra Opzioni ha un suo file (`opzioni.py`); i doppioni affiancati non usano più una variabile condivisa con la lista di lavoro.

## [3.9.0] — 2026-11-12

- **Nuovo:** nella Libreria il campo **Cerca per nome**: filtra i fumetti mostrati (una cartella, i doppioni, i danneggiati…); dalla cartella principale cerca in tutta la libreria. Con più parole devono esserci tutte.
- **Nuovo:** con il filtro **Doppioni** ogni copia è affiancata al fumetto che si tiene, e i gruppi hanno sfondi alterni; la descrizione dice di quale file è doppione.
- **Corretto:** nelle Opzioni la riga della libreria non è più schiacciata aprendo la finestra con una libreria sola.

## [3.8.2] — 2026-11-12

- **Corretto:** nelle Opzioni, aggiungendo una libreria la finestra si allunga: la riga nuova non resta più tagliata a metà.

## [3.8.1] — 2026-11-12

- **Tolto:** il tema chiaro provato nella 3.8.0 (testi e campi illeggibili): resta solo il tema scuro.

## [3.7.2] — 2026-11-12

- **Corretto:** l'avviso del primo controllo compare ogni volta che l'indice di questa installazione non conosce ancora la libreria (prima bastava che l'avesse controllata un'altra installazione, es. l'AppImage, e il programma da sorgente rileggeva tutto senza avvisare). Il file nascosto della libreria tiene solo nome e schema.

## [3.7.1] — 2026-11-12

- **Corretto:** nelle Opzioni i pulsanti «Scegli…» delle librerie si leggono (prima il testo era tagliato) e il campo «Quante» è largo quanto basta per una cifra.

## [3.7.0] — 2026-11-12

- **Nuovo:** **più librerie** (fino a 6): nelle Opzioni scegli quante, e per ognuna nome, cartella e schema delle cartelle (es. fumetti italiani `<Publisher>/<Series>`, manga `<Writer> - <Series>`). Un menu nella Libreria le alterna. Nome, schema e stato del controllo stanno in un file nascosto `.comicoptimizer.json` nella cartella base della libreria. La libreria della 3.6 diventa la prima, con il suo schema.
- **Cambiato:** il controllo copre tutte le librerie (i doppioni anche fra librerie diverse) e il riepilogo dice in quale sono i problemi. I fumetti sistemati vanno nella libreria aperta.
- **Nuovo:** prima del **primo controllo** di una libreria un avviso spiega che legge ogni fumetto e può durare molte ore, e chiede se avviarlo.
- **Corretto:** «Ferma controllo» si ferma subito, invece di aspettare la fine dei fumetti in lettura (con file grandi l'app sembrava bloccata).

## [3.6.3] — 2026-11-12

- **Nuovo:** il riepilogo di fine lavoro mostra la dimensione delle pagine (la più grande): com'era e com'è diventata, oppure che non è stata modificata.

## [3.6.2] — 2026-11-12

- **Cambiato:** il log scrive con che opzioni parte la conversione (qualità, lato massimo, WebP già fatti ricompressi o copiati).

## [3.6.1] — 2026-11-12

- **Cambiato:** la Libreria è alta tre righe intere di copertine (meno se lo schermo è basso; prima si abbassa il banner) e si ridimensiona quando cambi la dimensione delle miniature: mai copertine tagliate.
- **Cambiato:** nelle Opzioni il lato massimo diventa **"Leggi su:"**, con i dispositivi (iPad, tablet, telefono, monitor) e una spiegazione di cosa fa e quale scegliere.

## [3.6.0] — 2026-11-12

- **Nuovo:** la finestra **Opzioni** diventa quella di tutto il programma, in tre parti:
  - **Libreria:** cartella, spostamento automatico, schema delle cartelle, **controllo all'avvio** (sì/no) e **dimensione delle miniature** (piccole, medie, grandi).
  - **Conversione in WebP:** qualità, **lato massimo** delle pagine (originale, 3200, 2560, 1920 px: le più grandi si riducono), **ricompressione delle pagine già in WebP**, **originali cancellati** invece che nel cestino (dopo la verifica del CBZ) e **numero di processi** (di serie tutti meno uno).
  - **Info e rinomina:** lo **schema proposto** all'apertura, con i tasti dei campi; vuoto, resta l'ultimo usato.

## [3.5.7] — 2026-11-12

- **Nuovo:** nelle **Opzioni** la qualità WebP: **File piccoli** (75, più compressione), **Medio** (85, come prima) o **Alta qualità** (92, file più grandi). Vale per le pagine convertite da ora in poi, anche nell'editor delle pagine; quelle già in WebP non si ricomprimono.

## [3.5.6] — 2026-11-12

- **Cambiato:** la finestra della Libreria finisce subito dopo l'ultima colonna di copertine, senza lo spazio vuoto a destra.

## [3.5.5] — 2026-11-12

- **Nuovo:** pulsante **Opzioni** nella Libreria: cartella della libreria, spostamento automatico dei fumetti sistemati e schema delle cartelle, con i tasti +Publisher, +Series, +Writer, +Penciller, +Year, +StoryArc e + / (sottocartella) che aggiungono o tolgono i pezzi. Tolti dalla schermata principale.
- **Cambiato:** la Libreria è larga una copertina in più.
- **Cambiato:** file e cartelle trascinati da fuori in qualunque punto della finestra, anche sull'albero delle cartelle, aprono la lista di lavoro. I fumetti trascinati dalla Libreria si spostano solo sulle cartelle dell'albero.

## [3.5.4] — 2026-11-12

- **Nuovo:** tasto destro anche sulle card della lista di lavoro: Pagine, Info e rinomina, Sistema, Unisci, Sposta in libreria, Togli dalla lista e Cestina, in base alla selezione. Su una card non selezionata seleziona solo lei.
- **Nuovo:** pulsante **SPOSTA IN LIBRERIA** per i fumetti selezionati nella lista di lavoro (anche già sistemati): finiscono nelle cartelle dello schema, dopo una conferma con l'elenco; si annulla dalla Cronologia.

## [3.5.3] — 2026-11-12

- **Cambiato:** **schermata unica**: niente più schede, la finestra mostra la Libreria. Trascinando dei file compare la lista di lavoro; con **← LIBRERIA** (o quando la lista si svuota) si torna alla Libreria.
- **Cambiato:** la Libreria allarga la finestra come la lista di lavoro più grande.
- **Nuovo:** pulsante **⌂ Tutta la libreria** per tornare alla cartella principale.
- **Nuovo:** tasto destro sui fumetti della Libreria: le azioni possibili per la selezione, compresa **Unisci** (2 o più fumetti).
- **Cambiato:** RIORDINA si chiama **ORDINA IN CARTELLE**; tolto NELLA LISTA. Ogni pulsante ha la sua spiegazione.

## [3.5.2] — 2026-11-11

- **Nuovo:** **spostamento automatico nella libreria**: con la casella "Sposta qui i fumetti sistemati…" spuntata, a fine lavoro i CBZ sistemati nella lista di lavoro finiscono nella libreria, in cartelle costruite dalle info con uno schema come `<Publisher>/<Series>`. I campi vuoti spariscono; un fumetto senza quelle info resta dov'è e viene segnalato. Mai sovrascrivere: un nome già usato prende `_1`.
- **Nuovo:** pulsante **RIORDINA** nella Libreria: sposta i fumetti selezionati nelle cartelle dello schema, dopo una conferma con l'elenco.
- **Nuovo:** gli spostamenti finiscono nella **cronologia** e si annullano come le rinomine, anche se la libreria è su un altro disco.

## [3.5.1] — 2026-11-11

- **Nuovo:** **controllo della libreria** all'avvio: integrità, doppioni (anche in cartelle diverse) e fumetti non ancora in WebP. La prima volta legge tutto (può durare a lungo, si ferma con "Ferma controllo" e riprende da dove era), poi solo i file nuovi o cambiati. Un fumetto spostato o rinominato non viene riletto.
- **Nuovo:** se trova problemi nuovi chiede cosa fare: **Mostra**, **Converti in WebP**, **Cestina doppioni** o **Più tardi**. Il pulsante **Controlla** lo rifà quando vuoi.
- **Nuovo:** nella Libreria il filtro mostra i fumetti **da convertire**, i **doppioni** o i **danneggiati** di tutta la libreria; i nomi sono colorati per stato.
- **Cambiato:** i controlli di integrità e doppioni si salvano su disco (`libreria.json`, accanto alla cronologia delle rinomine): anche l'analisi della lista di lavoro non rilegge i file già controllati.

## [3.5.0] — 2026-11-11

- **Nuovo:** scheda **📚 Libreria**: scegli la cartella dove tieni i fumetti e la vedi nel programma, con l'albero delle cartelle a sinistra e le miniature a destra (anche di tutte le sottocartelle insieme).
- **Nuovo:** dalla Libreria si aprono le **pagine** (doppio click) e **Info e rinomina**, si sistemano o convertono in WebP i fumetti selezionati, si spostano nel cestino o si portano nella lista di lavoro. Avanzamento e Stop sono quelli di sempre.
- **Nuovo:** **gestione delle cartelle**: trascina i fumetti su una cartella dell'albero per spostarli (mai sovrascrivendo), crea una nuova cartella o spostane una nel cestino col tasto destro, rinominala con F2.
- **Nuovo:** le miniature della libreria vengono salvate nella cache del sistema: alla seconda apertura compaiono subito.

## [3.4.5] — 2026-11-06

- **Corretto:** nella ricerca online i risultati di **tutte** le fonti (ComicVine, MyAnimeList, AniList, come già ComicsBox) vengono messi in ordine di parole in comune con il testo cercato. Cercando il nome del file (`Absolute Wonder Woman 12 As My Mothers Made Me`) l'albo giusto finisce in cima, invece di stare in mezzo all'ordine alfabetico per serie e numero.

## [3.4.4] — 2026-11-06

- **Corretto:** su Windows e macOS, convertendo un fumetto con l'estensione maiuscola (`x.CBZ`), il programma segnalava un conflitto con se stesso e con "Sovrascrivi" mandava nel cestino anche il CBZ nuovo. Ora riconosce che è lo stesso file.
- **Corretto:** le info scritte convertendo un CBR, PDF o EPUB seguono le stesse regole dei CBZ: i caratteri non ammessi in XML (a volte presenti nelle trame trovate online) vengono tolti invece di rendere illeggibile il ComicInfo.xml, il numero perde gli zeri iniziali (`007` → `7`) e la lingua diventa il codice standard (`it-it` → `it-IT`).
- **Cambiato:** **Aggiorna app** controlla anche l'impronta (sha256) dell'AppImage scaricata prima di sostituire quella in uso.

## [3.4.3] — 2026-11-06

- **Corretto:** con **Aggiorna app** su Linux l'AppImage prende il nome della nuova versione (es. `ComicOptimizer-v3.4.3-x86_64.AppImage`) e quella vecchia viene tolta; prima restava il vecchio nome.

## [3.4.2] — 2026-11-06

- **Corretto:** nella rinomina un campo vuoto non diventa più "Senza Titolo" o "Senza Serie": sparisce dal nome insieme al suo separatore (`<Series> (<Year>) - <Title>` senza titolo dà `Batwoman (2026)`, `<A> - <B> - <C>` senza B dà `<A> - <C>`).

## [3.4.1] — 2026-11-05

- **Nuovo:** pulsante **Aggiorna app** in basso: mostra la versione in uso e controlla su GitHub se ce n'è una più nuova (la release segnata come Latest). Su Linux l'AppImage si scarica e si sostituisce da sola, poi si riavvia; su Windows e macOS (o dai sorgenti) si apre la pagina della release nel browser.

## [3.4.0] — 2026-11-03

- **Nuovo:** una sola finestra **Info e rinomina**, al posto delle vecchie Rinomina e Info: tutti i campi del ComicInfo.xml (anche disegnatore, volume, arco narrativo, personaggi, team, totale e trama), modifica di più file con `≠` per i valori diversi, estrazione dal nome, numerazione automatica.
- **Nuovo:** nella finestra Info e rinomina la **copertina è grande**, a piena risoluzione, con zoom x2 e x3 e spostamento col mouse.
- **Nuovo:** **ricerca online** completa su ComicVine, MyAnimeList, AniList e ComicsBox, con copertina, filtro e riuso dei risultati di ComicsBox per i file successivi.
- **Nuovo:** il nome nasce dai metadati con uno schema come `<Series> - <Number> - <Title>`; i bottoni dei campi diventano verdi se in uso e al secondo click li tolgono. `/` e `\\` diventano `-`, `:` diventa ` - `.
- **Cambiato:** nei CBZ le info si salvano aggiungendo il nuovo ComicInfo.xml in coda al file, senza riscrivere le immagini: molto più veloce. Gli altri formati vengono ancora convertiti in CBZ.
- **Cambiato:** a fine lavoro la lista **non si svuota più** da sola, così i fumetti convertiti si possono ancora rinominare.
- **Cambiato:** "Annulla rinomina" e l'annullamento dalla Cronologia chiedono **conferma** con l'elenco dei nomi che verranno ripristinati.
- **Cambiato:** la conversione in WebP vale per **tutte le pagine**, anche quando il WebP pesa più dell'originale (restano escluse solo quelle oltre il limite del formato o illeggibili).
- **Tolto:** marcatura col mouse dei pezzi del nome, Cerca/Sostituisci e cerca autore su Wikidata.

## [3.3.1] — 2026-10-25

- **Cambiato:** "Sistema", "Converti", "Solo Ripara" e "Salva info" non estraggono più tutti i fumetti prima di cominciare: ognuno si estrae subito prima di essere convertito (i due successivi si preparano mentre il corrente si converte) e la sua cartella temporanea si cancella appena finito. Con 445 fumetti l'attesa prima del primo fumetto pronto passa da 14 minuti a pochi secondi, e sul disco ci sono al massimo tre fumetti estratti invece di tutti (decine di GB). Un fumetto che non si estrae compare tra gli errori del riepilogo. L'unione di più fumetti li estrae ancora tutti prima, perché le servono insieme.
- **Cambiato:** l'importazione legge l'elenco delle pagine di più file insieme (8 alla volta; i PDF in fila): sulla stessa cartella di 500 file da 10 s a meno di 1 s (con i file già letti dal disco almeno una volta).
- **Cambiato:** l'analisi controlla più fumetti insieme (6 alla volta) e si può fermare con Stop. Il guadagno è piccolo (circa il 10%), perché 7-Zip e unrar usano già da soli più core.
- **Cambiato:** dopo un lavoro, l'analisi non ricontrolla da capo i CBZ appena creati, che sono già stati verificati (risparmia 1-4 s a fumetto).
- **Corretto:** **Stop** ora funziona in ogni fase, non solo durante la conversione: importazione, estrazione ("Preparazione"), analisi e apertura dell'editor si fermano subito (anche un 7-Zip o unrar a metà di un archivio grande), i file temporanei vengono cancellati e si torna allo stato di prima, senza aver toccato nessun fumetto.
- **Cambiato:** durante la conversione, la finestra di Stop spiega cosa succede ("i fumetti già finiti restano convertiti; quello in corso resta com'era") e i pulsanti diventano "Ferma subito", "Finisci questo e fermati", "Continua".
- **Corretto:** il file di log restava vuoto durante i lavori con PDF o conversione WebP: i processi di lavoro aprivano e ruotavano lo stesso file, cancellando quello in cui scriveva l'app. Ora il log lo scrive solo il programma principale.

## [3.3.0] — 2026-10-24

### Formati
- **Nuovo:** si importano i **CB7** (e i `.7z`), anche con le pagine in sottocartelle (ordine naturale) o con l'estensione sbagliata (un 7z chiamato `.cbz`).
- **Nuovo:** si importano gli **EPUB a fumetti**: le pagine nell'ordine di lettura del libro (spine), anche se i nomi dei file sono in un altro ordine; titolo, serie, numero, autori, editore, anno e lingua del libro riempiono la finestra Info e finiscono nel ComicInfo.xml del CBZ.
- **Nuovo:** i file che non si possono importare non spariscono più in silenzio: un solo messaggio li elenca con il motivo (protetto da password, EPUB con DRM, EPUB di solo testo, illeggibile).
- **Cambiato:** la scritta della lista vuota elenca anche CB7, 7Z ed EPUB.
- **Corretto:** 7-Zip e unrar non possono più fermarsi ad aspettare una password: un archivio protetto fallisce subito con il suo motivo.

### Info del fumetto
- **Cambiato:** nella finestra Info le colonne si chiamano come nella Rinomina: **Titolo** (`<tit>`, nel ComicInfo.xml la serie) e **Sottotitolo** (`<sott>`, il titolo della storia). Prima "Titolo" della Rinomina finiva nella colonna "Serie" e non si capiva dove fossero le marcature.
- **Cambiato:** le caselle in alto ("per più righe") si applicano subito alle righe selezionate (o a tutte) mentre scrivi; cancellando il testo tornano i valori di prima. Il pulsante "Applica alle selezionate" non serve più.
- **Cambiato:** nella Rinomina il pulsante "Info…" diventa **"📝 Salva info nel fumetto…"**.

### Rinomine
- **Nuovo:** **cronologia delle rinomine** su disco (`rinomine.jsonl`, accanto al log): ogni file rinominato è registrato subito, anche se il programma si chiude a metà. "Annulla rinomina" funziona anche dopo aver chiuso e riaperto il programma.
- **Nuovo:** pulsante **🕘 Rinomine** in basso: le ultime 50 rinomine con data, file e stato; ognuna si può annullare. I file spostati o convertiti nel frattempo vengono saltati con un avviso, mai sovrascritto niente.
- **Cambiato:** "Pulisci lista" e un nuovo lavoro non tolgono più la possibilità di annullare l'ultima rinomina.
- **Cambiato:** il file di log arriva al massimo a 2 MB (più 3 copie), invece di crescere senza limite con "Mantieni log".

## [3.2.0] — 2026-10-24

### Info del fumetto (ComicInfo.xml)
- **Nuovo:** pulsante **INFO** (compare con una selezione) e finestra "Info del fumetto": una riga per fumetto con Serie, Numero, Titolo, Anno, Autore, Editore, Edizione, Lingua e Manga, da scrivere nel file ComicInfo.xml che Komga, Kavita e YACReader leggono.
- **Nuovo:** le celle si riempiono da sole: dal ComicInfo.xml già presente nel fumetto (CBZ e cartelle) o, se non c'è, dal nome del file con le stesse regole della Rinomina. Doppio click per cambiare una cella; le caselle in alto (con 🔍 Cerca per l'autore) valgono per le righe selezionate o per tutte.
- **Nuovo:** il nome dalle info: con uno Schema (gli stessi schemi pronti e recenti della Rinomina) il fumetto prende anche il nome nuovo, costruito dai valori della tabella. Info e nome si salvano insieme.
- **Nuovo:** nella Rinomina, il pulsante **Info…** porta le righe selezionate (con le marcature e le caselle) nella finestra Info.
- **Cambiato:** `<tit>` e `<sott>` automatici non prendono più i pezzi che sono solo un'etichetta di numero (`Ch.`, `Cap.`, `Vol.`…; una lettera sola solo col punto, così "V" di *V for Vendetta* resta un titolo): in `Juujika no Rokunin (Shiryuu Nakatake) Ch. 015` il sottotitolo non è più "Ch.".
- **Nuovo:** l'Anno deve essere di 4 cifre (in ComicInfo è un numero), altrimenti la riga è rossa; la Lingua si può scrivere anche per esteso (Italiano, English, Giapponese…) e diventa il codice standard.
- **Nuovo:** "Applica alle selezionate" è istantaneo anche con centinaia di righe, e il riepilogo di fine lavoro dice "salvati con le info".
- **Nuovo:** "Salva" usa la procedura sicura di "Solo Ripara": pagine copiate senza ricompressione, nuovo CBZ verificato, originale nel cestino. CBR, PDF e cartelle diventano CBZ. Gli altri campi del ComicInfo.xml (trama, disegnatore…) restano; la lingua diventa il codice standard (ITA → it, ENG → en…). Le righe già uguali al file ("invariato") non vengono riscritte.

## [3.1.0] — 2026-10-21

### Sicurezza e stabilità
- **Corretto:** l'exe per Windows non partiva ("No such file or directory … pymupdf\layout\…") se compilato con PyMuPDF 2.0, uscita da poco: `requirements.txt` resta sotto la 2.0, e se PyMuPDF non funziona l'app parte lo stesso con i PDF disattivati.
- **Corretto:** su Windows, per i file su un disco di rete (NAS, unità mappata, `\\server\…`) "spostare nel cestino" li cancellava per sempre, in silenzio, perché lì il cestino non c'è. Ora quei file non vengono toccati: dopo una conversione l'originale resta dov'è, e "Cestina"/"Pulisci duplicati" li lasciano al loro posto.
- **Corretto:** un file senza permesso di lettura bloccava l'importazione su "Importazione…": ora viene saltato.
- **Corretto:** salvare dall'editor un fumetto senza pagine lo sostituiva con un CBZ vuoto: ora è un errore e l'originale resta com'è.
- **Corretto:** un errore imprevisto nella preparazione di un fumetto o nell'apertura dell'editor (disco pieno, `ComicInfo.xml` illeggibile…) lasciava l'app "occupata" per sempre: ora quel fumetto viene saltato o compare un messaggio.
- **Corretto:** nell'editor, due immagini aggiunte con lo stesso nome (o `01.png` e `01.jpg`) diventavano la stessa pagina e una andava persa.
- **Cambiato:** se il cestino non è disponibile per più file, un solo messaggio con l'elenco (prima una finestra per file, con un consiglio sbagliato su `send2trash`); i file restano al loro posto.
- **Cambiato:** la finestra "Novità" descrive le funzioni della 3.x.

### Rinomina: marcatura dei pezzi del nome
- **Nuovo:** riquadro col nome del fumetto (la riga selezionata o l'ultima cliccata) sopra lo Schema. Selezioni col mouse un pezzo del nome e col tasto destro dici cos'è: Titolo, Numero, Anno, Autore, Editore, Edizione, Lingua, oppure P1, P2… (il successivo libero o un numero a scelta). Si marca esattamente il testo selezionato, a parole intere (una parola presa per più di metà conta): se è solo una parte di un pezzo, il pezzo si divide lì da solo. I gruppi tra parentesi, come `(Shiryuu Nakatake)`, sono pezzi a sé. Ogni pezzo ha uno sfondo più chiaro e in cima al menu compare il testo che verrà marcato.
- **Nuovo:** la marcatura è una regola per tutti i file della finestra, basata sulla posizione del pezzo ("il terzo pezzo"), non sulle lettere: funziona anche con titoli di lunghezza diversa. I file con una struttura diversa (pezzi in più o in meno) diventano rossi con "⚠ schema non applicabile" e non vengono rinominati.
- **Nuovo:** marcando un pezzo, il suo segnaposto entra nello Schema dove c'è il cursore (al posto di `<nome>` se lo schema è solo quello); poi lo sposti o lo cancelli come sempre.
- **Nuovo:** segnaposto `<tit>` (anche `<titolo>`): il pezzo marcato come Titolo o, senza marcature, il primo pezzo di testo del nome (senza i gruppi tra parentesi: `Batman 050 (2016)` → `Batman`).
- **Nuovo:** nel menu anche "Ignora" (toglie il ruolo), "Unisci" (più pezzi diventano uno) e "Dividi" (la selezione diventa un pezzo a sé, senza ruolo), più "Azzera marcature", anche come pulsante.
- **Nuovo:** ogni ruolo ha un colore (palette leggibile anche dai daltonici) e una sottolineatura propria; il testo non marcato è grigio. La legenda sotto il riquadro mostra i ruoli marcati e il loro segnaposto.
- **Nuovo:** Autore, Editore, Edizione e Lingua: se il pezzo marcato c'è nel nome vince quello; se in un file non c'è, si usa la casella sotto (il valore scritto a mano o trovato con 🔍 non viene sovrascritto). Le parentesi attorno al pezzo si tolgono: `(1986)` → `1986`, `[ITA]` → `ITA`.
- **Cambiato:** senza marcature tutto funziona come prima (schemi recenti compresi); con delle marcature, i segnaposto dei ruoli non marcati restano automatici. Le marcature restano cambiando le righe selezionate; si azzerano cambiando "Dividi anche ai numeri" e dopo "Rinomina".
- **Corretto:** uscendo dal "nome singolo" (una sola riga selezionata) con dei segnaposto nello Schema, la riga teneva lo schema scritto (es. `<tit>`) invece del nome calcolato.
- **Nuovo:** l'Aiuto (F1) spiega la marcatura con un esempio passo per passo.
- **Cambiato:** gli schemi pronti nel menu a tendina diventano tre: Manga `<aut> - <tit> - Cap #<num>`, Graphic novel `<aut> - <tit> (<anno>) (<lang>)`, Serie americane `<tit> (<anno>) - #<num> - <sott> (<lang>)`. L'Aiuto ("Come conviene chiamare i file") usa questi tre.
- **Nuovo:** segnaposto `<sott>` (anche `<sottotitolo>`): il pezzo marcato come Sottotitolo o, senza marcature, l'ultimo pezzo di testo dopo il titolo (senza i gruppi tra parentesi); nel menu del tasto destro c'è il ruolo "Sottotitolo".
- **Corretto:** crash della finestra Rinomina dopo "Rinomina" con delle righe selezionate: la tabella cercava i file con i nomi vecchi. Se un file sparisce davvero (spostato o cancellato fuori dall'app) la riga è rossa con "⚠ file non trovato" e non viene rinominata.
- **Nuovo:** un errore non previsto non chiude più l'app di colpo: viene scritto nel log e mostrato in un messaggio, e il programma resta aperto.
- **Nuovo:** pulsante 🧹 accanto allo Schema: svuota gli schemi recenti (con conferma), nel menu restano solo i predefiniti.

## [3.0.0] — 2026-10-14

### Rinomina
- **Nuovo:** si possono rinominare i fumetti direttamente dall'app: doppio click sul nome nella card, tasto **F2** o pulsante "Rinomina selezionati" (compare con almeno un fumetto selezionato).
- **Nuovo:** finestra "Rinomina" con anteprima: una riga per fumetto (ordine naturale), con il nome attuale e il nuovo nome, modificabile a mano cella per cella.
- **Nuovo:** schema del nome libero, con i segnaposto `<nome>` (nome attuale), `<num>` (il numero già presente nel nome, uniformato nelle cifre: ideale per numerazioni sparse), `<n>` (numero progressivo) e `<p1>`, `<p2>`… (i pezzi del nome separati da " - ", per i nomi con più titoli e numeri). Esempio: `<p1> - #<num> - <p3>`.
- **Nuovo:** tasti "_ → spazio", "Iniziali Maiuscole" (senza abbassare le sigle come DC) e Cerca/Sostituisci, sulle righe selezionate o su tutte.
- **Cambiato:** le parti (`<p1>`, `<p2>`…) si dividono anche ai numeri staccati, anche con `#` davanti: "titolo 43 sottotitolo" → titolo · 43 · sottotitolo. Il numero attaccato a una parola (`X-Men2`) non divide; per nomi come "Fantastici 4" si toglie la spunta a "Dividi anche ai numeri". Una parte fatta solo di cifre prende le "Cifre" scelte (43 → 043).
- **Cambiato:** la colonna "Nuovo nome" si aggiorna in tempo reale, anche mentre si scrive in Cerca/Sostituisci (il pulsante "Sostituisci" non serve più). "_ → spazio" e "Iniziali Maiuscole" diventano interruttori (acceso/spento). Le correzioni a mano restano fisse anche cambiando schema o tasti; svuotando la cella torna il nome automatico.
- **Nuovo:** in "Sostituisci con", `*` e `?` rimettono il testo trovato dai jolly di Cerca, nello stesso ordine: Cerca `[*]` e Sostituisci `*` toglie solo le parentesi e tiene il testo (`Titolo [ testo ] 2` → `Titolo testo 2`); `* - *` → `* (*)` scambia i pezzi.
- **Nuovo:** jolly in Cerca: `?` = un carattere, `*` = qualsiasi testo (es. `(*)` toglie ogni gruppo tra parentesi), con la casella "Maiuscole/minuscole", come nel rinomina file di Mint.
- **Nuovo:** righe della tabella selezionabili col mouse, come in un file manager: il click seleziona solo quella riga (un altro click sulla stessa la deseleziona), trascinando o con Shift+click si seleziona un intervallo, Ctrl+click e Ctrl+trascina aggiungono o tolgono righe; pulsanti "Tutte" e "Nessuna". Con righe selezionate si rinominano solo quelle (schema, Cerca/Sostituisci e tasti) e il progressivo `<n>` conta solo loro; senza selezione si lavora su tutte.
- **Nuovo:** con una sola riga selezionata, lo Schema mostra direttamente il suo nome (come quando si rinomina un solo file): si scrive quello nuovo e vale solo per quella riga. Selezionando altro, il nome scritto resta su quella riga come correzione a mano e torna lo schema di prima.
- **Nuovo:** il campo Schema ricorda gli ultimi 10 schemi usati (menu a tendina), anche dopo aver chiuso l'app. Nel menu ci sono anche tre schemi pronti: serie (`<p1> #<p2>`), una storia per numero (`<p1> #<p2> - <p3>`) e testate contenitore con storie a volumi (`<p1> #<p2> - <p3> (Vol. <p4:1>)`).
- **Cambiato:** segnaposto più corti: `<p1>`, `<p2>`… (parti), `<aut>` (autore), `<pub>` (editore), `<edz>` (edizione), `<lang>` (lingua). Le forme lunghe di prima (`<parte1>`, `<autore>`…) funzionano ancora, così gli schemi già salvati restano validi.
- **Corretto:** un numero tra quadre, come in `Y L'ultimo Uomo [01] Senza Uomini`, non divideva le parti (risultava "parte 2 mancante"). Ora divide come un numero staccato; quelli tra parentesi tonde (anni, etichette) no.
- **Nuovo:** pulsante **🔍 Cerca** accanto ad Autore: cerca online gli autori dal titolo del fumetto (ricavato dal nome del file, modificabile) su **Wikidata** (titoli italiani, inglesi e originali; manga, comics e fumetti italiani) e **AniList** (manga), e riempie la casella con il risultato scelto. Viene inviato solo il titolo, e solo premendo il pulsante: l'informativa Privacy è aggiornata.
- **Cambiato:** dopo "Rinomina" la finestra resta aperta per altri passaggi: i nomi attuali si aggiornano, lo Schema torna `<nome>` e Cerca/Sostituisci e interruttori si azzerano (le caselle Autore, Editore, Edizione, Lingua restano). "Annulla" diventa "Chiudi"; "Annulla rinomina" annulla tutti i passaggi fatti nella finestra.
- **Nuovo:** caselle **Autore**, **Editore**, **Edizione** e **Lingua** nella finestra Rinomina, da inserire nello schema con `<aut>`, `<pub>`, `<edz>`, `<lang>` (es. `Berserk (Kentaro Miura) (Panini) Vol. 03 [ITA]`). Se lo schema usa una casella vuota la riga diventa rossa.
- **Nuovo:** segnaposto `<anno>`: l'anno a 4 cifre presente nel nome, preferito quello tra parentesi (`Absolute Batman 024 (2024) (Digital)` → `2024`).
- **Cambiato:** sette schemi pronti nel menu, ognuno con la descrizione del tipo di fumetto (es. "Manga a volumi · <p1> (<aut>) Vol. <p2:2>"; nel campo entra solo lo schema): manga a volumi (`<p1> (<aut>) Vol. <p2:2>`), manga a capitoli (`<p1> (<aut>) Ch. <p2>`), manga in edizione completa (`<p1> (<aut>) (<pub>) Vol. <p2:2> [<lang>]`), comics americani (`<p1> (<anno>) (<aut>) #<p2>`, anche con ` - <p3>` per il sottotitolo), una storia per numero e contenitori (questi due senza autore, che cambia da un numero all'altro). L'Aiuto spiega come conviene chiamare i file e organizzare le cartelle (una cartella per serie) per Komga, Kavita e YACReader.
- **Nuovo:** cifre per singolo segnaposto: `<num:4>` → 0045, `<p4:1>` → 2 (`:1` = il numero così com'è). Senza `:` valgono le "Cifre" del campo.
- **Nuovo:** nell'Aiuto della rinomina, la sezione "Come conviene chiamare i file": testata, `#` e numero a 3 cifre, titolo della storia dopo " - ", anno solo se serve, niente etichette; con esempi per serie, storie e contenitori.
- **Nuovo:** pulsante "Annulla rinomina" nella finestra principale: rimette i nomi di prima ai fumetti dell'ultima rinomina, senza mai sovrascrivere. Sparisce dopo un nuovo lavoro o con "Pulisci lista".
- **Corretto:** il pulsante della rinomina mostrava "Rinomina <n> di …" invece del numero dei file.
- **Corretto:** la finestra di aiuto non scorreva e il testo lungo non si leggeva tutto: ora è un'area con la barra di scorrimento, adattata allo schermo.
- **Nuovo:** pulsante "Aiuto" (o tasto F1) con la spiegazione di schema, segnaposto, tasti e righe rosse.
- **Sicurezza:** si cambia solo il nome sul disco (contenuto ed estensione restano uguali); un file esistente non viene mai sovrascritto. Le righe con un problema (nome già esistente, ripetuto, vuoto, numero o parte mancante) sono rosse e non vengono rinominate. La rinomina non è disponibile durante un lavoro in corso.

### Selezione
- **Nuovo:** selezione trascinando il mouse: premi sulla griglia (anche sopra una card) e trascina; le card toccate dal riquadro si aggiungono alla selezione. Con **Ctrl** premuto vengono invece tolte. Vicino al bordo superiore o inferiore la griglia scorre da sola, così si possono selezionare anche le card fuori vista.
- **Nuovo:** pulsante "Seleziona tutto", che diventa "Deseleziona tutto" appena c'è almeno un fumetto selezionato (un click toglie tutta la selezione), **Ctrl+A** per selezionare tutto ed **Esc** per togliere la selezione.
- **Invariato:** il click su una card la seleziona o deseleziona, Shift+click seleziona un intervallo, il doppio click apre l'editor (o la rinomina, sul nome).
- **Cambiato:** la riga con il suggerimento e la frase ironica (e, durante il lavoro, la barra di avanzamento con STOP) ora sta sotto i pulsanti, su una riga tutta sua: non sparisce più quando compaiono molti pulsanti.
- **Nuovo:** dodici nuove frasi ironiche all'avvio.
- **Corretto:** su schermi stretti la griglia mostrava fino a 7 colonne anche se non ci stavano: le ultime card restavano fuori dalla finestra e non si potevano raggiungere. Ora le colonne si adattano alla larghezza dello schermo (sugli schermi larghi non cambia nulla).

### Interfaccia
- **Cambiato:** pulsanti più compatti, così la finestra non si allarga oltre la griglia: "Sistema tutto" e "Sistema selezionati" diventano un solo pulsante **"Sistema"** (con dei fumetti selezionati chiede se sistemare i selezionati o tutti); "Rinomina selezionati", "Unisci selezionati" e "Cestina selezionati" diventano **"Rinomina"**, **"Unisci"** e **"Cestina"** (la spiegazione completa è nel suggerimento al passaggio del mouse).
- **Nuovo:** banner in stile cyberpunk al posto della scritta "ComicOptimizer, by Shuren" (fumetti in PDF, ZIP e RAR che diventano un CBZ ottimizzato). Si adatta alla larghezza della finestra; si rigenera con `tools/make_banner.py`. Incluso negli eseguibili per Windows e Linux.
- **Cambiato:** rimosso il riquadro "Trascina qui i file", che occupava molto spazio. Quando la lista è vuota la scritta compare al centro dello spazio delle card, senza riquadri, e sparisce appena si importano fumetti. I file si possono rilasciare in un punto qualsiasi della finestra; mentre li trascini la scritta e il bordo della griglia si illuminano.
- **Cambiato:** con la lista vuota la schermata è pulita: spariscono i pulsanti in alto, dietro la scritta "Trascina qui i file" compare un disegno al neon fatto solo di contorni (si rigenera con `tools/make_drop_art.py`) e il suggerimento azzurro diventa una frase d'invito ironica. Appena ci sono fumetti tutto torna come prima.
- **Corretto:** con la finestra massimizzata la griglia restava a 7 colonne e il banner piccolo, con molto spazio vuoto. Ora le colonne si adattano a tutta la larghezza (es. 9–10 su uno schermo da 2000 px), la griglia è centrata e il banner si allarga fino alla sua risoluzione piena; ripristinando la finestra torna la larghezza calcolata sulle card.
- **Corretto:** importando i fumetti, lo spazio delle card era di poco troppo basso e compariva la barra di scorrimento anche con una sola fila (la riga dei pulsanti ricompare e il banner è più alto con molte colonne). Ora la finestra si allunga quanto serve per una fila intera; se lo schermo è troppo basso, si abbassa il banner.
- **Corretto:** con pochi fumetti, il doppio click sul nome di una card per rinominarla poteva finire su un'altra zona: al primo click comparivano i pulsanti della selezione, la finestra si allargava e il banner, diventando più alto, spingeva giù le card. Ora il banner segue la larghezza della griglia (non cambia altezza) e la finestra si allarga solo dopo il tempo di un doppio click.
- **Nuovo:** a fine lavoro, chiuso il riepilogo, la lista si pulisce da sola se tutti i fumetti sono "CONVERTITO" (sistemati e in WebP). Se anche uno solo è in un altro stato, la lista resta.

### Compilazione
- **Nuovo:** script per compilare in locale, senza GitHub Actions: `tools/build_appimage.sh` (AppImage, su Linux) e `tools/build_windows.ps1` (exe, su Windows), con le stesse opzioni della compilazione su GitHub.
- **Nuovo:** versione per macOS: `tools/build_macos.sh` crea `ComicOptimizer.app` e un DMG, con 7-Zip incluso (legge anche i RAR). Va lanciato su un Mac; l'app funziona sui Mac con lo stesso processore (Apple Silicon o Intel) e non è firmata (la prima volta: tasto destro → Apri).
- **Corretto:** su macOS l'avviso "Dipendenze mancanti" chiedeva `unrar` e suggeriva `apt`: ora, come su Windows, basta 7-Zip. 7-Zip viene cercato anche con il nome `7zz` e nelle cartelle di Homebrew; il log dell'app per Mac va in `~/Library/Logs/ComicOptimizer`.

### Sicurezza e affidabilità (revisione del codice)
- **Corretto:** si potevano avviare due lavori insieme (per esempio "Fix" su una card mentre era in corso "Sistema tutto"): la risposta a un conflitto di nomi arrivava al lavoro sbagliato e il primo restava bloccato per sempre, fino a un possibile crash alla chiusura. Ora c'è un lavoro alla volta: Fix, Edita, Sistema, Unisci, Rinomina e Cestina chiedono di attendere la fine di quello in corso (anche durante l'estrazione).
- **Corretto:** se il cestino non era disponibile (dischi di rete, alcune chiavette), l'originale veniva cancellato definitivamente. Ora resta al suo posto; nella riparazione "sul posto" di un .cbz il vecchio file viene conservato come `.bak`. Mai cancellazioni definitive.
- **Corretto:** su macOS, se send2trash falliva, il cestino passava per uno script in cui il nome del file finiva dentro il testo: un nome costruito apposta poteva eseguire comandi. Ora il nome viene passato a parte.
- **Nuovo:** trascinando una cartella di immagini con più sottocartelle, l'app chiede conferma prima di farne un unico fumetto (una libreria trascinata per sbaglio diventava un solo CBZ enorme).
- **Migliorato:** dopo ogni lavoro l'analisi ricontrolla solo i file cambiati, non più tutta la lista (con centinaia di fumetti voleva dire minuti di attesa).
- **Migliorato:** le miniature si caricano poche alla volta (quanti sono i core): importando migliaia di CBR non partono più migliaia di processi 7z insieme. Le miniature non riuscite non lasciano più thread in memoria.
- **Corretto:** una cartella di immagini e un CBZ con lo stesso nome non sono più segnati come duplicati (e "Pulisci duplicati" non cestina più la cartella).
- **Cambiato:** lo stato dei fumetti (da sistemare / OK / convertito) è deciso da una sola regola, uguale all'importazione e all'analisi; sparisce il falso errore "check_status error" nel log per le cartelle. Un archivio di formato sconosciuto risulta "da sistemare" invece di "OK".
- **Cambiato:** l'apertura dell'editor usa la stessa estrazione degli altri lavori (circa 70 righe in meno); tolto codice inutilizzato.

### Test
- **Nuovo:** `tests/test_processing.py`: riparazione, WebP, cartelle di immagini, unione, originali al sicuro senza cestino, analisi, un lavoro alla volta, conferma delle cartelle, miniature.
- **Nuovo:** cartella `tests/` con i test automatici della rinomina e della selezione (`venv/bin/python tests/test_rename.py`, `tests/test_selection.py`, `tests/test_layout.py`, `tests/test_platform.py`, `tests/test_processing.py`, `tests/test_online.py`).

## [2.9.0] — 2026-10-13

### Editor delle pagine
- **Nuovo:** doppio click su una pagina per vederla in grande. Le frecce ← → (da tastiera o con i pulsanti ◀ ▶ accanto al nome del file) passano alla pagina precedente o successiva (nell'ordine attuale dell'editor); Esc o un click fuori chiudono l'anteprima. In basso compaiono la posizione (es. "12 / 163") e il nome del file. La finestra si adatta agli schermi piccoli.

### Cartelle di immagini
- **Nuovo:** una cartella trascinata nell'app che contiene solo immagini (anche dentro sottocartelle) diventa un unico fumetto, con la sua card. "Fix" crea il CBZ con il nome della cartella, accanto ad essa, anche in WebP.
- **Nuovo:** le pagine seguono l'ordine naturale, in profondità: prima le immagini della cartella, poi ogni sottocartella in ordine naturale, e così via; vengono rinumerate di seguito (0001, 0002…). Il log riporta l'elenco delle sottocartelle nell'ordine usato.
- **Nuovo:** se la cartella ha sia immagini sciolte sia sottocartelle, l'app chiede se le immagini sciolte vanno prima o dopo le sottocartelle.
- **Nuovo:** il ComicInfo.xml della cartella principale viene conservato (con `<PageCount>` aggiornato); quelli nelle sottocartelle vengono ignorati.
- **Nuovo:** la cartella originale va nel cestino solo dopo la verifica del nuovo CBZ. Se il cestino non è disponibile la cartella resta al suo posto (mai cancellata definitivamente).
- **Invariato:** le cartelle miste (immagini più PDF, CBZ o altro) si importano come prima: solo i file dentro, le immagini sciolte vengono ignorate. Le cartelle vuote o con sola spazzatura vengono scartate.
- **Cambiato:** anche `Thumbs.db`, `ehthumbs.db` e `desktop.ini` sono considerati spazzatura.

### Unione di fumetti
- **Nuovo:** con almeno due fumetti selezionati compare il pulsante "Unisci selezionati". I fumetti (anche di formati diversi: CBZ, CBR, ZIP, RAR, PDF, cartelle di immagini) vengono uniti in ordine naturale del nome in un unico CBZ, con le pagine rinumerate di seguito.
- **Nuovo:** nella finestra di unione si sceglie il nome (suggerito: la parte comune dei nomi senza il numero del capitolo) e la destinazione (di default la cartella del primo fumetto), poi "Unisci" oppure "Unisci e converti" (WebP).
- **Nuovo:** il nuovo CBZ viene verificato prima di toccare gli originali, che poi vanno nel cestino. Se anche un solo fumetto non si legge, l'unione viene annullata e gli originali restano intatti.
- **Nuovo:** si conserva il ComicInfo.xml del primo fumetto: `<PageCount>` diventa il totale, `<Title>` il nome scelto, `<Pages>` e `<Number>` vengono rimossi.
- **Corretto:** con "Sovrascrivi" su un file già presente nella griglia rimaneva una card in più; ora la griglia mostra una sola card per il file finale.

### Linux
- **Corretto:** nell'AppImage il log veniva creato in una cartella `~/ComicOptimizer`, che restava vuota alla chiusura. Ora va in `~/.local/state/ComicOptimizer` (o in `$XDG_STATE_HOME/ComicOptimizer`). La vecchia cartella vuota si può cancellare a mano.

## [2.8.0] — 2026-10-12

### Struttura del codice
- **Cambiato:** `main.py` (quasi 3000 righe) è stato diviso nel pacchetto `comicoptimizer/`, con un modulo per ogni compito: `config`, `logsetup`, `utils`, `pdf`, `archives`, `images`, `cbz`, `workers`, `style`, `dialogs`, `card`, `editor`, `main_window`, `app`.
- **Invariato:** il comportamento del programma. Il codice è stato solo spostato; i fumetti di prova (CBZ, ZIP, PDF) producono file identici a quelli della 2.7.1, sia in "Solo Ripara" sia in "Converti WebP", anche nell'eseguibile compilato.
- **Invariato:** `main.py` resta il punto di avvio (`python3 main.py`) e il comando di compilazione con PyInstaller non cambia.
- **Cambiato:** l'icona e la cartella `bin` (7-Zip su Windows) si cercano ora nella cartella del progetto, sopra il pacchetto.
- **Nuovo:** la versione si cambia in un solo punto, `comicoptimizer/config.py` (`APP_VERSION`).

## [2.7.1] — 2026-10-08

### Interfaccia
- **Rimosso:** il pulsante "Analizza" dalla barra in alto. L'analisi parte già da sola all'aggiunta dei file, quindi il pulsante era superfluo; si guadagna spazio per gli altri pulsanti.
- **Cambiato:** nella finestra del log il pulsante "Salva su file" ora si chiama "Salva".
- **Nuovo:** una riga in più nei Credits.

## [2.7.0] — 2026-10-08

### Sicurezza dei file
- **Corretto:** le pagine sotto i 5 KB (pagine bianche, crediti, pagine WebP semplici) venivano scartate in silenzio durante la riparazione/conversione, e l'originale veniva poi cancellato. Ora si controlla che siano state estratte *tutte* le pagine previste; se ne manca anche una il file viene saltato e l'originale resta intatto.
- **Corretto:** l'originale veniva cancellato definitivamente *prima* di spostare il nuovo CBZ, senza verificarlo. Ora il nuovo archivio viene verificato (integrità + numero di pagine) e solo dopo l'originale viene spostato nel **cestino**.
- **Corretto:** "Sistema tutto → Converti WebP" riconvertiva anche i fumetti già convertiti, perdendo qualità ad ogni passaggio. Ora sono esclusi, e le singole pagine già in WebP vengono copiate senza ricompressione.
- **Corretto:** ComicInfo.xml veniva perso. Ora viene conservato; `<PageCount>` viene aggiornato e `<Pages>` rimosso se le pagine sono cambiate o sono state riordinate nell'editor.
- **Corretto:** interrompendo il lavoro ("Annulla subito" / "Termina in corso") le cartelle temporanee dei file non ancora elaborati restavano sul disco. Ora vengono sempre eliminate; all'avvio vengono ripulite anche quelle rimaste da sessioni chiuse male.
- **Corretto:** se send2trash non riusciva a cestinare un file (es. dischi di rete) l'app poteva andare in crash. Ora ripiega sul metodo di sistema.


### Conversione immagini
- **Corretto:** le immagini CMYK, a 16 bit o con trasparenza facevano fallire l'intero fumetto. Ora vengono convertite correttamente (trasparenza su sfondo bianco).
- **Corretto:** le pagine più alte/larghe di 16383 px (limite del WebP) facevano fallire il fumetto. Ora restano nel formato originale.
- **Nuovo:** se il WebP pesa più dell'immagine originale, la pagina resta nel formato originale.
- **Nuovo:** una pagina problematica non fa più fallire l'intero fumetto: viene lasciata com'è e segnalata nel log.
- **Nuovo:** conversione WebP **su più core** in parallelo (tutti i core meno uno, per lasciare fluida l'interfaccia).
- **Nuovo:** i CBZ creati riportano un marcatore nel commento dell'archivio, così lo stato "CONVERTITO" è riconosciuto anche se alcune pagine sono rimaste nel formato originale.

### PDF
- **Nuovo:** le pagine-scansione (una sola immagine a tutta pagina, senza testo o disegni vettoriali sopra) vengono estratte nella **qualità originale**.
- **Migliorato:** le altre pagine vengono renderizzate in JPEG invece che in PNG (file molto più leggeri).
- **Migliorato:** uso di `import pymupdf` (il vecchio nome `fitz` è deprecato), con compatibilità per le versioni precedenti.
- **Corretto:** l'estrazione delle pagine-scansione dei PDF con immagini Flate/PNG poteva richiedere circa 2,7 secondi a pagina (16 minuti per 353 pagine). Ora le immagini vengono decodificate direttamente alla risoluzione originale (JPEG qualità 95; le pagine già JPEG sono copiate senza ricodifica; le scansioni a 1 bit restano PNG) e l'estrazione è circa 40 volte più veloce.
- **Migliorato:** il controllo "pagina-scansione o pagina con testo/vettori" usa `get_bboxlog()` (circa 0,1 ms a pagina invece di circa 100 ms).
- **Nuovo:** l'estrazione dei PDF con almeno 16 pagine usa più core in parallelo.
- **Nuovo:** durante la preparazione di un PDF compare l'avanzamento pagina per pagina (es. "Estrazione: nome.pdf (120/353 pagine)") con la barra di progresso.

### Duplicati e coerenza
- **Nuovo:** i duplicati vengono riconosciuti anche per contenuto (stesso numero di pagine e stesse dimensioni delle immagini), non solo per nome. Viene tenuto il .cbz valido con il nome più corto.
- **Corretto:** le estensioni delle pagine erano gestite in due liste diverse (GIF, BMP e TIFF venivano impacchettate ma non contate). Ora la lista è unica.

### Windows
- **Nuovo:** eseguibile per Windows, compilato automaticamente da GitHub Actions ad ogni Release (zip con 7-Zip incluso, nessuna installazione necessaria).
- **Nuovo:** 7z e unrar vengono cercati prima nel pacchetto, poi nel PATH, poi nelle cartelle di installazione standard di Windows. Su Windows basta 7-Zip, che legge anche RAR e RAR5.
- **Corretto:** su Windows ogni estrazione avrebbe aperto per un attimo una finestra di console: ora i programmi esterni partono nascosti.
- **Corretto:** nomi di file con lettere accentate negli archivi letti da 7-Zip su Windows.
- **Corretto:** il log veniva scritto nella cartella corrente (su Windows potenzialmente non scrivibile). Su Windows e nell'eseguibile ora va in `%LOCALAPPDATA%\ComicOptimizer`.
- **Corretto:** percorsi normalizzati all'importazione (evita doppioni nella griglia con i percorsi misti `/` e `\` di Windows).
- **Migliorato:** avviso delle dipendenze mancanti specifico per Windows; errore critico mostrato in una finestra (nell'exe non c'è console).

### Interfaccia
- **Nuovo:** a fine lavoro compare un riepilogo con fumetti elaborati, saltati, errori, spazio risparmiato e tempo impiegato.
- **Nuovo:** notifica di sistema con suono a fine lavoro (disattivabile con la casella "🔔 Avvisi" in basso).
- **Nuovo:** restyle grafico: pulsanti arrotondati con effetto al passaggio del mouse, barre di scorrimento sottili, caselle e barra di avanzamento nello stesso stile. Lo stile è ora in un unico foglio (`STYLESHEET`) invece che scritto pulsante per pulsante.
- **Corretto:** con un solo fumetto i pulsanti della barra in alto venivano tagliati. Ora hanno la larghezza del testo e la finestra si adatta quando compaiono "Sistema selezionati", "Cestina selezionati" e "Pulisci duplicati".
- **Corretto:** versione allineata a 2.7.0 in titolo, popup Novità, README e requirements.
- **Corretto:** errore del sistema di log alla chiusura del programma.
- **Corretto:** il log (terminale e finestra Log) si riempiva di messaggi di debug di Pillow (es. "failed to import FpxImagePlugin: No module named 'olefile'"). Ora le librerie esterne registrano solo avvisi ed errori.
- **Corretto:** su monitor piccoli o a bassa risoluzione, l'editor delle pagine e la finestra del log potevano aprirsi più grandi dello schermo, lasciando i pulsanti in basso (es. "SALVA") fuori dalla parte visibile. Ora si adattano allo schermo disponibile.
- **Corretto:** su schermi molto stretti, alcuni pulsanti della barra in alto o di quella in basso potevano finire fuori dalla finestra. Ora, se non c'è spazio a sufficienza, compare una barra di scorrimento orizzontale per raggiungerli comunque.
