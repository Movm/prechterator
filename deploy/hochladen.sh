#!/bin/sh
# Kopiert Code und die zur Laufzeit noetigen Daten (rund 1,2 GB) auf den Server. Schluessel bleiben hier.
# Aufruf: sh deploy/hochladen.sh root@SERVER   (Ziel dort: /srv/prechterator, braucht nur ssh und tar)
set -eu
[ $# -eq 1 ] || { echo "Server fehlt, z. B. root@SERVER"; exit 1; }
cd "$(dirname "$0")/.."
chmod -R a+rX server.py api.py web data
COPYFILE_DISABLE=1 tar --no-xattrs -cf - \
  server.py api.py web \
  data/clips data/transkripte data/clips.json data/embeddings-bge-m3.json data/witz.json data/tabu.json data/wo.json data/antworten.json \
  | ssh ${SSH_OPTS:-} "$1" 'mkdir -p /srv/prechterator && tar -xf - --no-same-owner -C /srv/prechterator'
