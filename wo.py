"""Prechts Antworten auf Lanz' "Wo erreiche ich dich?": von Hand ausgesuchte Segmente, als Clips geschnitten.
Aufruf: python3 wo.py  (schreibt data/wo.json und data/clips/<id>.m4a)
"""
import json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'app' / 'data'
# Folge: (erstes, letztes) Segment der Antwort in data/transkripte/<Folge>.json
ANTWORTEN = {
    227: (5, 5), 229: (5, 5), 231: (5, 5), 232: (5, 5), 233: (3, 3), 234: (3, 3), 235: (3, 4),
    236: (5, 6), 237: (4, 4), 238: (4, 4), 241: (4, 4), 242: (5, 5), 243: (4, 4), 244: (5, 5), 246: (5, 6),
    247: (4, 4), 249: (4, 4), 250: (3, 3), 251: (5, 8), 254: (4, 4), 255: (5, 5), 258: (4, 4), 261: (7, 9),
    262: (4, 4), 263: (4, 4), 269: (5, 5), 271: (4, 4), 272: (4, 4), 273: (4, 4), 275: (5, 5), 277: (5, 5),
}
originals = {int(re.search(r'Folge (\d+)', f.name).group(1)): f for f in (ROOT / 'originale').glob('*.m4a')}

antworten = []
for folge, (erstes, letztes) in ANTWORTEN.items():
    segmente = json.loads((DATA / 'transkripte' / f'{folge}.json').read_text())
    teile = segmente[erstes:letztes + 1]
    assert all(s[2] == 'Precht' for s in teile), folge
    # Etwas Luft, aber nie in den Nachbarn hinein.
    von = max(teile[0][0] - 0.15, segmente[erstes - 1][1])
    bis = min(teile[-1][1] + 0.25, max(segmente[letztes + 1][0], teile[-1][1]))
    clip = dict(id=f'{folge}-{int(teile[0][0] * 10)}', folge=folge, datum=originals[folge].name[:10],
                start_sekunde=teile[0][0], dauer_sekunden=round(bis - von, 2), text=' '.join(s[3] for s in teile))
    clip['audio_url'] = f'clips/{clip["id"]}.m4a'
    # -ss vor -i mit Neukodierung: bei Ein-Sekunden-Clips waere -c copy zu ungenau.
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{von:.3f}', '-i', str(originals[folge]), '-t', f'{bis - von:.3f}',
                    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(DATA / clip['audio_url'])], check=True)
    antworten.append(clip)
(DATA / 'wo.json').write_text(json.dumps(antworten, ensure_ascii=False))
print(len(antworten), 'Antworten')
