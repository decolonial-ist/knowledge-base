"""Формат файлов базы знаний: запись YAML и преобразование прозы.

Общее для копирования таблицы в файлы и для загрузчика экспортёра.

Проза в файле: Markdown в блоке `|`, одна фраза - одна строка, абзацы через пустую строку.
Текст ячейки таблицы: абзацы через `\n` (сайт рисует `<br>` по nl2br), фраз по строкам нет.
Преобразование обратимо:
  ячейка -> файл: абзац (строка ячейки) отделяется пустой строкой, пустые строки ячейки не
                  переносятся; внутри абзаца фразы разводятся одиночным `\n`;
  файл -> ячейка: `\n\n` -> `\n`, оставшиеся одиночные `\n` -> пробел.
"""
import json
import os
import re

import yaml

# ---------------------------------------------------------------- языки

# Языки файлов базы в порядке полей: русский последним, остальные по алфавиту кода.
LANGS = ("cs", "en", "pl", "uk", "ru")
# Языки, перевод на которые ещё идёт: поля в файле может не быть, бандл STIX для такого языка
# не собирается, правка его текста версию файла не поднимает. Перевод закончен - язык отсюда убирается.
DRAFT_LANGS = ("cs", "pl")


# ---------------------------------------------------------------- имена

# В файле стоит одно имя, английское: `name: Filtration Camp System`. Остальные языки - в translations.json
# в корне базы: {"T0023": {"cs": …, "pl": …, "uk": …, "ru": …}}; ключ - номер сущности. Так же имена
# контрибьюторов: в файле английское, оно же ключ в translations.json.
# Пока сущность готовится, имя можно писать прежним видом, словарём по языкам прямо в файле: после merge
# `procedure_names.py --names` оставит в файле английское, остальные языки перенесёт в translations.json.
NAMES_FILE = "translations.json"
NAME_LANGS = tuple(x for x in LANGS if x != "en")
_KEY_RANK = (("TA", 0), ("T", 1), ("G", 2), ("S", 3), ("C", 4))
# номер народа - его имя строчными («nokhchi»), он же имя файла в peoples/
PEOPLE_KEY = re.compile(r"[a-z][a-z0-9-]{1,40}")


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"ключ «{k}» записан дважды")
        out[k] = v
    return out


def parse_names(text: str) -> dict:
    """Текст translations.json -> {ключ: {язык: имя}}; повтор ключа - ошибка ValueError."""
    return json.loads(text, object_pairs_hook=_no_duplicates)


def load_names(root) -> dict:
    """translations.json из корня базы; файла нет - пустой словарь."""
    path = os.path.join(root, NAMES_FILE)
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return parse_names(f.read())


def _name_key(key):
    m = re.fullmatch(r"(TA|T|G|S|C)\d{4}(\.\d{3})?", key)
    if m:
        return (dict(_KEY_RANK)[m.group(1)], key)
    return (len(_KEY_RANK) + (0 if PEOPLE_KEY.fullmatch(key) else 1), key)


def dump_names(names: dict) -> str:
    """Словарь имён -> текст translations.json: тактики, техники, акторы, инструменты, кампании, народы, люди;
    внутри - по номеру, языки в порядке LANGS."""
    out = {}
    for key in sorted(names, key=_name_key):
        out[key] = {x: names[key][x] for x in LANGS if x in names[key]}
    return json.dumps(out, ensure_ascii=False, indent=4) + "\n"


def full_name(value, key, names) -> dict:
    """Имя на всех языках: английское - из файла, остальные - из translations.json.

    value - поле из файла: строка (английское имя) или словарь по языкам (прежний вид); у словаря
    написанное в файле главнее translations.json. Пустые имена не возвращаются."""
    own = value if isinstance(value, dict) else {"en": value}
    both = {**(names.get(str(key)) or {}), **{k: v for k, v in own.items() if v}}
    return {x: both[x] for x in LANGS if both.get(x)}


def contributor_key(value):
    """Английское имя контрибьютора - ключ в translations.json; None - английского имени ещё нет."""
    return (value.get("en") or None) if isinstance(value, dict) else value


