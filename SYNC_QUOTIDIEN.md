# Synchro quotidienne du flux des fiches projets (site de Mathieu)

## Commande exacte (à brancher dans une routine, ex. tous les jours à 7 h HNE)
```bash
/workspace/sunset/site-mathieu-cf-enrichi/tools/sync_quotidien.sh
```
Codes de sortie : `0` = VERT (flux publié) · `2` = ROUGE vérification (lien cassé, mur de connexion ou prix différent d'AlterEstate public → rien publié) · `3` = ROUGE PUT (Worker a refusé) · autre = erreur de script.
Journal : `/workspace/sunset/site-mathieu-cf-enrichi-work/sync-AAAA-MM-JJ.log`.

## Ce que fait le script
1. `FEED_ONLY_JSON=1 python3 tools/build_feed.py` : régénère `projects-live.json` (date du jour en heure de Toronto) depuis la source unique `tools/build_feed.py`.
2. Contrôle de structure (≥ 5 projets, version 2, aucun lien AlterEstate dans les documents).
3. `python3 tools/check_feed.py` : chaque lien HTTP 200, vrai PDF, aucun mur Google; prix d'entrée et maximum identiques aux valeurs publiques AlterEstate (Sun Garden, Moon Garden 2, AC Residences).
4. Seulement si tout est vert : `PUT https://sunset-meta-worker.sweet-frog-ea74.workers.dev/projects-live.json` avec le jeton de `/workspace/sunset/cf-live-f695e699/.projects_feed_token` (600, jamais affiché). Le Worker revalide (structure, prix > 0, aucun lien AlterEstate), archive la version précédente 30 jours et vide son cache.
5. Relit le flux en ligne et affiche la version publiée.

## Consigne pour la routine (Ryan)
- Avant de lancer le script : relire le portail Sunset Advisor (prix, dispo par typologie, livraison, plans de paiement) pour les 5 projets et mettre à jour `tools/build_feed.py` uniquement avec des valeurs vérifiées.
- Code 2 ou 3 : ne rien forcer; envoyer à Richard le résumé des lignes `KO`/`ÉCART` du journal.
- Le Worker rafraîchit aussi seul les prix d'entrée publics toutes les 6 h (00:17, 06:17, 12:17, 18:17 UTC); écart > 15 % ou prix nul = aucune écriture + alerte système `flux_projets_ecart`.
- Le site n'est jamais redéployé : il lit le flux du Worker (repli statique dans data.js si le Worker ne répond pas en 3,5 s).

## Retour arrière du flux
Versions archivées dans D1 `settings` (`projects_feed_hist:<date ISO>`). Pour republier une version : la relire (API D1) puis la renvoyer avec le même PUT.
