#!/usr/bin/env bash
# Génère du trafic varié vers l'application pendant N secondes (défaut : 120).
DUREE=${1:-120}
FIN=$((SECONDS + DUREE))
echo "Trafic vers http://localhost:5000 pendant ${DUREE} s..."
while [ $SECONDS -lt $FIN ]; do
  curl -s -o /dev/null localhost:5000/formations
  curl -s -o /dev/null "localhost:5000/devis?code=MG708&participants=$((RANDOM % 5 + 1))"
  curl -s -o /dev/null localhost:5000/formations/XXX              # 404
  curl -s -o /dev/null "localhost:5000/devis?code=DOC01&participants=0"   # 400
  [ $((RANDOM % 4)) -eq 0 ] && curl -s -o /dev/null localhost:5000/simuler-erreur   # 500
  sleep 0.5
done
echo "Terminé."
