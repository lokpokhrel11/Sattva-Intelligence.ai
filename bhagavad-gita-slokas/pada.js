(() => {
  'use strict';

  function lines(verse) {
    return [...verse.cadence.matchAll(/([^|]+)(\|{1,2})/g)].map(([, text, pause], i) => ({
      text: text.trim(),
      pause: pause.length === 1 ? '' : i === 3 ? '॥' : '।'
    }));
  }

  // Split a pāda into written syllables; a final consonant stays with the vowel before it.
  // Guru: long vowel, anusvāra, visarga, a closing consonant, or a cluster following.
  function syllables(text) {
    const pattern = /(?:[क-ह]्)*[क-ह][ािीुूृॄॢेैोौ]?[ंःँ]?(?:[क-ह]्(?![क-ह]))?ऽ?|[अ-औॠ][ंःँ]?(?:[क-ह]्(?![क-ह]))?ऽ?/gu;
    const found = [...text.matchAll(pattern)];
    let end = 0;
    return found.map((match, i) => {
      const before = text.slice(end, match.index);
      end = match.index + match[0].length;
      const cluster = /^[क-ह]्[क-ह]/u.test(found[i + 1]?.[0] || '');
      return { text: match[0], before, guru: cluster || /[ंःँआईऊॠएऐओऔाीूॄेैोौ]|्ऽ?$/u.test(match[0]) };
    });
  }

  function metre(verse) {
    const longer = ['2.7', '2.20', '2.22', '2.70', '11.32', '15.15'].includes(`${verse.chapter}.${verse.verse}`);
    return longer ? 'त्रिष्टुभ्-वर्ग, ११ अक्षर प्रति पाद' : 'अनुष्टुप्, ८ अक्षर प्रति पाद';
  }

  // Key words in the order of the verse, with sandhi undone, and their Nepali meanings.
  function renderWords(target, verse) {
    target.replaceChildren(...verse.words.map(({ word, meaning }) => {
      const row = document.createElement('div');
      const term = document.createElement('dt');
      const gloss = document.createElement('dd');
      term.textContent = word;
      term.lang = 'sa';
      gloss.textContent = meaning;
      row.append(term, gloss);
      return row;
    }));
  }

  function render(target, verse) {
    const meter = document.createElement('span');
    meter.className = 'pada-meter';
    meter.lang = 'ne';
    meter.textContent = metre(verse);
    const rows = lines(verse).map(({text, pause}, index) => {
      const row = document.createElement('span');
      row.className = 'pada-line';
      if (index === 2) row.classList.add('pada-second-half');
      row.lang = 'sa';
      row.textContent = text + pause;
      return row;
    });
    target.replaceChildren(meter, ...rows);
  }

  window.GitaPada = {lines, syllables, metre, render, renderWords};
})();
