// "Wo erreiche ich dich?": Zufall aus echten Antworten, ohne KI. Keine Wiederholung, bis alle dran waren.
const $ = (id) => document.getElementById(id);
const audio = new Audio();
let alle = [];
let stapel = [];
let zuletzt = null;

function mischen() {
  for (let i = alle.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [alle[i], alle[j]] = [alle[j], alle[i]];
  }
  stapel = [...alle];
  // Auch ueber den Stapelwechsel hinweg nicht zweimal dieselbe.
  if (stapel.at(-1) === zuletzt) stapel.reverse();
}

function antworten() {
  if (!stapel.length) mischen();
  zuletzt = stapel.pop();
  const datum = new Date(zuletzt.datum + 'T12:00').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
  const s = zuletzt.start_sekunde;
  const minute = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  $('zitat').textContent = `„${zuletzt.text}“`;
  $('quelle').textContent = `Precht, Folge ${zuletzt.folge}, ${datum}, ab Minute ${minute}.`;
  document.querySelector('section').hidden = false;
  $('fragen').textContent = 'Nochmal fragen';
  audio.src = zuletzt.audio_url;
  audio.play().catch(() => {});
}

$('fragen').addEventListener('click', () => { if (alle.length) antworten(); });
$('nochmal').addEventListener('click', () => { audio.currentTime = 0; audio.play().catch(() => {}); });

fetch('api/wo')
  .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
  .then((daten) => { alle = daten; })
  .catch(() => { $('fehler').hidden = false; $('fragen').hidden = true; });
