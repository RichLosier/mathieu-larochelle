# Fiches projets v2 — données en temps réel (staging, rien en production)

## Ce qui est en place dans cette copie
- `projects-live.json` : flux unique des 5 fiches (prix, unités, surfaces, dispo, livraison, plans de paiement, documents, commodités, distances), avec `updated_at` et la source de chaque inventaire.
- `main.js` charge `PROJECTS_FEED_URL` au démarrage (`cache: no-cache`, délai max 3,5 s). Les prix des cartes et le contenu des fiches se mettent à jour à partir du flux.
- Repli statique : le même flux est intégré dans `data.js` (bloc `FEED:BEGIN/END`). Si le flux ne répond pas, le site affiche quand même tout.
- `tools/build_feed.py` : source unique, régénère le JSON et le repli de `data.js`.
- `tools/check_feed.py` : vérifie chaque lien (HTTP 200, PDF réel, aucun mur Google) et compare les prix aux valeurs publiques AlterEstate en direct. Code 1 = mise à jour retenue pour validation.

## Branchement en direct (après GO, sans redéploiement HTML)
1. **Worker** `sunset-meta-worker` : route `GET /projects-live.json` servie depuis KV (cache 5 min), `PUT` protégé par jeton pour pousser une nouvelle version, historique 30 jours pour revenir en arrière. Brouillon : `tools/worker-route-projects-live.DRAFT.js`.
2. **Cron Worker toutes les 6 h** : rafraîchit les prix d'entrée publics AlterEstate (Sun Garden, Moon Garden 2, AC Residences). Écart > 15 % ou prix nul = aucune écriture et alerte.
3. **Routine Ryan quotidienne (box)** : relit le portail Sunset Advisor (capture du catalogue/fiches comme le 1er déc.), les brochures et les pages publiques, régénère le flux avec `build_feed.py`, lance `check_feed.py`, puis fait le `PUT` vers le Worker seulement si tout est vert. Sinon, le résumé des écarts est envoyé à Richard pour validation.
4. Passer `PROJECTS_FEED_URL` à `https://sunset-meta-worker.sweet-frog-ea74.workers.dev/projects-live.json` (un seul redéploiement, le dernier qui touche au HTML).

## Limites honnêtes
- AlterEstate public ne donne que les fourchettes min/max (pas le détail par unité). Les comptes de dispo par typologie viennent du portail Advisor, qui exige une connexion par code courriel : ils sont donc rafraîchis par la routine Ryan (quotidienne), pas par le Worker.
- `advisor_sync.py` cible l'ancien portail WordPress `/advisor-resources/` (mot de passe au coffre), pas `agents.sunsetrealestate.ca`. Il faut un petit module de capture pour le nouveau portail (même logique en lecture seule).
- Azzure et Bonita Beach n'ont pas de page AlterEstate publique : leur mise à jour passe par la liste de prix du promoteur dans Advisor.
