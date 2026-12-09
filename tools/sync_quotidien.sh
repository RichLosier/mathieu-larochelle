#!/usr/bin/env bash
# Synchro quotidienne du flux des fiches projets du site de Mathieu.
# 1) régénère projects-live.json depuis tools/build_feed.py (données mises à jour par Ryan après lecture d'Advisor)
# 2) vérifie tous les liens (200, PDF réel, sans connexion) + prix vs AlterEstate public
# 3) PUT vers le Worker SEULEMENT si tout est vert. Jamais de redéploiement du site. Le jeton n'est jamais affiché.
set -euo pipefail
SITE=/workspace/sunset/site-mathieu-cf-enrichi
TOKEN_FILE=/workspace/sunset/cf-live-f695e699/.projects_feed_token
URL=https://sunset-meta-worker.sweet-frog-ea74.workers.dev/projects-live.json
LOG=/workspace/sunset/site-mathieu-cf-enrichi-work/sync-$(date +%F).log
cd "$SITE"
exec > >(tee -a "$LOG") 2>&1
echo "== $(date '+%F %T %Z') synchro flux projets"
FEED_ONLY_JSON=1 python3 tools/build_feed.py
python3 -c "import json;f=json.load(open('projects-live.json'));assert f['version']==2 and len(f['projects'])>=5;assert 'alterestate' not in json.dumps([p.get('documents',[]) for p in f['projects']]).lower()"
if ! python3 tools/check_feed.py; then
  echo "ROUGE : vérification échouée, flux NON publié (le site garde la version actuelle)."; exit 2
fi
CODE=$(curl -sS -o /tmp/feed_put.json -w '%{http_code}' -X PUT \
  -H "authorization: Bearer $(tr -d '\n' < "$TOKEN_FILE")" -H 'content-type: application/json' \
  --data-binary @projects-live.json "$URL")
cat /tmp/feed_put.json; echo
[ "$CODE" = "200" ] || { echo "ROUGE : PUT HTTP $CODE"; exit 3; }
LIVE=$(curl -sS -H 'origin: https://mathieularochelle.pages.dev' "$URL?t=$(date +%s)" | python3 -c "import json,sys;print(json.load(sys.stdin)['updated_at'])")
echo "VERT : flux publié, version en ligne $LIVE"
