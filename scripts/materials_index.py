#!/usr/bin/env python3
"""MATERIALS.md - список карточек архива для поиска номера сноски прямо на GitHub.

    python scripts/materials_index.py [registry.json | URL]   # по умолчанию - сайт архива

Собирается CI после merge в main (stamp.yml) из registry.json архива; руками не правится.
"""
import json
import os
import sys
import urllib.request

SRC = sys.argv[1] if len(sys.argv) > 1 else "https://archive.decolonial.ist/registry.json"
if SRC.startswith("http"):
    with urllib.request.urlopen(SRC, timeout=60) as r:
        reg = json.load(r)
else:
    reg = json.load(open(SRC, encoding="utf-8"))
rows = sorted(reg["materials"], key=lambda m: m["id"])
REGISTRY = "[registry.json](https://archive.decolonial.ist/registry.json)"
INTRO = [  # порядок языков документов: en, cs, pl, uk, ru
    f"Built automatically from {REGISTRY} of the archive; do not edit by hand. In the text: `(Citation: <number>)`. "
    "Your source is not here - put a link, a bibliography line or a file from `sources/` into the citation, we assign the number.",
    f"Sestavuje se automaticky z {REGISTRY} archivu; ručně se neupravuje. V textu: `(Citation: <číslo>)`. "
    "Váš zdroj tu není - vložte do citace odkaz, bibliografický údaj slovy nebo soubor ze `sources/`, číslo přidělíme my.",
    f"Powstaje automatycznie z {REGISTRY} archiwum; ręcznie się go nie poprawia. W tekście: `(Citation: <numer>)`. "
    "Nie ma tu twojego źródła - wstaw do przypisu link, opis bibliograficzny słowami albo plik z `sources/`, numer nadamy my.",
    f"Збирається автоматично з {REGISTRY} архіву; руками не правиться. У тексті: `(Citation: <номер>)`. "
    "Немає вашого джерела - поставте у зноску посилання, бібліографію словами або файл із `sources/`, номер видамо ми.",
    f"Собирается автоматически из {REGISTRY} архива; руками не правится. В тексте: `(Citation: <номер>)`. "
    "Нет вашего источника - поставьте в сноску ссылку, библиографию словами или файл из `sources/`, номер выдадим мы.",
]
lines = ["# Archive materials / Materiály archivu / Materiały archiwum / Матеріали архіву / Материалы архива", ""]
for p in INTRO:
    lines += [p, ""]
lines += ["| № | Author / Autor / Автор | Title / Název / Tytuł / Назва / Название | Year / Rok / Рік / Год "
          "| Card / Karta / Картка / Карточка |", "|---|---|---|---|---|"]
for m in rows:
    t = (m.get("title") or "").replace("|", "\\|")
    a = (m.get("author") or "").replace("|", "\\|")
    lines.append(f"| {m['id']} | {a} | {t} | {m.get('year') or ''} | [{m['id']}]({m.get('card', '')}) |")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "MATERIALS.md")
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"MATERIALS.md: {len(rows)} карточек")