def expand_names(doc, names):
    """Копия документа, где name и contributors - словари по языкам. Файл не меняется."""
    if not isinstance(doc, dict):
        return doc
    out = dict(doc)
    if out.get("name"):
        out["name"] = full_name(out["name"], out.get("id"), names)
    if isinstance(out.get("contributors"), list):
        out["contributors"] = [full_name(c, contributor_key(c), names) for c in out["contributors"]]
    return out


def ref_name(name) -> str:
    """Название для ссылки «номер: название»: английское имя связанной сущности (строка в поле name);
    у имени прежнего вида, словаря по языкам, - английское, если его нет - русское, если нет и его -
    первое непустое в порядке LANGS; пустая строка - имени нет ни на одном языке."""
    if isinstance(name, str):
        return name
    for lang in ("en", "ru") + LANGS:
        if name.get(lang):
            return str(name[lang])
    return ""


def all_names(name) -> set:
    """Все непустые названия сущности на всех языках."""
    return {str(x) for x in (name or {}).values() if x} if isinstance(name, dict) else set()


def given_names(value, ident) -> list:
    """Названия, которые стоят под номером в поле-ссылке: строка или непустые значения словаря по языкам."""
    if not isinstance(value, dict):
        return []
    cur = value.get(ident)
    if isinstance(cur, dict):
        return [str(x) for x in cur.values() if x]
    return [cur] if isinstance(cur, str) and cur else []


# Поля-ссылки по типу файла; необязательные поля - те, что могут отсутствовать.
REF_FIELDS = {"procedure": ("campaign", "technique", "actor", "tool"),
              "technique": ("parent", "tactics"),
              "campaign": ("associated_campaigns",)}
OPTIONAL_REF_FIELDS = ("campaign", "parent", "associated_campaigns")


def _is_name_dict(v):
    """Имя прежнего вида: словарь, где ключи - коды языков, а значения - строки."""
    return isinstance(v, dict) and bool(v) and set(v) <= set(LANGS) and all(isinstance(x, str) for x in v.values())


def canonical_refs(doc):
    """Копия документа с полями-ссылками и народом в каноническом виде, для сверки со схемой.

    Ссылка в любом принятом виде (номер, список номеров, словарь «номер: строка», словарь
    «номер: названия по языкам») -> словарь «номер: название»; под номером - написанная строка или null.
    people -> имя с прописной; name и contributors - одно имя строкой. Сам файл не меняется."""
    if not isinstance(doc, dict):
        return doc
    out = dict(doc)
    if _is_name_dict(out.get("name")):
        out["name"] = ref_name(out["name"])
    if isinstance(out.get("contributors"), list):
        out["contributors"] = [ref_name(c) if _is_name_dict(c) else c for c in out["contributors"]]
    for field in REF_FIELDS.get(doc.get("type"), ()):
        if field not in out or out[field] is None:
            continue
        ids = as_list(out[field])
        if not ids:
            if field in OPTIONAL_REF_FIELDS:
                out.pop(field)
            continue
        value = out[field]
        out[field] = {str(i): (value[i] if isinstance(value, dict) and isinstance(value.get(i), str) and value[i] else None)
                      for i in ids}
    if out.get("people") is not None:
        out["people"] = people_label(out["people"])
    return out


# ---------------------------------------------------------------- народ

# Народы базы - файлы peoples/<номер>.yml. Значение `people` кампаний и процедур, приведённое к строчным,
# - номер народа. Новый народ - новый файл, код не правится.

def people_id(v):
    """Народ из поля `people` -> номер народа: строчные, без пробелов по краям («Nokhchi» -> «nokhchi»)."""
    if v is None:
        return None
    return str(v).strip().lower()


def people_label(v) -> str:
    """Народ -> вид для записи в файл: номер с прописной первой буквой («nokhchi» -> «Nokhchi»)."""
    pid = people_id(v) or ""
    return pid[:1].upper() + pid[1:]


# ---------------------------------------------------------------- YAML

class _Dumper(yaml.SafeDumper):
    pass


