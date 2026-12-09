#!/usr/bin/env python3
"""Génère les pages autonomes (client « bleu ») : /explorer et /projets/<id>.
Sources : projects-live.json (flux v3), data.js (noms, galeries), tools/lt_projects.py (Las Terrenas),
FAQ publique Sunset (consultée le 5 déc. 2026). Aucun chiffre inventé : une valeur non publiée est écrite comme telle."""
import json, os, re, html, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from lt_projects import LT
from points_projects import PTS

feed = json.load(open("projects-live.json", encoding="utf-8"))
meta = json.loads(subprocess.check_output(["node", "-e", 'global.window={};require("./data.js");process.stdout.write(JSON.stringify({P:window.PROJECTS,D:window.DESTINATIONS}))']))
LTM = json.load(open("tools/lt_manifest.json", encoding="utf-8"))
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)
SITE = "https://mathieularochelle.pages.dev"
CAL = "https://calendly.com/mlarochelle-sunsetrealestate"
WA = "https://wa.me/14188091413?text=" + "Bonjour%20Mathieu%2C%20j%27ai%20consult%C3%A9%20vos%20fiches%20en%20ligne."
FAQ_SRC = "FAQ publique de Sunset Real Estate (sunsetrealestate.ca/fr/faq), consultée le 5 décembre 2026"

ROI = {
 "sun-garden": "Non publié par le promoteur",
 "azzure": "Non publié (gestion hôtelière BlueStays)",
 "moon-garden-2": "Environ 75 % du profit net versé aux propriétaires (Garrya) ; rendement en % non publié",
 "ac-residences": "Non publié (programme propriétaires ONVIA)",
 "bonita-beach": "Non publié",
 "saumeria": "Non publié (location libre)",
 "aldea-savia": "Non publié",
 **{x["id"]: x["roi"] for x in PTS},
}
NOTE_LIEU = {
 "sun-garden": "Le Coral Golf Resort est à Cabeza de Toro / Bávaro, à Punta Cana, et non à Cap Cana.",
 "moon-garden-2": "Le Coral Golf Resort est à Cabeza de Toro / Bávaro, à Punta Cana, et non à Cap Cana.",
 "moon-garden-1": "Le Coral Golf Resort est à Cabeza de Toro / Bávaro, à Punta Cana, et non à Cap Cana.",
 "palm-view": "Le Coral Golf Resort est à Cabeza de Toro / Bávaro, à Punta Cana, et non à Cap Cana.",
 "coral-hills-villas": "Le Coral Golf Resort est à Cabeza de Toro / Bávaro, à Punta Cana, et non à Cap Cana.",
 "azzure": "Azzure at Coral Golf est au Coral Golf Resort, à Cabeza de Toro / Bávaro (Punta Cana), et non à Cap Cana. À ne pas confondre avec « Azzure at Cap Cana », un projet antérieur et distinct, déjà livré par le même promoteur (Bluewave Group).",
}
DEST = [
 ("punta-cana", "Punta Cana", "République dominicaine",
  "La région de Punta Cana regroupe les plages de Bávaro et le Coral Golf Resort, à Cabeza de Toro / Bávaro (et non à Cap Cana) : golf redessiné par P.B. Dye, lac de 48 000 m², clubhouse et accès au Pearl Beach Club, à une dizaine de minutes de l'aéroport international (selon les fiches des projets).",
  ["sun-garden", "azzure", "moon-garden-2", "moon-garden-1", "palm-view", "coral-hills-villas"]),
 ("cap-cana", "Cap Cana", "République dominicaine",
  "Cap Cana est une communauté fermée au sud de Punta Cana, avec marina, plage Juanillo et golfs Jack Nicklaus (Punta Espada, Las Iguanas). On y trouve des résidences de marque, des condos sur le golf, des villas de prestige et un centre d'affaires.",
  ["ac-residences", "bonita-beach", "bonita-golf", "cap-cana-villas", "essence", "makai", "olea", "crystal-garden", "wave-garden", "andara", "azul-garden", "level-business-center"]),
 ("las-terrenas", "Las Terrenas", "République dominicaine",
  "Sur la péninsule de Samaná, Las Terrenas est un village côtier tourné vers l'Atlantique : plages intimes, montagnes et nature (cascade El Limón, kitesurf, plongée), selon la présentation publique de Sunset.",
  ["silver-beach", "the-reef"]),
 ("mexique", "Mexique", "Tulum et Cancún",
  "Sur la Riviera Maya : Tulum allie jungle, cénotes et plages ; Cancún offre sa zone hôtelière, la lagune Nichupté et des quartiers en forte croissance. Au Mexique, un acheteur étranger possède en zone côtière par un fideicomiso (fiducie bancaire), selon la FAQ publique de Sunset.",
  ["saumeria", "aldea-savia", "koa-towers", "villalta", "zienna"]),
 ("dubai", "Dubaï", "Émirats arabes unis",
  "Aucun projet de Dubaï n'est présenté sur ce site pour l'instant : aucune fiche n'a encore été vérifiée. Mathieu peut vous indiquer ce qui est offert, sans engagement.",
  []),
]
FEES = {
 "République dominicaine": {"legal": (1, 2), "closing": (3, 5), "transfer": (3, 3), "label": "RD"},
 "Mexique": {"legal": (1, 2), "closing": (3, 5), "transfer": (2, 4), "label": "Mexique"},
}

