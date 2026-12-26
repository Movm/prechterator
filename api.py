"""Duenner Aufruf der Hetzner Inference API. Schluessel aus HETZNER_API_KEY oder app/.env."""
import json, os, pathlib, time, urllib.error, urllib.request


def key(name='HETZNER_API_KEY'):
    if value := os.environ.get(name):
        return value
    env = pathlib.Path(__file__).with_name('.env')
    for line in env.read_text().splitlines():
        if line.startswith(f'{name}='):
            return line.split('=', 1)[1].strip().strip('"\'')
    raise RuntimeError(f'{name} fehlt (app/.env)')


def post(path, body, timeout=60):
    request = urllib.request.Request(
        f'https://inference.hetzner.com/v1/{path}', data=json.dumps(body).encode(),
        headers={'Authorization': f'Bearer {key()}', 'Content-Type': 'application/json'})
    for attempt in range(9):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 8:
                raise
            time.sleep(min(2 ** attempt, 30))