def _str_representer(dumper, value):
    if "\n" in value:
        # блок `|`: многострочная проза; хвостовые пробелы в строках YAML не переживёт
        value = "\n".join(line.rstrip() for line in value.split("\n"))
        return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", value)


_Dumper.add_representer(str, _str_representer)


def dump_yaml(data) -> str:
    return yaml.dump(data, Dumper=_Dumper, allow_unicode=True, sort_keys=False,
                     width=10**9, default_flow_style=False)


# Порядок полей в начале файла процедуры: кампания сразу за id, дальше техника,
# народ, акторы и инструменты; у каждой ссылки под номером стоит английское название - человек видит,
# о чём текст, не открывая другие файлы. Поля, которых тут нет, идут дальше в том порядке, в каком были.
FIELD_ORDER = ("type", "id", "campaign", "created", "modified", "version", "technique", "people", "actor", "tool")
# прежний вид процедуры: названия отдельными полями; procedure_names.py переносит их под номера
LEGACY_NAME_FIELDS = ("campaign_name", "technique_name", "actor_name", "tool_name")


def order_fields(doc: dict) -> dict:
    ordered = {k: doc[k] for k in FIELD_ORDER if k in doc}
    ordered.update({k: v for k, v in doc.items() if k not in ordered})
    return ordered


def ref_id(v):
    """Номер из поля-ссылки с одним значением (technique, campaign, parent): «T0023» или {«T0023»: название} -> «T0023»."""
    ids = as_list(v)
    return ids[0] if ids else None


def as_list(v):
    """Номера из поля-ссылки (campaign, technique, actor, tool, parent, tactics, associated_campaigns):
    словарь «номер: название» (название - строка или, в прежнем виде, словарь по языкам),
    список номеров или один номер строкой -> список номеров в том же порядке."""
    if v is None or v == "":
        return []
    if isinstance(v, dict):
        return [str(k) for k in v]
    items = list(v) if isinstance(v, (list, tuple)) else [v]
    return [str(i.get("id") or "") if isinstance(i, dict) else i for i in items]


# пробельные строки в конце файла (после последней строки с текстом)
_TAIL_RE = re.compile(r"(?<=\n)(?:[ \t]*\n)*[ \t]*\Z")


def split_tail(text: str) -> tuple[str, str]:
    """Текст файла -> (текст до пробельных строк в конце, сами эти строки)."""
    m = _TAIL_RE.search(text)
    return (text[:m.start()], text[m.start():]) if m else (text, "")


def keep_tail(new_text: str, old_text: str) -> str:
    """Новый текст файла с теми же пробельными строками в конце, что были в старом:
    пробельные строки в конце файла сохраняются как были."""
    tail = split_tail(old_text)[1]
    return split_tail(new_text)[0] + tail if tail else new_text


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------- сноски

# тот же размотанный паттерн, что в экспортёре: скобки внутри ключа до двух уровней
_P0 = r"[^()]+"
_P3 = r"\((?:[^()]+|\([^()]*\))*\)"
CIT_RE = re.compile(r"\((?:Citation|citation|Цитата):\s*((?:" + _P0 + r"|" + _P3 + r")*?)\s*\)")


def citation_keys(text: str) -> list[str]:
    return [m.group(1).strip() for m in CIT_RE.finditer(text or "")]


def replace_citations(text: str, mapping) -> tuple[str, list[str]]:
    """Ключи «Название Год» -> номера материалов; mapping(key) -> номер или None.

    Возвращает (текст, список ненайденных ключей)."""
    missing = []

    def repl(m):
        key = m.group(1).strip()
        if re.fullmatch(r"\d+", key):
            return f"(Citation: {key})"
        num = mapping(key)
        if num is None:
            missing.append(key)
            return m.group(0)
        return f"(Citation: {num})"

    return CIT_RE.sub(repl, text or ""), missing


# ---------------------------------------------------------------- проза