def fmt_usd(v):
    if v is None: return "sur demande"
    return f"{int(round(v)):,}".replace(",", " ") + " $ US"
def rng(a, b, f=fmt_usd):
    if a is None and b is None: return "non publié"
    if b is None or a == b: return ("dès " if b is None else "") + f(a)
    return f"{f(a)} à {f(b)}"
def sqft_txt(u):
    s = u.get("sqft") or [None, None]
    if s[0] is None: return "non publiée"
    m = u.get("m2") or [round(s[0] * 0.0929), round((s[1] or s[0]) * 0.0929)]
    if s[0] == s[1] or s[1] is None: return f"{s[0]} pi² ({m[0]} m²)"
    return f"{s[0]} à {s[1]} pi² ({m[0]} à {m[1]} m²)"
def fsize(path):
    try: n = os.path.getsize(path)
    except OSError: return ""
    return (f"{n/1048576:.1f} Mo" if n > 1048576 else f"{n//1024} ko").replace(".", ",")

# ---- projets fusionnés
PM = {p["id"]: p for p in meta["P"]}
projects = []
for f in feed["projects"]:
    m = PM.get(f["id"], {})
    p = dict(f); p.update({k: m.get(k) for k in ("name", "type", "stage", "pitch", "cover", "gallery")})
    p["roi"] = ROI.get(p["id"], "Non publié")
    projects.append(p)
for l in LT:
    p = dict(l)
    man = LTM[p["id"]]
    p["gallery"] = [x["src"] for x in man if x["kind"] == "photo"]
    p["cover"] = p["gallery"][0]
    p["plans"] = [{"title": x["label"], "src": x["src"], "thumb": x["thumb"]} for x in man if x["kind"] == "plan"]
    projects.append(p)
DOCS = json.load(open("tools/points_docs.json", encoding="utf-8"))
for p in projects:
    p["docs"] = p.get("docs") or DOCS.get(p["id"], {})
BYID = {p["id"]: p for p in projects}
DEST_OF = {pid: d for d in DEST for pid in d[4]}
ORDER = [pid for d in DEST for pid in d[4]]

