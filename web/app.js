const $ = (id) => document.getElementById(id);
const DENKT = ['Er holt kurz aus.', 'Er sucht den größeren Zusammenhang.', 'Er hat die Frage schon fast vergessen.'];
const LAGEN = [17, 45, 28, 74, 90, 61];
const BALKEN = [22, 48, 70, 38, 88, 60, 30, 74, 96, 52, 34, 66, 18, 12, 44, 82, 58, 92, 40, 64, 28, 76, 50, 16, 36, 86, 68, 46, 94, 54, 32, 62, 42, 20];
const ORDNUNG = ['Erwiderung', 'Zweite Erwiderung', 'Dritte Erwiderung', 'Vierte Erwiderung', 'Fünfte Erwiderung'];
// Stille, mit der das Audio-Element noch im Klick freigeschaltet wird (Safari).
const STILLE = 'data:audio/wav;base64,UklGRiYAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQIAAAAAAA==';

const eingabe = $('eingabe');
const ruhig = matchMedia('(prefers-reduced-motion: reduce)');
const audio = new Audio();
let verlauf = [];   // gezeigte Aussagen zur aktuellen These
let stelle = 0;     // Index der angezeigten Aussage
let vorrat = [];    // schon ausgewählt, noch nicht gezeigt
let anfrage = null; // laufender AbortController
let wackeln = null;

const balken = BALKEN.map((hoehe) => {
  const span = document.createElement('span');
  span.style.height = hoehe + '%';
  return $('balken').appendChild(span);
});

function zeige(id) {
  clearInterval(wackeln);
  for (const main of document.querySelectorAll('main')) main.hidden = main.id !== id;
  scrollTo(0, 0);
}

function start(leeren) {
  anfrage?.abort();
  anfrage = null;
  audio.pause();
  if (leeren) {
    eingabe.value = '';
    verlauf = [];
    vorrat = [];
  }
  zeige('start');
  anpassen();
  eingabe.focus();
}

function figur(titel, text, knopf, klasse, aktion) {
  zeige('figur');
  $('figur-titel').textContent = titel;
  $('figur-text').textContent = text;
  $('figur-text').removeAttribute('role');
  $('figur-text').className = '';
  const quadrat = $('quadrat');
  quadrat.setAttribute('class', klasse);
  quadrat.style.transform = `rotate(17deg)`;
  const button = $('figur-knopf');
  button.hidden = !knopf;
  button.textContent = knopf;
  button.className = klasse === 'abbrechen' ? 'rand' : 'voll';
  button.onclick = aktion;
  $('figur-titel').focus();
}

function denken() {
  figur('Precht denkt nach', DENKT[0], 'Abbrechen', '', () => start(false));
  $('figur-knopf').className = 'rand';
  $('figur-text').setAttribute('role', 'status');
  $('figur-text').className = 'kursiv';
  let schritt = 0;
  wackeln = setInterval(() => {
    schritt += 1;
    if (!ruhig.matches) $('quadrat').style.transform = `rotate(${LAGEN[schritt % LAGEN.length]}deg)`;
    const zeile = DENKT[Math.floor(schritt / 2) % DENKT.length];
    if ($('figur-text').textContent !== zeile) $('figur-text').textContent = zeile;
  }, 750);
}

function nichts(folgen) {
  figur('Precht weicht aus', `In ${folgen} Folgen war nichts dabei. Nicht einmal etwas Unpassendes.`, 'These umformulieren', '', () => start(false));
  $('quadrat').style.transform = 'translate(58px, -34px) rotate(24deg) scale(0.86)';
}

function ernst() {
  const text = 'Wenn du in Gefahr bist oder nicht mehr weiterweißt: Die Telefonseelsorge ist rund um die Uhr kostenlos erreichbar, 0800 111 0 111 oder 0800 111 0 222. Im Notfall wähle 112.';
  figur('Dazu kein Witz', text, 'Neue These', '', () => start(true));
}

async function fragen() {
  const these = eingabe.value.trim();
  if (!these) {
    $('leer').textContent = 'Ohne These keine Erwiderung. Ein Wort genügt.';
    eingabe.focus();
    return;
  }
  // Noch im Klick: Audio freischalten.
  audio.src = STILLE;
  audio.play().catch(() => {});
  anfrage?.abort();
  const eigene = (anfrage = new AbortController());
  denken();
  try {
    const antwort = await fetch('api/erwiderung', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ these, gezeigt: verlauf.map((a) => a.id) }),
      signal: AbortSignal.any([eigene.signal, AbortSignal.timeout(60000)]),
    });
    if (!antwort.ok) throw new Error(antwort.status);
    const daten = await antwort.json();
    if (eigene !== anfrage) return;
    if (daten.status === 'treffer') {
      vorrat = daten.aussagen;
      naechste(these);
    } else if (daten.status === 'nichts') nichts(daten.folgen);
    else if (daten.status === 'ernst') ernst();
    else throw new Error('unbekannter Status');
  } catch (fehler) {
    if (eigene !== anfrage) return;
    const gebremst = fehler.message === '429';
    figur('Das lag nicht an Precht', gebremst ? 'Zu viele Fragen auf einmal. Warte kurz, deine These ist noch da.' : 'Die Suche ist abgebrochen. Deine These ist noch da.', 'Nochmal versuchen', 'gestrichelt', fragen);
  }
}

function naechste(these) {
  verlauf.push(vorrat.shift());
  anzeigen(verlauf.length - 1, these);
  audio.play().catch(() => {});
}

