# -*- coding: utf-8 -*-
"""Ajouts v3 (4 déc. 2026) — exécuté par build_feed.py juste avant l'écriture du flux.
- Ville / pays confirmés pour chaque projet, avec la source.
- Plans (master plan, étages, typologies) extraits des brochures officielles et hébergés dans assets/v3/<id>/.
- 4 nouvelles fiches : Saumeria et Aldea Savia (Tulum), The Court et Primelife (Algarve).
Sources : portail Sunset Advisor (capture du 1er déc. 2026, base_projets_latest.md), pages publiques
sunsetrealestate.ca/property/* et brochures PDF publiques (téléchargées le 4 déc. 2026). Aucune valeur inventée."""
import json as _json
_MAN = _json.loads((ROOT / "tools" / "assets_manifest.json").read_text("utf-8"))
ADV = "Portail Sunset Advisor, capture du 1er déc. 2026"
PUB = "Page publique Sunset (sunsetrealestate.ca), consultée le 4 déc. 2026"

LOC = {
 "sun-garden":    ("Punta Cana", "République dominicaine", "Coral Golf Resort · Cabeza de Toro / Bávaro", ADV + " + " + PUB),
 "azzure":        ("Punta Cana", "République dominicaine", "Coral Golf Resort · Cabeza de Toro / Bávaro", ADV + " + " + PUB),
 "moon-garden-2": ("Punta Cana", "République dominicaine", "Coral Golf Resort · Cabeza de Toro / Bávaro", ADV + " + " + PUB),
 "ac-residences": ("Cap Cana", "République dominicaine", "Face au golf, à quelques pas de la plage Juanillo", ADV + " + " + PUB),
 "bonita-beach":  ("Cap Cana", "République dominicaine", "Golf Las Iguanas · 2,5 min de la plage Juanillo", ADV + " + " + PUB),
}
FLOORS = {  # répartition des unités disponibles par étage (Advisor, 1er déc. 2026)
 "sun-garden": {"1 chambre": "Dispo aux étages 3 (5), 4 (4) et 5 (3)", "2 chambres": "Dispo aux étages 1 (18), 2 (38), 3 (20), 4 (7) et 5 (9)", "3 chambres": "Dispo aux étages 1 (2), 2 (1), 3 (2) et 4 (4)"},
 "moon-garden-2": {"2 chambres": "Dispo aux étages 1 (2), 2 (16), 3 (9), 4 (12) et 5 (8)", "3 chambres": "Dispo aux étages 2 (1), 3 (3), 4 (1) et 5 (1)"},
 "ac-residences": {"2 chambres": "Étages 1 à 6", "3 chambres": "Étages 1 et 4"},
 "bonita-beach": {"1 chambre + pièce de service": "Étages 1 à 8", "2 chambres": "Étages 1 à 8"},
}
EXTRA_OPTIONS = {
 "sun-garden": ["Unité d'entrée : B508, 5e étage, 377 pi² + 54 pi² de terrasse, 159 500 $ US (Advisor, 1er déc. 2026)", "13 plans de typologies (1A à 1C, 2A à 2F dont 2C Plus, 3A à 3C) : onglet Documents & plans"],
 "azzure": ["7 plans de typologies (A à G) : onglet Documents & plans"],
 "moon-garden-2": ["Plans par unité chez le promoteur (B110, B210, A206, A202, A201, B102, A211, B114) : Mathieu vous les envoie"],
 "ac-residences": ["15 plans de typologies (106, 107, 201 à 212 dont duplex, 301, 302) : onglet Documents & plans"],
}

def _plans(pid):
    return [{"title": x["label"], "src": x["src"], "thumb": x["thumb"]} for x in _MAN.get(pid, {}).get("plan", [])]

for p in P:
    c = LOC.get(p["id"])
    if c:
        p["city"], p["country"], p["sector"], p["location_source"] = c
    fl = FLOORS.get(p["id"], {})
    for x in p["units"]:
        if x["label"] in fl and x.get("available"):
            x["note"] = (x["note"] + " · " if x.get("note") else "") + fl[x["label"]]
    p["unit_options"] = p.get("unit_options", []) + EXTRA_OPTIONS.get(p["id"], [])
    p["plans"] = _plans(p["id"])

