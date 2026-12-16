# How to contribute

[Česky](#česky) · [Polski](#polski) · [Українською](#українською) · [По-русски](#по-русски)

## Editing in the browser

1. Find the file. From a page on the site - the "Suggest an edit" button; in the repository - by id: the procedure "System of Filtration Camps" in the First Russo-Chechen War is `campaigns/C1193/C1193.T0023.yml`.
2. Click the pencil "Edit this file". GitHub will offer to make a copy of the repository - accept.
3. Edit the text in the `description:` block of your language (`cs`, `en`, `pl`, `uk` or `ru`). One sentence per line, a blank line between paragraphs. Do not touch the two-space indentation in front of each line of the block.
4. At the bottom click "Propose changes", write what you changed and why, then "Create pull request".

To edit a name (of a technique, campaign, actor, tool, tactic): the English one is in the `name` field of the file, the others are in `translations.json` under the identifier of the file (`"T0023"`). In a new file you may write the name in all languages at once, as a list under `name:` (`en: …`, `uk: …`, `ru: …`): automation leaves the English one in the file and moves the rest to `translations.json`.

Do not touch the fields `created`, `modified`, `version` and the names written next to identifiers (`campaign`, `technique`, `actor`, `tool` in a procedure; `parent`, `tactics` in a technique; `associated_campaigns` in a campaign): automation sets them when the edit is accepted. Those names are the English names copied from the files of the campaigns, techniques, actors, tools and tactics they name, so that the reader sees what the identifier means; they are edited there. A procedure may have several actors or tools: then list the identifiers in `actor` or `tool`, one per line (`- S0017`); automation writes each name next to its identifier. The colonised people is given by name with a capital letter (`people: Nokhchi`, `people: Ukrainians`); letter case does not matter to the scripts.

## Citations

Every fact carries a citation to a source. If the source is in the archive, use its number: `(Citation: 1068)`; the numbers are in `MATERIALS.md` and at https://archive.decolonial.ist. If it is not, put a link, a bibliography line or a file into the citation, and we do the rest:

```
…held up to 400 people at a time(Citation: https://memohrc.org/ru/reports/...).
…counted 120 detainees in Pyatigorsk(Citation: ICRC report on Chechnya, April 1995).
…(Citation: sources/icrc-report-1995.pdf)      # put the file into the sources/ folder in the same pull request
```

The check will mark such a pull request "sources pending": we create the cards in the archive, assign the numbers and replace the citations in your branch. Nothing more is needed from you.

## What is checked automatically

On every pull request: the file shape against the schema (`schema/`), the existence of everything the file refers to (technique, actor, tool, card number in the archive), the same set of citations in every language of the file. A red check shows the error text under the pull request; fix it and add to the same pull request.

Content is reviewed by a human: we read the edit and reply in the pull request. The two main rules of the prose: the text reads without any background in history; short and without ornament.

## What is not on the site

The `unpublished/` folder mirrors the layout of the base and holds what is not on the site, with no reason in the file. To take a text off the site or bring it back, move the file between `campaigns/` and `unpublished/campaigns/` in one pull request. There is no "published" field in the files. The address of the page dies with the move: add a line to `redirects.yml` (old id, new address or the campaign, reason `unpublished`), otherwise the check is red. The same when a campaign is merged into another or a technique is split: `python scripts/redirects.py --suggest` drafts the lines.

## Without editing

A factual error, a missing source, a proposal for a new procedure or material - an issue from a template. The more precisely the place (file id, sentence) and the source are given, the faster.

## License

By submitting a pull request you agree to `LICENSE.md`: texts CC BY-SA 4.0, code Apache-2.0.

---

## Česky

### Úprava v prohlížeči

1. Najděte soubor. Ze stránky webu - tlačítko „Navrhnout úpravu na GitHubu“; v repozitáři - podle identifikátoru: procedura „Systém filtračních táborů“ v první rusko-čečenské válce je `campaigns/C1193/C1193.T0023.yml`.
2. Klikněte na tužku „Edit this file“. GitHub nabídne vytvoření kopie repozitáře - souhlaste.
3. Upravte text v bloku `description:` svého jazyka (`cs`, `en`, `pl`, `uk` nebo `ru`). Jedna věta - jeden řádek, mezi odstavci prázdný řádek. Odsazení o dvě mezery před každým řádkem bloku neměňte.
4. Dole klikněte na „Propose changes“, napište, co a proč jste změnili, a pak na „Create pull request“.

Chcete-li opravit název (techniky, kampaně, aktéra, nástroje, taktiky): anglický je v poli `name` souboru, ostatní jsou v `translations.json` pod identifikátorem souboru (`"T0023"`). V novém souboru můžete název napsat rovnou ve všech jazycích, seznamem pod `name:` (`en: …`, `uk: …`, `ru: …`): automatika nechá v souboru anglický a ostatní přesune do `translations.json`.

Pole `created`, `modified`, `version` a názvy zapsané vedle identifikátorů (`campaign`, `technique`, `actor`, `tool` v proceduře; `parent`, `tactics` v technice; `associated_campaigns` v kampani) neměňte: doplňuje je automatika po přijetí úpravy. Jsou to anglické názvy ze souborů kampaní, technik, aktérů, nástrojů a taktik, aby bylo vidět, co identifikátor znamená; upravují se tam. Procedura může mít několik aktérů nebo nástrojů: pak vypište identifikátory v `actor` nebo `tool`, každý na samostatném řádku (`- S0017`); automatika přepíše pole tak, aby každý název stál vedle svého identifikátoru. Národ se zapisuje názvem s velkým písmenem (`people: Nokhchi`, `people: Ukrainians`); pro skripty na velikosti písmen nezáleží.

### Citace

Každý fakt má citaci zdroje. Pokud je zdroj v archivu, uveďte jeho číslo: `(Citation: 1068)`; čísla jsou v `MATERIALS.md` a na https://archive.decolonial.ist. Pokud tam není, vložte do citace odkaz, bibliografický údaj slovy nebo soubor, zbytek uděláme my:

```
…drželi až 400 lidí najednou(Citation: https://memohrc.org/ru/reports/...).
…napočítal v Pjatigorsku 120 zadržených(Citation: Zpráva MVČK o Čečensku, duben 1995).
…(Citation: sources/zprava-mvck-1995.pdf)      # soubor vložte do složky sources/ ve stejném pull requestu
```

Takový pull request kontrola označí „zdroje čekají na přijetí“: založíme karty v archivu, přidělíme čísla a nahradíme citace ve vaší větvi. Od vás už není potřeba nic.

### Co se kontroluje automaticky

U každého pull requestu: forma souboru podle schématu (`schema/`), existence všeho, na co soubor odkazuje (technika, aktér, nástroj, číslo karty v archivu), stejná sada citací ve všech jazycích souboru. Je-li kontrola červená, text chyby je pod pull requestem; opravte ji a doplňte tentýž pull request.

Obsah kontroluje člověk: úpravu čteme a odpovídáme v pull requestu. Dvě hlavní pravidla textu: čtenář mu rozumí bez znalosti dějin; je stručný a bez ozdob.

### Co na webu není

Složka `unpublished/` opakuje uspořádání báze a drží to, co na webu není, bez uvedení důvodu v souboru. Odebrat text z webu nebo ho vrátit znamená přesunout soubor mezi `campaigns/` a `unpublished/campaigns/` jedním pull requestem. Pole „publikováno“ v souborech není. Adresa stránky přesunem zaniká: přidejte řádek do `redirects.yml` (starý identifikátor, nová adresa nebo kampaň, důvod `unpublished`), jinak je kontrola červená. Totéž platí, když byla kampaň sloučena s jinou nebo technika rozdělena: `python scripts/redirects.py --suggest` připraví koncept řádků.

### Bez úpravy

Věcná chyba, chybějící zdroj, návrh nové procedury nebo materiálu - issue podle šablony. Čím přesněji je uvedeno místo (identifikátor souboru, věta) a zdroj, tím rychleji to půjde.

### Licence

Odesláním pull requestu souhlasíte s `LICENSE.md`: texty CC BY-SA 4.0, kód Apache-2.0.

---

## Polski

### Poprawka w przeglądarce

1. Znajdź plik. Ze strony - przycisk „Zaproponuj poprawkę na GitHubie”; w repozytorium - według identyfikatora: procedura „System obozów filtracyjnych” w pierwszej wojnie rosyjsko-czeczeńskiej to `campaigns/C1193/C1193.T0023.yml`.
2. Kliknij ołówek „Edit this file”. GitHub zaproponuje utworzenie kopii repozytorium - zgódź się.
3. Popraw tekst w bloku `description:` w swoim języku (`cs`, `en`, `pl`, `uk` albo `ru`). Jedno zdanie - jeden wiersz, między akapitami pusty wiersz. Nie ruszaj wcięcia na dwie spacje przed każdym wierszem bloku.
4. Na dole kliknij „Propose changes”, napisz, co i dlaczego zostało zmienione, a potem „Create pull request”.

Żeby poprawić nazwę (techniki, kampanii, aktora, narzędzia, taktyki): angielska jest w polu `name` pliku, pozostałe w `translations.json` pod identyfikatorem pliku (`"T0023"`). W nowym pliku można zapisać nazwę od razu we wszystkich językach, listą pod `name:` (`en: …`, `uk: …`, `ru: …`): automat zostawi w pliku angielską, a pozostałe przeniesie do `translations.json`.

Nie ruszaj pól `created`, `modified`, `version` ani nazw zapisanych obok identyfikatorów (`campaign`, `technique`, `actor`, `tool` w procedurze; `parent`, `tactics` w technice; `associated_campaigns` w kampanii): wstawia je automat, kiedy poprawka zostaje przyjęta. Są to angielskie nazwy z plików kampanii, technik, aktorów, narzędzi i taktyk, żeby było widać, co oznacza identyfikator; poprawia się je tam. Procedura może mieć kilku aktorów albo kilka narzędzi: wtedy wypisz identyfikatory w `actor` albo `tool`, po jednym w wierszu (`- S0017`); automat przepisze pole tak, żeby każda nazwa stała obok swojego identyfikatora. Naród zapisuje się nazwą wielką literą (`people: Nokhchi`, `people: Ukrainians`); dla skryptów wielkość liter nie ma znaczenia.

### Przypisy

Każdy fakt ma przypis do źródła. Jeśli źródło jest w archiwum, podaj jego numer: `(Citation: 1068)`; numery są w `MATERIALS.md` i na https://archive.decolonial.ist. Jeśli go tam nie ma, wstaw do przypisu link, opis bibliograficzny słowami albo plik, resztę zrobimy my:

```
…trzymali do 400 osób jednocześnie(Citation: https://memohrc.org/ru/reports/...).
…naliczył w Piatigorsku 120 zatrzymanych(Citation: Raport MKCK o Czeczenii, kwiecień 1995).
…(Citation: sources/raport-mkck-1995.pdf)      # plik umieść w folderze sources/ w tym samym pull requeście
```

Taki pull request kontrola oznaczy jako „źródła czekają na przyjęcie”: założymy karty w archiwum, nadamy numery i zamienimy przypisy w twojej gałęzi. Z twojej strony nic więcej nie trzeba.

### Co jest sprawdzane automatycznie

W każdym pull requeście: forma pliku według schematu (`schema/`), istnienie wszystkiego, do czego plik się odwołuje (technika, aktor, narzędzie, numer karty w archiwum), ten sam zestaw przypisów we wszystkich językach pliku. Jeśli kontrola jest czerwona, treść błędu jest pod pull requestem; popraw go i uzupełnij ten sam pull request.

Treść sprawdza człowiek: czytamy poprawkę i odpowiadamy w pull requeście. Dwie główne zasady tekstu: jest zrozumiały bez przygotowania historycznego; jest krótki i bez ozdobników.

### Czego nie ma na stronie

Folder `unpublished/` powtarza układ bazy i przechowuje to, czego nie ma na stronie, bez podawania przyczyny w pliku. Zdjąć tekst ze strony albo go przywrócić to przenieść plik między `campaigns/` a `unpublished/campaigns/` jednym pull requestem. Pola „opublikowano” w plikach nie ma. Adres strony po przeniesieniu przestaje działać: dodaj wiersz do `redirects.yml` (stary identyfikator, nowy adres albo kampania, przyczyna `unpublished`), inaczej kontrola będzie czerwona. Tak samo, kiedy kampanię połączono z inną albo technikę podzielono: `python scripts/redirects.py --suggest` przygotuje szkic wierszy.

### Bez poprawiania

Błąd w faktach, brak źródła, propozycja nowej procedury albo materiału - issue według szablonu. Im dokładniej podane jest miejsce (identyfikator pliku, zdanie) i źródło, tym szybciej pójdzie.

### Licencja

Wysyłając pull request, zgadzasz się z `LICENSE.md`: teksty CC BY-SA 4.0, kod Apache-2.0.

---

## Українською

### Правка в браузері

1. Знайдіть файл. Зі сторінки сайту - кнопка «Запропонувати правку»; у репозиторії - за ідентифікатором: процедура «Система фільтраційних таборів» у Першій російсько-чеченській війні - `campaigns/C1193/C1193.T0023.yml`.
2. Натисніть олівець «Edit this file». GitHub запропонує зробити копію репозиторію - погодьтеся.
3. Правте текст у блоці `description:` своєї мови (`cs`, `en`, `pl`, `uk` або `ru`). Одна фраза - один рядок, абзац - порожній рядок. Відступ у два пробіли перед кожним рядком блоку не чіпайте.
4. Унизу натисніть «Propose changes», напишіть, що і чому змінили, та «Create pull request».

Щоб виправити назву (техніки, кампанії, актора, інструмента, тактики): англійська стоїть у полі `name` файлу, решта - у `translations.json` під ідентифікатором файлу (`"T0023"`). У новому файлі назву можна написати одразу всіма мовами, списком під `name:` (`en: …`, `uk: …`, `ru: …`): автоматика залишить у файлі англійську, а решту перенесе до `translations.json`.

Поля `created`, `modified`, `version` і назви, записані біля ідентифікаторів (`campaign`, `technique`, `actor`, `tool` у процедурі; `parent`, `tactics` у техніці; `associated_campaigns` у кампанії), не чіпайте: їх ставить автоматика, коли правку приймають. Ці назви - англійські назви з файлів кампаній, технік, акторів, інструментів і тактик, щоб було видно, що означає ідентифікатор; правлять їх там. У процедури може бути кілька акторів або інструментів: тоді перелічіть ідентифікатори в `actor` чи `tool`, по одному в рядку (`- S0017`); автоматика перепише поле так, щоб кожна назва стояла біля свого ідентифікатора. Народ записують назвою з великої літери (`people: Nokhchi`, `people: Ukrainians`); регістр літер для скриптів не важить.

### Зноски

Кожен факт - зі зноскою на джерело. Джерело є в архіві - поставте його номер: `(Citation: 1068)`; номери - у `MATERIALS.md` і на https://archive.decolonial.ist. Немає - поставте у зноску посилання, бібліографію словами або файл, решту зробимо ми:

```
…тримали до 400 людей одночасно(Citation: https://memohrc.org/ru/reports/...).
…нарахував у П'ятигорську 120 затриманих(Citation: Доповідь МКЧХ про Чечню, квітень 1995).
…(Citation: sources/dopovid-mkchh-1995.pdf)      # файл покладіть у папку sources/ у тому ж pull request
```

Такий pull request перевірка позначить «джерела на прийманні»: ми заведемо картки в архіві, видамо номери та замінимо зноски у вашій гілці. Від вас більше нічого не потрібно.

### Що перевіряється автоматично

На кожен pull request: форма файлу за схемою (`schema/`), існування всього, на що файл посилається (техніка, актор, інструмент, номер картки в архіві), однаковий набір зносок в усіх мовах файлу. Червона перевірка - текст помилки під pull request, правте й доповнюйте той самий pull request.

Зміст перевіряє людина: ми читаємо правку й відповідаємо в pull request. Два головні правила прози: текст читається без історичної підготовки; коротко й без прикрас.

### Що не на сайті

Папка `unpublished/` повторює розкладку бази й тримає те, чого на сайті немає, без причини у файлі. Зняти текст із сайту або повернути - перенести файл між `campaigns/` і `unpublished/campaigns/` одним pull request. Поля «опубліковано» у файлах немає. Адреса сторінки з перенесенням вмирає: додайте рядок у `redirects.yml` (старий ідентифікатор, нова адреса або кампанія, причина `unpublished`), інакше перевірка червона. Так само, коли кампанію злили в іншу або техніку розділили: `python scripts/redirects.py --suggest` робить чернетку рядків.

### Без правки

Помилка факту, немає джерела, пропозиція нової процедури чи матеріалу - issue за шаблоном. Чим точніше вказано місце (ідентифікатор файлу, фраза) та джерело, тим швидше.

### Ліцензія

Надсилаючи pull request, ви погоджуєтеся з `LICENSE.md`: тексти CC BY-SA 4.0, код Apache-2.0.

---

## По-русски

### Правка в браузере

1. Найдите файл. Со страницы сайта - кнопка «Предложить правку»; в репозитории - по идентификатору: процедура «Система фильтрационных лагерей» в Первой Русско-Чеченской войне - `campaigns/C1193/C1193.T0023.yml`.
2. Нажмите карандаш «Edit this file». GitHub предложит сделать копию репозитория - согласитесь.
3. Правьте текст в блоке `description:` своего языка (`cs`, `en`, `pl`, `uk` или `ru`). Одна фраза - одна строка, абзац - пустая строка. Отступ в два пробела перед каждой строкой блока не трогайте.
4. Внизу нажмите «Propose changes», напишите, что и почему изменили, и «Create pull request».

Чтобы исправить название (техники, кампании, актора, инструмента, тактики): английское стоит в поле `name` файла, остальные - в `translations.json` под идентификатором файла (`"T0023"`). В новом файле название можно написать сразу на всех языках, списком под `name:` (`en: …`, `uk: …`, `ru: …`): автоматика оставит в файле английское, а остальные перенесёт в `translations.json`.

Поля `created`, `modified`, `version` и названия, записанные рядом с идентификаторами (`campaign`, `technique`, `actor`, `tool` в процедуре; `parent`, `tactics` в технике; `associated_campaigns` в кампании), не трогайте: их ставит автоматика при принятии правки. Эти названия - английские названия из файлов кампаний, техник, акторов, инструментов и тактик, чтобы было видно, что значит идентификатор; правятся они там. У процедуры может быть несколько акторов или инструментов: тогда перечислите идентификаторы в `actor` или `tool`, по одному в строке (`- S0017`); автоматика перепишет поле так, чтобы каждое название стояло рядом со своим идентификатором. Народ записывается названием с прописной буквы (`people: Nokhchi`, `people: Ukrainians`); регистр букв скриптам не важен.

### Сноски

Каждый факт - со сноской на источник. Источник есть в архиве - поставьте его номер: `(Citation: 1068)`; номера - в `MATERIALS.md` и на https://archive.decolonial.ist. Нет - поставьте в сноску ссылку, библиографию словами или файл, остальное сделаем мы:

```
…держали до 400 человек одновременно(Citation: https://memohrc.org/ru/reports/...).
…насчитал в Пятигорске 120 задержанных(Citation: Доклад МККК о Чечне, апрель 1995).
…(Citation: sources/doklad-mkkk-1995.pdf)      # файл положите в папку sources/ в том же pull request
```

Такой pull request проверка пометит «источники на приёмке»: мы заведём карточки в архиве, выдадим номера и заменим сноски в вашей ветке. От вас больше ничего не нужно.

### Что проверяется автоматически

На каждый pull request: форма файла по схеме (`schema/`), существование всего, на что файл ссылается (техника, актор, инструмент, номер карточки в архиве), совпадение набора сносок во всех языках файла. Красная проверка - текст ошибки под pull request, правьте и дополняйте тот же pull request.

Содержание проверяет человек: мы читаем правку и отвечаем в pull request. Два главных правила прозы: текст читается без исторической подготовки; коротко и без украшений.

### Что не на сайте

Папка `unpublished/` повторяет раскладку базы и держит то, чего на сайте нет, без причины в файле. Снять текст с сайта или вернуть - перенести файл между `campaigns/` и `unpublished/campaigns/` одним pull request. Поля «опубликовано» в файлах нет. Адрес страницы с переносом умирает: добавьте строку в `redirects.yml` (старый идентификатор, новый адрес или кампания, причина `unpublished`), иначе проверка красная. То же, когда кампанию слили в другую или технику разделили: `python scripts/redirects.py --suggest` делает черновик строк.

### Без правки

Ошибка факта, нет источника, предложение новой процедуры или материала - issue по шаблону. Чем точнее указано место (идентификатор файла, фраза) и источник, тем быстрее.

### Лицензия

Отправляя pull request, вы соглашаетесь с `LICENSE.md`: тексты CC BY-SA 4.0, код Apache-2.0.
