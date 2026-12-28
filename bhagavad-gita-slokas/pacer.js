// Guided recitation: lights each syllable in turn at a pace set by the verse's metre.
// A laghu syllable lasts one mātrā and a guru two. The three speeds are practical
// starting points for practice, not tempos fixed by the tradition.
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const DATA = window.GITA_DATA;
  const nep = (value) => String(value).replace(/\d/g, (digit) => '०१२३४५६७८९'[digit]);
  const MATRA_MS = { slow: 380, medium: 280, fast: 200 };
  const REST = [1, 3, 1, 5]; // mātrās of silence after each pāda
  const KEY = 'gita-pacer-v1';

  let list = [];
  let index = 0;
  let steps = [];
  let position = 0;
  let round = 1;
  let timer = null;
  let startedMusic = false;
  let wakeLock = null;
  let speed = 'slow';

  function buildSteps(verse) {
    const result = [];
    window.GitaPada.lines(verse).forEach((line, pada) => {
      const syllables = window.GitaPada.syllables(line.text);
      syllables.forEach((syllable, i) => {
        const last = i === syllables.length - 1;
        result.push({ matras: (last || syllable.guru ? 2 : 1) + (last ? REST[pada] : 0) });
      });
    });
    return result;
  }

  const seconds = () => Math.round(steps.reduce((sum, step) => sum + step.matras, 0) * MATRA_MS[speed] / 1000);

  function showInfo() {
    const verse = list[index];
    $('pace-ref').textContent = `गीता ${verse.ref}`;
    $('pace-count').textContent = nep(`${index + 1}/${list.length}`);
    const repeat = $('pace-repeat').value;
    const rounds = repeat === '1' || repeat === 'loop' ? '' : `, ${round}/${repeat} पटक`;
    $('pace-info').textContent = nep(`${window.GitaPada.metre(verse)}, करिब ${seconds()} सेकेन्ड${rounds}`);
  }

  function show() {
    const verse = list[index];
    steps = buildSteps(verse);
    position = 0;
    const rows = window.GitaPada.lines(verse).map((line, pada) => {
      const row = document.createElement('span');
      row.className = pada === 2 ? 'pada-line pada-second-half' : 'pada-line';
      window.GitaPada.syllables(line.text).forEach((syllable) => {
        row.append(syllable.before);
        const span = document.createElement('span');
        span.className = 'syl';
        span.textContent = syllable.text;
        row.append(span);
      });
      row.append(line.pause);
      return row;
    });
    $('pace-verse').replaceChildren(...rows);
    window.GitaPada.renderWords($('pace-words'), verse);
    $('pace-meaning').textContent = verse.meaning;
    showInfo();
  }

  function paint() {
    $('pace-verse').querySelectorAll('.syl').forEach((span, i) => {
      span.classList.toggle('said', i < position);
      span.classList.toggle('now', i === position);
    });
  }

  function tick() {
    if (position >= steps.length) {
      const repeat = $('pace-repeat').value;
      if (repeat !== 'loop' && round >= Number(repeat)) {
        if (index === list.length - 1) { stop(); index = 0; round = 1; show(); return; }
        index++;
        round = 1;
      } else round++;
      show();
      timer = setTimeout(tick, 900);
      return;
    }
    paint();
    const wait = steps[position].matras * MATRA_MS[speed];
    position++;
    timer = setTimeout(tick, wait);
  }

  async function keepAwake() {
    try {
      const lock = await navigator.wakeLock?.request('screen');
      if (timer) wakeLock = lock; else lock?.release();
    } catch { /* The phone may refuse, for example on low battery. */ }
  }

  function play() {
    if (timer) return;
    $('pace-play').textContent = 'रोक्नुहोस्';
    $('pace-verse').classList.add('running');
    timer = setTimeout(tick, 900);
    if ($('pace-music').checked && !window.chantStudio.musicOn()) {
      startedMusic = true;
      window.chantStudio.startMusic();
    }
    keepAwake();
  }

  function stop() {
    clearTimeout(timer);
    timer = null;
    $('pace-play').textContent = 'पाठ सुरु गर्नुहोस्';
    if (startedMusic) window.chantStudio.stopMusic();
    startedMusic = false;
    wakeLock?.release();
    wakeLock = null;
  }

  function move(step) {
    const running = Boolean(timer);
    clearTimeout(timer);
    index = (index + step + list.length) % list.length;
    round = 1;
    show();
    if (running) timer = setTimeout(tick, 900);
  }

  function savePreferences() {
    try {
      localStorage.setItem(KEY, JSON.stringify({ speed, repeat: $('pace-repeat').value, music: $('pace-music').checked }));
    } catch { /* Preferences are only a convenience. */ }
  }

  function setSpeed(value) {
    speed = value;
    document.querySelectorAll('[data-speed]').forEach((button) => {
      const active = button.dataset.speed === value;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', active);
    });
    if (list.length) showInfo();
  }

  function setList(verses) {
    stop();
    list = verses;
    index = 0;
    round = 1;
    show();
  }

  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || '{}');
    if (MATRA_MS[saved.speed]) speed = saved.speed;
    if (['1', '3', '11', 'loop'].includes(saved.repeat)) $('pace-repeat').value = saved.repeat;
    if (typeof saved.music === 'boolean') $('pace-music').checked = saved.music;
  } catch { /* Start with the defaults. */ }
  setSpeed(speed);

  $('pace-play').addEventListener('click', () => (timer ? stop() : play()));
  $('pace-prev').addEventListener('click', () => move(-1));
  $('pace-next').addEventListener('click', () => move(1));
  $('pace-repeat').addEventListener('change', () => { round = 1; showInfo(); savePreferences(); });
  document.querySelectorAll('[data-speed]').forEach((button) => button.addEventListener('click', () => {
    setSpeed(button.dataset.speed);
    savePreferences();
  }));
  $('pace-music').addEventListener('change', () => {
    savePreferences();
    if (!timer) return;
    if ($('pace-music').checked && !window.chantStudio.musicOn()) { startedMusic = true; window.chantStudio.startMusic(); }
    else if (!$('pace-music').checked && startedMusic) { startedMusic = false; window.chantStudio.stopMusic(); }
  });
  document.querySelectorAll('.tab-btn').forEach((button) => button.addEventListener('click', () => { if (timer) stop(); }));
  document.addEventListener('visibilitychange', () => { if (document.hidden && timer) stop(); });

  window.GitaPacer = {
    setList,
    open(id) {
      const running = Boolean(timer);
      move(list.findIndex((verse) => verse.id === id) - index);
      $('pacer').scrollIntoView();
      if (!running) play();
    }
  };
})();
