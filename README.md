# DECOLONIAL.IST - a knowledge base on Russian colonialism

[Česky](#česky) · [Polski](#polski) · [Українською](#українською) · [По-русски](#по-русски)

A knowledge base on how Russia colonises peoples: the empire's actions described in the [MITRE ATT&CK](https://attack.mitre.org) structure, from the perspective of the colonised. Site - https://decolonial.ist. This repository holds the site's data itself: one YAML file for each people, tactic, technique, actor, tool, campaign and procedure, prose as Markdown inside the file.

## Layout

| Folder | What is inside | File name |
|---|---|---|
| `peoples/` | peoples - those who have lived through Russian colonialism or are living through it; the file holds the people's name and the text of its page | `nokhchi.yml` |
| `tactics/` | tactics - the coloniser's goals | `TA0001.yml` |
| `techniques/` | techniques and sub-techniques - how it acts | `T0023.yml`, `T0162.004.yml` |
| `actors/` | actors - who acts | `G0013.yml` |
| `tools/` | tools | `S0010.yml` |
| `campaigns/` | campaigns - a period or a system of policy against a people; the campaign folder holds its description and its procedures | `C1193/C1193.yml` |
| `campaigns/<campaign>/` | procedures - a concrete application of a technique in a campaign, the main text of the base; next to the identifiers of the campaign, technique, actor and tool the file carries their English names | `C1193/C1193.T0023.yml` |
| `sources/` | source files awaiting intake into the archive; empty in `main` | |
| `unpublished/` | what is not on the site, in the same layout; the site and the export do not read this folder, only the file shape is checked. To take off the site or bring back - move the file in one pull request | `unpublished/campaigns/C0052/C0052.T0128.yml` |
| `translations.json` | the names of peoples, tactics, techniques, actors, tools, campaigns and contributors in Czech, Polish, Ukrainian and Russian, by identifier; the English name is in the file itself | |
| `redirects.yml` | address moves: an id that used to live in `campaigns/` and does not any more (campaign merged, technique split, text taken off the site) with the new address; the site sends readers from the old page to the new one. Every vanished id needs an entry, or CI fails; draft - `scripts/redirects.py --suggest` | |

The file name is the identifier only; inside are the English name (`name: Filtration Camp System`) and the text in five languages (`cs`, `en`, `pl`, `uk`, `ru`). The same name in the other languages is in `translations.json`, under the identifier; the build takes it from there. A reference to another file is its identifier with the English name next to it (`T0023: Filtration Camp System`); the colonised people is given by name (`people: Nokhchi`). In the prose, one sentence per line, a blank line between paragraphs: this way an edit in a pull request is visible sentence by sentence. The rules of the prose are in `CONTRIBUTING.md`.

Sources live in the archive https://archive.decolonial.ist: a citation in the text is a card number, `(Citation: 1068)`; the list of numbers is `MATERIALS.md`. If your source is not there, put a link, a bibliography line or a file from `sources/` into the citation; we assign the number.

## STIX

On every merge into `main`, CI builds the base into five STIX 2.1 bundles, one per language (`scripts/export_stix.py`), and ATT&CK Navigator layers and puts them into the `stix` release at permanent addresses: https://github.com/decolonial-ist/knowledge-base/releases/download/stix/russia-colonialism.json (Russian), `russia-colonialism-cs.json`, `russia-colonialism-en.json`, `russia-colonialism-pl.json`, `russia-colonialism-uk.json`, `colonial_full_layer.json` (`-cs`, `-en`, `-pl`, `-uk`), `redirects.json` (address moves for the site), and `hostile_domains.py` (the rules for which addresses in references are clickable). The Czech and Polish texts are optional in a file: where a translation is missing, the bundle carries the Russian text. Object identifiers are stable: they derive from the identifiers used in the base (T0023, C1193). The decolonial.ist site is built from these same files.

## How to propose an edit

1. Open the file on GitHub and click the pencil "Edit" (or the "Suggest an edit" button on a page of the site).
2. Fix the text, click "Propose changes" at the bottom: GitHub creates the copy and the pull request for you.
3. The shape checks run automatically; we read the content and reply in the pull request.

Spotted an error but do not want to edit - open an issue from a template. Details - `CONTRIBUTING.md`.

License: texts CC BY-SA 4.0, code Apache-2.0 - `LICENSE.md`.

---

## Česky

Znalostní báze o tom, jak Rusko kolonizuje národy: činy impéria jsou popsány ve struktuře [MITRE ATT&CK](https://attack.mitre.org), z pozice kolonizovaných. Web - https://decolonial.ist. Zde leží samotná data webu: jeden soubor YAML pro každý národ, taktiku, techniku, aktéra, nástroj, kampaň a proceduru, text - Markdown uvnitř souboru.

### Uspořádání

| Složka | Co je uvnitř | Název souboru |
|---|---|---|
| `peoples/` | národy - ti, kdo zažili nebo zažívají ruský kolonialismus; v souboru je jméno národa a text jeho stránky | `nokhchi.yml` |
| `tactics/` | taktiky - cíle kolonizátora | `TA0001.yml` |
| `techniques/` | techniky a podtechniky - jak jedná | `T0023.yml`, `T0162.004.yml` |
| `actors/` | aktéři - kdo jedná | `G0013.yml` |
| `tools/` | nástroje | `S0010.yml` |
| `campaigns/` | kampaně - období nebo systém politiky proti národu; ve složce kampaně je její popis a procedury | `C1193/C1193.yml` |
| `campaigns/<kampaň>/` | procedury - konkrétní použití techniky v kampani, hlavní text báze; vedle identifikátorů kampaně, techniky, aktéra a nástroje stojí v souboru jejich anglické názvy | `C1193/C1193.T0023.yml` |
| `sources/` | soubory zdrojů, které čekají na přijetí do archivu; v `main` je prázdná | |
| `unpublished/` | to, co na webu není, ve stejném uspořádání; web ani export tuto složku nečtou, kontroluje se jen forma souborů. Odebrat text z webu nebo ho vrátit - přesunout soubor jedním pull requestem | `unpublished/campaigns/C0052/C0052.T0128.yml` |
| `translations.json` | názvy národů, taktik, technik, aktérů, nástrojů a kampaní a jména autorů úprav v češtině, polštině, ukrajinštině a ruštině, podle identifikátoru; anglický název je v samotném souboru | |
| `redirects.yml` | přesuny adres: identifikátor, který býval v `campaigns/` a už tam není (kampaň byla sloučena, technika rozdělena, text odebrán z webu), s novou adresou; web vede čtenáře ze staré stránky na novou. Každý zmizelý identifikátor potřebuje záznam, jinak CI skončí chybou; koncept - `scripts/redirects.py --suggest` | |

Název souboru je jen identifikátor; uvnitř je anglický název (`name: Filtration Camp System`) a text v pěti jazycích (`cs`, `en`, `pl`, `uk`, `ru`). Tentýž název v ostatních jazycích je v `translations.json` pod identifikátorem; sestavení ho bere odtud. Odkaz na jiný soubor je jeho identifikátor a vedle něj anglický název (`T0023: Filtration Camp System`); národ je zapsán názvem (`people: Nokhchi`). V textu stojí každá věta na samostatném řádku, odstavce odděluje prázdný řádek: úprava v pull requestu je tak vidět po větách. Pravidla psaní textů jsou v `CONTRIBUTING.md`.

Zdroje jsou v archivu https://archive.decolonial.ist: citace v textu je číslo karty, `(Citation: 1068)`; seznam čísel je v `MATERIALS.md`. Pokud tam váš zdroj není, vložte do citace odkaz, bibliografický údaj slovy nebo soubor ze `sources/`, číslo přidělíme my.

### STIX

Při každém sloučení do `main` sestaví CI z báze pět balíčků STIX 2.1, jeden pro každý jazyk (`scripts/export_stix.py`), a vrstvy ATT&CK Navigator a uloží je do vydání `stix` na stálých adresách: https://github.com/decolonial-ist/knowledge-base/releases/download/stix/russia-colonialism.json (ruský), `russia-colonialism-cs.json`, `russia-colonialism-en.json`, `russia-colonialism-pl.json`, `russia-colonialism-uk.json`, `colonial_full_layer.json` (`-cs`, `-en`, `-pl`, `-uk`), `redirects.json` (přesuny adres pro web) a `hostile_domains.py` (pravidla, na které adresy v citacích lze kliknout). Český a polský text není v souboru povinný: kde překlad chybí, je v balíčku ruský text. Identifikátory objektů jsou stálé: odvozují se z identifikátorů báze (T0023, C1193). Web decolonial.ist se sestavuje z týchž souborů.

### Jak navrhnout úpravu

1. Otevřete soubor na GitHubu a klikněte na tužku „Edit“ (nebo na tlačítko „Navrhnout úpravu na GitHubu“ na stránce webu).
2. Opravte text a dole klikněte na „Propose changes“: GitHub sám vytvoří kopii a pull request.
3. Kontroly formy proběhnou automaticky; obsah čteme my a odpovídáme v pull requestu.

Všimli jste si chyby, ale upravovat nechcete - založte issue podle šablony. Podrobnosti - `CONTRIBUTING.md`.

Licence: texty CC BY-SA 4.0, kód Apache-2.0 - `LICENSE.md`.

---

## Polski

Baza wiedzy o tym, jak Rosja kolonizuje narody: działania imperium opisane w strukturze [MITRE ATT&CK](https://attack.mitre.org), z perspektywy skolonizowanych. Strona - https://decolonial.ist. Tutaj leżą same dane strony: jeden plik YAML na każdy naród, taktykę, technikę, aktora, narzędzie, kampanię i procedurę, tekst - Markdown wewnątrz pliku.

### Układ

| Folder | Co jest w środku | Nazwa pliku |
|---|---|---|
| `peoples/` | narody - ci, którzy przeżyli lub przeżywają rosyjski kolonializm; w pliku jest nazwa narodu i tekst jego strony | `nokhchi.yml` |
| `tactics/` | taktyki - cele kolonizatora | `TA0001.yml` |
| `techniques/` | techniki i podtechniki - jak działa | `T0023.yml`, `T0162.004.yml` |
| `actors/` | aktorzy - kto działa | `G0013.yml` |
| `tools/` | narzędzia | `S0010.yml` |
| `campaigns/` | kampanie - okres albo system polityki przeciw narodowi; w folderze kampanii jest jej opis i procedury | `C1193/C1193.yml` |
| `campaigns/<kampania>/` | procedury - konkretne zastosowanie techniki w kampanii, główny tekst bazy; obok identyfikatorów kampanii, techniki, aktora i narzędzia stoją w pliku ich angielskie nazwy | `C1193/C1193.T0023.yml` |
| `sources/` | pliki źródeł, które czekają na przyjęcie do archiwum; w `main` jest pusty | |
| `unpublished/` | to, czego nie ma na stronie, w tym samym układzie; strona i eksport nie czytają tego folderu, sprawdzana jest tylko forma plików. Zdjąć tekst ze strony albo przywrócić - przenieść plik jednym pull requestem | `unpublished/campaigns/C0052/C0052.T0128.yml` |
| `translations.json` | nazwy narodów, taktyk, technik, aktorów, narzędzi i kampanii oraz nazwiska autorów poprawek po czesku, polsku, ukraińsku i rosyjsku, według identyfikatora; angielska nazwa jest w samym pliku | |
| `redirects.yml` | przeniesienia adresów: identyfikator, który był w `campaigns/`, a już go tam nie ma (kampanię połączono z inną, technikę podzielono, tekst zdjęto ze strony), z nowym adresem; strona prowadzi czytelnika ze starego adresu na nowy. Każdy identyfikator, który zniknął, potrzebuje wpisu, inaczej CI zgłosi błąd; szkic - `scripts/redirects.py --suggest` | |

Nazwa pliku to tylko identyfikator; w środku jest angielska nazwa (`name: Filtration Camp System`) i tekst w pięciu językach (`cs`, `en`, `pl`, `uk`, `ru`). Ta sama nazwa w pozostałych językach jest w `translations.json`, pod identyfikatorem; stamtąd jest pobierana przy budowaniu strony. Odwołanie do innego pliku to jego identyfikator i obok angielska nazwa (`T0023: Filtration Camp System`); naród zapisany jest nazwą (`people: Nokhchi`). W tekście każde zdanie stoi w osobnym wierszu, akapity oddziela pusty wiersz: dzięki temu poprawkę w pull requeście widać zdanie po zdaniu. Zasady pisania tekstów są w `CONTRIBUTING.md`.

Źródła są w archiwum https://archive.decolonial.ist: przypis w tekście to numer karty, `(Citation: 1068)`; lista numerów - `MATERIALS.md`. Jeśli twojego źródła tam nie ma, wstaw do przypisu link, opis bibliograficzny słowami albo plik z `sources/`, numer nadamy my.

### STIX

Przy każdym scaleniu z `main` CI buduje z bazy pięć pakietów STIX 2.1, po jednym na język (`scripts/export_stix.py`), oraz warstwy ATT&CK Navigator i umieszcza je w wydaniu `stix` pod stałymi adresami: https://github.com/decolonial-ist/knowledge-base/releases/download/stix/russia-colonialism.json (rosyjski), `russia-colonialism-cs.json`, `russia-colonialism-en.json`, `russia-colonialism-pl.json`, `russia-colonialism-uk.json`, `colonial_full_layer.json` (`-cs`, `-en`, `-pl`, `-uk`), `redirects.json` (przeniesienia adresów dla strony) i `hostile_domains.py` (zasady, które adresy w przypisach są klikalne). Czeski i polski tekst nie jest w pliku obowiązkowy: gdzie brakuje tłumaczenia, w pakiecie jest tekst rosyjski. Identyfikatory obiektów są stałe: powstają z identyfikatorów bazy (T0023, C1193). Strona decolonial.ist budowana jest z tych samych plików.

### Jak zaproponować poprawkę

1. Otwórz plik na GitHubie i kliknij ołówek „Edit” (albo przycisk „Zaproponuj poprawkę na GitHubie” na stronie).
2. Popraw tekst i na dole kliknij „Propose changes”: GitHub sam utworzy kopię i pull request.
3. Kontrole formy przejdą automatycznie; treść czytamy my i odpowiadamy w pull requeście.

Widzisz błąd, ale nie chcesz poprawiać go samodzielnie - załóż issue według szablonu. Szczegóły - `CONTRIBUTING.md`.

Licencja: teksty CC BY-SA 4.0, kod Apache-2.0 - `LICENSE.md`.

---

## Українською

База знань про те, як Росія колонізує народи: дії імперії описані в структурі [MITRE ATT&CK](https://attack.mitre.org), з позиції колонізованих. Сайт - https://decolonial.ist. Тут лежать самі дані сайту: один YAML-файл на кожен народ, тактику, техніку, актора, інструмент, кампанію і процедуру, проза - Markdown усередині файлу.

### Устрій

| Папка | Що всередині | Ім'я файлу |
|---|---|---|
| `peoples/` | народи - ті, хто пережив або переживає російський колоніалізм; у файлі ім'я народу й текст його сторінки | `nokhchi.yml` |
| `tactics/` | тактики - цілі колонізатора | `TA0001.yml` |
| `techniques/` | техніки й підтехніки - як він діє | `T0023.yml`, `T0162.004.yml` |
| `actors/` | актори - хто діє | `G0013.yml` |
| `tools/` | інструменти | `S0010.yml` |
| `campaigns/` | кампанії - період або система політики проти народу; у папці кампанії її опис і процедури | `C1193/C1193.yml` |
| `campaigns/<кампанія>/` | процедури - конкретне застосування техніки в кампанії, головний текст бази; біля ідентифікаторів кампанії, техніки, актора та інструменту у файлі стоять їхні англійські назви | `C1193/C1193.T0023.yml` |
| `sources/` | файли джерел, які чекають на приймання в архів; у `main` порожня | |
| `unpublished/` | те, чого на сайті немає, тією самою розкладкою; сайт і експорт папку не читають, перевіряється лише форма файлів. Зняти з сайту або повернути - перенесення файлу одним pull request | `unpublished/campaigns/C0052/C0052.T0128.yml` |
| `translations.json` | назви народів, тактик, технік, акторів, інструментів, кампаній та імена авторів правок чеською, польською, українською й російською, за ідентифікатором; англійська назва - у самому файлі | |
| `redirects.yml` | переноси адрес: ідентифікатор, який лежав у `campaigns/` і більше там не лежить (кампанію злили, техніку розділили, текст зняли з сайту), з новою адресою; сайт веде читача зі старої сторінки на нову. Кожен зниклий ідентифікатор потребує запису, інакше CI червоний; чернетка - `scripts/redirects.py --suggest` | |

Ім'я файлу - лише ідентифікатор; усередині англійська назва (`name: Filtration Camp System`) і текст п'ятьма мовами (`cs`, `en`, `pl`, `uk`, `ru`). Та сама назва іншими мовами - у `translations.json`, під ідентифікатором; збірка бере її звідти. Посилання на інший файл - його ідентифікатор і поруч англійська назва (`T0023: Filtration Camp System`); народ записано назвою (`people: Nokhchi`). У прозі одна фраза - один рядок, абзац - порожній рядок: так правка в pull request видна за фразою. Правила прози - у `CONTRIBUTING.md`.

Джерела живуть в архіві https://archive.decolonial.ist: зноска в тексті - номер картки, `(Citation: 1068)`; список номерів - `MATERIALS.md`. Немає вашого джерела - поставте у зноску посилання, бібліографію словами або файл із `sources/`, номер видамо ми.

### STIX

За кожного merge у `main` CI збирає базу у п'ять бандлів STIX 2.1, по одному на мову (`scripts/export_stix.py`), і шари ATT&CK Navigator та кладе їх у реліз `stix` з постійними адресами: https://github.com/decolonial-ist/knowledge-base/releases/download/stix/russia-colonialism.json (російська), `russia-colonialism-cs.json`, `russia-colonialism-en.json`, `russia-colonialism-pl.json`, `russia-colonialism-uk.json`, `colonial_full_layer.json` (`-cs`, `-en`, `-pl`, `-uk`), `redirects.json` (переноси адрес для сайту) і `hostile_domains.py` (правила, які адреси у виносках клікабельні). Чеський і польський тексти у файлі необов'язкові: де перекладу немає, у бандлі стоїть російський текст. Ідентифікатори об'єктів стабільні: вони виводяться з ідентифікаторів бази (T0023, C1193). Сайт decolonial.ist збирається з цих самих файлів.

### Як запропонувати правку

1. Відкрийте файл на GitHub і натисніть олівець «Edit» (або кнопку «Запропонувати правку» на сторінці сайту).
2. Виправте текст, унизу натисніть «Propose changes»: GitHub сам створить копію та pull request.
3. Перевірки форми пройдуть автоматично; зміст читаємо ми й відповідаємо в pull request.

Помітили помилку, але правити не хочете - створіть issue за шаблоном. Докладно - `CONTRIBUTING.md`.

Ліцензія: тексти CC BY-SA 4.0, код Apache-2.0 - `LICENSE.md`.

---

## По-русски

База знаний о том, как Россия колонизирует народы: действия империи описаны в структуре [MITRE ATT&CK](https://attack.mitre.org), с позиции колонизированных. Сайт - https://decolonial.ist. Здесь лежат сами данные сайта: один YAML-файл на каждый народ, тактику, технику, актора, инструмент, кампанию и процедуру, проза - Markdown внутри файла.

### Устройство

| Папка | Что внутри | Имя файла |
|---|---|---|
| `peoples/` | народы - те, кто пережил или переживает российский колониализм; в файле имя народа и текст его страницы | `nokhchi.yml` |
| `tactics/` | тактики - цели колонизатора | `TA0001.yml` |
| `techniques/` | техники и подтехники - как он действует | `T0023.yml`, `T0162.004.yml` |
| `actors/` | акторы - кто действует | `G0013.yml` |
| `tools/` | инструменты | `S0010.yml` |
| `campaigns/` | кампании - период или система политики против народа; в папке кампании её описание и процедуры | `C1193/C1193.yml` |
| `campaigns/<кампания>/` | процедуры - конкретное применение техники в кампании, главный текст базы; рядом с идентификаторами кампании, техники, актора и инструмента в файле стоят их английские названия | `C1193/C1193.T0023.yml` |
| `sources/` | файлы источников, которые ждут приёмки в архив; в `main` пуста | |
| `unpublished/` | то, чего на сайте нет, той же раскладкой; сайт и экспорт папку не читают, проверяется только форма файлов. Снять с сайта или вернуть - перенос файла одним pull request | `unpublished/campaigns/C0052/C0052.T0128.yml` |
| `translations.json` | названия народов, тактик, техник, акторов, инструментов, кампаний и имена авторов правок на чешском, польском, украинском и русском, по идентификатору; английское название - в самом файле | |
| `redirects.yml` | переносы адресов: идентификатор, который лежал в `campaigns/` и больше там не лежит (кампанию слили, технику разделили, текст сняли с сайта), с новым адресом; сайт ведёт читателя со старой страницы на новую. Каждому пропавшему идентификатору нужна запись, иначе CI красный; черновик - `scripts/redirects.py --suggest` | |

Имя файла - только идентификатор; внутри английское название (`name: Filtration Camp System`) и текст на пяти языках (`cs`, `en`, `pl`, `uk`, `ru`). То же название на других языках - в `translations.json`, под идентификатором; сборка берёт его оттуда. Ссылка на другой файл - его идентификатор и рядом английское название (`T0023: Filtration Camp System`); народ записан названием (`people: Nokhchi`). В прозе одна фраза - одна строка, абзац - пустая строка: так правка в pull request видна по фразе. Правила прозы - в `CONTRIBUTING.md`.

Источники живут в архиве https://archive.decolonial.ist: сноска в тексте - номер карточки, `(Citation: 1068)`; список номеров - `MATERIALS.md`. Нет вашего источника - поставьте в сноску ссылку, библиографию словами или файл из `sources/`, номер выдадим мы.

### STIX

При каждом merge в `main` CI собирает базу в пять бандлов STIX 2.1, по одному на язык (`scripts/export_stix.py`), и слои ATT&CK Navigator и кладёт их в релиз `stix` с постоянными адресами: https://github.com/decolonial-ist/knowledge-base/releases/download/stix/russia-colonialism.json (русский), `russia-colonialism-cs.json`, `russia-colonialism-en.json`, `russia-colonialism-pl.json`, `russia-colonialism-uk.json`, `colonial_full_layer.json` (`-cs`, `-en`, `-pl`, `-uk`), `redirects.json` (переносы адресов для сайта) и `hostile_domains.py` (правила, какие адреса в сносках кликабельны). Чешский и польский тексты в файле необязательны: где перевода нет, в бандле стоит русский текст. Идентификаторы объектов стабильны: они выводятся из идентификаторов базы (T0023, C1193). Сайт decolonial.ist собирается из этих же файлов.

### Как предложить правку

1. Откройте файл на GitHub и нажмите карандаш «Edit» (или кнопку «Предложить правку» на странице сайта).
2. Исправьте текст, внизу нажмите «Propose changes»: GitHub сам создаст копию и pull request.
3. Проверки формы пройдут автоматически; содержание читаем мы и отвечаем в pull request.

Заметили ошибку, но править не хотите - создайте issue по шаблону. Подробности - `CONTRIBUTING.md`.

Лицензия: тексты CC BY-SA 4.0, код Apache-2.0 - `LICENSE.md`.
