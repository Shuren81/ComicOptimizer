<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.0

**A ferramenta completa para organizar, reparar e otimizar a sua biblioteca de quadrinhos digitais.**

Gratuito e de código aberto. Sem anúncios, sem telemetria: seus quadrinhos nunca saem do seu computador.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="versão" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=vers%C3%A3o&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-principais-recursos"><img alt="6 idiomas" src="https://img.shields.io/badge/idiomas-6-7a3fc0"></a>

**[Baixar](#-baixar)** · [Recursos](#-principais-recursos) · [Telas](#screenshots) · [Privacidade](#️-privacidade-e-segurança) · [Novidades](#-novidades)

[English](README.md) · [Italiano](README.it.md) · **Português (Brasil)** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

</div>

Criado com paixão por **Michele** *"Shuren"* **Bancheri**, o ComicOptimizer nasceu para transformar coleções bagunçadas e pesadas em bibliotecas leves, padronizadas e prontas para qualquer leitor.

<a id="screenshots"></a>

![Biblioteca](docs/schermate/pt_BR/libreria.png)

<img src="docs/schermate/pt_BR/info.png" alt="Informações e renomear" width="49%"> <img src="docs/schermate/pt_BR/lavoro.png" alt="Lista de trabalho" width="49%">

### 🆕 Novidades

**v4.8: valores personalizados, e as séries com o seu ano.** Em *Configurações*, a qualidade e o lado maior das páginas agora têm também *Valor personalizado*, ao lado das opções prontas. A busca on-line preenche também *Count* (quantos números tem, só para séries encerradas) e, com o ComicVine e o ComicsBox, *Volume* (o ano em que a série começou): com o novo botão `+Volume`, `<Publisher>/<Series> (<Volume>)` mantém separadas as séries com o mesmo nome. Os avisos com uma lista de arquivos ficaram mais fáceis de ler, os arquivos `.cbt` e as páginas em JPEG XL (`.jxl`) também abrem, e a janela reabre maximizada se você a fechou assim.

**v4.7: uma pasta para os volumes únicos.** Com `<Series> (<Publisher>)` cada volume único tinha uma pasta só para ele. Agora em *Configurações → Bibliotecas* você pode preencher *Volumes únicos*, por exemplo `Volumes únicos (<Publisher>)`: vão para lá os quadrinhos sem número e sozinhos na sua série, tanto ao organizar em pastas quanto na movimentação automática. Quando chega o segundo da mesma série, ele vai para uma pasta própria. Vazio, nada muda. E até 6 de janeiro a janela de boas-vindas comemora o Ano-Novo. 🎆

**v4.6: a busca dentro de *Informações e renomear*.** A busca online não abre mais em uma janela separada: ela ocupa o lugar dos campos, com a lista de quadrinhos sempre à esquerda e as duas capas à direita. A do arquivo é verde e a encontrada é amarela; se você a pegar e ligar *Usar como capa principal*, ela fica verde, e a antiga mostra para qual página vai. *Voltar aos campos* fecha só a busca. Agora também dá para pegar capas para PDF, CBR e pastas: elas entram no novo CBZ com *Salvar informações, converter e mover ▸*. A Biblioteca e a Oficina agora têm a mesma largura, com uma capa a mais por linha. Nas *Opções* você escolhe se *Usar como capa principal* começa ligada ou desligada. Quando uma fonte traz como título só o tipo de volume (*HC*, *TPB*…), ele agora vai para *Format* e o título fica vazio. Os volumes que reúnem várias edições (*Vol. 1: …*) não recebem mais o número de uma edição.

**v4.5: capas alternativas.** Na busca online, as setas ◀ ▶ embaixo da capa percorrem todas as que o ComicVine ou o Metron têm para a edição. *Pegar todas* ou *Pegar selecionada* as adiciona ao CBZ quando você salva: depois da primeira página, da 2 em diante, ou na frente se você ligar *Usar como capa principal*. A capa do quadrinho sempre continua. Em um quadrinho em WebP elas também viram WebP. Entre as imagens do ComicVine pode haver também páginas internas: dê uma olhada antes de pegar todas.

**v4.4: busca por ISBN.** Digite ou cole o ISBN de um volume no campo de busca (10 ou 13 dígitos, com ou sem hífens), com qualquer fonte: série, título, editora, ano e autores vêm do SBN, o catálogo das bibliotecas italianas, e o número vem das páginas do ComicsBox já salvas no disco, se a edição estiver lá. O ISBN fica no novo campo *GTIN*. Vale para volumes publicados na Itália; as edições de banca não têm ISBN. A conversão para escala de cinza e a exportação em EPUB também estão muito mais rápidas. No ComicsBox você também pode colar o link de um autor (`comicsbox.it/autore/…`): a busca mostra todas as obras catalogadas, com editora e data. Ou aperte *Buscar autor…* e digite o nome: funciona no ComicsBox, ComicVine, Metron, AniList, MangaDex e Manga Passion; se as obras são séries, depois você escolhe a edição. Para trabalhar só com os CBR, escolha o filtro *Somente CBR* na Biblioteca (vale para a pasta aberta e suas subpastas) ou aperte *Selecionar CBR* na lista de trabalho; durante o trabalho o programa mostra em qual quadrinho está, por exemplo [3/120]. Onde não há lixeira, como nos discos de rede (NAS), os duplicados podem ir para uma pasta *TRASH* dentro da biblioteca, que o programa não verifica mais: você a esvazia quando quiser. Ali você também pode excluí-los para sempre, depois de uma verificação da cópia que fica. Na primeira vez, o programa propõe ativar a pasta *TRASH* para tudo o que ele remove onde não há lixeira (também os originais depois de uma conversão); dá para mudar nas *Opções*. Lembre-se de esvaziá-la depois de conferir.

**v4.3: o ComicsBox busca primeiro no disco.** A busca olha primeiro as páginas do ComicsBox já salvas no disco, por série, título e número da edição, mesmo com correspondência parcial; só acessa o site se não encontrar nada, ou com *Buscar no site*. Ao escolher uma série, abre-se a lista das edições (número, título, data), com a mais parecida com o arquivo já selecionada.

**v4.2: conversão para JPG.** *AÇÕES → Converter para JPG*, na Biblioteca e na Oficina, deixa todas as páginas em JPG: para leitores que não abrem WebP ou para quadrinhos com imagens em formatos diferentes. Usa a qualidade e o tamanho *Ler em* escolhidos para o WebP, e as páginas que já estão em JPG são copiadas sem perder qualidade.

**v4.1: tema de inverno.** De dezembro a fevereiro o programa se veste de inverno sozinho (azul-noite, gelo e dourado, com neve no título); de 1º de dezembro a 6 de janeiro aparecem também as luzinhas e os gorros de Natal. Em *Configurações → Aparência* você pode mantê-lo o ano todo (*Inverno*) ou nunca (*Clássico*). Esta versão traz ainda cerca de 360 correções nos textos e vários problemas resolvidos: veja o [changelog](CHANGELOG.md).

**v4.0: seis idiomas.** Além de italiano e inglês, o programa agora está em português brasileiro, espanhol, francês e alemão: escolha na primeira abertura ou em *Configurações → Idioma*. Alguma tradução soa estranha? Abra uma issue.

**v4.0: fontes de busca para cada idioma.** O *Grand Comics Database* agora busca primeiro as edições do país do seu idioma (Itália, EUA, Brasil, Espanha, França, Alemanha), com as capas. Novas fontes: *MangaDex* (título e sinopse dos mangás no seu idioma, quando existem) e *Manga Passion* (mangás publicados na Alemanha, volume por volume). Nenhuma chave é necessária; no *Grand Comics Database*, uma conta gratuita (*Configurações → Busca on-line*) aumenta o limite de 30 solicitações por hora para 2000 por dia. Sem conta, são cerca de dez edições por hora: o programa avisa em quantos minutos tentar de novo, e as séries já pesquisadas ficam salvas por um dia.

**v3.18–3.19: a biblioteca num relance, um ComicsBox mais esperto.** Na grade da Biblioteca, cada capa mostra o número de páginas, e um ✓ verde marca os quadrinhos que já têm as informações (ComicInfo.xml): os que faltam aparecem na hora. As páginas lidas do ComicsBox ficam guardadas no disco (as fichas das edições e as páginas completas das séries não expiram), as solicitações são espaçadas e o programa avisa quando parou no meio; na janela de busca você pode mandar *insistir até o fim da série* e *baixar as fichas de todas as edições*, e assim uma série de 300 edições é aplicada de uma só vez. Para as séries antológicas (por exemplo, 100% Panini), ele sugere o *StoryArc* (“The Witcher”), para encontrar as edições de uma mesma saga. Os duplicados enviados para a lixeira são registrados no log e contados em um aviso.

**v3.17: escala de cinza, bibliotecas, relatórios.** *AÇÕES → Converter para escala de cinza* deixa todas as páginas em preto e branco (para leitores e-ink), e em *Configurações* as páginas em preto e branco salvas em cores podem ser salvas em escala de cinza, mais leves. *Organizar em pastas* (botão direito na Biblioteca) agora também move os quadrinhos para outra biblioteca, com o modelo de pastas dela. O resumo de fim de trabalho tem *Salvar relatório…* (um JSON com cada quadrinho e o seu SHA-256). Na linha de comando: `--output-dir` deixa os originais intactos, `--manifest` grava o mesmo relatório, e os arquivos danificados que perderam páginas terminam com código de saída 3.

**v3.16: Suwayomi.** Marque *Suwayomi* em uma biblioteca, em *Configurações → Bibliotecas*: os capítulos que se chamam apenas `Chapter 12` pegam a série da pasta acima e, na importação, o programa pergunta quando os nomes parecem capítulos do Suwayomi. Centenas de quadrinhos não travam mais a janela no fim do trabalho.

**v3.15: EPUB e linha de comando.** *Exportar EPUB* cria, para cada CBZ, um EPUB pronto para leitores de e-books (Kobo, Kindle, Komga), com série, autores e sentido de leitura dos mangás, e *Ler em* agora lista os Kobo e os Kindle. Em um servidor, `ComicOptimizer --convert PASTA --webp` converte sem abrir a janela (veja *Guia rápido*). No Debian, os arquivos RAR são lidos com o `unar`.

**v3.14: em inglês.** Todo o programa também está em inglês: o idioma é escolhido na primeira abertura (depois, em *Configurações → Idioma*). Ao abrir, ele também verifica se o 7-Zip, o unrar e as bibliotecas necessárias estão presentes e se oferece para instalá-los (no Linux, com o gerenciador de pacotes; nos outros casos, explica onde baixá-los).

Versões anteriores: [CHANGELOG.md](CHANGELOG.md) (em inglês e italiano).

### ✨ Principais recursos

***📚 Biblioteca***

* **A sua coleção dentro do programa:** uma ou mais bibliotecas (por exemplo, quadrinhos nacionais, mangás, quadrinhos americanos), cada uma com o seu nome, a sua pasta e o seu modelo de pastas. Árvore de pastas e miniaturas (também de todas as subpastas juntas) com o número de páginas e um ✓ verde nos quadrinhos que têm as informações, com páginas, Informações e renomear, Ações, Mesclar e Lixeira nos botões ou no menu do botão direito.
* **Verificação da biblioteca:** duplicados (dentro de cada biblioteca, mesmo em pastas diferentes), arquivos danificados e quadrinhos que não estão em WebP. Na primeira vez ele lê tudo; depois, só os arquivos novos ou alterados. Um filtro mostra os problemas de toda a biblioteca. O filtro *Possíveis duplicados* também encontra o mesmo quadrinho salvo em arquivos diferentes (ex.: JPG e WebP), comparando a aparência de algumas páginas: ele só os mostra. *Não são duplicados / manter todas as cópias* (botão direito) deixa de marcar as cópias que você quer manter.
* **Pastas em ordem:** quadrinhos movidos arrastando-os para a árvore, ou para pastas criadas a partir das informações (`<Publisher>/<Series>`), também automaticamente depois do trabalho. Nada é sobrescrito, e as movimentações podem ser desfeitas pelo Histórico.

***🛠️ Padronização universal***

* **Conversão total:** importe arquivos .pdf, .cbr, .rar, .zip, .cb7, .7z, .cbt e .epub (de quadrinhos) e transforme-os no padrão .cbz. Os arquivos com senha ou DRM, e os EPUB só de texto, são indicados em uma mensagem em vez de sumirem.
* **Otimização WebP:** reduza drasticamente o tamanho da coleção sem sacrificar a qualidade visual. Em Configurações, escolha a qualidade e o dispositivo em que você lê: as páginas maiores que a tela dele são reduzidas. Converte também as páginas em JPEG 2000 (`.jp2`) e JPEG XL (`.jxl`), que quase nenhum leitor abre.
* **Limpeza dos arquivos:** arquivos inúteis como .DS_Store, __MACOSX ou temporários são removidos automaticamente.

### 🧠 Inteligência e controle

* **Análise de duplicados:** arquivos com o mesmo nome (por exemplo, .cbr e .cbz) e arquivos com conteúdo idêntico (mesmo número de páginas e mesmas dimensões das imagens) são reconhecidos como duplicados, mesmo com nomes diferentes. A análise começa sozinha quando você adiciona os arquivos.
* **Editor avançado:** um editor visual integrado para reordenar páginas, excluir digitalizações ruins ou adicionar novas imagens a um arquivo existente. Clique duas vezes em uma página para vê-la ampliada.
* **Pastas de imagens:** uma pasta que contém só imagens (também em subpastas) vira um único quadrinho, com as páginas em ordem natural.
* **Mesclar quadrinhos:** vários quadrinhos selecionados viram um único CBZ, com o nome e o destino que você escolher.
* **Informações e renomear:** metadados e nome de um ou mais quadrinhos em uma só janela, com busca on-line, prévia e sem sobrescrever nada.
* **Integração com o sistema:** os duplicados e os originais substituídos vão para a lixeira do sistema (send2trash, com o gio trash como reserva no Linux).
* **Seis idiomas:** italiano, inglês, português brasileiro, espanhol, francês e alemão; o idioma é escolhido na primeira abertura e pode ser mudado em Configurações.

### 🔎 Busca on-line: o que vem de cada fonte

<details>
<summary>Abrir as tabelas</summary>

| Campo | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | ano de início | ano de início | 1, 2, 3… | – | – | – | – | – |
| Count | – | se encerrada | se encerrada | se encerrada | se conhecido | se conhecido | se conhecido | se encerrada |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | do título | ✓ | – | – | – | – | – |
| Format | – ² | ✓ em inglês | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + link | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | alemão |
| Capas alternativas | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year e Summary só ao escolher um volume, não a série.<br>
² Se o título é só “HC”, “TPB” ou parecido, ele vira *Format*.

| Fonte | Acesso | Etapas |
| --- | --- | --- |
| ComicVine | chave gratuita | busca, ficha da edição, depois a série (editora e ano de início) |
| ComicsBox | livre | lê as páginas do site: busca, edição, depois a série (Volume, Count, Format) |
| Metron | conta gratuita | busca, ficha da edição, depois a série (Count) |
| Grand Comics Database | livre (30 solicitações por hora), ou conta gratuita | busca da série, lista das suas edições (Count, sem as reimpressões), ficha e capa |
| MyAnimeList | Client ID gratuito | uma só solicitação |
| AniList, MangaDex | livre | uma só solicitação |
| Manga Passion | livre | busca da edição, lista dos volumes, sinopse do volume |

* **Count** só é preenchido quando a fonte diz quantos números a série tem no final. O ComicVine não diz se uma série foi encerrada, então de lá não vem Count.
* **Volume:** o ComicVine dá o ano da edição original, o ComicsBox o da edição italiana, o Metron um número progressivo. Se você o usa nos nomes das pastas, é melhor usar sempre a mesma fonte para cada série.
* **ComicsBox:** pelo menos 4 segundos entre uma solicitação e outra. As páginas ficam no seu disco, e a busca olha primeiro lá.
* **MyAnimeList, AniList e MangaDex** conhecem a série, não cada volume: o número continua sendo o do seu arquivo.
* **Idioma:** o Grand Comics Database busca primeiro as edições do país do seu idioma; o MangaDex dá título e sinopse no seu idioma, quando existem.
* **ISBN:** se você digita um ISBN, usa-se o SBN (o catálogo das bibliotecas italianas), com qualquer fonte escolhida. Ele dá Series, Number, Title, Year, Publisher, autores, idioma e GTIN, sem capa nem sinopse. O que falta vem das páginas do ComicsBox já no disco, se o quadrinho estiver lá.

</details>

### 📥 Baixar

Baixe na página de [Releases](https://github.com/Shuren81/ComicOptimizer/releases).

#### 🪟 Windows

Baixe o arquivo **ComicOptimizer-…-windows.zip**, extraia a pasta INTEIRA e abra o `ComicOptimizer.exe`. O 7-Zip já está incluído; não é preciso instalar mais nada.

*Atualizar o aplicativo* baixa a nova versão, confere o arquivo, substitui a pasta do programa e o reinicia (a partir da 4.4; de uma versão mais antiga, baixe o zip manualmente mais uma vez). Seus arquivos na pasta ficam, e se algo der errado a versão anterior volta. Se a pasta não puder ser gravada (ex.: *Arquivos de Programas*), abre a página de download.

Na primeira abertura, o Windows pode mostrar o aviso “O Windows protegeu o computador”, porque o executável não é assinado: clique em **Mais informações → Executar assim mesmo**.

No Windows, o log fica em `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

A versão para Windows é compilada automaticamente pelo GitHub Actions (`.github/workflows/build.yml`) a cada nova Release.

#### 🐧 Linux (AppImage)

Baixe a AppImage na página de [Releases](https://github.com/Shuren81/ComicOptimizer/releases) (ou compile no seu computador com `bash tools/build_appimage.sh`, veja abaixo). Ela se atualiza sozinha com o botão *Atualizar o aplicativo*. Para abri-la:

```bash
./ComicOptimizer-*.AppImage
```

Para ler arquivos RAR são necessários `p7zip-full` e `unrar`: ao abrir, o programa se oferece para instalá-los. No Debian, onde o `unrar` está em non-free, ele instala o `unar` (livre, também lê RAR5).

O log da AppImage fica em `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Baixe o `.dmg` da [versão 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2), a mais recente para Mac: `arm64` para Apple Silicon (M1 e posteriores), `x86_64` para Intel. Abra-o e arraste o aplicativo para *Aplicativos*.

O aplicativo não é assinado, por isso na primeira vez o macOS o bloqueia: abra **Ajustes do Sistema → Privacidade e Segurança** e clique em **Abrir Mesmo Assim** (até o macOS 14, basta **clique direito → Abrir**).

**Nem toda versão sai para Mac.** Uma nova só é lançada com novos recursos ou correções importantes, não para correções que dizem respeito só ao Windows ou ao Linux. Se a versão mais recente não tiver o `.dmg`, use a indicada aqui.
No Mac, *Atualizar o aplicativo* procura a versão mais recente que tem o `.dmg` para o seu processador e abre a página dela.

No Mac, o log fica em `~/Library/Logs/ComicOptimizer`.

### 📦 Instalação e requisitos (Linux / a partir do código-fonte)

Para abrir o programa bastam o PyQt6 e o Pillow, a partir da pasta do projeto:

```bash
pip install -r requirements.txt
```

(ou só `pip install PyQt6 Pillow`). A cada abertura o programa verifica o resto: se faltarem o 7-Zip ou o unrar (para ler os arquivos compactados e os RAR) ou as bibliotecas Python `pymupdf`, `send2trash`, `beautifulsoup4` e `pillow-jxl-plugin`, ele se oferece para instalá-los (no Linux com apt, dnf ou pacman, pedindo a sua senha); caso contrário, explica como fazer. Também dá para fazer isso em *Configurações → Programas externos*. Manualmente, no Ubuntu/Mint:

```bash
sudo apt install p7zip-full unrar      # Debian: unar em vez de unrar
```

### 🛠️ Guia rápido

* **Abertura:** execute `python3 main.py` na pasta do projeto. Na primeira vez ele pergunta o idioma.
* **Biblioteca:** a janela abre na sua biblioteca (as bibliotecas são adicionadas em *Configurações*, e o menu no alto alterna entre elas). À esquerda, a árvore de pastas; à direita, as miniaturas; *⌂ Biblioteca inteira* volta à pasta principal. Seleção clássica: um clique escolhe só aquele quadrinho, Ctrl+clique adiciona ou remove, Shift+clique seleciona um intervalo, arrastar no espaço vazio desenha um retângulo; clique duplo para ver as páginas; *📂 Abrir pasta* (ou o botão direito) abre a pasta no gerenciador de arquivos. *AÇÕES* (Reparar/Converter para CBZ, Converter para WebP, Colocar todos na biblioteca, Mover duplicados para a lixeira) trabalha com os quadrinhos selecionados ou com todos os que aparecem. Arraste os quadrinhos para uma pasta da árvore para movê-los. Em *Configurações*, *Verificar agora* refaz a verificação rápida (arquivos íntegros, duplicados, WebP, ComicInfo) e *Verificação completa* também lê cada página; o menu de filtros mostra os problemas (os duplicados ao lado do arquivo que é mantido). O campo *Buscar pelo nome* filtra o que você vê; na pasta principal, busca em toda a biblioteca.
* **Configurações:** pasta e modelo de pastas da biblioteca, movimentação automática, qualidade WebP, “Ler em” (redução das páginas para o seu dispositivo), recompressão das páginas WebP, originais excluídos ou na lixeira, processos, modelo de renomeação, verificação ao abrir, tamanho das miniaturas e idioma.
* **Importação:** arraste arquivos ou pastas para qualquer ponto da janela: *Informações e renomear* abre com todos os quadrinhos da lista de trabalho (também os arrastados antes, um de cada vez). Preencha as informações, renomeie, e depois *Salvar informações, converter e mover ▸* os converte (para CBZ ou WebP), move para a biblioteca e tira da lista; já *Avançar* mostra a lista de trabalho sem converter (reimportar arquivos que já estão na lista abre Informações e renomear do mesmo jeito). Ao voltar para a Biblioteca, a lista continua lá: o botão *OFICINA (N)* leva você de volta. O X na lista de trabalho volta para a Biblioteca; na Biblioteca, fecha o programa inteiro, perguntando antes sobre alterações não salvas e trabalhos em andamento (*← BIBLIOTECA* volta para a biblioteca, que reaparece sozinha quando a lista fica vazia). Os arquivos com extensões não suportadas não são importados. Uma pasta só de imagens vira um quadrinho: as páginas seguem a ordem natural, primeiro as imagens da pasta e depois as das subpastas (se houver as duas, o programa pergunta se as imagens soltas vão antes ou depois). Nas pastas mistas (imagens mais arquivos compactados ou PDF), só os arquivos compactados e os PDF são importados.
* **Análise:** é feita automaticamente. Cada quadrinho mostra o seu estado: a corrigir, ok, reparado, convertido, duplicado ou danificado.
* **Seleção:** clique nos cartões para selecioná-los ou arraste o mouse pela grade para selecionar vários com um retângulo (com Ctrl, o retângulo os remove; perto da borda a grade rola sozinha). Shift+clique seleciona um intervalo, “Selecionar tudo” ou `Ctrl+A` seleciona todos; com uma seleção o botão vira “Limpar seleção” (ou `Esc`). Com uma seleção aparecem “Renomear”, “Mover para a biblioteca” e “Lixeira”, e com pelo menos dois quadrinhos também “Mesclar”; “AÇÕES” (Reparar/Converter para CBZ, Converter para WebP, Colocar todos na biblioteca, Mover duplicados para a lixeira) trabalha com os selecionados ou com todos os quadrinhos adequados da lista. O botão direito em um cartão mostra as mesmas ações.
* **Só converter ou mesclar:** na Biblioteca, *OFICINA ▸* abre a lista de trabalho, mesmo vazia: os quadrinhos arrastados para lá não passam por *Informações e renomear* e ficam prontos para converter ou mesclar (como no antigo ComicOptimizer).
* **Mesclar:** “Mesclar” parte da ordem natural dos nomes; arraste os quadrinhos na lista para mudá-la (o primeiro fornece a capa); uma marca escolhe de qual manter as informações, e passando o mouse sobre um quadrinho você as vê. Escolha o nome e o destino, e depois “Mesclar” ou “Mesclar e converter” (WebP). Os originais só vão para a lixeira depois que o novo CBZ é verificado.
* **Otimização:** escolha se quer reparar os arquivos (números de página uniformes e conversão para .CBZ) ou converter as páginas para WebP para economizar espaço (ou para JPG, se o seu leitor não abre WebP).
* **Ordem das páginas:** em cada arquivo você pode mudar a ordem das páginas, adicionar novas e/ou remover algumas. Os números das páginas são ajustados. Clique duas vezes em uma página para vê-la ampliada (setas ← → ou botões ◀ ▶ para navegar, Esc para fechar). As páginas novas entram no fim: **lembre-se de movê-las à mão para a posição desejada**.
* **Informações e renomear:** clique duplo no nome no cartão, tecla `F2` ou o botão “INFORMAÇÕES E RENOMEAR”. Altere os campos (com vários arquivos selecionados, um campo vazio não é tocado) ou busque on-line. O modelo monta o nome a partir dos campos: os botões adicionam e removem os marcadores. “Salvar metadados” grava o ComicInfo.xml; um CBR, um PDF ou uma pasta vira CBZ. As renomeações podem ser desfeitas pelo histórico.
* **Buscar vários quadrinhos em sequência:** com *Aplicar automaticamente…* ligado, se um só resultado tiver a série e o número do arquivo, as informações são aplicadas e o próximo começa; ele só para nos casos duvidosos.
* **O YACReader não mostra as informações?** O YACReader só lê o ComicInfo.xml quando um quadrinho entra na biblioteca dele, e só se a importação das informações do ComicInfo.xml estiver ligada nas configurações dele. Ligue-a e faça-o reler as informações (ou remova e adicione o quadrinho de novo).
* **Exportar EPUB:** em *AÇÕES* ou no botão direito, um EPUB de cada CBZ na pasta que você escolher, para leitores de e-books (Kobo, Kindle com o Send to Kindle, Komga que envia ao Kobo). As páginas WebP viram JPEG; *Configurações → EPUB para leitores de e-books* tem pasta fixa, tamanho das páginas, escala de cinza e uma subpasta por série. Para os quadrinhos sem informações, ele pergunta se você quer preenchê-las antes. O CBZ fica como está.
* **Linha de comando (Linux):** sem janela, para servidores e cron:
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /quadrinhos/novos --webp --side 1448 --quality 85
  ```
  `--jpg` no lugar de `--webp` converte para JPG. Sem nenhum dos dois, os quadrinhos são só reparados em CBZ. Os originais vão para a lixeira depois que o novo quadrinho é verificado; onde não há lixeira (comum em servidores), eles ficam como `.bak`, a menos que você adicione `--delete-originals`. Com `--output-dir PASTA`, os arquivos novos vão para lá (com as mesmas subpastas) e os originais não são tocados; `--manifest ARQUIVO.json` grava um relatório de cada quadrinho (resultado, páginas, tamanho, SHA-256); `--grayscale` salva em escala de cinza as páginas em preto e branco. `--help` lista tudo. Código de saída: 0 tudo certo, 1 alguns erros, 2 nada a fazer, 3 alguns arquivos danificados perderam páginas (originais mantidos).
* **Log:** o botão “Log” (ou a tecla `L`) abre a janela do log, com filtro por nível, busca e o botão “Salvar”. O log é sempre em italiano.

### 🧩 Estrutura do projeto

```
main.py                   ponto de entrada
comicoptimizer/
  config.py               versão, constantes, caminhos (APP_VERSION é alterada aqui)
  logsetup.py             log em arquivo, console e janela do log
  utils.py                lixeira, 7z/unrar, nomes, pastas temporárias, formatação, dependências
  doppioni.py             possíveis duplicados (JPG e WebP), cópias a manter
  pdf.py                  suporte a PDF (PyMuPDF)
  archives.py             leitura, verificação e extração dos arquivos compactados
  images.py               preparação e conversão das páginas (WebP...)
  cbz.py                  criação e verificação dos CBZ, ComicInfo.xml
  epub_export.py          CBZ → EPUB para leitores de e-books (Exportar EPUB)
  cli.py                  linha de comando (--convert), sem janela
  workers.py              threads de trabalho (importação, análise, processamento...)
  style.py                folha de estilo (QSS)
  dialogs.py              janela do log, parada, mesclagem, histórico, boas-vindas, escolha do idioma, widgets genéricos
  metadata_dialog.py      janela Informações e renomear, busca on-line
  comicinfo.py            leitura e gravação do ComicInfo.xml, nomes a partir dos modelos
  ricerca.py              fontes de busca: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 cartão de um quadrinho na grade
  editor.py               editor avançado das páginas
  library.py              Biblioteca: árvore, miniaturas, verificação, movimentação para pastas
  opzioni.py              janela Configurações (bibliotecas, conversão WebP, Informações e renomear, idioma)
  aggiorna.py             verificação da versão no GitHub e atualização da AppImage
  lingua.py               idioma da interface: tr(), a lista dos idiomas
  en.py, pt_br.py, es.py, fr.py, de.py   as traduções, um arquivo por idioma
  main_window.py          janela principal
  app.py                  inicialização do aplicativo Qt, escolha do idioma na primeira abertura
tests/                    testes automáticos, um por área (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      gera o banner (comicoptimizer_banner.png)
tools/make_drop_art.py    gera o desenho da lista vazia (comicoptimizer_drop.png)
tools/make_inverno.py     gera os desenhos do tema de inverno
tools/build_appimage.sh   compila a AppImage no seu computador
tools/build_windows.ps1   compila o exe para Windows no seu computador
tools/build_macos.sh      compila o aplicativo para macOS (DMG) em um Mac
.github/workflows/        compilação automática para Windows, quando uma Release é publicada
```

O código e os comentários estão em italiano: no código, os textos italianos são as chaves, e cada arquivo de idioma (`en.py`, `pt_br.py`, `es.py`, `fr.py`, `de.py`) os associa ao seu idioma. Para um idioma novo: o arquivo dele, mais uma entrada em `LINGUE` e uma em `TESTI` (`lingua.py`).

**Compilar no seu computador** (sem o GitHub):

* **AppImage (Linux):** na pasta do projeto, com o `venv` pronto: `bash tools/build_appimage.sh`. Na primeira vez ele baixa o `appimagetool`. O resultado é `ComicOptimizer-v<versão>-x86_64.AppImage`. Uma AppImage compilada em um sistema recente só abre em sistemas iguais ou mais novos.
* **Windows:** é preciso um PC com Windows, Python 3.12 (de python.org, com "Add python.exe to PATH") e 7-Zip (de 7-zip.org). No PowerShell, na pasta do projeto: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. O resultado é `ComicOptimizer-v<versão>-windows.zip` (o exe também está em `dist\ComicOptimizer`).
* **macOS:** é preciso um Mac com Python 3.12 (instalador de python.org) e o 7-Zip para macOS: baixe o arquivo "macOS" em [7-zip.org](https://www.7-zip.org/download.html) e extraia-o em `tools/7zip-mac/` (deve conter `7zz` e `License.txt`; o 7-Zip também lê RAR, `unrar` não é necessário). No Terminal, na pasta do projeto: `bash tools/build_macos.sh`. O resultado é `ComicOptimizer-v<versão>-macos-<arm64|x86_64>.dmg`: o aplicativo funciona nos Macs com o mesmo processador (Apple Silicon ou Intel) daquele que o compilou. Ele não é assinado: em outro Mac, na primeira vez o macOS o bloqueia: abra **Ajustes do Sistema → Privacidade e Segurança** e clique em **Abrir Mesmo Assim** (até o macOS 14 basta **botão direito → Abrir**). O log fica em `~/Library/Logs/ComicOptimizer`.

O script para Windows usa as mesmas opções da compilação automática no GitHub (`.github/workflows/build.yml`).

### 🛡️ Privacidade e segurança

**100% local:** nenhum dado ou imagem é enviado a servidores externos. Tudo acontece no seu PC. Primeira exceção, só se você a usar: a *Busca on-line* (janela Informações e renomear) envia à fonte escolhida (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex ou Manga Passion) **o texto que você vê e confirma**, com a sua chave de API ou a sua conta se a fonte exigir, e baixa as fichas e as capas (as páginas do ComicsBox ficam em um cache local, `comicsbox.sqlite`, ao lado do log: fichas das edições e páginas completas das séries para sempre, buscas e a página mais recente de uma série por um dia; as séries do Grand Comics Database também ficam ali por um dia). Nunca os arquivos nem o caminho deles. Uma segunda exceção, também só se você quiser: depois de um erro, o programa pode oferecer o envio do log ao desenvolvedor (ao bot dele no Telegram; o log contém os nomes de quadrinhos e pastas, nunca os quadrinhos, e a sua pasta pessoal vira `~`). Ele só é enviado se você clicar em *Enviar*, e com *Mostrar o que será enviado* você vê antes todo o conteúdo. Desative em *Configurações → Log*. Terceira exceção: *Atualizar o aplicativo*, quando você clica nele, consulta no GitHub qual é a versão mais recente, e o que falta ao programa só é baixado se você aceitar instalá-lo. Fora desses casos, o programa não usa a internet. Se você buscar por ISBN, só o ISBN é enviado, ao SBN (`opac.sbn.it`), o catálogo das bibliotecas italianas.

**Resiliência:** se você interromper um trabalho, os seus arquivos originais continuam intactos: eles só vão para a lixeira depois que o novo arquivo é criado e verificado. Se a lixeira não estiver disponível (por exemplo, em um disco de rede), o original fica onde está: nada é excluído de forma definitiva, a menos que você escolha isso em Configurações (e, mesmo assim, só depois da verificação do novo CBZ). As pastas temporárias são sempre limpas.

### ✍️ Nota do autor

“O ComicOptimizer nasceu para colocar ordem no caos digital.

Um agradecimento especial à minha esposa, a escritora [Keyla Damaer](https://keyladamaer.com/), pelo apoio constante.”

### 🤖 Agradecimentos à IA

Este projeto foi escrito com a ajuda da inteligência artificial, e não há nada a esconder:

* **Gemini** ajudou nas primeiras versões, respondendo a perguntas existenciais sobre código às três da manhã.
* **Claude** (Anthropic) escreveu, reescreveu e testou boa parte do código a partir da 2.6: correções, conversão WebP em vários núcleos, PDFs mais rápidos, a nova interface, as versões para Windows e Linux, a divisão em módulos e as traduções. Também apagou um recurso inteiro sem reclamar, quando mudamos de ideia.

As ideias, as decisões e os testes são do Michele: a IA escreve o código e, de vez em quando, dá uma sugestão.

### ☕ Apoie o projeto

O ComicOptimizer é gratuito. Se ele for útil para você, pode apoiá-lo com [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) ou [Ko-fi](https://ko-fi.com/shuren81).

### 📜 Licença

[GNU GPL versão 3](LICENSE): você pode usar, estudar, modificar e redistribuir o ComicOptimizer, sob a mesma licença. Ele é oferecido como está, sem garantia.

***Feito com ❤️ para quem coleciona quadrinhos.***