# после этих сокращений точка не кончает фразу (ru, uk, en, pl, cs)
_ABBR = r"""г|т|ст|им|ул|р|д|др|пр|е|см|ср|акад|проф|ген|кап|ред|сост|пер|св|ін|пров|обл|р-н|с-ще|смт|м
|Mr|Mrs|Ms|Dr|St|ed|eds|cf|e\.g|i\.e|repr|trans|Jr|Sr|Inc|Ltd|Co|Gen|Col|Lt|Capt|Sgt|Prof|Rev|Mt|Ft|U\.S|U\.K|a\.m|p\.m
|r|w|ok|np|tzw|tzn|św|płk|ppłk|mjr|kpt|por|ul|al|im|nr|art|ust|pkt|lit|zob|wg|m\.in|tys|mln|mld|godz|woj|gub|obw|płn|płd|wsch|zach
|např|tzv|tj|mj|sv|nám|tis|mil|pplk|plk|genmjr|doc|ing|mgr|popř|resp|stol
""".replace("\n", "")
# В списке только сокращения, за которыми идёт слово с заглавной («г. Грозный», «им. Ленина», «ген. Ермолов»).
# Сокращения перед числами - в _NUM_ABBR: «1994-1996 гг. Затем…» - настоящий конец фразы.
_ABBR_RE = re.compile(r"(?:^|[\s(«„\"'])(?:" + _ABBR + r")\.$", re.IGNORECASE)
# после этих сокращений точка не кончает фразу, если дальше число («1994-1996 гг. 5 мая», «т. 2», «с. 45»,
# «ф. 1, оп. 2», «10 ч. 30 мин.», «p. 12», «Dec. 11»); перед заглавной они кончают фразу
_NUM_ABBR = r"""гг|вв|в|рр|с|стр|стор|л|лл|об|оп|ф|дд|спр|арк|тт|ч|кн|вып|п|пп|рис|табл|прим|гл|разд|ок
|No|Nos|Nr|vol|vols|p|pp|para|paras|art|arts|fig|ch|sec|n|nn|fn|fol|ff
|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec
|č|čl|odst|písm|str|s|cca
""".replace("\n", "")
_NUM_ABBR_RE = re.compile(r"(?:^|[\s(«„\"'])(?:" + _NUM_ABBR + r")\.$", re.IGNORECASE)
# заглавные буквы: кириллица ru и uk, латиница en, pl, cs
_UPPER = "А-ЯЁІЇЄҐA-ZĄĆĘŁŃÓŚŹŻÁČĎÉĚÍŇŘŠŤÚŮÝŽ"
# инициал: одиночная заглавная с точкой («А.», «Е. Н.»); в cs инициал бывает из двух букв («E. Ch. Chasmagomadov», «Dž.»)
_INITIAL_RE = re.compile(r"(?:^|[\s(«„\"'])(?:[" + _UPPER + r"]|Ch|Dž)\.$")
# кандидат в разрыв: пробелы перед заглавной, кавычкой или цифрой
_GAP_RE = re.compile(r"\s+(?=[" + _UPPER + r"«„\"“0-9])")
# дата cs и pl с порядковыми числами («11. 12. 1994»): точки после дня и месяца - не конец фразы
_DAY_RE = re.compile(r"(?:^|\s)\d{1,2}\.$")
_DAY_NEXT_RE = re.compile(r"\d{1,2}\.\s+\d")
_DAY_MONTH_RE = re.compile(r"(?:^|\s)\d{1,2}\.\s+\d{1,2}\.$")
# текст до разрыва кончается знаком конца фразы; за ним - до двух закрывающих кавычек или скобок
# («labels.” The…»; «„Ne.“ Pak…» cs; «“subhumans,” “militants,”» - перечень, не разрыв) и сноски («…не явились!»(Citation: 711) Зелимхан…»)
_END_RE = re.compile(r"[.!?…][»\"”“)\]]{0,2}(?:\x00\d+\x00)*$")
_MASK_TAIL_RE = re.compile(r"(?:\x00\d+\x00)+$")


