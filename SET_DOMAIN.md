# Changer l'adresse du site (ex. quand mathieularochelle.ca sera acheté)

Toutes les URL absolues du site utilisent une seule base : `https://mathieularochelle.pages.dev/`
(index.html : canonical, og:url, og:image, twitter:image, JSON-LD; confidentialite.html : canonical; robots.txt; sitemap.xml).

Changement en une ligne, depuis ce dossier :

    grep -rl "https://mathieularochelle.pages.dev/" --include=*.html --include=*.xml --include=*.txt . | xargs sed -i 's#https://mathieularochelle.pages.dev/#https://mathieularochelle.ca/#g'

Puis redéployer : `wrangler pages deploy . --project-name mathieularochelle --branch main`
(ou le déploiement par API : /workspace/sunset/pages-deploy-mathieu/README.md).
Le Worker sunset-meta-worker accepte déjà https://mathieularochelle.ca et https://www.mathieularochelle.ca (CORS, 2026-12-02).