def head(title, desc, path, extra=""):
    return f"""<!doctype html>
<html lang="fr-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fff8f1">
<link rel="icon" href="/favicon.png" type="image/png" sizes="48x48">
<link rel="preload" href="/assets/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/pages.css">
<script defer src="/pages.js"></script>
{extra}</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="pg-nav">
  <a class="pg-brand" href="/"><strong>Mathieu <em>Larochelle</em></strong><small>Conseiller immobilier · Sunset Real Estate</small></a>
  <nav aria-label="Navigation des fiches">
    <a href="/explorer#destinations">Destinations</a>
    <a href="/explorer#comparer">Comparer</a>
    <a href="/explorer#calculateur">Calculateur</a>
    <a href="/explorer#faq">FAQ</a>
  </nav>
</header>
<main id="contenu">
"""
FOOT = f"""</main>
<footer class="pg-foot">
  <p>Mathieu Larochelle, conseiller immobilier international chez Sunset Real Estate. Une équipe sur place en République dominicaine avec Marie, des bureaux au Québec, et Mathieu se déplace souvent sur les projets.</p>
  <p><a href="/">Accueil</a> · <a href="/explorer">Explorer les projets</a> · <a href="/confidentialite">Confidentialité</a></p>
</footer>
</body>
</html>
"""
def cta(small=True):
    return f"""<aside class="pg-cta" aria-label="Pour aller plus loin">
  <p><strong>Vous avez tout lu et une question demeure?</strong> Rien ne vous oblige à écrire. Si vous le souhaitez :</p>
  <p class="pg-cta__links"><a href="/formulaire">Questionnaire de 2 minutes</a> <a href="{CAL}" target="_blank" rel="noopener">Réserver un appel</a> <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></p>
</aside>"""

def card(p):
    return f"""<a class="pg-card" href="/projets/{p['id']}">
  <img src="/{E(p['cover'])}" alt="{E(p['name'])}" loading="lazy" decoding="async">
  <span class="pg-card__b"><strong>{E(p['name'])}</strong><small>{E(p.get('sector') or p.get('location'))}</small>
  <span>{('Dès ' + E(fmt_usd(p['price_from_usd']))) if p['price_from_usd'] else 'Prix sur demande'} · {E(p['facts'].get('delivery'))}</span></span></a>"""

