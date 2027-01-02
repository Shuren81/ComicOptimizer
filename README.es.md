<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.1

**La herramienta completa para organizar, reparar y optimizar tu biblioteca de cómics digitales.**

Gratuito y de código abierto. Sin anuncios ni telemetría: tus cómics nunca salen de tu ordenador.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/licencia-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="versión" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=versi%C3%B3n&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-funciones-principales"><img alt="6 idiomas" src="https://img.shields.io/badge/idiomas-6-7a3fc0"></a>

**[Descarga](#-descarga)** · [Funciones](#-funciones-principales) · [Capturas](#screenshots) · [Privacidad](#️-privacidad-y-seguridad) · [Novedades](#-novedades)

[English](README.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md)

</div>

Creado con pasión por **Michele** *"Shuren"* **Bancheri**, ComicOptimizer nació para convertir colecciones desordenadas y pesadas en bibliotecas ligeras, estandarizadas y listas para cualquier lector.

<a id="screenshots"></a>

![Biblioteca](docs/schermate/es/libreria.png)

<img src="docs/schermate/es/info.png" alt="Información y renombrar" width="49%"> <img src="docs/schermate/es/lavoro.png" alt="Lista de trabajo" width="49%">

### 🆕 Novedades

**v4.8: valores personalizados, y las series con su año.** En *Opciones*, la calidad y el lado largo de las páginas tienen ahora también *Valor personalizado*, junto a las opciones ya preparadas. La búsqueda en línea rellena también *Count* (cuántos números tiene, solo en las series terminadas) y, desde ComicVine y ComicsBox, *Volume* (el año en que empezó la serie): con el nuevo botón `+Volume`, `<Publisher>/<Series> (<Volume>)` mantiene separadas las series con el mismo nombre. Los avisos con una lista de archivos se leen mejor, también se abren los archivos `.cbt` y las páginas JPEG XL (`.jxl`), y la ventana se vuelve a abrir maximizada si la cerraste así.

**v4.7: una carpeta para los tomos únicos.** Con `<Series> (<Publisher>)` cada tomo único tenía una carpeta para él solo. Ahora en *Opciones → Bibliotecas* puedes rellenar *Tomos únicos*, por ejemplo `Tomos únicos (<Publisher>)`: allí van los cómics sin número y solos en su serie, tanto al ordenar en carpetas como con el movimiento automático. Cuando llega el segundo de la misma serie, va a una carpeta propia. Vacío, no cambia nada. Y hasta el 6 de enero la ventana de bienvenida celebra el Año Nuevo. 🎆

**v4.6: la búsqueda dentro de *Información y renombrar*.** La búsqueda en línea ya no se abre en una ventana aparte: ocupa el lugar de los campos, con la lista de cómics siempre a la izquierda y las dos portadas a la derecha. La del archivo es verde y la encontrada, amarilla; si la tomas y activas *Usar como portada principal*, pasa a verde, y la antigua indica a qué página va. *Volver a los campos* cierra solo la búsqueda. Ahora también puedes tomar portadas para PDF, CBR y carpetas: entran en el CBZ nuevo con *Guardar información, convertir y mover ▸*. La Biblioteca y el Taller tienen ahora el mismo ancho, con una portada más por fila. En *Opciones* eliges si *Usar como portada principal* empieza activada o desactivada. Cuando una fuente da como título solo el tipo de volumen (*HC*, *TPB*…), ahora va a *Format* y el título queda vacío. Los tomos recopilatorios (*Vol. 1: …*) ya no reciben el número de un cómic suelto.

**v4.5: portadas alternativas.** En la búsqueda en línea, las flechas ◀ ▶ bajo la portada recorren todas las que ComicVine o Metron tienen del número. *Tomar todas* o *Tomar seleccionada* las añade al CBZ al guardar: después de la primera página, desde la 2, o delante si activas *Usar como portada principal*. La portada del cómic siempre se conserva. En un cómic en WebP también pasan a WebP. Entre las imágenes de ComicVine puede haber también páginas interiores: échales un vistazo antes de tomarlas todas.

**v4.4: búsqueda por ISBN.** Escribe o pega el ISBN de un tomo en el campo de búsqueda (10 o 13 cifras, con o sin guiones), con cualquier fuente: serie, título, editorial, año y autores llegan de SBN, el catálogo de las bibliotecas italianas, y el número de las páginas de ComicsBox ya guardadas en el disco, si el cómic está ahí. El ISBN se guarda en el nuevo campo *GTIN*. Sirve para los tomos publicados en Italia; los números de quiosco no tienen ISBN. La conversión a escala de grises y la exportación a EPUB también son mucho más rápidas. En ComicsBox también puedes pegar el enlace de un autor (`comicsbox.it/autore/…`): la búsqueda muestra todas sus obras catalogadas, con editorial y fecha. O pulsa *Buscar autor…* y escribe el nombre: funciona en ComicsBox, ComicVine, Metron, AniList, MangaDex y Manga Passion; si las obras son series, luego eliges el número. Para trabajar solo con los CBR, elige el filtro *Solo CBR* en la Biblioteca (vale para la carpeta abierta y sus subcarpetas) o pulsa *Seleccionar CBR* en la lista de trabajo; mientras trabaja, el programa muestra por qué cómic va, por ejemplo [3/120]. Donde no hay papelera, como en los discos de red (NAS), los duplicados se pueden poner en una carpeta *TRASH* dentro de la biblioteca, que el programa ya no revisa: la vacías cuando quieras. Allí también puedes borrarlos para siempre, tras comprobar la copia que queda. En el primer inicio, el programa propone activar la carpeta *TRASH* para todo lo que quita donde no hay papelera (también los originales tras una conversión); se cambia en *Opciones*. Acuérdate de vaciarla después de revisarla.

**v4.3: ComicsBox busca primero en el disco.** La búsqueda mira primero las páginas de ComicsBox ya guardadas en el disco, por serie, título y número, aunque la coincidencia sea parcial; solo accede al sitio si no encuentra nada, o con *Buscar en el sitio*. Al elegir una serie se abre la lista de sus números (número, título, fecha), con el más parecido al archivo ya seleccionado.

**v4.2: conversión a JPG.** *ACCIONES → Convertir a JPG*, en la Biblioteca y en el Taller, pasa todas las páginas a JPG: para los lectores que no abren WebP o para los cómics con imágenes en formatos distintos. Usa la calidad y el tamaño *Leer en* elegidos para el WebP, y las páginas que ya están en JPG se copian sin perder calidad.

**v4.1: tema de invierno.** De diciembre a febrero el programa se viste de invierno solo (azul noche, hielo y dorado, con nieve en el título); del 1 de diciembre al 6 de enero aparecen también las luces y los gorros de Navidad. En *Opciones → Apariencia* puedes dejarlo todo el año (*Invierno*) o nunca (*Clásico*). Esta versión incluye además unas 360 correcciones en los textos y muchos errores resueltos: consulta el [changelog](CHANGELOG.md).

**v4.0: seis idiomas.** Además de italiano e inglés, el programa está ahora en portugués brasileño, español, francés y alemán: se elige en el primer inicio o en *Opciones → Idioma*. ¿Alguna traducción suena mal? Abre una incidencia.

**v4.0: fuentes de búsqueda para cada idioma.** *Grand Comics Database* busca ahora primero las ediciones del país de tu idioma (Italia, EE. UU., Brasil, España, Francia, Alemania), con sus portadas. Fuentes nuevas: *MangaDex* (título y argumento del manga en tu idioma, cuando existen) y *Manga Passion* (manga publicado en Alemania, tomo a tomo). No hace falta ninguna clave; en *Grand Comics Database*, una cuenta gratuita (*Opciones → Búsqueda en línea*) sube el límite de 30 peticiones por hora a 2000 al día. Sin cuenta, son unos diez números por hora: el programa indica en cuántos minutos volver a intentarlo, y las series ya buscadas quedan guardadas durante un día.

**v3.18–3.19: la biblioteca de un vistazo, un ComicsBox más listo.** En la cuadrícula de la Biblioteca cada portada muestra su número de páginas, y un ✓ verde marca los cómics que ya tienen la información (ComicInfo.xml): los pendientes se reconocen enseguida. Las páginas leídas de ComicsBox se guardan en el disco (las fichas de los números y las páginas completas de las series no caducan), las peticiones se espacian y el programa avisa cuando se ha quedado a medias; en la ventana de búsqueda puedes decirle que *insista hasta el final de la serie* y que *descargue las fichas de todos los números*, y así una serie de 300 números se aplica de una sola vez. Para las series antológicas (p. ej. 100% Panini) propone el *StoryArc* («The Witcher»), para encontrar los números de una misma saga. Los duplicados enviados a la papelera se anotan en el registro y un aviso dice cuántos son.

**v3.17: escala de grises, bibliotecas, informes.** *ACCIONES → Convertir a escala de grises* pasa todas las páginas a blanco y negro (para los lectores e-ink), y en *Opciones* las páginas en blanco y negro guardadas en color se pueden guardar en escala de grises, más ligeras. *Ordenar en carpetas* (botón derecho en la Biblioteca) ahora también mueve los cómics a otra biblioteca, con su patrón de carpetas. El resumen de fin de trabajo tiene *Guardar informe…* (un JSON con cada cómic y su SHA-256). En la línea de comandos: `--output-dir` deja intactos los originales, `--manifest` escribe el mismo informe, y los archivos dañados que han perdido páginas terminan con código de salida 3.

**v3.16: Suwayomi.** Marca *Suwayomi* en una biblioteca, en *Opciones → Bibliotecas*: los capítulos que se llaman solo `Chapter 12` toman la serie de la carpeta superior y, al importar, el programa pregunta cuando los nombres parecen capítulos de Suwayomi. Cientos de cómics ya no bloquean la ventana al terminar el trabajo.

**v3.15: EPUB y línea de comandos.** *Exportar EPUB* crea de cada CBZ un EPUB listo para los lectores electrónicos (Kobo, Kindle, Komga), con serie, autores y sentido de lectura del manga, y *Leer en* incluye ahora los Kobo y los Kindle. En un servidor, `ComicOptimizer --convert CARPETA --webp` convierte sin abrir la ventana (consulta la *Guía rápida*). En Debian, los RAR se leen con `unar`.

**v3.14: en inglés.** Todo el programa está también en inglés: el idioma se elige en el primer inicio (después, en *Opciones → Idioma*). Al iniciar comprueba además que estén 7-Zip, unrar y las bibliotecas necesarias, y propone instalarlos (en Linux con el gestor de paquetes; si no, explica dónde descargarlos).

Versiones anteriores: [CHANGELOG.md](CHANGELOG.md) (en inglés e italiano).

### ✨ Funciones principales

***📚 Biblioteca***

* **Tu colección en el programa:** una o varias bibliotecas (p. ej. cómics españoles, manga, cómics americanos), cada una con su nombre, su carpeta y su patrón de carpetas. Árbol de carpetas y miniaturas (también de todas las subcarpetas juntas) con el número de páginas y un ✓ verde en los cómics que tienen la información, con páginas, Información y renombrar, Acciones, Unir y Papelera desde los botones o el menú del botón derecho.
* **Comprobación de la biblioteca:** duplicados (dentro de cada biblioteca, también en carpetas distintas), archivos dañados y cómics que no están en WebP. La primera vez lo lee todo; después, solo los archivos nuevos o modificados. Un filtro muestra los problemas de toda la biblioteca. El filtro *Posibles duplicados* encuentra también el mismo cómic guardado en archivos distintos (p. ej., JPG y WebP) comparando el aspecto de algunas páginas: solo los muestra. *No son duplicados / conservar todas las copias* (clic derecho) deja de señalar las copias que quieres conservar.
* **Carpetas en orden:** los cómics se mueven arrastrándolos al árbol, o a carpetas creadas a partir de su información (`<Publisher>/<Series>`), también de forma automática después de arreglarlos. Nunca se sobrescribe nada, y los movimientos se pueden deshacer desde el Historial.

***🛠️ Estandarización universal***

* **Conversión total:** importa archivos .pdf, .cbr, .rar, .zip, .cb7, .7z, .cbt y .epub (de cómics) y conviértelos al estándar .cbz. Los archivos con contraseña o DRM, y los EPUB de solo texto, se indican en un mensaje en vez de desaparecer.
* **Optimización WebP:** reduce drásticamente el tamaño de tu colección sin sacrificar la calidad visual. En Opciones eliges la calidad y el dispositivo en el que lees: las páginas más grandes que su pantalla se reducen. Convierte también las páginas en JPEG 2000 (`.jp2`) y JPEG XL (`.jxl`), que casi ningún lector abre.
* **Limpieza de archivos:** los archivos «basura» como .DS_Store, __MACOSX o los temporales se eliminan automáticamente.

### 🧠 Inteligencia y control

* **Análisis de duplicados:** los archivos con el mismo nombre (p. ej. .cbr y .cbz) y los que tienen un contenido idéntico (mismo número de páginas y mismas dimensiones de las imágenes) se reconocen como duplicados, aunque se llamen de otra forma. El análisis empieza solo cuando añades archivos.
* **Editor avanzado:** un editor visual integrado para reordenar páginas, eliminar escaneos malos o añadir imágenes nuevas a un archivo existente. Haz doble clic en una página para verla en grande.
* **Carpetas de imágenes:** una carpeta que contiene solo imágenes (también en subcarpetas) se convierte en un único cómic, con las páginas en orden natural.
* **Unión de cómics:** varios cómics seleccionados se convierten en un único CBZ, con el nombre y el destino que elijas.
* **Información y renombrar:** metadatos y nombre de uno o varios cómics en una sola ventana, con búsqueda en línea, vista previa y sin sobrescribir nada.
* **Integración con el sistema:** los duplicados y los originales sustituidos van a la papelera del sistema (send2trash, con gio trash como alternativa en Linux).
* **Seis idiomas:** italiano, inglés, portugués brasileño, español, francés y alemán; el idioma se elige en el primer inicio y se puede cambiar en Opciones.

### 🔎 Búsqueda en línea: qué llega de cada fuente

<details>
<summary>Abrir las tablas</summary>

| Campo | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | año de inicio | año de inicio | 1, 2, 3… | – | – | – | – | – |
| Count | – | si terminó | si terminó | si terminó | si se sabe | si se sabe | si se sabe | si terminó |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | del título | ✓ | – | – | – | – | – |
| Format | – ² | ✓ en inglés | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + enlace | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | alemán |
| Portadas alternativas | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year y Summary solo al elegir un tomo, no la serie.<br>
² Si el título es solo «HC», «TPB» o similar, pasa a *Format*.

| Fuente | Acceso | Pasos |
| --- | --- | --- |
| ComicVine | clave gratuita | búsqueda, ficha del número, luego la serie (editorial y año de inicio) |
| ComicsBox | libre | lee las páginas del sitio: búsqueda, número, luego la serie (Volume, Count, Format) |
| Metron | cuenta gratuita | búsqueda, ficha del número, luego la serie (Count) |
| Grand Comics Database | libre (30 peticiones por hora), o cuenta gratuita | búsqueda de la serie, lista de sus números (Count, sin reimpresiones), ficha y portada |
| MyAnimeList | Client ID gratuito | una sola petición |
| AniList, MangaDex | libre | una sola petición |
| Manga Passion | libre | búsqueda de la edición, lista de los tomos, argumento del tomo |

* **Count** solo se rellena cuando la fuente dice cuántos números tiene la serie al final. ComicVine no dice si una serie ha terminado, así que de ahí no llega Count.
* **Volume:** ComicVine da el año de la edición original, ComicsBox el de la edición italiana, Metron un número progresivo. Si lo usas en los nombres de las carpetas, conviene usar siempre la misma fuente para cada serie.
* **ComicsBox:** al menos 4 segundos entre una petición y otra. Las páginas se quedan en tu disco, y la búsqueda mira primero ahí.
* **MyAnimeList, AniList y MangaDex** conocen la serie, no cada tomo: el número sigue siendo el de tu archivo.
* **Idioma:** Grand Comics Database busca primero las ediciones del país de tu idioma; MangaDex da título y argumento en tu idioma, cuando los hay.
* **ISBN:** si escribes un ISBN se usa SBN (el catálogo de las bibliotecas italianas), con cualquier fuente elegida. Da Series, Number, Title, Year, Publisher, autores, idioma y GTIN, sin portada ni argumento. Lo que falta se toma de las páginas de ComicsBox que ya están en el disco, si el cómic está ahí.

</details>

### 📥 Descarga

Descárgalo en la página de [Releases](https://github.com/Shuren81/ComicOptimizer/releases).

#### 🪟 Windows

Descarga el archivo **ComicOptimizer-…-windows.zip**, extrae la carpeta ENTERA y abre `ComicOptimizer.exe`. 7-Zip ya está incluido; no hay que instalar nada más.

*Actualizar* descarga la nueva versión, la comprueba, sustituye la carpeta del programa y lo reinicia (desde la 4.4; desde una versión anterior, descarga el zip a mano una vez más). Tus archivos de la carpeta se quedan, y si algo sale mal vuelve la versión anterior. Si no se puede escribir en la carpeta (p. ej. *Archivos de programa*), abre la página de descarga.

En el primer inicio, Windows puede mostrar el aviso «Windows protegió su PC» porque el ejecutable no está firmado: haz clic en **Más información → Ejecutar de todas formas**.

En Windows, el registro está en `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

GitHub Actions compila automáticamente la versión para Windows (`.github/workflows/build.yml`) con cada nueva Release.

#### 🐧 Linux (AppImage)

Descarga la AppImage en la página de [Releases](https://github.com/Shuren81/ComicOptimizer/releases) (o compílala en tu equipo con `bash tools/build_appimage.sh`, ver más abajo). Se actualiza sola con el botón *Actualizar*. Para abrirla:

```bash
./ComicOptimizer-*.AppImage
```

Para leer los RAR hacen falta `p7zip-full` y `unrar`: al iniciar, el programa propone instalarlos. En Debian, donde `unrar` está en non-free, instala en su lugar `unar` (libre, también lee RAR5).

El registro de la AppImage está en `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Descarga el `.dmg` de la [versión 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2), la última para Mac: `arm64` para Apple Silicon (M1 y posteriores), `x86_64` para Intel. Ábrelo y arrastra la aplicación a *Aplicaciones*.

La aplicación no está firmada, así que la primera vez macOS la bloquea: abre **Ajustes del Sistema → Privacidad y seguridad** y pulsa **Abrir igualmente** (hasta macOS 14 basta con **clic derecho → Abrir**).

**No todas las versiones salen para Mac.** Solo se publica una nueva con funciones nuevas o correcciones importantes, no por correcciones que afectan solo a Windows o Linux. Si la última versión no tiene el `.dmg`, usa la que se indica aquí.
En Mac, *Actualizar* busca la última versión que tenga el `.dmg` para tu procesador y abre su página.

En Mac, el registro está en `~/Library/Logs/ComicOptimizer`.

### 📦 Instalación y requisitos (Linux / desde el código fuente)

Para abrir el programa solo hacen falta PyQt6 y Pillow, desde la carpeta del proyecto:

```bash
pip install -r requirements.txt
```

(o solo `pip install PyQt6 Pillow`). En cada inicio el programa comprueba el resto: si faltan 7-Zip o unrar (para leer los archivos comprimidos y los RAR) o las bibliotecas de Python `pymupdf`, `send2trash`, `beautifulsoup4` y `pillow-jxl-plugin`, propone instalarlos (en Linux con apt, dnf o pacman, pidiendo tu contraseña); si no, explica cómo hacerlo. También se puede desde *Opciones → Programas externos*. A mano, en Ubuntu/Mint:

```bash
sudo apt install p7zip-full unrar      # Debian: unar en lugar de unrar
```

### 🛠️ Guía rápida

* **Inicio:** ejecuta `python3 main.py` desde la carpeta del proyecto. La primera vez pregunta el idioma.
* **Biblioteca:** la ventana se abre en tu biblioteca (las bibliotecas se añaden en *Opciones* y el menú de arriba cambia de una a otra). A la izquierda, el árbol de carpetas; a la derecha, las miniaturas; *⌂ Toda la biblioteca* vuelve a la carpeta principal. Selección clásica: un clic elige solo ese cómic, Ctrl+clic añade o quita, Mayús+clic selecciona un intervalo, y arrastrando en el espacio vacío se dibuja un rectángulo; doble clic para ver las páginas; *📂 Abrir carpeta* (o el botón derecho) la abre en el gestor de archivos. *ACCIONES* (Reparar/Convertir a CBZ, Convertir a WebP, Poner todos en la biblioteca, Duplicados a la papelera) trabaja con los cómics seleccionados, o con todos los que se muestran. Arrastra los cómics a una carpeta del árbol para moverlos. En *Opciones*, *Comprobar ahora* repite la comprobación rápida (archivos íntegros, duplicados, WebP, ComicInfo) y *Comprobación completa* lee además cada página; el menú de filtros muestra los problemas (los duplicados junto al archivo que se conserva). El campo *Buscar por nombre* filtra lo que ves; desde la carpeta principal busca en toda la biblioteca.
* **Opciones:** carpeta y patrón de carpetas de la biblioteca, traslado automático, calidad WebP, «Leer en» (reducción de las páginas para tu dispositivo), recompresión de las páginas WebP, originales eliminados o en la papelera, procesos, patrón de nombres, comprobación al iniciar, tamaño de las miniaturas e idioma.
* **Importación:** arrastra tus archivos o carpetas a cualquier punto de la ventana: se abre *Información y renombrar* con todos los cómics de la lista de trabajo (también los que arrastraste antes, uno a uno). Escribe la información, renombra y después *Guardar información, convertir y mover ▸* los convierte (a CBZ o WebP), los mueve a la biblioteca y los quita de la lista; *Siguiente*, en cambio, muestra la lista de trabajo sin convertir (si vuelves a importar archivos que ya están en la lista, Información y renombrar se abre igualmente). Al volver a la Biblioteca, la lista se conserva: el botón *TALLER (N)* te lleva de nuevo a ella. La X de la lista de trabajo vuelve a la Biblioteca; en la Biblioteca cierra todo el programa, preguntando antes por los cambios sin guardar y los trabajos en curso (*← BIBLIOTECA* vuelve a la biblioteca, que reaparece sola cuando la lista se vacía). Los archivos con extensiones no compatibles no se importan. Una carpeta de solo imágenes se convierte en un cómic: las páginas siguen el orden natural, primero las imágenes de la carpeta y después las de las subcarpetas (si hay de las dos, el programa pregunta si las imágenes sueltas van antes o después). En las carpetas mixtas (imágenes más archivos comprimidos o PDF) solo se importan los archivos comprimidos y los PDF.
* **Análisis:** se hace automáticamente. Cada cómic muestra su estado: por arreglar, ok, reparado, convertido, duplicado o dañado.
* **Selección:** haz clic en las tarjetas para seleccionarlas, o arrastra el ratón por la cuadrícula para seleccionar muchas con un rectángulo (con Ctrl el rectángulo las quita; cerca del borde la cuadrícula se desplaza sola). Mayús+clic selecciona un intervalo, «Seleccionar todo» o `Ctrl+A` las selecciona todas; con una selección el botón pasa a ser «Quitar selección» (o `Esc`). Con una selección aparecen «Renombrar», «Mover a la biblioteca» y «A la papelera», y con al menos dos cómics también «Unir»; «ACCIONES» (Reparar/Convertir a CBZ, Convertir a WebP, Poner todos en la biblioteca, Duplicados a la papelera) trabaja con los seleccionados, o con todos los cómics adecuados de la lista. El botón derecho sobre una tarjeta muestra las mismas acciones.
* **Solo convertir o unir:** en la Biblioteca, *TALLER ▸* abre la lista de trabajo, aunque esté vacía: los cómics que arrastres allí no pasan por *Información y renombrar* y quedan listos para convertir o unir (como en el antiguo ComicOptimizer).
* **Unión:** «Unir» parte del orden natural de los nombres; arrastra los cómics en la lista para cambiarlo (el primero pone la portada); una marca elige de cuál se conserva la información, y al pasar el ratón sobre un cómic la ves. Elige nombre y destino, y después «Unir» o «Unir y convertir» (WebP). Los originales van a la papelera solo después de comprobar el nuevo CBZ.
* **Optimización:** elige si quieres reparar los archivos (números de página uniformes y conversión a .CBZ) o convertir las páginas a WebP para ahorrar espacio (o a JPG, si tu lector no abre WebP).
* **Orden de las páginas:** en cada archivo puedes cambiar el orden de las páginas, añadir nuevas y/o quitar algunas. Los números de página se ajustan. Haz doble clic en una página para verla en grande (flechas ← → o botones ◀ ▶ para avanzar, Esc para cerrar). Las páginas nuevas se añaden al final: **recuerda moverlas a mano a la posición que quieras**.
* **Información y renombrar:** doble clic en el nombre de la tarjeta, la tecla `F2` o el botón «INFORMACIÓN Y RENOMBRAR». Cambia los campos (con varios archivos seleccionados, un campo vacío no se toca) o busca en línea. El patrón construye el nombre a partir de los campos: los botones añaden y quitan los marcadores. «Guardar metadatos» escribe el ComicInfo.xml; un CBR, un PDF o una carpeta pasan a ser CBZ. Los cambios de nombre se pueden deshacer desde el historial.
* **Buscar varios cómics seguidos:** con *Aplicar automáticamente…* activado, si un solo resultado tiene la serie y el número del archivo, se aplica su información y se pasa al siguiente; solo se detiene en los casos dudosos.
* **¿YACReader no muestra la información?** YACReader lee el ComicInfo.xml solo cuando un cómic entra en su biblioteca, y solo si en sus ajustes está activada la importación de la información desde ComicInfo.xml. Actívala y haz que vuelva a leer la información (o quita el cómic y añádelo de nuevo).
* **Exportar EPUB:** en *ACCIONES* o con el botón derecho, un EPUB de cada CBZ en la carpeta que elijas, para los lectores electrónicos (Kobo, Kindle con Send to Kindle, Komga que los envía al Kobo). Las páginas WebP pasan a JPEG; *Opciones → EPUB para lectores electrónicos* tiene carpeta fija, tamaño de las páginas, escala de grises y una subcarpeta por serie. Con los cómics sin información pregunta si quieres escribirla antes. El CBZ se queda como está.
* **Línea de comandos (Linux):** sin ventana, para servidores y cron:
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /comics/nuevos --webp --side 1448 --quality 85
  ```
  `--jpg` en lugar de `--webp` convierte a JPG. Sin ninguno de los dos, los cómics solo se reparan como CBZ. Los originales van a la papelera después de comprobar el cómic nuevo; donde no hay papelera (habitual en los servidores) se quedan como `.bak`, salvo que añadas `--delete-originals`. Con `--output-dir CARPETA` los archivos nuevos van allí (con las mismas subcarpetas) y los originales no se tocan; `--manifest ARCHIVO.json` escribe un informe de cada cómic (resultado, páginas, tamaño, SHA-256); `--grayscale` guarda en escala de grises las páginas en blanco y negro. `--help` lo enumera todo. Código de salida: 0 todo bien, 1 algunos errores, 2 nada que hacer, 3 algunos archivos dañados han perdido páginas (se conservan los originales).
* **Registro:** el botón «Log» (o la tecla `L`) abre la ventana del registro, con filtro por nivel, búsqueda y botón «Guardar». El registro está siempre en italiano.

### 🧩 Estructura del proyecto

```
main.py                   punto de entrada
comicoptimizer/
  config.py               versión, constantes, rutas (APP_VERSION se cambia aquí)
  logsetup.py             registro en archivo, consola y ventana del registro
  utils.py                papelera, 7z/unrar, nombres, carpetas temporales, formato, dependencias
  doppioni.py             posibles duplicados (JPG y WebP), copias que se conservan
  pdf.py                  compatibilidad con PDF (PyMuPDF)
  archives.py             lectura, comprobación y extracción de los archivos comprimidos
  images.py               preparación y conversión de las páginas (WebP...)
  cbz.py                  creación y comprobación de los CBZ, ComicInfo.xml
  epub_export.py          CBZ → EPUB para lectores electrónicos (Exportar EPUB)
  cli.py                  línea de comandos (--convert), sin ventana
  workers.py              hilos de trabajo (importación, análisis, procesamiento...)
  style.py                hoja de estilo (QSS)
  dialogs.py              ventana del registro, detención, unión, historial, bienvenida, elección del idioma, widgets genéricos
  metadata_dialog.py      ventana Información y renombrar, búsqueda en línea
  comicinfo.py            lectura y escritura del ComicInfo.xml, nombres a partir de los patrones
  ricerca.py              fuentes de búsqueda: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 tarjeta de un cómic en la cuadrícula
  editor.py               editor avanzado de las páginas
  library.py              Biblioteca: árbol, miniaturas, comprobación, traslados a carpetas
  opzioni.py              ventana Opciones (bibliotecas, conversión a WebP, Información y renombrar, idioma)
  aggiorna.py             comprobación de la versión en GitHub y actualización de la AppImage
  lingua.py               idioma de la interfaz: tr(), la lista de idiomas
  en.py, pt_br.py, es.py, fr.py, de.py   las traducciones, un archivo por idioma
  main_window.py          ventana principal
  app.py                  inicio de la aplicación Qt, elección del idioma en el primer inicio
tests/                    pruebas automáticas, una por área (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      genera el banner (comicoptimizer_banner.png)
tools/make_drop_art.py    genera el dibujo de la lista vacía (comicoptimizer_drop.png)
tools/make_inverno.py     genera los dibujos del tema de invierno
tools/build_appimage.sh   compila la AppImage en tu equipo
tools/build_windows.ps1   compila el exe para Windows en tu equipo
tools/build_macos.sh      compila la aplicación para macOS (DMG) en un Mac
.github/workflows/        compilación automática para Windows, al publicar una Release
```

El código y sus comentarios están en italiano: en el código los textos italianos son las claves, y cada archivo de idioma (`en.py`, `pt_br.py`, `es.py`, `fr.py`, `de.py`) los asocia a su idioma. Para un idioma nuevo: su archivo, más una entrada en `LINGUE` y otra en `TESTI` (`lingua.py`).

**Compilar en tu equipo** (sin GitHub):

* **AppImage (Linux):** desde la carpeta del proyecto, con el `venv` preparado: `bash tools/build_appimage.sh`. La primera vez descarga `appimagetool`. El resultado es `ComicOptimizer-v<versión>-x86_64.AppImage`. Una AppImage compilada en un sistema reciente solo funciona en sistemas iguales o más nuevos.
* **Windows:** hace falta un PC con Windows, Python 3.12 (de python.org, con "Add python.exe to PATH") y 7-Zip (de 7-zip.org). En PowerShell, desde la carpeta del proyecto: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. El resultado es `ComicOptimizer-v<versión>-windows.zip` (el exe está también en `dist\ComicOptimizer`).
* **macOS:** hace falta un Mac con Python 3.12 (instalador de python.org) y 7-Zip para macOS: descarga el archivo "macOS" de [7-zip.org](https://www.7-zip.org/download.html) y extráelo en `tools/7zip-mac/` (debe contener `7zz` y `License.txt`; 7-Zip también lee los RAR, `unrar` no hace falta). En el Terminal, desde la carpeta del proyecto: `bash tools/build_macos.sh`. El resultado es `ComicOptimizer-v<versión>-macos-<arm64|x86_64>.dmg`: la aplicación funciona en los Mac con el mismo procesador (Apple Silicon o Intel) que el que la compiló. No está firmada: en otro Mac, la primera vez macOS la bloquea: abre **Ajustes del Sistema → Privacidad y seguridad** y haz clic en **Abrir igualmente** (hasta macOS 14 basta con **botón derecho → Abrir**). El registro está en `~/Library/Logs/ComicOptimizer`.

El script para Windows usa las mismas opciones que la compilación automática en GitHub (`.github/workflows/build.yml`).

### 🛡️ Privacidad y seguridad

**100 % local:** ningún dato ni imagen se sube a servidores externos. Todo ocurre en tu PC. Primera excepción, solo si la usas: la *Búsqueda en línea* (ventana Información y renombrar) envía a la fuente elegida (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex o Manga Passion) **el texto que ves y confirmas**, con tu clave de API o tu cuenta si la fuente las pide, y descarga sus fichas y portadas (las páginas de ComicsBox se quedan en una caché local, `comicsbox.sqlite`, junto al registro: las fichas de los números y las páginas completas de las series para siempre; las búsquedas y la página más reciente de una serie, un día; las series de Grand Comics Database también se guardan ahí un día). Nunca los archivos ni su ruta. Una segunda excepción, también solo si tú quieres: después de un error, el programa puede proponerte enviar el registro al desarrollador (a su bot de Telegram; contiene los nombres de cómics y carpetas, nunca los cómics, y tu carpeta personal pasa a ser `~`). Solo se envía si pulsas *Enviar*, y con *Mostrar lo que se envía* ves antes todo el contenido. Se desactiva en *Opciones → Registro*. Tercera excepción: *Actualizar*, cuando lo pulsas, consulta en GitHub cuál es la última versión, y lo que le falta al programa solo se descarga si aceptas instalarlo. Aparte de estos casos, el programa no usa Internet. Si buscas por ISBN, solo se envía el ISBN, a SBN (`opac.sbn.it`), el catálogo de las bibliotecas italianas.

**Resiliencia:** si detienes un trabajo, tus archivos originales quedan intactos: van a la papelera solo después de crear y comprobar el archivo nuevo. Si la papelera no está disponible (por ejemplo, en un disco de red), el original se queda donde está: nada se elimina definitivamente, salvo que lo elijas en Opciones (e incluso entonces, solo después de comprobar el nuevo CBZ). Las carpetas temporales se limpian siempre.

### ✍️ Nota del autor

«ComicOptimizer nació para poner orden en el caos digital.

Un agradecimiento especial a mi esposa, la escritora [Keyla Damaer](https://keyladamaer.com/), por su apoyo constante».

### 🤖 Agradecimientos a la IA

Este proyecto se ha escrito con la ayuda de la inteligencia artificial, y no hay nada que ocultar:

* **Gemini** ayudó con las primeras versiones, respondiendo a preguntas existenciales sobre código a las tres de la madrugada.
* **Claude** (Anthropic) ha escrito, reescrito y probado buena parte del código desde la 2.6: correcciones, conversión a WebP con varios núcleos, PDF más rápidos, la nueva interfaz, las versiones para Windows y Linux, la división en módulos y las traducciones. También borró una función entera sin quejarse, cuando cambiamos de idea.

Las ideas, las decisiones y las pruebas son de Michele: la IA escribe el código y de vez en cuando hace alguna sugerencia.

### ☕ Apoya el proyecto

ComicOptimizer es gratis. Si te resulta útil, puedes apoyarlo con [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) o [Ko-fi](https://ko-fi.com/shuren81).

### 📜 Licencia

[GNU GPL versión 3](LICENSE): puedes usar, estudiar, modificar y redistribuir ComicOptimizer, con la misma licencia. Se ofrece tal cual, sin garantía.

***Hecho con ❤️ para quienes coleccionan cómics.***
