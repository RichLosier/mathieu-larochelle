#!/usr/bin/env python3
"""Points de Mathieu (7 déc. 2026) : boutons « Master plan », « Plans d'unité », « Brochure » de chaque fiche.
- Plans d'unité : un PDF assemblé à partir des plans d'unités publiés (pages des brochures officielles ou pages publiques),
  hébergé dans assets/docs/<id>-plans-unites.pdf.
- Master plan : image du master plan hébergée (assets/v3/<id>/plan-NN.webp).
- Brochure : PDF officiel hébergé (assets/docs/<id>-brochure.pdf ou catalogue).
Aucun bouton n'est créé quand le document n'est pas public. Écrit tools/points_docs.json."""
import json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PM = json.load(open("tools/points_manifest.json", encoding="utf-8"))
AM = json.load(open("tools/assets_manifest.json", encoding="utf-8"))
LM = json.load(open("tools/lt_manifest.json", encoding="utf-8"))
# Projets existants : index (1 = plan-01) du master plan et des plans d'unité, lus dans les brochures (titres d'assets_manifest).
OLD = {"sun-garden": ([1], list(range(7, 20))), "azzure": ([], list(range(1, 8))), "moon-garden-2": ([1, 2], []),
       "ac-residences": ([1], list(range(2, 16))), "bonita-beach": ([], []), "saumeria": ([1], []), "aldea-savia": ([1], list(range(2, 8))),
       "silver-beach": ([], [1, 2]), "the-reef": ([], [1, 2])}
BROCH = {"sun-garden": "sun-garden-brochure.pdf", "azzure": "azzure-brochure.pdf", "moon-garden-2": "moon-garden-2-brochure.pdf",
         "ac-residences": "ac-residences-catalogue-en.pdf", "saumeria": "saumeria-brochure.pdf", "aldea-savia": "aldea-savia-brochure.pdf",
         "silver-beach": "silver-beach-brochure.pdf"}
def size(path):
    n = os.path.getsize(path); return (f"{n/1048576:.1f} Mo" if n >= 1048576 else f"{n//1024} ko").replace(".", ",")
def build_pdf(pid, imgs):
    out = f"assets/docs/{pid}-plans-unites.pdf"
    pages = []
    for x in imgs:
        im = Image.open(x["src"]).convert("RGB")
        if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        pages.append(im)
    pages[0].save(out, "PDF", save_all=True, append_images=pages[1:], resolution=150, quality=80)
    return out
docs = {}
def entry(pid, plans):
    masters = [x for x in plans if x.get("kind") == "master"]; units = [x for x in plans if x.get("kind") == "unit"]
    d = {}
    if masters: d["master"] = {"url": masters[0]["src"], "title": masters[0]["label"], "n": len(masters)}
    if units:
        u = build_pdf(pid, units); d["units"] = {"url": u, "n": len(units), "size": size(u)}
    b = f"assets/docs/{BROCH.get(pid, pid + '-brochure.pdf')}"
    if os.path.exists(b): d["brochure"] = {"url": b, "size": size(b)}
    docs[pid] = d
for pid, v in PM.items():
    entry(pid, v.get("plan", []))
for pid, (mi, ui) in OLD.items():
    src = LM[pid] if pid in LM else AM.get(pid, {}).get("plan", [])
    src = [x for x in src if x["kind"] == "plan"] if pid in LM else src
    plans = []
    for k, x in enumerate(src, 1):
        x = dict(x); x["kind"] = "master" if k in mi else "unit" if k in ui else "other"; plans.append(x)
    entry(pid, plans)
# Master plan publié seulement dans l'outil interactif du promoteur (page publique, sans inscription)
EXT_MASTER = {"villalta": "https://onixliving.mx/disponibilidad-villalta/", "zienna": "https://onixliving.mx/disponibilidad-zienna/"}
for pid, u in EXT_MASTER.items():
    docs[pid]["master"] = {"url": u, "title": "Master plan interactif du promoteur (Onix Living)", "n": 1, "ext": True}
json.dump(docs, open("tools/points_docs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in docs.items(): print(k, {a: (b.get("n"), b.get("size")) for a, b in v.items()})
