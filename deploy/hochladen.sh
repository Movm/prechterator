#!/bin/sh
# Kopiert Code und die zur Laufzeit noetigen Daten (rund 1,2 GB) auf den Server. Schluessel bleiben hier.
# Aufruf: sh deploy/hochladen.sh root@SERVER:/srv/prechterator
set -eu
[ $# -eq 1 ] || { echo "Ziel fehlt, z. B. root@SERVER:/srv/prechterator"; exit 1; }
cd "$(dirname "$0")/.."
chmod -R a+rX server.py api.py web data
rsync -rt --perms --delete --relative \
  server.py api.py web \
  data/clips data/transkripte data/clips.json data/embeddings-bge-m3.json data/witz.json data/tabu.json data/wo.json data/antworten.json \
  "$1/"