# ---------------- pages projet
os.makedirs("projets", exist_ok=True)
written = []
for i, pid in enumerate(ORDER):
    p = BYID[pid]; f = p["facts"]; d = DEST_OF[pid]
    prev_p = BYID[ORDER[i - 1]]; next_p = BYID[ORDER[(i + 1) % len(ORDER)]]
    rows = [("Promoteur", f.get("developer")), ("Emplacement", f"{p.get('sector')} · {p.get('city')}, {p.get('country')}"),
            ("Statut", f.get("status")), ("Livraison", f.get("delivery")), ("Nombre d'unités", f.get("total_units")),
            ("Unités disponibles", f.get("available_units") if f.get("available_units") is not None else "Non publié"),
            ("Réservation", f.get("reservation")), ("CONFOTUR / fiscalité", f.get("confotur") or "Non indiqué par le promoteur"),
            ("Gestion locative", f.get("rental")), ("Rendement publié", p["roi"]), ("Mobilier", f.get("furnished") or "Non indiqué")]
    facts = "".join(f"<tr><th scope='row'>{E(k)}</th><td>{E(v)}</td></tr>" for k, v in rows)
    units = "".join(f"<tr><td>{E(u['label'])}</td><td>{E(sqft_txt(u))}</td><td>{E(rng(*(u.get('price_usd') or [None, None])))}</td><td>{E('non publié' if u.get('available') is None else str(u['available']) + (' / ' + str(u['total']) if u.get('total') else ''))}</td><td>{E(u.get('note',''))}</td></tr>" for u in p["units"])
    ulist = ""
    if p.get("unit_list"):
        ulist = "<h3>Liste des appartements publiée</h3><div class='pg-scroll'><table class='pg-table'><thead><tr>" + "".join(f"<th>{E(k)}</th>" for k in p["unit_list"]["columns"]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in p["unit_list"]["rows"]) + "</tbody></table></div>" if isinstance(p["unit_list"], dict) else ""
    plans_pay = "".join(f"<div class='pg-plan'><h4>{E(pl['name'])}</h4><ol>" + "".join(f"<li><strong>{E(s[0])} %</strong> {E(s[1])}</li>" for s in pl["steps"]) + "</ol></div>" for pl in p["payment_plans"]) or "<p>Le plan de paiement n'est pas publié par le promoteur.</p>"
    notes = "".join(f"<li>{E(n)}</li>" for n in p.get("payment_notes") or [])
    plan_imgs = "".join(f"<figure><a class='pg-planimg' data-kind='plan' href='/{E(x['src'])}' target='_blank' rel='noopener'><img src='/{E(x.get('thumb') or x['src'])}' alt='{E(x['title'])}' loading='lazy' decoding='async'></a><figcaption>{E(x['title'])}</figcaption></figure>" for x in p.get("plans") or [])
    docs = []
    for doc in p.get("documents") or []:
        url = doc["url"]
        if doc["kind"] == "pdf":
            docs.append(f"<li><a class='pg-doc' data-kind='pdf' href='/{E(url)}' target='_blank' rel='noopener'>{E(doc['title'])}</a> <small>PDF · {E(fsize(url) or doc.get('size',''))} · {E(doc.get('detail',''))}</small></li>")
        elif doc["kind"] == "3d":
            docs.append(f"<li><a class='pg-doc' data-kind='3d' href='{E(url)}' target='_blank' rel='noopener'>{E(doc['title'])}</a> <small>outil interactif du promoteur · {E(doc.get('detail',''))}</small></li>")
        elif doc["kind"] == "plan":
            u = url if url.startswith("http") else "/" + url
            docs.append(f"<li><a class='pg-doc' data-kind='plan' href='{E(u)}' target='_blank' rel='noopener'>{E(doc['title'])}</a> <small>{E(doc.get('detail',''))}</small></li>")
    docs_html = ("<ul class='pg-docs'>" + "".join(docs) + "</ul>") if docs else ""
    if p.get("documents_note"): docs_html += f"<p class='pg-note'>{E(p['documents_note'])}</p>"
    if not docs_html: docs_html = "<p class='pg-note'>Aucun document public n'est disponible pour ce projet.</p>"
    gal = "".join(f"<a href='/{E(g)}' target='_blank' rel='noopener'><img src='/{E(g.replace('.webp','-480.webp') if '/v3/' in g else g)}' alt='{E(p['name'])}, photo {k+1}' loading='lazy' decoding='async'></a>" for k, g in enumerate(p.get("gallery") or []))
    amen = "".join(f"<li>{E(a)}</li>" for a in p.get("amenities") or [])
    loc = "".join(f"<li><strong>{E(v)}</strong> {E(k)}</li>" for k, v in p.get("location") or [])
    opts = "".join(f"<li>{E(o)}</li>" for o in p.get("unit_options") or [])
    fee = FEES.get(p["country"])
    if fee:
        tr = "0 % si le projet porte CONFOTUR (à confirmer)" if (f.get("confotur") or "").startswith("Oui") else (f"environ {fee['transfer'][0]} %" if fee['transfer'][0] == fee['transfer'][1] else f"{fee['transfer'][0]} à {fee['transfer'][1]} % selon l'État")
        fees = f"<ul><li>Frais juridiques : généralement 1 à 2 % du prix</li><li>Frais de clôture (notaire, taxes, enregistrement) : 3 à 5 %</li><li>Taxe de transfert ({E(p['country'])}) : {E(tr)}</li></ul><p class='pg-src'>Repères généraux, pas un devis. Source : {E(FAQ_SRC)}.</p>"
    else:
        fees = "<p>Les frais sont confirmés par écrit avant toute réservation.</p>"
    dk = p.get("docs") or {}
    btns = [(dk["master"]["url"], "Master plan", "outil interactif du promoteur" if dk["master"].get("ext") else "image du master plan publiée par le promoteur") if dk.get("master") else None,
            (dk["units"]["url"], f"Plans d'unité ({dk['units']['n']})", f"PDF · {dk['units']['size']}") if dk.get("units") else None,
            (dk["brochure"]["url"], "Brochure PDF", f"PDF · {dk['brochure']['size']}") if dk.get("brochure") else None]
    btns = [b for b in btns if b]
    absent = [n for k, n in (("master", "master plan"), ("units", "plans d'unité"), ("brochure", "brochure")) if not dk.get(k)]
    docbar = ("<div class='pg-docbar' aria-label='Documents du projet'>" + "".join(f"<a class='pg-docbtn' data-kind='{k}' href='{E(u if u.startswith('http') else '/' + u)}' target='_blank' rel='noopener'><strong>{E(l)}</strong><small>{E(d2)}</small></a>" for (u, l, d2), k in zip(btns, [b[1].split(' ')[0].lower() for b in btns])) + "</div>") if btns else ""
    if absent:
        docbar += f"<p class='pg-note'>Non publié par le promoteur pour ce projet : {E(', '.join(absent))}. Mathieu peut vous transmettre le dossier complet sur demande.</p>"
    lieu = f"<p class='pg-alert'>{E(NOTE_LIEU[pid])}</p>" if pid in NOTE_LIEU else ""
    bonita = "<p class='pg-alert'>Prix de départ de 356 000 $ US à confirmer avec Mathieu (liste du promoteur, portail Sunset Advisor).</p>" if pid == "bonita-beach" else ""
    title = f"{p['name']} · {p.get('city')} · fiche complète | Mathieu Larochelle"
    desc = f"{p['name']} ({p.get('sector')}, {p.get('country')}) : prix {('dès ' + fmt_usd(p['price_from_usd'])) if p['price_from_usd'] else 'sur demande'}, unités, plans de paiement, plans, brochure et frais, sources à l'appui."
    body = head(title, desc, f"/projets/{pid}") + f"""
<nav class="pg-crumbs" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <a href="/explorer">Explorer</a> › <a href="/explorer#{d[0]}">{E(d[1])}</a> › <span>{E(p['name'])}</span></nav>
<section class="pg-hero">
  <img src="/{E(p['cover'])}" alt="{E(p['name'])}" fetchpriority="high">
  <div class="pg-hero__t">
    <p class="pg-eyebrow">{E(p.get('type'))} · {E(p.get('stage'))}</p>
    <h1>{E(p['name'])}</h1>
    <p class="pg-loc">{E(p.get('sector'))} · {E(p.get('city'))}, {E(p.get('country'))}</p>
    <p class="pg-price">{('Dès <strong>' + E(fmt_usd(p['price_from_usd'])) + '</strong>') if p['price_from_usd'] else 'Prix <strong>sur demande</strong> (Mathieu confirme)'}</p>
    <p>{E(p.get('pitch'))}</p>
  </div>
</section>
{docbar}
{lieu}{bonita}
<nav class="pg-toc" aria-label="Sur cette page"><a href="#bref">En bref</a><a href="#unites">Prix et unités</a><a href="#paiement">Paiement</a><a href="#plans">Plans</a><a href="#documents">Documents</a><a href="#photos">Photos</a><a href="#commodites">Commodités</a><a href="#frais">Frais</a></nav>
<section id="bref"><h2>En bref</h2><table class="pg-table pg-facts"><tbody>{facts}</tbody></table>
<p class="pg-src">Emplacement : {E(p.get('location_source'))}.</p></section>
<section id="unites"><h2>Prix et unités</h2><div class="pg-scroll"><table class="pg-table"><thead><tr><th>Typologie</th><th>Superficie</th><th>Prix</th><th>Disponibles</th><th>Note</th></tr></thead><tbody>{units}</tbody></table></div>
<p class="pg-src">{E(p.get('inventory_source'))}. Prix en $ US, sujets à changement sans préavis.</p>
{ulist}{('<h3>Options et particularités</h3><ul>' + opts + '</ul>') if opts else ''}</section>
<section id="paiement"><h2>Plans de paiement</h2><div class="pg-plans">{plans_pay}</div>{('<ul class="pg-notes">' + notes + '</ul>') if notes else ''}
<p><a href="/explorer?projet={pid}#calculateur">Calculer l'échéancier de ce projet →</a></p></section>
<section id="plans"><h2>Plans</h2>{('<div class="pg-plangrid">' + plan_imgs + '</div>') if plan_imgs else "<p class='pg-note'>Les plans ne sont pas publiés pour ce projet : la brochure officielle est remise par le promoteur sur demande, et Mathieu peut vous la transmettre sans engagement.</p>"}</section>
<section id="documents"><h2>Documents</h2>{docs_html}<p class="pg-src">Documents officiels du promoteur, hébergés sur ce site, consultables librement, sans inscription.</p></section>
<section id="photos"><h2>Photos</h2><div class="pg-gallery">{gal}</div><p class="pg-src">Rendus et photos du promoteur, à titre indicatif.</p></section>
<section id="commodites"><h2>Commodités et emplacement</h2><div class="pg-two"><ul>{amen}</ul><ul class="pg-dist">{loc or '<li>Distances non publiées</li>'}</ul></div></section>
<section id="frais"><h2>Frais à prévoir en plus du prix</h2>{fees}<p><a href="/explorer#faq">Lire la FAQ sur le processus d'achat →</a></p></section>
<p class="pg-src pg-disc">{E(feed.get('disclaimer',''))} Données à jour au {E(feed.get('updated_label',''))} (Las Terrenas : 5 décembre 2026), à reconfirmer.</p>
<nav class="pg-pn" aria-label="Autres projets"><a href="/projets/{prev_p['id']}">← {E(prev_p['name'])}</a><a href="/explorer#comparer">Comparer tous les projets</a><a href="/projets/{next_p['id']}">{E(next_p['name'])} →</a></nav>
{cta()}
<script type="application/json" id="pg-data">{json.dumps({"id": pid}, ensure_ascii=False)}</script>
""" + FOOT
    open(f"projets/{pid}.html", "w", encoding="utf-8").write(body); written.append(f"projets/{pid}.html")

