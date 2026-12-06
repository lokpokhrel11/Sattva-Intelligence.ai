(() => {
  'use strict';

  function lines(verse) {
    return [...verse.cadence.matchAll(/([^|]+)(\|{1,2})/g)].map(([, text, pause], i) => ({
      text: text.trim(),
      pause: pause.length === 1 ? '' : i === 3 ? '॥' : '।'
    }));
  }

  function render(target, verse) {
    const longer = verse.chapter === 2 && [20, 22].includes(verse.verse) ||
      verse.chapter === 11 && verse.verse === 32;
    const meter = document.createElement('span');
    meter.className = 'pada-meter';
    meter.lang = 'ne';
    meter.textContent = longer ? 'त्रिष्टुभ्-वर्ग · ११ अक्षर प्रति पाद' : 'अनुष्टुप् · ८ अक्षर प्रति पाद';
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

  window.GitaPada = {lines, render};
})();
