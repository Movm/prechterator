#!/bin/sh
# Kopiert die Daten, die nicht im Repo liegen (rund 1,2 GB), auf den Server. Code kommt per git push.
# Aufruf: sh deploy/hochladen.sh root@SERVER   (Ziel dort: /srv/prechterator/data, braucht nur ssh und tar)
set -eu
[ $# -eq 1 ] || { echo "Server fehlt, z. B. root@SERVER"; exit 1; }
cd "$(dirname "$0")/.."
chmod -R a+rX data
COPYFILE_DISABLE=1 tar --no-xattrs -cf - \
  data/clips data/transkripte data/clips.json data/embeddings-bge-m3.json data/wo.json \
  | ssh ${SSH_OPTS:-} "$1" 'mkdir -p /srv/prechterator && tar -xf - --no-same-owner -C /srv/prechterator'
