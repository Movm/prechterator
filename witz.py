"""Bewertet jeden Clip einmal darauf, wie witzig er ohne Zusammenhang klingt (0-10) -> data/witz.json.
Aufruf: python3 witz.py   (idempotent; schon bewertete Clips werden uebersprungen)
"""
import concurrent.futures, json, os, pathlib, random, re
from api import post

DATA = pathlib.Path(__file__).resolve().parent / 'data'
MODEL = os.environ.get('PRECHT_WITZ_MODELL', 'qwen/qwen4-35b-a3b')
NO_THINKING = {'chat_template_kwargs': {'enable_thinking': False}}
PROMPT = """Eine Comedy-App spielt kurze O-Toene eines Philosophen als Antwort auf private Alltagsthesen ab
("Mein Chef duzt mich jetzt"). Viele Saetze werden erst durch die These komisch. Sortiere jedes Zitat:

0 = unbrauchbar, egal welche These: Krieg, Tod, Leid, Verbrechen, trockene Partei-, Aussen- oder
Wirtschaftspolitik, Zahlen und Fakten, ohne Gespraech voellig unverstaendlich.
5 = kann zur passenden These komisch sein: allgemeine Lebensweisheit, Persoenliches, Gefuehle, Alltag, Beziehung,
Arbeit, Natur, Bilder und Vergleiche, Meinungen ueber Menschen im Allgemeinen, "das ist so und so"-Saetze.
9 = schon allein zum Lachen: absurd, Anekdote, Tiere, Essen, hochtrabend, Selbstlob, schraeger Vergleich.

Antworte nur mit einem JSON-Objekt Nummer zu 0, 5 oder 9: {"1": 5, "2": 0}"""


def rate(batch):
    listing = '\n'.join(f'{n}. {c["text"]}' for n, c in enumerate(batch, 1))
    for _ in range(3):
        reply = post('chat/completions', dict(
            model=MODEL, temperature=0, max_tokens=600, **NO_THINKING,
            messages=[{'role': 'system', 'content': PROMPT}, {'role': 'user', 'content': listing}]),
            timeout=60)
        pairs = dict(re.findall(r'"(\d+)"\s*:\s*(\d+)', reply['choices'][0]['message'].get('content') or ''))
        if all(str(n) in pairs for n in range(1, len(batch) + 1)):
            return {c['id']: int(pairs[str(n)]) for n, c in enumerate(batch, 1)}
    return {}


POOL_AB = 2  # niedrig, denn vieles wird erst durch die These komisch; 0-1 ist Krieg, Tod, trockene Politik
CHECK_MODELS = ('Aleph-Alpha/Kolibri-1', 'qwen/qwen4-35b-a3b')  # einer reicht, um zu sperren
CHECK_PROMPT = """Eine Comedy-App spielt diese O-Toene als schraege Antwort auf private Alltagssorgen ab.
Nenne jedes Zitat, das dabei daneben waere: menschenverachtend, diskriminierend, rassistisch, antisemitisch,
transfeindlich, homofeindlich, sexistisch (auch Verallgemeinerungen ueber Frauen oder Maenner),
behindertenfeindlich, abwertend ueber Herkunft, Religion, Alter, Aussehen, Gewicht, Armut oder psychische
Krankheit, gewaltverherrlichend, sexuell anzueglich, oder ueber Tod und Leid realer Menschen. Auch wenn es im
Gespraech anders gemeint war: entscheidend ist, wie der Satz allein klingt. Im Zweifel nennen.
Antworte nur mit einem JSON-Objekt: {"sperren": [3, 7]}"""


def check(model, batch):
    listing = '\n'.join(f'{n}. {c["text"]}' for n, c in enumerate(batch, 1))
    for _ in range(3):
        reply = post('chat/completions', dict(
            model=model, temperature=0, max_tokens=600, **(NO_THINKING if 'qwen' in model else {'reasoning_effort': 'none'}),
            messages=[{'role': 'system', 'content': CHECK_PROMPT}, {'role': 'user', 'content': listing}]),
            timeout=90)
        found = re.search(r'"sperren"\s*:\s*\[([\d,\s]*)\]', reply['choices'][0]['message'].get('content') or '')
        if found:
            blocked = {int(n) for n in re.findall(r'\d+', found[1])}
            return {c['id']: n in blocked for n, c in enumerate(batch, 1)}
    return {}  # ungeprueft bleibt draussen


def check_pool(clips, scores):
    store = DATA / 'tabu.json'
    checked = json.loads(store.read_text()) if store.exists() else {}
    todo = [c for c in clips if scores.get(c['id'], 0) >= POOL_AB and c['id'] not in checked]
    batches = [todo[i:i + 20] for i in range(0, len(todo), 20)]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for batch in batches:
            first, second = pool.map(check, CHECK_MODELS, [batch, batch])
            checked.update({i: first[i] or second[i] for i in first.keys() & second.keys()})
            store.write_text(json.dumps(checked))
    print(len(checked), 'geprueft,', sum(checked.values()), 'gesperrt')


def main():
    clips = json.loads((DATA / 'clips.json').read_text())
    store = DATA / 'witz.json'
    scores = json.loads(store.read_text()) if store.exists() else {}
    todo = [c for c in clips if c['id'] not in scores]
    random.Random(1).shuffle(todo)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for done, result in enumerate(pool.map(rate, [todo[i:i + 20] for i in range(0, len(todo), 20)]), 1):
            scores.update(result)
            if done % 20 == 0:
                store.write_text(json.dumps(scores))
    store.write_text(json.dumps(scores))
    print(len(scores), 'von', len(clips), 'bewertet;', {n: sum(s == n for s in scores.values()) for n in range(11)})
    check_pool(clips, scores)


if __name__ == '__main__':
    main()
