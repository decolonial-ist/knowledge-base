#!/usr/bin/env python3
"""Мета-поля created / modified / version: ставит CI после merge в main.

    python scripts/stamp_meta.py <файл.yml> [...]        # обычно - изменённые файлы из git diff

Для каждого файла с изменённым содержимым:
  - `modified` = сегодня (UTC);
  - `version` поднимается на 0.1, если `modified` до этого была не сегодняшней (не чаще раза в день);
  - `created` ставится, если поля нет.
Автор PR эти поля не трогает; если тронул - CI их перезапишет.
Правка только служебных полей (эти три и названия под номерами в ссылках на другие файлы базы), регистр
в поле people («nokhchi» и «Nokhchi» - один народ), перенос строк
внутри прозы и текст на языке, который ещё переводится (kbformat.DRAFT_LANGS), - не изменение содержимого: файл сравнивается с версией из HEAD~1 без них и, если равен, не штампуется. Карточек материалов в базе нет (они в архиве).
Имя сущности - содержимое: в файле оно английское, остальные языки в translations.json. Если среди аргументов есть
translations.json, к файлам добавляются те, чьё имя в нём изменилось; перенос имени из файла в translations.json
без правки - не изменение.
Файл переписывается тем же дампером, что у копии из таблицы, поэтому меняются только эти три строки.
Названия кампании и техники в процедурах ставит соседний procedure_names.py (CI гонит его следом).
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbformat  # noqa: E402

META_KINDS = ("peoples", "tactics", "techniques", "actors", "tools", "campaigns")
# поля, смена которых содержимым не считается
# (associated_groups - поле, которого в файлах акторов больше нет: его удаление содержимым не считается)
SERVICE_FIELDS = ("created", "modified", "version", "campaign", "campaign_name", "technique_name", "actor_name", "tool_name",
                  "associated_groups")


def _prose(v):
    # перенос строк внутри прозы (одна фраза на строку) содержимым не считается: на сайте текст тот же;
    # текст на языке, который ещё переводится, - тоже: на сайт он не выходит
    if isinstance(v, dict):
        if v and set(v) <= set(kbformat.LANGS):
            v = {k: x for k, x in v.items() if k not in kbformat.DRAFT_LANGS}
        return {k: _prose(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_prose(x) for x in v]
    return kbformat.prose_key(v) if isinstance(v, str) else v


def content(doc, names):
    """Содержимое файла для сравнения; names - имена из translations.json той же версии базы."""
    doc = kbformat.expand_names(doc, names)
    out = {k: v for k, v in doc.items() if k not in SERVICE_FIELDS}
    # контрибьютор - своим английским именем (без него - как записан): написание на других языках служебное
    if isinstance(out.get("contributors"), list):
        out["contributors"] = [c.get("en") or c for c in out["contributors"]]
    # в полях-ссылках содержимое - только номера: название под номером служебное, и переход
    # от «T0023» к словарю «T0023: название» (в любом виде названия) содержимым не считается
    for field in ("technique", "actor", "tool", "parent", "tactics", "associated_campaigns"):
        if field in out:
            out[field] = kbformat.as_list(out[field])
    # народ - номером: смена регистра содержимым не считается
    if "people" in out:
        out["people"] = kbformat.people_id(out["people"])
    return _prose(out)


def git_root(path):
    """Корень репозитория, в котором лежит файл; None - это не git."""
    import subprocess
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, cwd=os.path.dirname(path))
        return r.stdout.strip() or None
    except OSError:
        return None


def previous_text(path):
    """Текст файла из HEAD~1 (до merge), None - если его там нет или это не git."""
    import subprocess
    top = git_root(path)
    if not top:
        return None
    r = subprocess.run(["git", "show", f"HEAD~1:{os.path.relpath(path, top)}"], capture_output=True, text=True, cwd=top)
    return r.stdout if r.returncode == 0 else None


def previous(path):
    """Файл из HEAD~1 разобранным, None - если его там нет или он не читается."""
    text = previous_text(path)
    try:
        return kbformat.yaml.safe_load(text) if text is not None else None
    except kbformat.yaml.YAMLError:
        return None


_NAMES = {}


def names_of(path):
    """Имена из translations.json: (до merge, сейчас)."""
    top = git_root(path) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if top not in _NAMES:
        old = previous_text(os.path.join(top, kbformat.NAMES_FILE))
        _NAMES[top] = (kbformat.parse_names(old) if old else {}, kbformat.load_names(top))
    return _NAMES[top]


def renamed_files(names_path):
    """Файлы сущностей, чьё имя в translations.json изменилось (языки, которые ещё переводятся, не в счёт)."""
    import glob
    top = os.path.dirname(os.path.abspath(names_path))
    old, new = names_of(os.path.abspath(names_path))
    seen = lambda names, k: {x: v for x, v in (names.get(k) or {}).items() if x not in kbformat.DRAFT_LANGS}
    ids = {k for k in set(old) | set(new) if seen(old, k) != seen(new, k)}
    return [p for kind in META_KINDS for p in sorted(glob.glob(os.path.join(top, kind, "**", "*.yml"), recursive=True))
            if os.path.splitext(os.path.basename(p))[0] in ids]


def bump(version):
    try:
        major, minor = str(version or "1.0").split(".")
        return f"{major}.{int(minor) + 1}"
    except ValueError:
        return "1.1"


def stamp(path, today):
    parts = os.path.normpath(os.path.abspath(path)).split(os.sep)
    if not any(k in parts for k in META_KINDS):   
        return False
    doc = kbformat.load_yaml(path)
    if not isinstance(doc, dict):
        return False
    prev_doc = previous(os.path.abspath(path))
    old_names, new_names = names_of(os.path.abspath(path))
    if isinstance(prev_doc, dict) and content(prev_doc, old_names) == content(doc, new_names):
        return False
    before = dict(doc)
    if not doc.get("created"):
        doc["created"] = today
    prev = doc.get("modified")
    prev = prev if isinstance(prev, dt.date) else (dt.date.fromisoformat(str(prev)) if prev else None)
    if prev != today:
        doc["version"] = bump(doc.get("version"))
    doc["modified"] = today
    if doc == before:
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(kbformat.dump_yaml(kbformat.order_fields(doc)))
    return True


def main(paths):
    today = dt.datetime.now(dt.timezone.utc).date()
    paths = [os.path.abspath(p) for p in paths]
    for p in [p for p in paths if os.path.basename(p) == kbformat.NAMES_FILE]:
        paths += [x for x in renamed_files(p) if x not in paths]
    changed = [p for p in paths if p.endswith(".yml") and os.path.isfile(p) and stamp(p, today)]
    for p in changed:
        print("stamped", p)
    print(f"файлов проштамповано: {len(changed)}")


if __name__ == "__main__":
    main(sys.argv[1:])