# ---------------- explorer
dest_html = ""
chips = ""
for slug, name, country, intro, ids in DEST:
    chips += f"<a class='pg-chip' href='#{slug}' data-dest='{slug}'>{E(name)}<small>{len(ids) or 'aucun'} projet{'s' if len(ids) > 1 else ''}</small></a>"
    cards = "".join(card(BYID[i]) for i in ids)
    dest_html += f"<section class='pg-dest' id='{slug}' data-dest='{slug}'><h3>{E(name)} <small>{E(country)}</small></h3><p>{E(intro)}</p>{('<div class=pg-cards>' + cards + '</div>') if cards else ''}</section>"
comp_rows = ""
calc_data = {}
for pid in ORDER:
    p = BYID[pid]; f = p["facts"]; d = DEST_OF[pid]
    plans = " ; ".join(pl["name"].replace("Plan du promoteur", "") + " " + "/".join(str(s[0]) for s in pl["steps"]) for pl in p["payment_plans"]) or "Non publié"
    fee = FEES.get(p["country"])
    feetxt = ("1-2 % + 3-5 % + transfert " + ("0 % (CONFOTUR)" if (f.get("confotur") or "").startswith("Oui") else f"{fee['transfer'][0]}-{fee['transfer'][1]} %".replace("3-3", "~3"))) if fee else "Non publié"
    comp_rows += f"<tr data-dest='{d[0]}' data-price='{p['price_from_usd'] or ''}'><th scope='row'><a href='/projets/{pid}'>{E(p['name'])}</a></th><td>{E(d[1])}</td><td data-v='{p['price_from_usd'] or ''}'>{E(fmt_usd(p['price_from_usd']))}</td><td>{E(p['roi'])}</td><td>{E(feetxt)}</td><td>{E(plans.strip())}</td><td>{E(f.get('delivery'))}</td><td>{E(f.get('available_units') if f.get('available_units') is not None else 'Non publié')}</td></tr>"
    calc_data[pid] = {"name": p["name"], "price": p["price_from_usd"], "country": p["country"], "confotur": (f.get("confotur") or "").startswith("Oui"),
                      "plans": [{"name": pl["name"], "steps": pl["steps"]} for pl in p["payment_plans"]]}
