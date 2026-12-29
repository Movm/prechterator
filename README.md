# Prechterator

Du tippst eine These, und als Erwiderung läuft ein echter O-Ton von Richard David Precht aus dem Podcast „Lanz & Precht“.

Ein privates Spaßprojekt. Kein Angebot von Richard David Precht, Markus Lanz, dem ZDF oder den Produzenten und nicht mit ihnen verbunden.

## Regeln

- Nur echte Aussagen: Das Sprachmodell wählt aus dem Bestand aus, es schreibt keinen Zitattext.
- Jede Antwort zeigt Folge, Datum und Zeitstempel.
- Eingaben werden nicht gespeichert und nicht protokolliert.

## Wie es funktioniert

1. Ein Modell prüft die These: Witz, Ernstfall oder Hass.
2. BGE-M3 sucht die passendsten Sätze aus den von Hand ausgewählten Antworten (`data/antworten.json`), dazu kommen ein paar zufällige.
3. Kolibri wählt fünf davon aus, die passendste zuerst.

Beide Modelle laufen über die Inference-Schnittstelle von Hetzner. Server: Python-Standardbibliothek, Oberfläche: HTML, CSS und JavaScript ohne Build.

## Was nicht im Repo liegt

Audio und Transkripte gehören den Rechteinhabern und sind nicht enthalten. `clips.py` erwartet neben diesem Ordner die eigenen Audiodateien (`../originale/`) und die daraus gewonnenen Aussagen (`../aussagen.jsonl`); die Transkription selbst ist nicht Teil des Repos. Die Kennungen in `data/*.json` passen nur zu dem Bestand, aus dem sie entstanden sind.

## Lokal starten

```bash
HETZNER_API_KEY=... python3 server.py
```

Danach http://127.0.0.1:8765. Zum Schneiden der Clips braucht es `ffmpeg`. 

## Server

Coolify baut `docker-compose.yaml` bei jedem Push auf `main`. `HETZNER_API_KEY` steht in den Umgebungsvariablen der Anwendung. `SEITE_URL` (z. B. `https://example.org`) legt die öffentliche Adresse für Link-Vorschau, Canonical und Sitemap fest; ohne sie gilt die Adresse der Anfrage. Sinnvoll, sobald die Seite unter mehreren Domains erreichbar ist. Die Daten, die nicht im Repo liegen, kopiert `deploy/hochladen.sh` nach `/srv/prechterator/data`; die Compose-Datei hängt sie einzeln ein:

| auf dem Server | im Container |
| --- | --- |
| `/srv/prechterator/data/clips` | `/app/data/clips` |
| `/srv/prechterator/data/transkripte` | `/app/data/transkripte` |
| `/srv/prechterator/data/clips.json` | `/app/data/clips.json` |
| `/srv/prechterator/data/embeddings-bge-m3.json` | `/app/data/embeddings-bge-m3.json` |
| `/srv/prechterator/data/wo.json` | `/app/data/wo.json` |

Wer die Seite selbst betreibt, ersetzt `web/impressum.html` und `web/datenschutz.html` durch eigene Angaben.

## Lizenz

MIT für den Code. Die Lizenz gilt nicht für die Zitate und Aufnahmen. Die Schrift EB Garamond steht unter der SIL Open Font License (`web/eb-garamond-lizenz.txt`).