def _quote_depth(text: str):
    """Глубина кавычек в каждой позиции; None, если кавычки в абзаце не парные.

    „…“ - вложенные кавычки ru и uk и кавычки cs, “…” - кавычки en, „…” - кавычки pl: “ закрывает „
    и открывает в остальных случаях, ” закрывает “ и „; прямая " закрывает открытую прямую и открывает
    в остальных случаях. Одинарные кавычки (‚…‘ cs, ‘…’ en) и апостроф глубину не меняют."""
    depth, stack = [], []
    for ch in text:
        if ch == '"':
            if stack and stack[-1] == '"':
                stack.pop()
            else:
                stack.append(ch)
        elif ch in "«„":
            stack.append(ch)
        elif ch == "“":
            if stack and stack[-1] == "„":
                stack.pop()
            else:
                stack.append(ch)
        elif ch == "»":
            if not stack or stack.pop() != "«":
                return None
        elif ch == "”":
            if not stack or stack.pop() not in "“„":
                return None
        depth.append(len(stack))
    return depth if not stack else None


def split_sentences(paragraph: str) -> list[str]:
    """Абзац -> фразы. Ошибочный разрыв безвреден: загрузчик склеит строки пробелом.

    Сноски на время разбивки прячутся за метки: внутри ключа «Название Год» бывают
    точки и заглавные, рвать его нельзя. Цитата в кавычках из нескольких фраз
    остаётся на строке той фразы, в которой стоит; если кавычки в абзаце
    не парные, разрыв ищется и внутри них."""
    cits = []

    def hide(m):
        cits.append(m.group(0))
        return f"\x00{len(cits) - 1}\x00"

    masked = CIT_RE.sub(hide, paragraph)
    depth = _quote_depth(masked)
    out, start = [], 0
    for m in _GAP_RE.finditer(masked):
        if depth is not None and depth[m.start()]:
            continue
        before = masked[start:m.start()]
        if not _END_RE.search(before):
            continue
        core = _MASK_TAIL_RE.sub("", before)
        if _ABBR_RE.search(core) or _INITIAL_RE.search(core):
            continue
        if masked[m.end()].isdigit() and _NUM_ABBR_RE.search(core):
            continue
        if ((_DAY_RE.search(core) and _DAY_NEXT_RE.match(masked, m.end()))
                or (_DAY_MONTH_RE.search(core) and masked[m.end()].isdigit())):
            continue
        out.append(before.strip())
        start = m.end()
    tail = masked[start:].strip()
    if tail:
        out.append(tail)
    out = out or [masked.strip()]
    return [re.sub(r"\x00(\d+)\x00", lambda m: cits[int(m.group(1))], s) for s in out]


def cell_to_block(text: str) -> str:
    """Текст ячейки таблицы -> проза файла (абзацы пустой строкой, фраза на строку)."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return ""
    # лишние пустые строки ячейки (два Enter подряд) не переносятся: абзац - одна пустая строка
    paras = [p.strip() for p in text.split("\n") if p.strip()]
    return "\n\n".join("\n".join(split_sentences(p)) for p in paras)


_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def without_comments(text: str) -> str:
    """Проза без комментариев HTML. В комментарий автор убирает то, что на сайт пока не идёт, например ссылку
    на страницу, которой ещё нет: «слова<!-- [слова](/procedures/C1193.T0023/) -->» -> «слова»."""
    return _COMMENT_RE.sub("", text or "")


def plain_phrase(text: str) -> str:
    """Фраза без сносок и ссылок: «[слова](/адрес/)(Citation: 12)» -> «слова»."""
    return re.sub(r"\[([^\[\]]+)\]\([^()\s]*\)", r"\1", CIT_RE.sub("", text or "")).strip()


def block_to_cell(block: str) -> str:
    """Проза файла -> текст ячейки, как он лежал в таблице."""
    block = (block or "").strip("\n")
    paras = block.split("\n\n")
    # абзацы - пустой строкой, как в таблице: сайт (markdown) делает из них <p>; один перенос дал бы <br>
    return "\n\n".join(" ".join(line.strip() for line in p.split("\n")).strip() for p in paras)


def prose_key(text: str) -> str:
    """Проза без разбивки на строки: абзацы и слова как у загрузчика, пробелы схлопнуты.

    Две прозы с одним ключом на сайте одинаковы: отличаются только места переноса строк."""
    return "\n\n".join(" ".join(p.split()) for p in block_to_cell(text).split("\n\n"))
