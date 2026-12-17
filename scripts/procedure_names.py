#!/usr/bin/env python3
"""Названия кампании, техники, акторов и инструментов в файле процедуры: стоят под номером, в словарях
campaign, technique, actor, tool. Тем же видом пишутся ссылки в файлах техник (parent, tactics) и кампаний
(associated_campaigns): скрипт без аргументов проходит и их. Народ (people) в процедурах и кампаниях
скрипт пишет с прописной: `Nokhchi`, `Ukrainians`.

    python scripts/procedure_names.py [КОРЕНЬ]          # все процедуры, техники и кампании в корне и в unpublished/
    python scripts/procedure_names.py <файл.yml> [...]  # только эти файлы
    python scripts/procedure_names.py --check [...]     # ничего не писать, код 1 - если есть расхождения
    python scripts/procedure_names.py --names [КОРЕНЬ]  # имена сущностей: языки из файлов - в translations.json

Названия нужны читателю файла: без них не видно, о какой кампании и технике текст и что значит номер.
Под номером стоит одно название, английское: копия поля `name` из файла кампании (описание в той же папке),
техники, тактики, актора и инструмента; источник правды - эти файлы. Пока английского названия нет, под
номером стоит русское (иначе - первое написанное), следующий запуск после перевода заменит его английским.
Пробельные строки в конце файла сохраняются как были. Руками достаточно написать номер:
`technique: T0023`, `tool: S0017` или списком; скрипт перепишет поле в словарь «номер: название».
Принимаются и прежние виды: словарь «номер: названия по языкам» и поля campaign_name, technique_name,
actor_name, tool_name; скрипт переводит их в новый. Народ принимается в любом регистре.
--names: у новой сущности имя может стоять в файле словарём по языкам; скрипт оставляет в файле английское
(`name: Filtration Camp System`), остальные языки переносит в translations.json в корне базы. Так же имена
в contributors. Имя без английского не трогает: оно ждёт перевода. CI гонит этот шаг после merge, в ветке он
не нужен: общий файл translations.json правит один CI, и ветки в нём не сталкиваются.
Словарь, а не комментарий YAML: stamp_meta.py после merge переписывает файл дампером, комментарии он теряет.
Порядок полей - kbformat.FIELD_ORDER. CI гонит скрипт после stamp_meta.py на всех процедурах; автор - при
создании файла и после переименования кампании или техники. В папке кампании с частичной выкладкой
(git sparse-checkout) нужны techniques/, actors/, tools/ и своя папка campaigns/<C>; кампании из
unpublished/ ищутся и в campaigns/ корня; если файла связанной сущности нет, остаётся название, которое уже
стоит под номером.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbformat  # noqa: E402

PROC_RE = re.compile(r"^(C\d{4})\.(T\d{4}(?:\.\d{3})?)\.yml$")


def find_root(start):
    """Корень репозитория: папка, где лежат techniques/ (и schema/)."""
    d = os.path.abspath(start)
    while True:
        if os.path.isdir(os.path.join(d, "techniques")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def procedure_files(root):
    out = []
    for base in ("campaigns", os.path.join("unpublished", "campaigns")):
        for path in glob.glob(os.path.join(root, base, "**", "*.yml"), recursive=True):
            if PROC_RE.match(os.path.basename(path)):
                out.append(path)
    return sorted(out)


def name_of(path):
    """Название сущности из её файла (kbformat.ref_name: en, иначе ru, иначе любой язык);
    None - файла нет или в нём нет поля name; пустая строка - название не написано ни на одном языке."""
    doc = kbformat.load_yaml(path) if os.path.isfile(path) else None
    name = (doc or {}).get("name") if isinstance(doc, dict) else None
    return kbformat.ref_name(name) if isinstance(name, (dict, str)) else None


def first_found(names):
    """Первое непустое название; если непустых нет - пустая строка, если файл нашёлся; None - файлов нет."""
    names = list(names)
    return next((n for n in names if n), "" if any(n is not None for n in names) else None)


def campaign_name(root, proc_path, cid):
    """Описание кампании - в папке процедуры; для unpublished/ - там же или в campaigns/ корня."""
    return first_found(name_of(os.path.join(d, f"{cid}.yml"))
                       for d in (os.path.dirname(proc_path), os.path.join(root, "campaigns", cid)))


def missing_text(what, n):
    return f"нет файла {what}" if n is None else f"у {what} нет названия ни на одном языке"


def expected(root, proc_path):
    m = PROC_RE.match(os.path.basename(proc_path))
    if not m:
        return None, None, "имя файла не похоже на процедуру"
    cid, tid = m.groups()
    cn = campaign_name(root, proc_path, cid)
    tn = entity_name(root, "techniques", tid)
    missing = [missing_text(x, v) for x, v in (("кампании " + cid, cn), ("техники " + tid, tn)) if not v]
    return cn, tn, "; ".join(missing) if missing else None


def current_name(value, ident):
    """Название, которое уже стоит под номером: строка или, в прежнем виде, словарь по языкам (kbformat.ref_name)."""
    if not isinstance(value, dict):
        return None
    cur = value.get(ident)
    if isinstance(cur, dict):
        cur = kbformat.ref_name(cur)
    return cur if isinstance(cur, str) and cur else None


def ref_names(root, value, sub, field, problems):
    """Словарь «номер: название» для поля-ссылки; None - поле пустое. На входе годятся словарь
    (под номером строка или словарь по языкам), список номеров и один номер строкой."""
    ids = kbformat.as_list(value)
    if not ids:
        return None
    names = {}
    for one in ids:
        found = entity_name(root, sub, one)
        n = found or current_name(value, one)   # файла сущности нет в частичной выкладке - название уже стоит, оставляем
        if not n:
            problems.append(f"{missing_text(one, found)} ({field})")
        names[one] = n
    return names


def want_people(doc):
    """Народ в виде для записи (с прописной), если поле есть и не пустое."""
    v = doc.get("people")
    if v is None or not str(v).strip():
        return {}
    return {"people": kbformat.people_label(v)}


def same(a, b):
    """Равенство значений; у словаря «номер: название» важен и порядок номеров."""
    return a == b and type(a) is type(b) and (not isinstance(a, dict) or list(a) == list(b))


def process(root, path, check):
    cn, tn, problem = expected(root, path)
    if not PROC_RE.match(os.path.basename(path)):
        return "error", problem
    old_text = open(path, encoding="utf-8").read()
    doc = kbformat.yaml.safe_load(old_text)
    if not isinstance(doc, dict):
        return "error", "YAML не читается"
    if problem:
        # файла кампании или техники нет (частичная выкладка, сущность ещё не заведена) - название уже стоит, оставляем
        cid, tid = PROC_RE.match(os.path.basename(path)).groups()
        cn = cn or current_name(doc.get("campaign"), cid)
        tn = tn or current_name(doc.get("technique"), tid)
        if not cn or not tn:
            return "error", problem
    problems = []
    linked = {field: ref_names(root, doc.get(field), sub, field, problems)
              for field, sub in (("actor", "actors"), ("tool", "tools"))}
    if problems:
        return "error", "; ".join(problems)
    cid, tid = PROC_RE.match(os.path.basename(path)).groups()
    # под номером - английское название: campaign, technique, actor, tool - словари «номер: название»
    want = {"campaign": {cid: cn}, "technique": {tid: tn}, **linked, **want_people(doc)}

    legacy = [f for f in kbformat.LEGACY_NAME_FIELDS if f in doc]
    if not legacy and all(same(doc.get(k), v) for k, v in want.items()) and list(doc) == list(kbformat.order_fields(doc)):
        return "ok", None
    if check:
        return "diff", "названия в ссылках или вид народа отстают от файлов сущностей: python scripts/procedure_names.py"
    for f in legacy:
        doc.pop(f)
    doc.update(want)
    with open(path, "w", encoding="utf-8") as f:
        f.write(kbformat.keep_tail(kbformat.dump_yaml(kbformat.order_fields(doc)), old_text))
    return "written", None


# ссылки в файлах техник и кампаний: поле -> папка сущностей
ENTITY_REFS = {"technique": (("parent", "techniques"), ("tactics", "tactics")),
               "campaign": (("associated_campaigns", "campaigns"),)}


def entity_files(root):
    """Файлы техник и описания кампаний в корне и в unpublished/."""
    out = []
    for base in ("", "unpublished"):
        out += glob.glob(os.path.join(root, base, "techniques", "*.yml"))
        for path in glob.glob(os.path.join(root, base, "campaigns", "**", "*.yml"), recursive=True):
            if re.fullmatch(r"C\d{4}\.yml", os.path.basename(path)):
                out.append(path)
    return sorted(out)


def entity_name(root, sub, ident):
    """Название сущности по номеру (см. name_of): в папке корня и в unpublished/; кампания ищется
    по всем папкам campaigns/ и unpublished/campaigns/."""
    if sub != "campaigns":
        return first_found(name_of(os.path.join(root, base, sub, f"{ident}.yml")) for base in ("", "unpublished"))
    return first_found(name_of(path) for base in ("campaigns", os.path.join("unpublished", "campaigns"))
                       for path in glob.glob(os.path.join(root, base, "**", ident, f"{ident}.yml"), recursive=True))


def process_entity(root, path, check):
    """Техника или кампания: parent, tactics, associated_campaigns - словари «номер: название»;
    у кампании - народ с прописной."""
    old_text = open(path, encoding="utf-8").read()
    doc = kbformat.yaml.safe_load(old_text)
    if not isinstance(doc, dict) or doc.get("type") not in ENTITY_REFS:
        return "ok", None
    want, problems = {}, []
    for field, sub in ENTITY_REFS[doc["type"]]:
        names = ref_names(root, doc.get(field), sub, field, problems)
        if names is not None:
            want[field] = names
    if doc["type"] == "campaign":
        want.update(want_people(doc))
    if problems:
        return "error", "; ".join(problems)
    if all(same(doc.get(k), v) for k, v in want.items()):
        return "ok", None
    if check:
        return "diff", "названия в ссылках или вид народа отстают от файлов сущностей: python scripts/procedure_names.py"
    doc.update(want)
    with open(path, "w", encoding="utf-8") as f:
        f.write(kbformat.keep_tail(kbformat.dump_yaml(doc), old_text))
    return "written", None


NAMED_KINDS = ("peoples", "tactics", "techniques", "actors", "tools", "campaigns")


def collapse_names(root):
    """Имена прежнего вида (словарь по языкам в файле) -> английское в файле, остальные языки в translations.json.

    Сначала пишется translations.json, потом файлы: прерванный запуск имён не теряет."""
    names = kbformat.load_names(root)
    new_names = {k: dict(v) for k, v in names.items()}
    writes, waiting = [], []

    def collapse(value, key, where):
        """Имя из файла -> то, что в нём останется; остальные языки - в new_names."""
        if not isinstance(value, dict):
            return value
        if not value.get("en"):
            waiting.append(where)
            return value
        full = kbformat.full_name(value, key, new_names)
        new_names[str(key)] = {x: n for x, n in full.items() if x != "en"}
        return value["en"]

    for base in ("", "unpublished"):
        for kind in NAMED_KINDS:
            for path in sorted(glob.glob(os.path.join(root, base, kind, "**", "*.yml"), recursive=True)):
                old_text = open(path, encoding="utf-8").read()
                doc = kbformat.yaml.safe_load(old_text)
                if not isinstance(doc, dict):
                    continue
                new, where = dict(doc), os.path.relpath(path, root)
                if "name" in doc:
                    new["name"] = collapse(doc["name"], doc.get("id"), where)
                if isinstance(doc.get("contributors"), list):
                    new["contributors"] = [collapse(c, kbformat.contributor_key(c), where) for c in doc["contributors"]]
                if new != doc:
                    writes.append((path, kbformat.keep_tail(kbformat.dump_yaml(new), old_text)))
    if new_names != names:
        with open(os.path.join(root, kbformat.NAMES_FILE), "w", encoding="utf-8") as f:
            f.write(kbformat.dump_names(new_names))
    for path, text in writes:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    print(f"имён в {kbformat.NAMES_FILE}: {len(new_names)} (было {len(names)}); файлов переписано: {len(writes)}; "
          f"ждут английского имени: {len(waiting)}")
    for w in waiting:
        print(" -", w)
    return 0


def main(argv):
    check = "--check" in argv
    args = [a for a in argv if a not in ("--check", "--names")]
    if "--names" in argv:
        root = find_root(args[0] if args else os.path.join(os.path.dirname(__file__), ".."))
        if not root:
            sys.exit("не нашёл корень базы знаний (папку techniques/)")
        return collapse_names(root)
    files = [a for a in args if a.endswith(".yml")]
    root = find_root(os.path.dirname(files[0]) if files else (args[0] if args else os.path.join(os.path.dirname(__file__), "..")))
    if not root:
        sys.exit("не нашёл корень базы знаний (папку techniques/)")
    entities = []
    if not files:
        files = procedure_files(root)
        entities = entity_files(root)
    else:   # названные файлы: процедуры - по имени, остальное - техники и кампании
        entities = [f for f in files if not PROC_RE.match(os.path.basename(f))]
        files = [f for f in files if PROC_RE.match(os.path.basename(f))]
    counts, bad = {}, []
    for path in files:
        status, msg = process(root, os.path.abspath(path), check)
        counts[status] = counts.get(status, 0) + 1
        if msg:
            bad.append(f"{os.path.relpath(path, root)}: {msg}")
    print(f"процедур: {len(files)}; " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    ecounts = {}
    for path in entities:
        status, msg = process_entity(root, os.path.abspath(path), check)
        ecounts[status] = ecounts.get(status, 0) + 1
        if msg:
            bad.append(f"{os.path.relpath(path, root)}: {msg}")
    if entities:
        print(f"техник и кампаний: {len(entities)}; " + ", ".join(f"{k}: {v}" for k, v in sorted(ecounts.items())))
    for b in bad:
        print(" -", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