P += [
 {
  "id": "saumeria", "price_from_usd": 148023,
  "city": "Tulum", "country": "Mexique", "sector": "SM 003, Calle 8 Norte, 77762 Tulum (Quintana Roo)", "location_source": ADV + " + " + PUB,
  "facts": {"developer": "Onix Living", "status": "Sur plan", "delivery": "À confirmer par le promoteur",
            "total_units": "234 unités · 2 privadas (Lavanda et Aloe) · communauté de 22 ha", "available_units": 70,
            "reservation": "Dépôt de 50 000 MXN, inclus dans l'acompte de 30 %", "confotur": None,
            "rental": "Gestion libre, au choix du propriétaire", "furnished": "Cuisine équipée (four, plaque, hotte, chauffe-eau, placards) · mobilier en option (Actual Studio)"},
  "inventory_source": "Liste de prix du promoteur · 19 nov. 2026 (portail Sunset du 1er déc. 2026)",
  "units": [u("1 chambre", 1, (549, 549), (148023, 165807), 4, 6, "Condo"),
            u("2 chambres", 2, (753, 926), (158296, 203102), 49, 144, "Condo tour A, duplex rooftop ou duplex garden"),
            u("3 chambres", 3, (1358, 1358), (322993, 322993), 2, 27, "Maisons Lavanda · jardin de 95 m²"),
            u("Villa 4 chambres", 4, (1914, 1914), (400743, 602190), 15, 57, "Villas Palo Santo (privada Aloe) · piscine privée · terrasse 22,35 m² · jardin 176 à 378 m²")],
  "unit_options": ["Environ 45 % d'espaces verts", "Cénotes naturels protégés dans la communauté", "Services enfouis, communauté privée et sécurisée"],
  "payment_plans": [{"name": "Plan du promoteur", "steps": [[30, "Acompte (dépôt de 50 000 MXN inclus)"], [40, "Pendant la construction"], [30, "À la livraison"]]}],
  "payment_notes": ["Prix affichés en $ US par le portail Sunset (liste du promoteur en pesos mexicains) : Mathieu confirme le montant exact au moment de réserver."],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Saumeria", "detail": "Présentation complète des privadas Lavanda et Aloe", "url": DOCS + "saumeria-brochure.pdf", "size": "14,0 Mo"},
    {"kind": "3d", "title": "Visite virtuelle 360°", "detail": "Visite immersive du promoteur", "url": "https://kuula.co/share/5kqrY/collection/7JCDy?logo=0&info=0&fs=1&vr=1&initload=0&thumbs=1"}],
  "plans": _plans("saumeria"),
  "documents_note": "Les plans détaillés de chaque modèle (condo, duplex, maison Lavanda, villa Palo Santo) sont remis par le promoteur. Mathieu vous les envoie directement, sans engagement.",
  "amenities": ["Piscine olympique et piscines de privada", "Cénotes naturels avec stalactites, pour la baignade", "Gym climatisé", "Clubhouse avec restaurant et sport bar", "Tennis, padel et multi-terrain", "Piste d'athlétisme", "Cinéma extérieur", "Espace coworking", "Zone commerciale", "Barbecue et zone détente", "Aire de jeux, skate park et parc pour chiens"],
  "location": [["Gare du Train Maya", "à proximité"], ["Aéroport international de Tulum", "à proximité"], ["Centre-ville de Tulum et centres commerciaux", "à proximité"], ["Plages de la mer des Caraïbes", "à proximité"]]
 },
 {
  "id": "aldea-savia", "price_from_usd": 144283,
  "city": "Tulum", "country": "Mexique", "sector": "Quinta Avenida, C. 5 Bis Norte, Tumben Kaa", "location_source": ADV + " + " + PUB,
  "facts": {"developer": "Onix Living", "status": "Phase 1 livrée · phase 2 disponible · phase 3 en prévente", "delivery": "Phase 2 : disponible · phase 3 : à confirmer par le promoteur",
            "total_units": "4 phases sur 10 ha · 44 unités à la liste de prix actuelle", "available_units": 42,
            "reservation": "Non publiée (Mathieu confirme)", "confotur": None,
            "rental": "À confirmer avec Mathieu", "furnished": "Mobilier haut de gamme offert en option"},
  "inventory_source": "Liste de prix du promoteur · 18 nov. 2026 (portail Sunset du 1er déc. 2026)",
  "units": [u("1 chambre", 1, (628, 705), (144283, 147924), 15, 15, "Condos des tours H et M"),
            u("2 chambres", 2, (861, 947), (175182, 233870), 14, 15, "Duplex Chaca Roof (rooftop) ou Chaca Garden (jardin)"),
            u("3 chambres", 3, (2675, 2675), (285324, 285324), 13, 14, "Maisons Tamay (phase 3) · 3,5 salles de bain · 2 niveaux · certifiées EDGE")],
  "unit_options": ["Certification EDGE : 22 % d'énergie, 34 % d'eau et 62 % d'énergie grise en moins qu'un projet local de référence", "Prototypes Aralia, Dracena, Chaca et Tamay : plans dans l'onglet Documents & plans"],
  "payment_plans": [],
  "payment_notes": ["Le plan de paiement n'est pas publié par le promoteur : Mathieu vous transmet les modalités à jour, par écrit."],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Aldea Savia", "detail": "20 pages · master plan p. 4 · prototypes et plans p. 6-16 · commodités p. 20", "url": DOCS + "aldea-savia-brochure.pdf", "size": "18,0 Mo"},
    {"kind": "plan", "title": "Master plan (phases 1 à 3)", "detail": "Directement dans la brochure, page 4", "url": DOCS + "aldea-savia-brochure.pdf#page=4"}],
  "plans": _plans("aldea-savia"),
  "amenities": ["Piscine résidentielle avec couloir de nage (30 × 3 m)", "Piscine à débordement panoramique", "Piscine pour enfants", "2 gyms climatisés", "Barbecue et pergola", "Aire de hamacs", "Salle de réunion", "Aire de jeux et parc pour chiens", "Stationnement visiteurs et vélos"],
  "location": [["Quinta Avenida de Tulum", "sur place"], ["Gare du Train Maya", "à proximité"], ["Aéroport international de Tulum", "à proximité"], ["Cénotes et plages de Tulum", "à proximité"]]
 },
 {
  "id": "the-court", "price_from_usd": 339416,
  "city": "Carvoeiro (Lagoa, Algarve)", "country": "Portugal", "sector": "Salicos, Carvoeiro", "location_source": ADV + " + " + PUB,
  "facts": {"developer": "Carvoeiro Branco", "status": "Sur plan (construction lancée en nov. 2024 selon le promoteur)", "delivery": "4e trimestre 2026 annoncé par le promoteur · à confirmer",
            "total_units": "104 appartements · 2 immeubles (58 à la liste de prix actuelle)", "available_units": 18,
            "reservation": "Non publiée (Mathieu confirme)", "confotur": None,
            "rental": "Pool locatif Prime Resorts : 80 % des revenus locatifs (hors TVA), versés chaque trimestre", "furnished": "Entièrement meublé (Georgia Design)"},
  "inventory_source": "Liste de prix du promoteur · 5 oct. 2026 (portail Sunset du 1er déc. 2026 · prix convertis d'euros en $ US par le portail)",
  "units": [u("Studio (T0)", 0, (418, 480), (339416, 465328), 12, 27, "Étages 0 à 2 · orientés nord ou sud"),
            u("1 chambre (T1)", 1, (0, 0), None, 0, 13, "Épuisé"),
            u("2 chambres (T2)", 2, (960, 960), (640511, 875912), 6, 18, "Étages 0 à 2 · majoritairement orientés sud")],
  "unit_options": ["Terrasses sur le toit avec jacuzzi pour les unités des étages supérieurs", "Jardins privatifs pour certaines unités au rez-de-chaussée", "Vues sur les montagnes de Monchique et sur la mer"],
  "payment_plans": [],
  "payment_notes": ["Rendement garanti de 5 % par année pendant les 3 premières années, géré par Prime Resorts (selon le promoteur).", "Jusqu'à 8 semaines d'usage personnel par année, plus des semaines bonis.", "Le plan de paiement n'est pas publié : Mathieu vous transmet les modalités à jour, par écrit."],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle The Court", "detail": "52 pages · plan du site p. 24 · studios T0 p. 28-31 · T1 p. 32-35 · T2 p. 36-39 · rendement p. 48", "url": DOCS + "the-court-brochure.pdf", "size": "20,7 Mo"},
    {"kind": "plan", "title": "Plan du site et des commodités", "detail": "Directement dans la brochure, page 24", "url": DOCS + "the-court-brochure.pdf#page=24"}],
  "plans": _plans("the-court"),
  "amenities": ["Piscines intérieure et extérieure, piscine pour enfants", "Centre de mieux-être : gym Algarve Health Club®, sauna, massothérapie", "4 terrains de padel", "Terrain multisports (basketball, volleyball, pickleball)", "Restaurant et bar", "Conciergerie", "Navette gratuite vers la plage", "Location de vélos à l'année", "Aires de jeux et jeux d'eau pour enfants"],
  "location": [["Plages et falaises de Carvoeiro", "navette gratuite"], ["Gare d'Estômbar", "6,6 km"], ["Aéroport international de Faro", "45 min"]]
 },
 {
  "id": "primelife", "price_from_usd": 640511,
  "city": "Carvoeiro (Lagoa, Algarve)", "country": "Portugal", "sector": "Carvoeiro · 750 m de la plage", "location_source": ADV + " + " + PUB,
  "facts": {"developer": "Carvoeiro Branco", "status": "Sur plan", "delivery": "À confirmer par le promoteur",
            "total_units": "30 appartements · 5 blocs (A à E)", "available_units": 10,
            "reservation": "Non publiée (Mathieu confirme)", "confotur": None,
            "rental": "Gestion locative clé en main (Prime Resorts)", "furnished": "Entièrement meublé (Georgia Design)"},
  "inventory_source": "Liste de prix du promoteur · 5 oct. 2026 (portail Sunset du 1er déc. 2026 · prix convertis d'euros en $ US par le portail)",
  "units": [u("2 chambres (T2)", 2, (1023, 1023), (640511, 722628), 9, 25, "95 m² habitables · rez-de-chaussée ou 1er étage"),
            u("3 chambres (T3)", 3, (1292, 1292), (793796, 793796), 1, 5, "120 m² habitables")],
  "unit_list": {"title": "Les 30 appartements (plans officiels du promoteur)",
                "columns": ["Appartement", "Type", "Habitable", "Extérieur", "Total"],
                "note": "Superficies tirées du cahier de plans 3D/2D du promoteur. La disponibilité de chaque appartement change vite : Mathieu confirme l'unité précise avant toute réservation.",
                "rows": []},
  "unit_options": ["Grandes terrasses et vues sur le paysage de l'Algarve", "Chauffe-eau solaire"],
  "payment_plans": [],
  "payment_notes": ["Le plan de paiement n'est pas publié : Mathieu vous transmet les modalités à jour, par écrit."],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Primelife (anglais)", "detail": "24 pages · plan d'implantation p. 21", "url": DOCS + "primelife-brochure-en.pdf", "size": "16,9 Mo"},
    {"kind": "plan", "title": "Cahier de plans 3D et 2D", "detail": "32 pages · un plan pour chacun des 30 appartements (A1 à E6)", "url": DOCS + "primelife-plans-3d-2d.pdf", "size": "21,3 Mo"}],
  "plans": _plans("primelife"),
  "amenities": ["Piscine", "Jardins paysagers", "Stationnement privé", "Chauffe-eau solaire"],
  "location": [["Restaurants et cafés", "200 m"], ["Transport public", "350 m"], ["Plage de Carvoeiro", "750 m"], ["Aéroport international de Faro", "45 min"]]
 },
]
# Primelife : 30 appartements (cahier de plans 3D/2D, pages 2 à 31)
_PL = [("A1",140,120,20),("A2",111,95,16),("A3",123,95,28),("A4",138,95,43),("A5",111,95,16),("A6",111,95,16),("B1",123,95,28),("B2",140,120,20),("B3",111,95,16),("B4",138,95,43),
       ("C1",123,95,28),("C2",111,95,16),("C3",111,95,16),("C4",140,120,20),("C5",111,95,16),("C6",111,95,16),("C7",138,95,43),("D1",140,120,20),("D2",111,95,16),("D3",111,95,16),
       ("D4",123,95,28),("D5",138,95,43),("D6",111,95,16),("D7",111,95,16),("E1",123,95,28),("E2",111,95,16),("E3",140,120,20),("E4",111,95,16),("E5",111,95,16),("E6",138,95,43)]
for _p in P:
    if _p["id"] == "primelife":
        _p["unit_list"]["rows"] = [[a, "T3" if g == 120 else "T2", f"{g} m²", f"{o} m²", f"{t} m²"] for a, t, g, o in _PL]
for _p in P:
    _p.setdefault("city", None)
