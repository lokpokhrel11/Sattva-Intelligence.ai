(function () {
  const DATA = window.GITA_DATA;
  const STORAGE_KEY = 'bhagavad_gita_slokas_mastered_v1';

  const masteredIds = new Set();
  try {
    const storedIds = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    if (Array.isArray(storedIds)) {
      for (const verse of DATA.shlokas) {
        if (storedIds.includes(verse.id)) masteredIds.add(verse.id);
      }
    }
  } catch {
    // Continue in memory when saved progress is corrupt or storage is unavailable.
  }
  const nep = (value) => String(value).replace(/\d/g, (digit) => '०१२३४५६७८९'[digit]);
  const refOf = (id) => DATA.shlokas.find((s) => s.id === id).ref;
  let filteredShlokas = [...DATA.shlokas];
  let currentIndex = 0;
  let triggerMode = true; // true = First-Word Trigger mode, false = Full Verse
  let revealed = false;
  let verseScale = 1;
  let presIndex = 0;
  let presShlokas = DATA.shlokas;

  // Verses of one theme in the order of the text; every verse in app order for 'all'.
  function versesForTheme(value) {
    if (value === 'all') return [...DATA.shlokas];
    return DATA.shlokas
      .filter((s) => String(s.theme) === String(value))
      .sort((a, b) => a.chapter - b.chapter || a.verse - b.verse);
  }

  // DOM References
  const progressCountEl = document.getElementById('progress-count');
  const scopeSelect = document.getElementById('scope-select');
  const btnModeTrigger = document.getElementById('btn-mode-trigger');
  const btnModeFull = document.getElementById('btn-mode-full');
  const flashcardEl = document.getElementById('flashcard');

  function saveMastered() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...masteredIds]));
    } catch {
      progressCountEl.title = 'यो ब्राउजरमा प्रगति स्थायी रूपमा सुरक्षित गर्न सकिएन।';
    }
    updateProgressUI();
  }

  function updateProgressUI() {
    progressCountEl.textContent = nep(`${masteredIds.size} / ${DATA.shlokas.length}`);
    document.getElementById('progress-bar').style.width = `${(masteredIds.size / DATA.shlokas.length) * 100}%`;
  }

  // Populate scope filters from the practice schedule and themes.
  function initFilters() {
    const dayGroup = document.createElement('optgroup');
    dayGroup.label = 'अभ्यास दिन अनुसार';
    DATA.schedule.forEach((d) => {
      const opt = document.createElement('option');
      opt.value = `day-${d.day}`;
      opt.textContent = `${d.title} (${nep(d.ids.length)} श्लोक)`;
      dayGroup.appendChild(opt);
    });
    scopeSelect.appendChild(dayGroup);

    const themeGroup = document.createElement('optgroup');
    themeGroup.label = 'विषय अनुसार';
    DATA.themes.forEach((t) => {
      const opt = document.createElement('option');
      opt.value = `theme-${t.id}`;
      opt.textContent = t.title;
      themeGroup.appendChild(opt);
    });
    scopeSelect.appendChild(themeGroup);

    // Also populate Reference Theme Filter
    const refThemeSelect = document.getElementById('ref-theme-select');
    DATA.themes.forEach((t) => {
      const opt = document.createElement('option');
      opt.value = String(t.id);
      opt.textContent = t.title;
      refThemeSelect.appendChild(opt);
      document.getElementById('chant-theme-select').appendChild(opt.cloneNode(true));
    });
  }

  function applyScopeFilter(val) {
    if (val === 'all') {
      filteredShlokas = [...DATA.shlokas];
    } else if (val.startsWith('day-')) {
      const dayNum = Number(val.split('-')[1]);
      const dayObj = DATA.schedule.find((d) => d.day === dayNum);
      filteredShlokas = dayObj
        ? dayObj.ids.map((id) => DATA.shlokas.find((s) => s.id === id))
        : [...DATA.shlokas];
    } else if (val.startsWith('theme-')) {
      const themeId = Number(val.split('-')[1]);
      filteredShlokas = versesForTheme(themeId);
    }
    currentIndex = 0;
    revealed = false;
    renderFlashcard();
  }

  function renderFlashcard() {
    if (!filteredShlokas.length) return;
    const item = filteredShlokas[currentIndex];
    const themeObj = DATA.themes.find((t) => t.id === item.theme);
    const isDone = masteredIds.has(item.id);

    document.getElementById('card-ref').textContent = `गीता ${item.ref}`;
    document.getElementById('card-theme').textContent = `${themeObj ? themeObj.title : ''} (${nep(`${currentIndex + 1}/${filteredShlokas.length}`)})`;

    const triggerBox = document.getElementById('trigger-box');
    const verseDisplay = document.getElementById('verse-display');

    if (triggerMode && !revealed) {
      triggerBox.style.display = 'flex';
      verseDisplay.style.display = 'none';
      document.getElementById('trigger-words').textContent = item.trigger;
    } else {
      triggerBox.style.display = 'none';
      verseDisplay.style.display = 'block';
      window.GitaPada.render(document.getElementById('card-sanskrit'), item);
      window.GitaPada.renderWords(document.getElementById('card-words'), item);
      document.getElementById('card-meaning').textContent = item.meaning;
      document.getElementById('card-tip').textContent = item.tip;
    }

    const masteredBtn = document.getElementById('btn-mastered');
    masteredBtn.textContent = isDone ? 'कण्ठस्थ भयो ✓' : 'कण्ठस्थ भयो?';
    masteredBtn.classList.toggle('is-mastered', isDone);
  }

  function nextCard() {
    currentIndex = (currentIndex + 1) % filteredShlokas.length;
    revealed = false;
    renderFlashcard();
  }

  function prevCard() {
    currentIndex = (currentIndex - 1 + filteredShlokas.length) % filteredShlokas.length;
    revealed = false;
    renderFlashcard();
  }

  // Swipe gestures for Flashcard
  let touchStartX = 0;
  flashcardEl.addEventListener('touchstart', (e) => {
    touchStartX = e.changedTouches[0].screenX;
  }, { passive: true });

  flashcardEl.addEventListener('touchend', (e) => {
    const dx = e.changedTouches[0].screenX - touchStartX;
    if (Math.abs(dx) > 48) {
      if (dx < 0) nextCard();
      else prevCard();
    }
  }, { passive: true });

  // Render Chanting List with Cadence Highlights
  function renderChanting() {
    const container = document.getElementById('chant-list');
    container.innerHTML = '';
    const verses = versesForTheme(document.getElementById('chant-theme-select').value);
    window.GitaPacer.setList(verses);
    verses.forEach((s) => {
      const card = document.createElement('div');
      card.className = 'chant-item';
      card.innerHTML = `
        <div class="chant-item-head">
          <strong>गीता ${s.ref}</strong>
          <button class="copy-mini-btn" type="button" aria-label="गीता ${s.ref} लयमा पाठ गर्नुहोस्">लयमा पाठ</button>
        </div>
        <div class="chant-text"></div>
      `;
      window.GitaPada.render(card.querySelector('.chant-text'), s);
      card.querySelector('button').addEventListener('click', () => window.GitaPacer.open(s.id));
      container.appendChild(card);
    });
  }

  // Render the practice schedule and transition bridges.
  function renderSchedule() {
    const listEl = document.getElementById('schedule-list');
    listEl.innerHTML = '';

    DATA.schedule.forEach((d) => {
      const doneCount = d.ids.filter((id) => masteredIds.has(id)).length;
      const card = document.createElement('div');
      card.className = doneCount === d.ids.length ? 'day-card complete' : 'day-card';

      const pillsHtml = d.ids
        .map((id) => {
          const s = DATA.shlokas.find((item) => item.id === id);
          const done = masteredIds.has(id);
          return `<button class="verse-pill ${done ? 'done' : ''}" data-jump-id="${id}">
            ${s.ref}${done ? ' ✓' : ''}
          </button>`;
        })
        .join('');

      const reviewHtml = d.review.length
        ? `<div class="review-note">पुनरावृत्ति: ${d.review.map(refOf).join(', ')}</div>`
        : '';

      card.innerHTML = `
        <div class="day-card-header">
          <div class="day-title">${d.title}</div>
          <div class="day-status">${nep(`${doneCount}/${d.ids.length}`)} कण्ठस्थ</div>
        </div>
        ${d.ids.length > 6
          ? `<details><summary>${nep(d.ids.length)} श्लोक हेर्नुहोस्</summary><div class="pill-list">${pillsHtml}</div></details>`
          : `<div class="pill-list">${pillsHtml}</div>`}
        ${reviewHtml}
      `;
      listEl.appendChild(card);
    });

    listEl.querySelectorAll('[data-jump-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const targetId = Number(btn.getAttribute('data-jump-id'));
        scopeSelect.value = 'all';
        filteredShlokas = [...DATA.shlokas];
        currentIndex = filteredShlokas.findIndex((s) => s.id === targetId);
        revealed = false;
        switchTab('practice');
        renderFlashcard();
      });
    });

    const bridgesEl = document.getElementById('bridges-list');
    bridgesEl.innerHTML = '';
    DATA.bridges.forEach((b) => {
      const div = document.createElement('div');
      div.className = 'bridge-card';
      div.innerHTML = `
        <div class="bridge-label">${b.from}</div>
        <div class="bridge-quote">“${b.text}”</div>
      `;
      bridgesEl.appendChild(div);
    });
  }

  // Render Full Reference Library
  function renderReference() {
    const query = document.getElementById('ref-search').value.trim().toLowerCase();
    const referenceQuery = query.replace(/[०-९]/g, digit => '०१२३४५६७८९'.indexOf(digit));
    const themeFilter = document.getElementById('ref-theme-select').value;
    const container = document.getElementById('ref-list');
    container.innerHTML = '';

    // A complete reference such as 13.2 finds that verse, not 13.28 as well.
    const exactReference = DATA.shlokas.some((s) => `${s.chapter}.${s.verse}` === referenceQuery);
    const matchesReference = (s) => {
      const reference = `${s.chapter}.${s.verse}`;
      return exactReference ? reference === referenceQuery : reference.startsWith(referenceQuery);
    };

    const results = DATA.shlokas.filter((s) => {
      const matchesTheme = themeFilter === 'all' || String(s.theme) === themeFilter;
      const matchesQuery =
        !query ||
        s.sanskrit.toLowerCase().includes(query) ||
        s.meaning.toLowerCase().includes(query) ||
        s.words.some(({ word, meaning }) => word.includes(query) || meaning.includes(query)) ||
        matchesReference(s) ||
        String(s.id) === referenceQuery;
      return matchesTheme && matchesQuery;
    });

    results.forEach((s) => {
      const card = document.createElement('div');
      card.className = 'ref-card';
      card.innerHTML = `
        <div class="ref-card-top">
          <span class="badge-ref">गीता ${s.ref}</span>
          <button class="copy-mini-btn" data-copy-id="${s.id}">प्रतिलिपि</button>
        </div>
        <div class="sanskrit-verse"></div>
        <dl class="word-list" aria-label="मुख्य शब्दको अर्थ"></dl>
        <div class="meaning-box"><span class="meaning-label">भावार्थ</span>${s.meaning}</div>
        <div class="tip-box"><strong>सम्झने सूत्र:</strong> ${s.tip}</div>
      `;
      window.GitaPada.render(card.querySelector('.sanskrit-verse'), s);
      window.GitaPada.renderWords(card.querySelector('.word-list'), s);
      container.appendChild(card);
    });

    container.querySelectorAll('[data-copy-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const s = DATA.shlokas.find((item) => item.id === Number(btn.getAttribute('data-copy-id')));
        const text = `${s.sanskrit}
(${s.ref})
शब्दार्थ: ${s.words.map(({ word, meaning }) => `${word} = ${meaning}`).join('; ')}
भावार्थ: ${s.meaning}`;
        navigator.clipboard?.writeText(text);
        btn.textContent = 'प्रतिलिपि भयो ✓';
        setTimeout(() => (btn.textContent = 'प्रतिलिपि'), 1500);
      });
    });
  }

  // Presentation Mode
  function openPresentation() {
    presIndex = 0;
    presShlokas = versesForTheme(document.getElementById('ref-theme-select').value);
    document.getElementById('pres-overlay').classList.add('open');
    renderPresentationSlide();
  }

  function renderPresentationSlide() {
    const s = presShlokas[presIndex];
    const themeObj = DATA.themes.find((t) => t.id === s.theme);
    document.getElementById('pres-counter').textContent = `गीता ${s.ref} (${nep(`${presIndex + 1}/${presShlokas.length}`)})`;
    document.getElementById('pres-theme').textContent = themeObj ? themeObj.title : '';
    window.GitaPada.render(document.getElementById('pres-sanskrit'), s);
    window.GitaPada.renderWords(document.getElementById('pres-words'), s);
    document.getElementById('pres-meaning').textContent = s.meaning;
  }

  // Voice Memo Recorder
  async function toggleRecording() { await window.chantStudio.toggleRecording(); }

  // Tab Navigation
  function switchTab(tabName) {
    document.querySelectorAll('.view-panel').forEach((p) => p.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
    document.getElementById(`view-${tabName}`).classList.add('active');
    document.querySelector(`.tab-btn[data-tab="${tabName}"]`).classList.add('active');
    window.scrollTo(0, 0);

    if (tabName === 'schedule') renderSchedule();
    if (tabName === 'reference') renderReference();
  }

  // Event Listeners
  scopeSelect.addEventListener('change', (e) => applyScopeFilter(e.target.value));

  btnModeTrigger.addEventListener('click', () => {
    triggerMode = true;
    revealed = false;
    btnModeTrigger.classList.add('active');
    btnModeFull.classList.remove('active');
    renderFlashcard();
  });

  btnModeFull.addEventListener('click', () => {
    triggerMode = false;
    btnModeFull.classList.add('active');
    btnModeTrigger.classList.remove('active');
    renderFlashcard();
  });

  document.getElementById('btn-reveal').addEventListener('click', () => {
    revealed = true;
    renderFlashcard();
  });

  document.getElementById('btn-prev').addEventListener('click', prevCard);
  document.getElementById('btn-next').addEventListener('click', nextCard);

  document.getElementById('btn-mastered').addEventListener('click', () => {
    const item = filteredShlokas[currentIndex];
    if (masteredIds.has(item.id)) masteredIds.delete(item.id);
    else masteredIds.add(item.id);
    saveMastered();
    renderFlashcard();
  });

  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.getAttribute('data-tab')));
  });

  document.getElementById('btn-record').addEventListener('click', toggleRecording);

  document.getElementById('font-dec').addEventListener('click', () => {
    verseScale = Math.max(0.85, +(verseScale - 0.08).toFixed(2));
    document.documentElement.style.setProperty('--verse-scale', verseScale);
  });
  document.getElementById('font-reset').addEventListener('click', () => {
    verseScale = 1;
    document.documentElement.style.setProperty('--verse-scale', verseScale);
  });
  document.getElementById('font-inc').addEventListener('click', () => {
    verseScale = Math.min(1.4, +(verseScale + 0.08).toFixed(2));
    document.documentElement.style.setProperty('--verse-scale', verseScale);
  });

  document.getElementById('ref-search').addEventListener('input', renderReference);
  document.getElementById('ref-theme-select').addEventListener('change', renderReference);
  document.getElementById('chant-theme-select').addEventListener('change', renderChanting);
  document.getElementById('btn-open-pres').addEventListener('click', openPresentation);
  document.getElementById('btn-close-pres').addEventListener('click', () => {
    document.getElementById('pres-overlay').classList.remove('open');
  });
  document.getElementById('pres-prev').addEventListener('click', () => {
    presIndex = (presIndex - 1 + presShlokas.length) % presShlokas.length;
    renderPresentationSlide();
  });
  document.getElementById('pres-next').addEventListener('click', () => {
    presIndex = (presIndex + 1) % presShlokas.length;
    renderPresentationSlide();
  });

  // A keyboard or slide remote can drive a lecture.
  document.addEventListener('keydown', (e) => {
    if (!document.getElementById('pres-overlay').classList.contains('open')) return;
    const target = { ArrowRight: 'pres-next', PageDown: 'pres-next', ArrowLeft: 'pres-prev', PageUp: 'pres-prev', Escape: 'btn-close-pres' }[e.key];
    if (!target) return;
    e.preventDefault();
    document.getElementById(target).click();
  });

  // PWA Install Prompt Handling
  let deferredPrompt = null;
  const installBtn = document.getElementById('btn-install-pwa');

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    installBtn.classList.add('visible');
  });

  installBtn.addEventListener('click', async () => {
    if (!deferredPrompt) return;
    deferredPrompt.prompt();
    await deferredPrompt.userChoice;
    deferredPrompt = null;
    installBtn.classList.remove('visible');
  });

  // Register Service Worker
  if ('serviceWorker' in navigator) {
    // Show a new version straight away when it arrives just after opening.
    if (navigator.serviceWorker.controller) {
      navigator.serviceWorker.addEventListener('controllerchange', () => {
        if (performance.now() < 15000 && !window.chantStudio.musicOn()) location.reload();
      }, { once: true });
    }
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js', { scope: './' }).catch(error => console.warn('Offline setup failed', error));
    });
  }

  // Initialize App
  initFilters();
  updateProgressUI();
  renderFlashcard();
  renderChanting();
})();
