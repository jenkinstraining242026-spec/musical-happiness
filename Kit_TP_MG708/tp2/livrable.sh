#!/usr/bin/env bash
# Construit le livrable standard du catalogue : une archive unique, nommée et tracée.
set -euo pipefail
VERSION=$(cat VERSION)
COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "local")
NOM="catalogue-${VERSION}-${COMMIT}"
mkdir -p dist
cat > MANIFEST.json <<FIN
{"application": "catalogue", "version": "${VERSION}", "commit": "${COMMIT}",
 "construit_le": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
FIN
tar -czf "dist/${NOM}.tar.gz" app.py catalogue.py requirements.txt VERSION MANIFEST.json
(cd dist && sha256sum "${NOM}.tar.gz" > "${NOM}.tar.gz.sha256")
rm MANIFEST.json
echo "Livrable : dist/${NOM}.tar.gz"
echo "NOM_LIVRABLE=${NOM}" >> "${GITHUB_ENV:-/dev/null}"
