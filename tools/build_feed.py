#!/usr/bin/env python3
"""Source unique des fiches projets « client bleu ».
Écrit projects-live.json (flux chargé par le site) + le repli statique dans data.js (bloc FEED:BEGIN/END).
Toutes les valeurs viennent du portail Sunset Advisor (capture 1er déc. 2026), des brochures officielles
et des pages publiques vérifiées les 3 et 4 déc. 2026 (v3 : PDF, plans et photos hébergés sur le site). Aucune valeur inventée : un champ inconnu = null."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRE = "https://www.sunsetrealestate.ca"
DOCS = "assets/docs/"  # PDF hébergés sur le site (même domaine), copiés des sources publiques le 4 déc. 2026

def u(label, ch, sqft, price, avail, total, note=None):
    lo, hi = sqft
    return {"label": label, "bedrooms": ch, "sqft": [lo, hi], "m2": [round(lo/10.7639), round(hi/10.7639)],
            "price_usd": price, "available": avail, "total": total, "note": note}

P = [
 {
  "id": "sun-garden", "price_from_usd": 159500,
  "facts": {"developer": "Gesproin Group", "status": "Début de construction imminent", "delivery": "À confirmer par le promoteur",
            "total_units": "203 condos · 5 immeubles (A à E)", "available_units": 113, "reservation": "Non publiée (Mathieu confirme)",
            "confotur": "Non indiqué par le promoteur", "rental": "Gestion locative privée et personnalisée offerte", "furnished": "Forfaits d'ameublement haut de gamme offerts"},
  "inventory_source": "Disponibilités du promoteur en direct · 1er déc. 2026",
  "units": [u("1 chambre", 1, (377, 538), (159500, 172725), 12, 35, "Types 1A à 1C"),
            u("2 chambres", 2, (764, 947), (275500, 449820), 92, 152, "Types 2A à 2F, dont 2C Plus"),
            u("3 chambres", 3, (1001, 1087), (362250, 523950), 9, 16, "Types 3A à 3C")],
  "unit_options": ["Unités swim-up avec accès direct à la piscine", "Penthouses avec terrasse panoramique", "Unités de coin lumineuses", "Condos avec picuzzi privé"],
  "payment_plans": [{"name": "Plan du promoteur", "steps": [[20, "Signature du contrat"], [30, "Pendant la construction"], [50, "À la livraison"]]}],
  "payment_notes": [],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Sun Garden", "detail": "51 pages · master plan p. 4 et 29 · plans des étages p. 30-34 · plans de chaque typologie p. 36-48", "url": DOCS + "sun-garden-brochure.pdf", "size": "5,8 Mo"},
    {"kind": "plan", "title": "Master plan & plans d'unités", "detail": "Directement dans la brochure, page 29", "url": DOCS + "sun-garden-brochure.pdf#page=29"},
    {"kind": "3d", "title": "Visite virtuelle 3D", "detail": "Maquette interactive du projet", "url": "https://devppgstudios.com/DEV/coral/coral-sun-demo-endpoint/"}],
  "amenities": ["Golf 18 trous redessiné par P.B. Dye", "Lac de 48 000 m² pour activités nautiques", "Grande piscine centrale de style resort", "Piscine et bar sur le toit", "Spa de luxe sur le toit", "Gym et espace bien-être", "Espace coworking", "Piscine pour enfants", "Restaurant et pool bar", "Plage autour du lagon", "Clubhouse et Lake Club", "Accès au Pearl Beach Club", "Tennis, padel et pickleball", "Sentiers piétons et pistes cyclables", "Zone commerciale avec restaurants", "Recharge pour véhicules électriques", "Sécurité 24/7", "Réception de style hôtelier"],
  "location": [["Pearl Beach Club", "3 min"], ["Bávaro Adventure Park", "4 min"], ["Downtown Mall, Coco Bongo, Imagine", "5 min"], ["Aéroport international de Punta Cana", "10 min"]]
 },
 {
  "id": "azzure", "price_from_usd": 169250,
  "facts": {"developer": "Bluewave Group", "status": "Prévente · sur plan", "delivery": "Septembre 2028",
            "total_units": "115 appartements", "available_units": 83, "reservation": "Incluse dans le versement de 20 % à la signature",
            "confotur": "Loi 16-95 CONFOTUR expliquée dans la brochure (p. 6) · admissibilité à confirmer", "rental": "Gestion hôtelière BlueStays (Bluewave Group)", "furnished": "Meublé, électroménagers et climatisation des chambres inclus"},
  "inventory_source": "Liste de prix du promoteur · 30 sept. 2026 (portail Sunset du 1er déc. 2026)",
  "units": [u("1 chambre", 1, (560, 743), (169250, 194000), 19, 19, "Type B"),
            u("2 chambres", 2, (743, 1496), (216750, 367750), 55, 55, "Types C, D, E (avec family) et F"),
            u("3 chambres", 3, (1313, 1690), (390250, 454750), 9, 9, "Type G")],
  "unit_options": ["Casier privé en option : 3,55 m² dès 8 500 $ US, jusqu'à 4,94 m² pour 12 250 $ US", "Face à la fin des trous 1 et 10 du golf"],
  "payment_plans": [
    {"name": "Plan 1", "steps": [[20, "À la signature"], [40, "Versements flexibles pendant la construction"], [40, "À la livraison"]]},
    {"name": "Plan 2 · rabais de 5 %", "steps": [[60, "À la signature"], [20, "Pendant la construction"], [20, "À la livraison"]]},
    {"name": "Plan 3 · rabais de 7 %", "steps": [[90, "À la signature"], [10, "À la livraison"]]}],
  "payment_notes": ["Rabais selon les modalités de paiement (brochure p. 46-48)."],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Azzure at Coral Golf", "detail": "49 pages · CONFOTUR p. 6 · Coral Golf Resort p. 17-23 · plans des 7 types d'unités p. 31-38 · plans de paiement p. 46-48", "url": DOCS + "azzure-brochure.pdf", "size": "15,8 Mo"},
    {"kind": "plan", "title": "Plans des unités (types A à G)", "detail": "Directement dans la brochure, page 31", "url": DOCS + "azzure-brochure.pdf#page=31"},
    {"kind": "3d", "title": "Outil de visite virtuelle 3D", "detail": "Choisir son unité dans la maquette", "url": "https://azzure.hauzd.app/"}],
  "amenities": ["Piscine à débordement et piscine pour enfants", "Lounge et solarium", "Espace bien-être et gym", "Golf 18 trous redessiné par P.B. Dye", "Lac de 48 000 m² et plage autour du lagon", "Clubhouse et Lake Club", "Accès au Pearl Beach Club", "Tennis et pickleball", "Sentiers piétons et pistes cyclables", "Zone commerciale avec restaurants", "Recharge pour véhicules électriques", "Sécurité 24/7"],
  "location": [["Pearl Beach Club", "3 min"], ["Bávaro Adventure Park", "4 min"], ["Downtown Mall", "5 min"], ["Aéroport international de Punta Cana", "10 min"]]
 },
 {
  "id": "moon-garden-2", "price_from_usd": 283500,
  "facts": {"developer": "Gesproin Group", "status": "En construction depuis juin 2025", "delivery": "Septembre 2028",
            "total_units": "108 condos · 5 étages", "available_units": 53, "reservation": "Promesse de 20 % au plus tard 30 jours après la réservation",
            "confotur": "Non indiqué par le promoteur", "rental": "Gestion hôtelière 5★ Garrya (Banyan Group) · environ 75 % du profit net aux propriétaires", "furnished": "Meubles et électroménagers inclus"},
  "inventory_source": "Disponibilités du promoteur en direct · 1er déc. 2026",
  "units": [u("1 chambre", 1, (0, 0), None, 0, 9, "Épuisé"),
            u("2 chambres", 2, (714, 791), (283500, 430500), 47, 90, "Configuration lock-off possible"),
            u("3 chambres", 3, (1073, 1124), (429450, 504000), 6, 9, "Configuration lock-off possible")],
  "unit_options": ["Piscine privée (picuzzi) pour chaque unité aux étages", "Résidences swim-out au rez-de-chaussée", "Vue sur le lagon ou sur le golf", "Usage personnel annuel et échanges de séjours (Sanctuary Club)"],
  "payment_plans": [{"name": "Plan du promoteur", "steps": [[20, "Promesse d'achat (≤ 30 jours après la réservation)"], [40, "Pendant la construction"], [40, "À la livraison"]]}],
  "payment_notes": [],
  "documents": [
    {"kind": "pdf", "title": "Brochure officielle Moon Garden 2", "detail": "32 pages · master plan Coral Golf p. 8-9 · master plan Moon Garden p. 15 · commodités p. 16 · spa p. 24", "url": DOCS + "moon-garden-2-brochure.pdf", "size": "6,1 Mo"},
    {"kind": "plan", "title": "Master plan Moon Garden (phases 1 et 2)", "detail": "Directement dans la brochure, page 15", "url": DOCS + "moon-garden-2-brochure.pdf#page=15"},
    {"kind": "3d", "title": "Visite virtuelle 3D Coral Golf Resort", "detail": "Maquette interactive du domaine", "url": "https://clientes.ppgstudios.com/coral_golf/_app/"}],
  "amenities": ["Spa 5★ de plus de 5 000 pi² avec circuit d'eau intérieur et extérieur", "Plage de lagon, terrasses et picuzzi privé", "Conciergerie et réception hôtelière 5★", "Sécurité 24 h", "Accès privilégié au Pearl Beach Club", "Kayak, restaurants, piscines et sport bar", "Clinique sportive, centre de conditionnement et jardins", "Accès au golf, ascenseurs et stationnement", "Accès à toutes les commodités de la phase 1", "Tarifs préférentiels et réservations prioritaires au golf"],
  "location": [["Plage", "5 min"], ["Pearl Beach Club et Bávaro Adventure Park", "quelques minutes"], ["Aéroport international de Punta Cana", "moins de 12 min"]]
 },
 {
  "id": "ac-residences", "price_from_usd": 776042,
  "facts": {"developer": "Gesproin Group · architecture Morph", "status": "Sur plan", "delivery": "À confirmer par le promoteur",
            "total_units": "60 résidences seulement", "available_units": 52, "reservation": "Non publiée (Mathieu confirme)",
            "confotur": "Non indiqué par le promoteur", "rental": "Programme propriétaires ONVIA · statut Marriott Bonvoy Gold Elite", "furnished": "Entièrement meublé"},
  "inventory_source": "Disponibilités du promoteur en direct · 1er déc. 2026",
  "units": [u("1 chambre", 1, (0, 0), None, 0, 3, "Épuisé"),
            u("2 chambres", 2, (1184, 1701), (776042, 1893510), 50, 55, "Avec terrasses, jardins privés ou duplex"),
            u("3 chambres", 3, (1539, 1647), (1381305, 1403530), 2, 2, None)],
  "unit_options": ["Grandes terrasses, jardins privés et options duplex", "Vues sur la mer et le golf"],
  "payment_plans": [{"name": "Plan du promoteur", "steps": [[20, "Signature"], [40, "Pendant la construction"], [40, "À la livraison"]]}],
  "payment_notes": [],
  "documents": [
    {"kind": "pdf", "title": "Catalogue officiel AC Residences (anglais)", "detail": "60 pages · master plan p. 10 · plans de chaque typologie p. 43-57 · programme ONVIA p. 58-59", "url": DOCS + "ac-residences-catalogue-en.pdf", "size": "3,3 Mo"},
    {"kind": "plan", "title": "Master plan & typologies", "detail": "Directement dans le catalogue, page 10", "url": DOCS + "ac-residences-catalogue-en.pdf#page=10"},
    {"kind": "pdf", "title": "Catálogo oficial (espagnol)", "detail": "Version espagnole du catalogue", "url": DOCS + "ac-residences-catalogo-es.pdf", "size": "3,2 Mo"}],
  "amenities": ["Piscine avec solarium", "Restaurant et bar", "Owner's Lounge et VIP Lounge", "Rooftop", "Gym", "Espace coworking", "Media Room", "Kids Club", "Salle d'événements", "Sécurité 24/7", "Services hôteliers 5★ à domicile (ONVIA)"],
  "location": [["Plage Juanillo", "à quelques pas"], ["Golf de Cap Cana", "en face"], ["Marina et aéroport international", "quelques minutes"]]
 },
 {
  "id": "bonita-beach", "price_from_usd": 356000,
  "facts": {"developer": "Bonita Residences", "status": "En construction depuis le 15 oct. 2026", "delivery": "Déc. 2028 (Sunrise et villas) · juil. 2029 (Sunset) · déc. 2029 (Beach)",
            "total_units": "584 appartements + 19 villas · 3 phases", "available_units": 123, "reservation": "5 000 $ US (15 000 $ US au-delà de 1 M$), 30 jours pour signer",
            "confotur": "Oui : 0 % taxe de transfert et 0 % impôt foncier pendant 15 ans", "rental": "À confirmer avec Mathieu", "furnished": "À confirmer avec Mathieu"},
  "inventory_source": "Liste de prix du promoteur · 1er oct. 2026 (portail Sunset du 1er déc. 2026)",
  "units": [u("1 chambre + pièce de service", 1, (721, 721), (356000, 499000), 46, 193, "Vue golf"),
            u("2 chambres", 2, (980, 1625), (489000, 975000), 76, 371, "Vues plage, golf ou mer; unités de coin convertibles en 3 ch."),
            u("Villa 4 chambres", 4, (3002, 3002), (1970000, 1970000), 1, 17, "Villa avec jardin, vue golf"),
            u("Villa 5 chambres", 5, (0, 0), None, 0, 3, "Épuisé")],
  "unit_options": ["Vues golf et mer à partir du 5e étage", "Seul projet du secteur autorisé à 8 étages + rooftop"],
  "payment_plans": [
    {"name": "Plan 30/40/30", "steps": [[30, "Signature (réservation déduite)"], [40, "Versements sans intérêt pendant la construction"], [30, "Remise des clés"]]},
    {"name": "Plan 50/30/20 · rabais de 3 %", "steps": [[50, "Signature"], [30, "Pendant la construction"], [20, "Livraison"]]},
    {"name": "Plan 80/20 · rabais de 5 %", "steps": [[80, "Signature"], [20, "Livraison"]]}],
  "payment_notes": ["Signature possible à distance (signature électronique, messager ou procuration).", "Le dernier versement peut être financé par une banque dominicaine une fois le titre émis.", "Projet financé à 100 % par les fonds propres du promoteur."],
  "documents": [],
  "documents_note": "La brochure officielle (43 pages : master plan, plan de chaque type d'appartement) est remise par le promoteur sur demande. Mathieu vous l'envoie directement, sans engagement.",
  "amenities": ["Crystal Lagoon® de 15 000 m² avec plage privée, sans sargasses", "Beach club sur le lagon", "Restaurant intérieur et extérieur", "Rooftop avec piscine", "2 gyms, dont un avec vue sur le golf", "Spa", "2 terrains de padel", "Aire de jeux pour enfants"],
  "location": [["Plage Juanillo", "2,5 min en voiturette"], ["Golf Las Iguanas", "sur place"]]
 },
]

exec(open(Path(__file__).with_name("feed_v3_additions.py"), encoding="utf-8").read())
exec(open(Path(__file__).with_name("feed_points_additions.py"), encoding="utf-8").read())

import os
from datetime import datetime
from zoneinfo import ZoneInfo
_now = datetime.now(ZoneInfo("America/Toronto"))
_MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
UPDATED_AT = os.environ.get("FEED_UPDATED_AT") or _now.isoformat(timespec="seconds")
UPDATED_LABEL = os.environ.get("FEED_UPDATED_LABEL") or f"{_now.day}{'er' if _now.day == 1 else ''} {_MOIS[_now.month - 1]} {_now.year}"
feed = {"version": 2, "schema": 3,  # version reste 2 : le Worker n'accepte que version 2 au PUT; schema 3 = plans, docs hébergés, 23 projets
        "updated_at": UPDATED_AT, "updated_label": UPDATED_LABEL,
        "source": "Portail Sunset Advisor (1er déc. 2026), brochures officielles et pages publiques vérifiées les 3 et 4 déc. 2026",
        "disclaimer": "Prix et disponibilités sujets à changement sans préavis; Mathieu confirme l'unité, le prix et le plan de paiement par écrit avant toute réservation.",
        "projects": P}
# Taille réelle des PDF hébergés (après compression ghostscript du 5 déc. 2026)
for _p in feed["projects"]:
    for _d in _p.get("documents", []):
        _u = str(_d.get("url", "")).split("#")[0]
        if (_d.get("kind") == "pdf" or "size" in _d) and _u.endswith(".pdf") and _u.startswith("assets/") and (ROOT / _u).exists():
            _n = (ROOT / _u).stat().st_size
            _d["size"] = (f"{_n/1048576:.1f} Mo" if _n >= 1048576 else f"{_n//1024} ko").replace(".", ",")
js = json.dumps(feed, ensure_ascii=False, separators=(",", ":"))
(ROOT / "projects-live.json").write_text(json.dumps(feed, ensure_ascii=False, indent=1) + "\n", "utf-8")
d = (ROOT / "data.js").read_text("utf-8")
block = f"/* FEED:BEGIN (repli statique généré par tools/build_feed.py — ne pas éditer) */\nwindow.PROJECT_FEED = {js};\n/* FEED:END */\n"
d = re.sub(r"/\* FEED:BEGIN.*?/\* FEED:END \*/\n", "", d, flags=re.S) + block
if os.environ.get("FEED_ONLY_JSON") != "1":
    (ROOT / "data.js").write_text(d, "utf-8")
print("ok", len(P), "projets")