FAQ = [
 ("Un Canadien peut-il acheter à l'étranger?", "Oui. En République dominicaine, il n'y a aucune restriction à la propriété pour un étranger. Au Mexique, un étranger peut acheter ; près du littoral et des frontières, la propriété passe par un fideicomiso, une fiducie bancaire : la banque détient le titre en votre nom et vous gardez le plein contrôle (vendre, louer, léguer). Un avocat local indépendant confirme le tout."),
 ("Comment se déroule un achat sur plan?", "En général : réservation d'une unité, signature du contrat avec un premier versement, versements pendant la construction, puis solde à la livraison. La FAQ de Sunset donne comme repère, en République dominicaine, 20 % à la signature, 40 % pendant la construction et 40 % à la livraison ; au Mexique, 30 % / 40 % / 30 %. Chaque projet a son propre plan : voir la fiche."),
 ("Combien coûte la réservation?", "Repère de la FAQ Sunset : environ 5 000 $ en République dominicaine et 2 500 $ au Mexique. Le montant réel varie selon le projet ; il est indiqué dans la fiche quand le promoteur le publie."),
 ("Quels frais prévoir en plus du prix?", "Frais juridiques : généralement 1 à 2 % du prix. Frais de clôture (notaire, taxes, enregistrement) : 3 à 5 %. Taxe de transfert : environ 3 % de la valeur estimative en République dominicaine ; au Mexique, variable selon l'État, généralement 2 à 4 %. Les projets CONFOTUR en République dominicaine sont exemptés de taxe de transfert et d'impôt foncier pendant 15 ans."),
 ("Peut-on financer l'achat?", "En République dominicaine, la banque Scotia (partenaire de Sunset) permet aux acheteurs étrangers un financement allant jusqu'à 40 % du prix à la fin de la construction, et un refinancement jusqu'à 70 % de la valeur après la livraison. Au Mexique, le promoteur offre des versements sans intérêt pendant la construction ; un financement bancaire local est possible à la livraison, à des taux élevés. Beaucoup d'acheteurs refinancent un bien au Canada ou paient comptant."),
 ("Combien de temps prend un achat?", "Pour une vente classique, 30 à 60 jours selon la FAQ Sunset. Pour un projet sur plan, l'échéancier suit la construction : la date de livraison est indiquée dans chaque fiche, ou « à confirmer » si le promoteur ne l'a pas publiée."),
 ("Peut-on louer son unité?", "Oui, selon le projet : certains imposent un exploitant hôtelier, d'autres laissent la location libre. Les rendements affichés par les promoteurs sont des projections, jamais des garanties ; le comparateur indique « non publié » quand aucun chiffre n'est publié."),
 ("Est-ce du temps partagé?", "Non. Sunset précise ne faire aucune vente en temps partagé : vous êtes propriétaire de votre unité."),
]
faq_html = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ)
title = "Explorer et comparer les projets à votre rythme | Mathieu Larochelle"
desc = "Choisissez une destination, comparez prix, rendement publié, frais et échéancier, ouvrez les fiches complètes, calculez vos versements et lisez la FAQ, sans inscription."
ex = head(title, desc, "/explorer") + f"""
<nav class="pg-crumbs" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <span>Explorer</span></nav>
<section class="pg-intro">
  <p class="pg-eyebrow">Exploration autonome</p>
  <h1>Tout voir, tout comparer, <em>à votre rythme.</em></h1>
  <p>Pas d'inscription, pas d'appel obligatoire. Choisissez une destination, comparez les projets, ouvrez les fiches complètes (unités, plans, brochures), estimez vos versements et lisez les réponses aux questions fréquentes. Chaque chiffre affiché est sourcé ; quand une donnée n'est pas publiée, c'est écrit.</p>
  <ol class="pg-steps"><li><a href="#destinations">Choisir une destination</a></li><li><a href="#comparer">Comparer les projets</a></li><li><a href="#calculateur">Calculer les versements</a></li><li><a href="#faq">Comprendre le processus</a></li></ol>
</section>
<section id="destinations"><h2>1. Choisir une destination</h2><div class="pg-chips">{chips}<a class="pg-chip" href="#destinations" data-dest="">Toutes</a></div>{dest_html}</section>
<section id="comparer"><h2>2. Comparer les projets</h2>
<p class="pg-tools"><label>Destination <select id="cmpDest"><option value="">Toutes</option>{''.join(f"<option value='{s}'>{E(n)}</option>" for s, n, _, _, ids in DEST if ids)}</select></label> <label>Trier <select id="cmpSort"><option value="">Par destination</option><option value="asc">Prix croissant</option><option value="desc">Prix décroissant</option></select></label></p>
<div class="pg-scroll"><table class="pg-table pg-cmp" id="cmpTable"><thead><tr><th>Projet</th><th>Destination</th><th>Prix dès</th><th>Rendement publié</th><th>Frais (repères)</th><th>Plans de paiement (%)</th><th>Livraison</th><th>Unités dispo.</th></tr></thead><tbody>{comp_rows}</tbody></table></div>
<p class="pg-src">Prix et disponibilités : flux du site du {E(feed.get('updated_label',''))} (portail Sunset Advisor, brochures et pages publiques) ; Las Terrenas : portail Sunset Advisor (1er déc. 2026) et pages publiques (5 déc. 2026). Frais : {E(FAQ_SRC)}. Les rendements sont des projections des promoteurs, jamais des garanties.</p></section>
<section id="calculateur"><h2>3. Calculer les versements</h2>
<form class="pg-calc" id="calc" onsubmit="return false">
  <label>Projet <select id="cProj">{''.join(f"<option value='{pid}'>{E(BYID[pid]['name'])}</option>" for pid in ORDER)}</select></label>
  <label>Prix de l'unité ($ US) <input id="cPrice" type="number" min="10000" step="500" inputmode="numeric"></label>
  <label>Plan de paiement <select id="cPlan"></select></label>
</form>
<div id="cOut" class="pg-calc__out" aria-live="polite"></div>
<p class="pg-src">Estimation indicative, pas une offre ni un devis. Les frais sont des fourchettes générales de la FAQ publique de Sunset ; le plan et le prix exacts sont confirmés par écrit avant toute réservation.</p>
<script type="application/json" id="calcData">{json.dumps(calc_data, ensure_ascii=False)}</script></section>
<section id="faq"><h2>4. Comprendre le processus d'achat</h2><div class="pg-faq">{faq_html}</div><p class="pg-src">Source : {E(FAQ_SRC)}. Repères généraux : un avocat local et un fiscaliste canadien confirment votre situation.</p></section>
{cta()}
""" + FOOT
open("explorer.html", "w", encoding="utf-8").write(ex); written.append("explorer.html")

# sitemap
urls = ["/", "/explorer"] + [f"/projets/{p}" for p in ORDER] + ["/confidentialite"]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>2026-12-07</lastmod></url>\n" for u in urls) + "</urlset>\n"
open("sitemap.xml", "w", encoding="utf-8").write(sm)
print("\n".join(written)); print(len(written), "pages")
