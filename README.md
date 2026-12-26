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

Danach http://127.0.0.1:8765. Zum Schneiden der Clips braucht es `ffmpeg`. Für den Server: `deploy/docker-compose.yml` und `deploy/hochladen.sh`.

Wer die Seite selbst betreibt, ersetzt `web/impressum.html` und `web/datenschutz.html` durch eigene Angaben.

## Lizenz

MIT für den Code. Die Lizenz gilt nicht für die Zitate und Aufnahmen.
