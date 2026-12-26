"""Baut den Clip-Bestand: ganze Saetze von Precht, 50-300 Zeichen, 3-20 s, samt Audio und Embeddings.
Aufruf: python3 clips.py   (idempotent; vorhandene Clips und Embeddings werden wiederverwendet)
"""
import collections, json, math, pathlib, re, subprocess
from api import post

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'app' / 'data'
SENTENCE_END = re.compile(r'[.?!…]["“”]?$')

rows = [json.loads(l) for l in open(ROOT / 'aussagen.jsonl')]
originals = {int(re.search(r'Folge (\d+)', f.name).group(1)): f for f in (ROOT / 'originale').glob('*.m4a')}


def precht_speaker(folge, segments):
    """Sprecher-Kennung von Precht, abgeleitet aus seinen abgelegten Aussagen."""
    texts = {(s[0], s[2]) for r in rows if r['folge'] == folge and r['person'] == 'Precht' for s in r['segmente']}
    votes = collections.Counter(s.get('speaker_id') for s in segments if (s['start'], s['text'].strip()) in texts)
    return votes.most_common(1)[0][0]


def sentences(segments, speaker):
    """Saetze des Sprechers; ein Fremdsegment davor, dazwischen oder gleichzeitig verwirft bzw. trennt."""
    current, starts_clean = [], True
    for i, s in enumerate(segments):
        text = s['text'].strip()
        if s.get('speaker_id') != speaker:
            current, starts_clean = [], False
            continue
        if not current:
            previous = segments[i - 1] if i else None
            # Nach einem Sprecherwechsel beginnt ein Satz nur, wenn er gross anfaengt.
            own_end = previous is None or previous.get('speaker_id') != speaker or SENTENCE_END.search(previous['text'].strip())
            starts_clean = bool(own_end) and text[:1].isupper()
        current.append(i)
        if SENTENCE_END.search(text):
            yield current if starts_clean else None
            current = []


def overlaps(segments, first, last, speaker, start, end):
    return any(s.get('speaker_id') != speaker and s['start'] < end and s['end'] > start
               for s in segments[max(0, first - 3):last + 4])


def clips_of(segments, speaker):
    group = []

    def build(g):
        first, last = g[0][0], g[-1][-1]
        start, end = segments[first]['start'], segments[last]['end']
        text = ' '.join(segments[i]['text'].strip() for part in g for i in part)
        if 50 <= len(text) <= 300 and 3 <= end - start <= 20 and not overlaps(segments, first, last, speaker, start, end):
            before = segments[first - 1]['end'] if first else 0
            after = segments[last + 1]['start'] if last + 1 < len(segments) else end + 1
            return dict(start=start, ende=end, text=text,
                        von=max(0, start - min(0.12, max(0, start - before))),
                        bis=end + min(0.2, max(0.0, after - end)))

    for sentence in [*sentences(segments, speaker), None]:
        if sentence is None or (group and sentence[0] != group[-1][-1] + 1):
            if group and (c := build(group)):
                yield c
            group = []
            if sentence is None:
                continue
        candidate = group + [sentence]
        length = sum(len(segments[i]['text']) + 1 for part in candidate for i in part)
        duration = segments[sentence[-1]]['end'] - segments[candidate[0][0]]['start']
        if group and (length > 220 or duration > 17):
            if c := build(group):
                yield c
            candidate = [sentence]
        group = candidate


def transcript(folge, segments, precht):
    """Transkript fuer den Kontext: [start, ende, sprecher, text] je Segment."""
    texts = {(s[0], s[2]) for r in rows if r['folge'] == folge and r['person'] == 'Lanz' for s in r['segmente']}
    lanz = collections.Counter(s.get('speaker_id') for s in segments
                               if (s['start'], s['text'].strip()) in texts).most_common(1)[0][0]
    names = {precht: 'Precht', lanz: 'Lanz'}
    return [[s['start'], s['end'], names.get(s.get('speaker_id'), 'Gast'), s['text'].strip()] for s in segments]


def main():
    (DATA / 'clips').mkdir(parents=True, exist_ok=True)
    (DATA / 'transkripte').mkdir(exist_ok=True)
    clips = []
    for folder in sorted((ROOT / 'folgen').iterdir()):
        folge = int(folder.name[-3:])
        segments = json.load(open(folder / 'mistral.json'))['segments']
        source = originals[folge]
        date = source.name[:10]
        precht = precht_speaker(folge, segments)
        (DATA / 'transkripte' / f'{folge}.json').write_text(json.dumps(transcript(folge, segments, precht), ensure_ascii=False))
        for c in clips_of(segments, precht):
            c = dict(id=f'{folge}-{int(c["start"] * 10)}', folge=folge, datum=date, **c)
            out = DATA / 'clips' / f'{c["id"]}.m4a'
            if not out.exists():
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{c["von"]:.3f}', '-i', str(source),
                                '-t', f'{c["bis"] - c["von"]:.3f}', '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
            clips.append(c)
    (DATA / 'clips.json').write_text(json.dumps(clips, ensure_ascii=False))
    print(len(clips), 'Clips,', len({c['folge'] for c in clips}), 'Folgen')

    store = DATA / 'embeddings-bge-m3.json'
    vectors = json.loads(store.read_text()) if store.exists() else {}
    missing = [c for c in clips if vectors.get(c['id'], [None])[0] != c['text']]
    for i in range(0, len(missing), 64):
        batch = missing[i:i + 64]
        result = post('embeddings', dict(model='BAAI/bge-m3', input=[c['text'] for c in batch]))
        for c, item in zip(batch, result['data']):
            norm = math.hypot(*item['embedding'])
            vectors[c['id']] = [c['text'], [round(x / norm, 6) for x in item['embedding']]]
    store.write_text(json.dumps({c['id']: vectors[c['id']] for c in clips}, ensure_ascii=False))
    print(len(missing), 'neu eingebettet')


if __name__ == '__main__':
    main()
