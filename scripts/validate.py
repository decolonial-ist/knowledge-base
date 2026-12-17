#!/usr/bin/env python3
"""Механическая проверка базы знаний (CI и локально): форма файлов, ссылки, сноски.

    .venv/bin/python scripts/validate.py [КОРЕНЬ]        # по умолчанию - корень репозитория

Проверяет:
  1. каждый файл - по своей JSON Schema из schema/ (обязательные поля, типы, форматы, лишние поля);
     имя файла совпадает с полем id;
  2. ссылки существуют: тактики техник, родитель подтехники, кампания/техника/актор/инструмент
     процедуры, родитель кампании; список procedures кампании совпадает с файлами процедур;
     campaign, technique, actor, tool процедуры, parent и tactics техники, associated_campaigns кампании -
     словари «номер: название». Схема сверяется с копией файла, где ссылки и народ приведены к каноническому
     виду (kbformat.canonical_refs), поэтому проходят и виды, которые procedure_names.py принимает на входе:
     номер, список номеров, словарь «номер: названия по языкам». Ошибка - номер, которого нет в базе, и
     название под номером, которое не совпадает ни с одним названием этой сущности ни на одном языке.
     people кампании и процедуры - известный народ (регистр не важен), народ процедуры равен народу кампании;
     Имена: в файле - английское (name: Filtration Camp System), остальные языки - в translations.json в корне
     базы; у каждой сущности там есть русское имя, лишних ключей нет. Имя прежнего вида, словарь по языкам
     в самом файле, проходит: после merge его переносит procedure_names.py --names;
  3. сноски: в трёх языках одной прозы - одинаковый набор; сноски дат кампании - номера. Номер, которого
     ещё нет в реестре архива (registry.json с archive.decolonial.ist или локальный файл через KB_REGISTRY),
     не ошибка, а строка в отчёте: карточка источника выходит на витрину после merge. Сноска не по номеру - ссылка, библиография словами или файл
     в sources/ - это источник на приёмке в архиве: PR не мержится, пока источнику не выдан номер.
Содержание прозы не проверяет: это чекеры и люди. Код возврата 1 = есть ошибки.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbformat  # noqa: E402

try:
    import jsonschema
except ImportError:  # pragma: no cover
    sys.exit("нужен пакет jsonschema: .venv/bin/pip install jsonschema")

KINDS = ("peoples", "tactics", "techniques", "actors", "tools", "campaigns", "procedures")
FLAT = ("peoples", "tactics", "techniques", "actors", "tools")
LANGS = kbformat.LANGS


def load_registry_ids():
    """Номера карточек архива: KB_REGISTRY=<файл> или registry.json с сайта архива."""
    import json
    src = os.environ.get("KB_REGISTRY") or "https://archive.decolonial.ist/registry.json"
    if src.startswith("http"):
        import urllib.request
        with urllib.request.urlopen(src, timeout=60) as r:
            reg = json.load(r)
    else:
        reg = json.load(open(src, encoding="utf-8"))
    return {str(m["id"]) for m in reg["materials"]}


def _dates_to_str(v):
    """YAML читает 2026-10-24 как дату; схема проверяет её строкой ISO."""
    import datetime as dt
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()[:10]
    if isinstance(v, dict):
        return {k: _dates_to_str(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_dates_to_str(x) for x in v]
    return v


def _read(path):
    try:
        return _dates_to_str(kbformat.load_yaml(path))
    except Exception as e:  # YAML не разобрался - тоже ошибка формы
        return e


def read_names(root, errors):
    """translations.json с проверкой формы: {ключ: {язык: имя}} без английского."""
    path = os.path.join(root, kbformat.NAMES_FILE)
    if not os.path.isfile(path):
        return {}
    try:
        names = kbformat.load_names(root)
    except ValueError as e:
        errors.append(f"{kbformat.NAMES_FILE}: не читается: {e}")
        return {}
    good = {}
    for key, value in names.items():
        if not isinstance(value, dict):
            errors.append(f"{kbformat.NAMES_FILE}: {key}: нужен словарь «язык: имя»")
            continue
        for lang, text in value.items():
            if lang == "en":
                errors.append(f"{kbformat.NAMES_FILE}: {key}: английское имя пишется в файле сущности, в поле name")
            elif lang not in kbformat.NAME_LANGS:
                errors.append(f"{kbformat.NAMES_FILE}: {key}: неизвестный язык «{lang}»")
            elif not isinstance(text, str) or not text.strip():
                errors.append(f"{kbformat.NAMES_FILE}: {key}: пустое имя на языке {lang}")
        good[key] = value
    return good


def is_partial(root):
    """Часть файлов базы не выложена на диск (git sparse-checkout папки одной кампании)."""
    import subprocess
    try:
        r = subprocess.run(["git", "ls-files", "-z", "*.yml"], capture_output=True, text=True, cwd=root)
    except OSError:
        return False
    return any(p and not os.path.exists(os.path.join(root, p)) for p in r.stdout.split("\0"))


def load_all(root, layout_errors):
    """campaigns/ обходится деревом: C1193/C1193.yml - кампания, C1193.T*.yml рядом - процедуры, C*/ - эпизоды."""
    data = {k: {} for k in KINDS}
    for kind in FLAT:
        for path in sorted(glob.glob(os.path.join(root, kind, "*.yml"))):
            data[kind][path] = _read(path)
    parent_of, campaign_of = {}, {}

    def walk(d, parent):
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            if os.path.isdir(path):
                if not re.fullmatch(r"C\d{4}", name):
                    layout_errors.append(f"{os.path.relpath(path, root)}: папка не похожа на кампанию (CNNNN)")
                    continue
                own = os.path.join(path, f"{name}.yml")
                if not os.path.isfile(own):
                    layout_errors.append(f"{os.path.relpath(path, root)}: нет файла описания {name}.yml")
                else:
                    data["campaigns"][own] = _read(own)
                    parent_of[name] = parent
                walk(path, name)
            elif name.endswith(".yml"):
                if d == os.path.join(root, "campaigns"):
                    layout_errors.append(f"{os.path.relpath(path, root)}: файл вне папки кампании")
                elif re.fullmatch(rf"{os.path.basename(d)}\.T\d{{4}}(\.\d{{3}})?\.yml", name):
                    data["procedures"][path] = _read(path)
                    campaign_of[path] = os.path.basename(d)
                elif name != f"{os.path.basename(d)}.yml":
                    layout_errors.append(f"{os.path.relpath(path, root)}: лишний файл в папке кампании")
    if os.path.isdir(os.path.join(root, "campaigns")):
        walk(os.path.join(root, "campaigns"), None)
    return data, parent_of, campaign_of


def main(root):
    errors = []
    err = lambda path, msg: errors.append(f"{os.path.relpath(path, root)}: {msg}")
    # схемы лежат рядом со скриптом; у проверяемого дерева (например, неопубликованного) их может не быть
    schema_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schema")
    schemas = {k: json.load(open(os.path.join(schema_dir, f"{k}.json"), encoding="utf-8")) for k in KINDS}
    data, parent_of, campaign_of = load_all(root, errors)
    names = read_names(root, errors)
    used_names = set()   # ключи translations.json, на которые есть сущность или контрибьютор

    def with_names(path, doc):
        """Документ с именами на всех языках; заодно - проверка, что русское имя есть."""
        full = kbformat.expand_names(doc, names)
        if doc.get("name"):
            used_names.add(str(doc.get("id")))
            if isinstance(doc["name"], str) and re.search("[А-Яа-яЁёІіЇїЄєҐґ]", doc["name"]):
                err(path, f"name: в файле стоит английское имя, остальные языки - в {kbformat.NAMES_FILE}")
            if not full["name"].get("ru"):
                err(path, f"нет русского имени: добавьте {doc.get('id')} в {kbformat.NAMES_FILE}")
        people = doc.get("contributors") if isinstance(doc.get("contributors"), list) else []
        for c, f in zip(people, full.get("contributors") or []):
            used_names.add(str(kbformat.contributor_key(c)))
            if not f.get("ru"):
                err(path, f"contributors: нет русского написания имени «{f.get('en')}» в {kbformat.NAMES_FILE}")
        return full

    # 1. форма
    by_id = {k: {} for k in KINDS}
    for kind, files in data.items():
        validator = jsonschema.Draft202012Validator(schemas[kind])
        for path, doc in files.items():
            if isinstance(doc, Exception):
                err(path, f"YAML не читается: {doc}")
                continue
            for e in sorted(validator.iter_errors(kbformat.canonical_refs(doc)), key=lambda e: list(e.path)):
                where = "/".join(str(p) for p in e.path) or "<корень>"
                err(path, f"схема: {where}: {e.message}")
            stem = os.path.splitext(os.path.basename(path))[0]
            if isinstance(doc, dict) and str(doc.get("id")) != stem:
                err(path, f"имя файла «{stem}» не совпадает с id «{doc.get('id')}»")
            if isinstance(doc, dict):
                files[path] = doc = with_names(path, doc)
                by_id[kind][str(doc.get("id"))] = doc

    tactics, techniques, actors, tools = by_id["tactics"], by_id["techniques"], by_id["actors"], by_id["tools"]
    campaigns, procedures, peoples = by_id["campaigns"], by_id["procedures"], by_id["peoples"]
    partial = is_partial(root)   # часть файлов не на диске: то, чего не видно, ошибкой не считается
    materials = load_registry_ids()
    pending = []   # источники на приёмке: ссылки, библиография словами, файлы в sources/
    no_card = []   # номера без карточки на витрине архива: не ошибка

    # страницы сайта, на которые ведут ссылки прямо в тексте: [слова](/procedures/C0012.T0118/)
    pages = {"campaigns": campaigns, "procedures": procedures, "peoples": peoples,
             "groups": actors, "software": tools, "tactics": tactics, "techniques": techniques}

    def check_links(path, prose):
        """Ссылка на страницу сайта: её файл есть в базе. Ссылку на страницу, которой ещё нет, прячут в комментарий
        (kbformat.without_comments), он не проверяется."""
        missing = set()
        for lang in LANGS:
            for section, ident in re.findall(r"\]\(/([a-z]+)/([^()\s#]+?)/?(?:#[^()\s]*)?\)",
                                             kbformat.without_comments(prose.get(lang))):
                if section in LANGS:
                    err(path, f"ссылка с языком в адресе: /{section}/{ident}; язык страницы добавляет сайт")
                    continue
                ident = ident.replace("/", ".") if section == "techniques" else ident
                if section in pages and ident not in pages[section]:
                    missing.add(f"/{section}/{ident}/")
        for address in sorted(missing):
            if not partial:
                err(path, f"ссылка на страницу, которой нет в базе: {address}")

    def check_prose(path, prose):
        if not isinstance(prose, dict):
            return
        check_links(path, prose)
        sets = {}
        for lang in LANGS:
            keys = kbformat.citation_keys(prose.get(lang) or "")
            for k in keys:
                if re.fullmatch(r"\d+", k):
                    # Карточка источника выходит на витрину архива после merge, поэтому номера без
                    # карточки CI не красят. Выдан ли номер, проверяется до merge.
                    if k not in materials:
                        no_card.append((path, k))
                elif k.startswith("sources/"):
                    if not os.path.isfile(os.path.join(root, k)):
                        err(path, f"сноска на файл, которого нет в репозитории: {k}")
                    pending.append((path, k))
                else:
                    pending.append((path, k))
            if prose.get(lang):
                sets[lang] = sorted(set(keys))
        if len({tuple(v) for v in sets.values()}) > 1:
            err(path, f"разный набор сносок по языкам: { {l: len(v) for l, v in sets.items()} }")

    def check_people(path, doc, known=peoples):
        """people кампании и процедуры: имя файла из peoples/ в любом регистре."""
        if not isinstance(doc, dict) or "people" not in doc or (partial and not known):
            return
        if kbformat.people_id(doc.get("people")) not in known:
            allowed = ", ".join(kbformat.people_label(x) for x in sorted(known))
            err(path, f"people: неизвестный народ «{doc.get('people')}»; допустимо: {allowed}")

    hint = "python scripts/procedure_names.py"

    def check_given(path, field, value, ident, entity):
        """Название, написанное под номером, должно быть одним из названий этой сущности на любом языке.
        Принимаются и устаревшие, но узнаваемые виды (русское название, словарь по языкам);
        канонический вид ставит procedure_names.py."""
        if not isinstance(entity, dict) or not isinstance(entity.get("name"), dict):
            return
        own = kbformat.all_names(entity["name"])
        for g in kbformat.given_names(value, ident):
            if g not in own:
                err(path, f"{field}: под номером {ident} написано «{g}» - это не название {ident}: {hint}")

    def check_names(path, p, cid, camp, tech):
        """Названия под номерами в campaign / technique / actor / tool процедуры."""
        check_given(path, "campaign", p.get("campaign"), cid, camp)
        if tech:
            check_given(path, "technique", p.get("technique"), str(tech.get("id")), tech)
        for field, known in (("actor", actors), ("tool", tools)):
            for i in kbformat.as_list(p.get(field)):
                check_given(path, field, p.get(field), i, known.get(i))

    def check_refs(path, doc, fields):
        """Названия под номерами в ссылках техник и кампаний (тактики, родитель, связанные кампании)."""
        for field, known in fields:
            for i in kbformat.as_list(doc.get(field)):
                check_given(path, field, doc.get(field), i, known.get(i))

    def check_cit_list(path, lst, field):
        for k in lst or []:
            if not re.fullmatch(r"\d+", str(k)):
                err(path, f"{field}: сноска должна быть номером материала: {k}")
            elif str(k) not in materials:
                no_card.append((path, str(k)))

    # 2-3. ссылки и сноски
    first_year = {}   # народ -> год начала его самой ранней кампании
    for c in campaigns.values():
        if re.match(r"\d{4}", str(c.get("first_seen") or "")):
            pid, year = kbformat.people_id(c.get("people")), int(str(c["first_seen"])[:4])
            first_year[pid] = min(first_year.get(pid, year), year)
    for path, p in data["peoples"].items():
        if not isinstance(p, dict):
            continue
        coverage = p.get("coverage") if isinstance(p.get("coverage"), dict) else {}
        start, earliest = coverage.get("from"), first_year.get(str(p.get("id")))
        if isinstance(start, int) and earliest and start > earliest:
            err(path, f"coverage: from {start} позже первой кампании этого народа ({earliest})")
        for prose in (p.get("description"), coverage.get("note"), p.get("sources")):
            check_prose(path, prose)
        check_cit_list(path, [x.get("citation") for x in p.get("population") or [] if isinstance(x, dict)], "population")
    for path, t in data["techniques"].items():
        if not isinstance(t, dict):
            continue
        for ta in kbformat.as_list(t.get("tactics")):
            if ta not in tactics:
                err(path, f"тактика {ta} не существует")
        parent = kbformat.ref_id(t.get("parent"))
        if parent and parent not in techniques:
            err(path, f"родитель {parent} не существует")
        if "." in str(t.get("id")) and not parent:
            err(path, "у подтехники нет поля parent")
        check_refs(path, t, (("tactics", tactics), ("parent", techniques)))
        check_prose(path, t.get("description"))
    for kind in ("tactics", "actors", "tools"):
        for path, d in data[kind].items():
            if isinstance(d, dict):
                check_prose(path, d.get("description"))
    for path, p in data["procedures"].items():
        if not isinstance(p, dict):
            continue
        cid = campaign_of[path]
        if cid not in campaigns:
            err(path, f"папка кампании {cid} без описания {cid}.yml")
        tid = kbformat.ref_id(p.get("technique"))
        if tid not in techniques:
            err(path, f"техника {tid} не существует")
        for actor_id in kbformat.as_list(p.get("actor")):
            if actor_id not in actors:
                err(path, f"актор {actor_id} не существует")
        for tool_id in kbformat.as_list(p.get("tool")):
            if tool_id not in tools:
                err(path, f"инструмент {tool_id} не существует")
        if f"{cid}.{tid}" != str(p.get("id")):
            err(path, f"id должен быть «{cid}.{tid}» (кампания.техника)")
        if p.get("campaign") is not None and kbformat.ref_id(p.get("campaign")) != cid:
            err(path, f"campaign должен быть {cid} - по папке, где лежит файл")
        check_people(path, p)
        if cid in campaigns and kbformat.people_id(campaigns[cid].get("people")) != kbformat.people_id(p.get("people")):
            err(path, f"народ процедуры не совпадает с народом кампании {cid}")
        check_names(path, p, cid, campaigns.get(cid), techniques.get(tid))
        check_prose(path, p.get("description"))
    for path, c in data["campaigns"].items():
        if not isinstance(c, dict):
            continue
        check_refs(path, c, (("associated_campaigns", campaigns),))
        check_people(path, c)
        for a in kbformat.as_list(c.get("associated_campaigns")):
            if a not in campaigns:
                err(path, f"связанная кампания {a} не существует")
        if parent_of.get(str(c.get("id"))) and kbformat.people_id(campaigns[parent_of[str(c["id"])]].get("people")) != kbformat.people_id(c.get("people")):
            err(path, f"народ эпизода не совпадает с народом родителя {parent_of[str(c['id'])]}")
        check_cit_list(path, c.get("first_seen_citation"), "first_seen_citation")
        check_cit_list(path, c.get("last_seen_citation"), "last_seen_citation")
        check_prose(path, c.get("description"))

    # 4. unpublished/ - то, чего на сайте нет:
    # та же раскладка, проверяется только форма (YAML, схема, имя файла = id, народ, названия под номерами);
    # существование ссылок и сноски не требуются
    unp_root = os.path.join(root, "unpublished")
    unp_counts = {}
    if os.path.isdir(unp_root):
        unp_errors = []
        unp_data, _, _ = load_all(unp_root, unp_errors)
        for e in unp_errors:
            # процедура не на сайте, а её кампания на сайте: папка в unpublished/ без описания - законна
            m = re.match(r"campaigns/(?:.*/)?(C\d{4}): нет файла описания", e)
            if m and str(m.group(1)) in campaigns:
                continue
            errors.append(f"unpublished/{e}")
        unp_peoples = {str(p.get("id")): p for p in unp_data["peoples"].values() if isinstance(p, dict)}
        for kind, files in unp_data.items():
            validator = jsonschema.Draft202012Validator(schemas[kind])
            for path, doc in files.items():
                if isinstance(doc, Exception):
                    err(path, f"YAML не читается: {doc}")
                    continue
                for e in sorted(validator.iter_errors(kbformat.canonical_refs(doc)), key=lambda e: list(e.path)):
                    where = "/".join(str(p) for p in e.path) or "<корень>"
                    err(path, f"схема: {where}: {e.message}")
                stem = os.path.splitext(os.path.basename(path))[0]
                if isinstance(doc, dict) and str(doc.get("id")) != stem:
                    err(path, f"имя файла «{stem}» не совпадает с id «{doc.get('id')}»")
                if isinstance(doc, dict):
                    files[path] = doc = with_names(path, doc)
                if kind in ("campaigns", "procedures"):
                    check_people(path, doc, {**peoples, **unp_peoples})
                if kind == "procedures" and isinstance(doc, dict):
                    cid = stem.split(".")[0]
                    unp_camp = next((c for c in unp_data["campaigns"].values() if isinstance(c, dict) and c.get("id") == cid), None)
                    check_names(path, doc, cid, unp_camp or campaigns.get(cid), techniques.get(kbformat.ref_id(doc.get("technique"))))
        unp_counts = {k: len(v) for k, v in unp_data.items() if v}

    # 5. translations.json: ключ, за которым нет ни сущности, ни контрибьютора (в папке одной кампании не проверить)
    if set(names) - used_names and not partial:
        for key in sorted(set(names) - used_names):
            errors.append(f"{kbformat.NAMES_FILE}: {key}: такой сущности или контрибьютора в базе нет")

    counts = {k: len(v) for k, v in data.items()}
    print("файлов:", counts, "| карточек в архиве:", len(materials))
    if unp_counts:
        print("unpublished/ (не на сайте, проверена только форма):", unp_counts)
    # язык, перевод на который идёт: сколько названий и текстов уже переведено (не ошибка)
    docs = [d for v in data.values() for d in v.values() if isinstance(d, dict)]
    for lang in kbformat.DRAFT_LANGS:
        done = {f: sum(1 for d in docs if isinstance(d.get(f), dict) and d[f].get("ru") and d[f].get(lang))
                for f in ("name", "description")}
        need = {f: sum(1 for d in docs if isinstance(d.get(f), dict) and d[f].get("ru")) for f in ("name", "description")}
        print(f"перевод {lang}: названий {done['name']} из {need['name']}, текстов {done['description']} из {need['description']}")
    if no_card:
        numbers = sorted({k for _, k in no_card}, key=int)
        print(f"\nсносок на номера без карточки в архиве: {len(no_card)}, номеров: {len(numbers)} (не ошибка: карточка выходит после merge)")
        print("  " + ", ".join(numbers))
    if pending:
        print(f"\nИСТОЧНИКИ НА ПРИЁМКЕ: {len(pending)} (PR ждёт номера карточек)")
        for path, k in pending:
            print(f" - {os.path.relpath(path, root)}: (Citation: {k})")
        errors.append(f"источников без номера карточки: {len(pending)}")
    if errors:
        print(f"\nОШИБОК: {len(errors)}")
        for e in errors:
            print(" -", e)
        return 1
    print("ошибок нет")
    return 0


if __name__ == "__main__":
    sys.exit(main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))))
