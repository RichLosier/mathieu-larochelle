# Site Mathieu — v3 (staging, NON déployée) · 4 déc. 2026

Copie de travail de `site-mathieu-cf-enrichi/` (source de la prod f89afcb6). La prod, la v1 et la v2 n'ont pas été touchées. Le Worker n'a pas été touché.

## Changements
- Les 6 destinations sont de vrais boutons (clic + clavier) : Punta Cana (3 projets) · Cap Cana (2) · Tulum (2) · Algarve (2) → projets en surbrillance + bandeau « Voir tous les projets » ; Las Terrenas · Dubaï (0) → formulaire de contact avec `#f-dest` prérempli, focus sur Nom.
- 4 nouvelles fiches complètes : Saumeria, Aldea Savia (Tulum), The Court, Primelife (Algarve).
- Les 9 fiches : PDF hébergés (`assets/docs/`), galerie de 8 photos officielles par projet (`assets/v3/<id>/photo-*.webp`), plans (`plan-*.webp`) dans l'onglet Documents & plans, ville/pays (« Emplacement ») dans la Vue d'ensemble, dispo par étage si Advisor la donne, tableau des 30 appartements Primelife.
- Flux : `version` 2 (le PUT du Worker n'accepte que 2) + `schema` 3. Tant que le Worker sert un flux de schéma 2, le site garde la fiche v3 intégrée et ne reprend du Worker que les prix et disponibilités (testé).

## À la mise en ligne (sur GO de Richard seulement)
1. Déployer ce dossier sur le projet Pages `mathieularochelle` (méthode : `pages-deploy-mathieu/README.md`) en EXCLUANT : `tools/`, `TEMPS-REEL.md`, `preview-*.png`, `DIFF*.patch`, `NOTES-V3.md`, `NOUVEAUX-FICHIERS.txt`.
2. Pousser `projects-live.json` (schéma 3) au Worker par le PUT existant, pour que le temps réel couvre les 9 projets.
3. Retour arrière : redéployer la v2 en prod (f89afcb6) ou la v1 (5bb6e8d0).

## Contrôles faits
`FEED_BASE=http://127.0.0.1:8765/ python3 tools/check_feed.py` → tout conforme. Tests Chrome sans affichage (bureau 1440 + mobile 390), avec le flux v3 et avec le flux v2 actuel du Worker : 0 erreur console, 6/6 destinations, 9 × 5 onglets, 0 image cassée, 0 débordement, aucun « alterestate ».
