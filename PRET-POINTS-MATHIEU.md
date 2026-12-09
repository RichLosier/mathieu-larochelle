# Points de Mathieu (7 déc. 2026) : prêt pour la production, en attente du go de Richard

**Aperçu (branche Pages `mathieu-points-preview`, PAS main)** : https://mathieu-points-preview.mathieularochelle.pages.dev
Déploiement d'aperçu : https://24d3e7b0.mathieularochelle.pages.dev (7 déc. 2026, HNE)
Production actuelle (inchangée) : déploiement `00861d72-4af0-4c1e-9bd3-d5405a61bbb4` sur https://mathieularochelle.pages.dev
Worker : non touché (version en ligne ed8a582d).

## Ce qui change
- Portugal retiré : The Court et Primelife (fiches, destination Algarve, questionnaire, accueil, sitemap, frais). 301 de /projets/the-court et /projets/primelife vers /explorer.
- 16 projets ajoutés : Coral Golf Resort (Moon Garden, Palm View, Coral Hills Villas) ; Cap Cana (Bonita Golf, Cap Cana Villas, Essence, Makai, Olea, Crystal Garden, Wave Garden, Andara, Azul Garden, Level Business Center) ; Mexique/Cancún (Koa Towers, Villalta Laguna, Zienna).
- Boutons directs « Master plan », « Plans d'unité », « Brochure PDF » sur chaque fiche (/projets/<id>) et en tête de chaque dossier de l'accueil. Aucun bouton quand le document n'est pas public (mention écrite à la place).
- Destinations : Punta Cana (Coral Golf, 6), Cap Cana (12), Las Terrenas (2, page explorer), Mexique (Tulum + Cancún, 5), Dubaï (aucun). Accueil : « Cinq endroits ».

## Commande de production (seulement après le go de Richard, dans ses propres mots)
```bash
bash /workspace/sunset/v3-work/prepare_deploy.sh   # recopie site-mathieu-v3-staging -> v3-deploy-copie (exclut tools, *.md, DIFF*.patch)
cd /workspace/sunset/v3-work/wr && ./node_modules/.bin/wrangler pages deploy /workspace/sunset/v3-deploy-copie \
  --project-name mathieularochelle --branch main --commit-dirty=true
```
(Lancer wrangler depuis le dossier `wr` : lancé depuis un autre dossier, il échoue sur une erreur de permission `/node_modules/.cache`.)
Après : relancer `python3 /workspace/sunset/v3-work/crawl/crawl.py https://mathieularochelle.pages.dev out.json` ; les 16 URL canoniques /projets/<nouveau> passeront alors à 200.

## Retour arrière vers 00861d72
1. Tableau de bord Cloudflare > Workers & Pages > mathieularochelle > Deployments > déploiement `00861d72…` > « Rollback to this deployment ».
2. Ou par l'API (jeton Cloudflare dans une variable d'environnement, jamais affiché) :
```bash
curl -sS -X POST -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/accounts/50882e868390a5359dd13e327a2832a4/pages/projects/mathieularochelle/deployments/00861d72-4af0-4c1e-9bd3-d5405a61bbb4/rollback"
```
3. Sources d'avant les points (pour redéployer l'ancienne version) : /workspace/sunset/v3-work/points/*.avant*, portugal-retire/ (fiches, photos, PDF retirés).

## Régénération
`python3 tools/points_build_docs.py && FEED_UPDATED_LABEL="7 décembre 2026" python3 tools/build_feed.py && python3 tools/build_pages.py` (dans site-mathieu-v3-staging). Données : tools/points_projects.py ; photos et plans : /workspace/sunset/v3-work/points/build_assets_points.py.

## Attention
- Le flux du Worker (schéma 2, 5 projets) ne fait que mettre à jour prix et dispo des projets existants : les nouveaux projets viennent du repli intégré (data.js). Si un jour un flux de schéma 3 est poussé au Worker sans les 16 nouveaux projets, ils disparaîtraient des dossiers de l'accueil (les fiches /projets restent).
- Sur l'aperçu, le Worker refuse le témoin d'analyse `/event` (403) parce que l'origine n'est pas la production. C'est attendu, ça n'affecte pas l'affichage.