function anzeigen(index, these = eingabe.value.trim()) {
  stelle = index;
  const aussage = verlauf[index];
  const nummer = index + 1;
  zeige('antwort');
  const titel = $('these-titel');
  titel.textContent = these;
  titel.style.fontSize = these.length > 140 ? 'clamp(23px, 2.7cqw, 38px)' : these.length > 60 ? 'clamp(28px, 3.8cqw, 52px)' : 'clamp(36px, 5.4cqw, 76px)';
  $('ordnung').textContent = ORDNUNG[index] ?? `${nummer}. Erwiderung`;
  $('vorige').hidden = index === 0;
  const zitat = $('zitat');
  zitat.className = aussage.text.length <= 80 ? 'kurz' : aussage.text.length <= 200 ? 'mittel' : 'lang';
  const hoch = () => Object.assign(document.createElement('sup'), { textContent: nummer });
  zitat.replaceChildren(`„${aussage.text}“`, hoch());
  const datum = new Date(aussage.datum + 'T12:00').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
  $('quelle').replaceChildren(hoch(), `Precht, in: Folge ${aussage.folge}, ${datum}, ab Minute ${uhr(aussage.start_sekunde)}.`);
  audio.src = aussage.audio_url;
  kontextZu();
  stand(0);
  titel.focus();
}

function kontextZu() {
  $('kontext').hidden = true;
  $('kontext').replaceChildren();
  $('kontext-knopf').textContent = 'Kontext lesen';
  $('kontext-knopf').setAttribute('aria-expanded', 'false');
}

async function kontext() {
  if (!$('kontext').hidden) return kontextZu();
  const { id } = verlauf[stelle];
  const feld = $('kontext');
  const absatz = (klasse, ...kinder) => {
    const p = Object.assign(document.createElement('p'), { className: klasse });
    p.append(...kinder);
    return p;
  };
  feld.hidden = false;
  feld.replaceChildren(absatz('hinweis', 'Wird geholt …'));
  $('kontext-knopf').textContent = 'Kontext schließen';
  $('kontext-knopf').setAttribute('aria-expanded', 'true');
  try {
    const antwort = await fetch(`api/kontext/${id}`, { signal: AbortSignal.timeout(20000) });
    if (!antwort.ok) throw new Error(antwort.status);
    const { beitraege } = await antwort.json();
    if (verlauf[stelle]?.id !== id || feld.hidden) return;
    feld.replaceChildren(
      absatz('hinweis', 'Automatisches Transkript, je eine Minute davor und danach. Es kann Fehler enthalten.'),
      ...beitraege.map((b) => absatz('',
        Object.assign(document.createElement('span'), { textContent: `${b.sprecher}, ab ${uhr(b.start)}` }),
        ...b.teile.flatMap((t) => [t.zitat ? Object.assign(document.createElement('mark'), { textContent: t.text }) : t.text, ' ']),
      )),
    );
  } catch {
    if (verlauf[stelle]?.id === id) feld.replaceChildren(absatz('hinweis', 'Der Kontext ließ sich nicht laden. Bitte nochmal öffnen.'));
  }
}

const uhr = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function stand(t = audio.currentTime) {
  const aussage = verlauf[stelle];
  if (!aussage) return;
  const dauer = aussage.dauer_sekunden;
  const anteil = Math.min(1, t / dauer);
  balken.forEach((b, i) => b.classList.toggle('gespielt', i / balken.length < anteil));
  $('regler').max = dauer;
  $('regler').value = t;
  $('regler').setAttribute('aria-valuetext', `${Math.floor(t)} von ${Math.round(dauer)} Sekunden`);
  $('zeit').textContent = `${uhr(t)} / ${uhr(dauer)}`;
  $('dreher').style.transform = `rotate(${17 + (ruhig.matches ? 0 : anteil * 90)}deg)`;
}

function knopf() {
  const laeuft = !audio.paused && !audio.ended && !audio.src.startsWith('data:');
  $('abspielen').classList.toggle('laeuft', laeuft);
  $('abspielen').setAttribute('aria-label', laeuft ? 'Pausieren' : 'Abspielen');
}

for (const ereignis of ['play', 'pause', 'ended', 'emptied']) audio.addEventListener(ereignis, knopf);
audio.addEventListener('timeupdate', () => { if (!audio.src.startsWith('data:')) stand(); });
(function lauf() {
  if (!audio.paused && !audio.src.startsWith('data:')) stand();
  requestAnimationFrame(lauf);
})();

function anpassen() {
  const lang = eingabe.value.length > 60;
  eingabe.rows = lang ? 5 : 2;
  $('beispiele').hidden = lang;
}

$('formular').addEventListener('submit', (e) => { e.preventDefault(); verlauf = []; vorrat = []; fragen(); });
eingabe.addEventListener('input', () => { $('leer').textContent = ''; anpassen(); });
eingabe.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    $('formular').requestSubmit();
  }
});
$('beispiele').addEventListener('click', (e) => {
  if (!(e.target instanceof HTMLButtonElement)) return;
  eingabe.value = e.target.textContent;
  $('leer').textContent = '';
  anpassen();
  eingabe.focus();
});
$('abspielen').addEventListener('click', () => {
  if (audio.paused || audio.ended) audio.play().catch(() => {});
  else audio.pause();
});
$('regler').addEventListener('input', (e) => {
  audio.currentTime = Number(e.target.value);
  stand(Number(e.target.value));
});
$('vorige').addEventListener('click', () => { anzeigen(stelle - 1); });
$('noch-eine').addEventListener('click', () => (vorrat.length ? naechste() : fragen()));
$('kontext-knopf').addEventListener('click', kontext);
$('neu').addEventListener('click', () => start(true));
