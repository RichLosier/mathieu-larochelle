# -*- coding: utf-8 -*-
"""Points de Mathieu (7 déc. 2026) — exécuté par build_feed.py après feed_v3_additions.py.
- Retire le Portugal (The Court, Primelife) : « on n'en vend pas ».
- Ajoute les 16 projets de tools/points_projects.py (Coral Golf Resort, Cap Cana, Mexique) avec plans hébergés.
- Ajoute à chaque fiche les liens directs « Master plan », « Plans d'unité », « Brochure » (tools/points_docs.json)."""
import sys as _sys
_sys.path.insert(0, str(ROOT / "tools"))
from points_projects import PTS as _PTS
_PMAN = _json.loads((ROOT / "tools" / "points_manifest.json").read_text("utf-8"))
_DOCS = _json.loads((ROOT / "tools" / "points_docs.json").read_text("utf-8"))
P[:] = [p for p in P if p["id"] not in ("the-court", "primelife")]
_META = ("dest", "name", "type", "stage", "loc", "pitch")
for _x in _PTS:
    _f = {k: v for k, v in _x.items() if k not in _META}
    for _u in _f["units"]:
        _s = _u.get("sqft") or [None, None]
        _u["m2"] = [round(_s[0] / 10.7639) if _s[0] else None, round(_s[1] / 10.7639) if _s[1] else None]
    _f["plans"] = [{"title": y["label"], "src": y["src"], "thumb": y["thumb"]} for y in _PMAN.get(_x["id"], {}).get("plan", [])]
    _d = _DOCS.get(_x["id"], {})
    if "brochure" in _d:
        _f["documents"] = [{"kind": "pdf", "title": f"Brochure officielle {_x['name']}", "detail": "Document public du promoteur, copie hébergée sur ce site", "url": _d["brochure"]["url"], "size": _d["brochure"]["size"]}] + _f["documents"]
    P.append(_f)
for p in P:
    p["docs"] = _DOCS.get(p["id"], {})
