// Kalenderblatt: der Server waehlt je Tag ein Zitat, alle sehen dasselbe.
const $ = (id) => document.getElementById(id);
const audio = new Audio();

const de = (tag, optionen) => new Date(tag + 'T12:00').toLocaleDateString('de-DE', optionen);

async function laden() {
  try {
    const antwort = await fetch('api/kalender');
    if (!antwort.ok) throw new Error(antwort.status);
    const { tag, aussage } = await antwort.json();
    $('wochentag').textContent = de(tag, { weekday: 'long' });
    $('tag').textContent = de(tag, { day: 'numeric' }).replace('.', '');
    $('monat').textContent = de(tag, { month: 'long', year: 'numeric' });
    const zitat = $('zitat');
    zitat.textContent = `„${aussage.text}“`;
    zitat.className = aussage.text.length <= 80 ? 'kurz' : aussage.text.length <= 200 ? 'mittel' : 'lang';
    const s = aussage.start_sekunde;
    const minute = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
    $('quelle').textContent = `Precht, Folge ${aussage.folge}, ${de(aussage.datum, { day: 'numeric', month: 'long', year: 'numeric' })}, ab Minute ${minute}.`;
    audio.src = aussage.audio_url;
    $('fehler').hidden = true;
    document.querySelector('section').hidden = false;
  } catch {
    $('fehler').hidden = false;
  }
}

$('hoeren').addEventListener('click', () => { audio.currentTime = 0; audio.play().catch(() => {}); });
// Ueber Nacht offen gelassen: beim Zurueckkommen das neue Blatt holen.
document.addEventListener('visibilitychange', () => { if (!document.hidden && audio.paused) laden(); });
laden();
