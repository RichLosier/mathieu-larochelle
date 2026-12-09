# Sun Garden : master plan numéroté (9 déc. 2026)

Demande de Mathieu (relayée par Richard, 9 déc. 12 h 42) : le site montrait le master plan sans numéros d'unités.

- Production : déploiement Cloudflare Pages `3f164a29` (avant : `d39f73b5`, retour arrière en un clic).
- Source : « Masterplan Sun Garden.pdf », fichier Drive officiel 1Etjgdt0e7Up0bWuxOZSmyWwfYL0Qzut3 (MD5 bbed9d79d41028f2c15937609a1692d3), 5 pages = niveaux 1 à 5.
- 14 fichiers changés, rien d'autre : `assets/v3/sun-garden/plan-02..06(.webp, -480.webp)` = pages numérotées 1 à 5 (3200 px);
  `assets/docs/sun-garden-master-plan-numerote.pdf` (2,7 Mo, 5 niveaux); bouton « Master plan » (fiche + accueil) vers ce PDF;
  légendes « Master plan numéroté · niveau N » dans `data.js`, `projects-live.json`, `projets/sun-garden.html`.
- À reporter dans la source de travail (site-mathieu-v3-staging, tools/points_projects.py et les images de plans) avant le prochain déploiement complet,
  sinon le prochain déploiement remettra la version sans numéros. Script : `tools/patch_masterplan_numerote_sun_garden.py`.
