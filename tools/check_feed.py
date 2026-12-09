#!/usr/bin/env python3
"""Contrôle du flux projects-live.json (lecture seule, GET publics uniquement).
1) Chaque lien de document doit répondre HTTP 200 sans mur de connexion (PDF = application/pdf).
   v3 : les liens relatifs (assets/docs/…, plans assets/v3/…) sont vérifiés sur le disque (vrai PDF = en-tête %PDF,
   image non vide) et, si FEED_BASE est défini (ex. http://127.0.0.1:8765/), en HTTP 200 sur ce serveur.
   Aucun texte « alterestate » ne doit apparaître dans les fichiers publiés (hors tools/).
2) Compare le prix d'entrée / maximum aux valeurs publiques AlterEstate en direct (min_sale / max_sale).
Code de sortie 1 si un lien casse ou si un prix diverge : la mise à jour du flux est alors retenue pour validation."""
import json, os, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "projects-live.json"
BASE = os.environ.get("FEED_BASE", "")
ALTER = {"sun-garden": "sun-garden", "moon-garden-2": "moon-garden-2", "ac-residences": "ac-residences-by-marriott-cap-cana"}
UA = "Mozilla/5.0 (compatible; sunset-feed-check; read-only GET)"
def get(url):
    p = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, "-o", "/tmp/_feed_chk", "-w", "%{http_code}|%{content_type}|%{url_effective}", url], capture_output=True, text=True)
    code, ctype, eff = (p.stdout.split("|") + ["", "", ""])[:3]
    return code, ctype, eff, Path("/tmp/_feed_chk").read_bytes() if Path("/tmp/_feed_chk").exists() else b""
feed = json.loads(FEED.read_text("utf-8")); bad = 0; seen = {}
def local(url, pdf):
    fp = ROOT / url
    ok = fp.is_file() and fp.stat().st_size > 1000 and (not pdf or fp.read_bytes()[:5] == b"%PDF-")
    code, ctype = ("200" if ok else "404"), ("application/pdf" if pdf else "image/webp")
    if ok and BASE:
        code, ctype, _, body = get(BASE + url)
        ok = code == "200" and (not pdf or ("pdf" in ctype and body[:5] == b"%PDF-"))
    return ok, code, ctype
for pr in feed["projects"]:
    for pl in pr.get("plans", []):
        for k in ("src", "thumb"):
            if pl[k] not in seen:
                seen[pl[k]] = local(pl[k], False)
            ok, code, ctype = seen[pl[k]]; bad += not ok
            if not ok or k == "src":
                print(("OK " if ok else "KO ") + f"{pr['id']:<14} {code} plan  {pl[k]}")
    for d in pr.get("documents", []):
        url = d["url"].split("#")[0]
        if url not in seen and not re.match(r"https?:", url):
            seen[url] = local(url, url.endswith(".pdf"))
        if url not in seen:
            code, ctype, eff, body = get(url)
            login = "accounts.google.com" in eff or b"ServiceLogin" in body[:200000]
            ok = code == "200" and not login and (not url.endswith(".pdf") or "pdf" in ctype)
            seen[url] = (ok, code, ctype)
        ok, code, ctype = seen[url]
        bad += not ok
        print(("OK " if ok else "KO ") + f"{pr['id']:<14} {code} {ctype[:24]:<24} {d['url']}")
    slug = ALTER.get(pr["id"])
    if slug:
        code, _, _, body = get(f"https://brokers.alterestate.com/disponibilidad/{slug}")
        h = body.decode("utf-8", "replace").replace('\\"', '"')
        m = re.search(r'"project_values":(\{[^}]+\})', h)
        if m:
            v = json.loads(m.group(1)); lo = pr["price_from_usd"]
            hi = max(u["price_usd"][1] for u in pr["units"] if u.get("price_usd"))
            same = round(v["min_sale"]) == lo and round(v["max_sale"]) == hi
            bad += not same
            print(("OK " if same else "ÉCART ") + f"{pr['id']:<14} AlterEstate en direct {v['min_sale']:.0f}–{v['max_sale']:.0f} / flux {lo}–{hi}")
hits = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and p.suffix in (".html", ".js", ".json", ".css", ".xml", ".txt")
        and "tools" not in p.relative_to(ROOT).parts and "alterestate" in p.read_text("utf-8", "ignore").lower()]
bad += len(hits)
print(("KO " if hits else "OK ") + "aucun texte « alterestate » dans les fichiers publiés" + (f" : {hits}" if hits else ""))
print("RÉSULTAT :", "tout est conforme" if not bad else f"{bad} point(s) à valider")
sys.exit(1 if bad else 0)
