# Bhagavad Gītā Ślokas — Progressive Web App (PWA)

An offline-capable, mobile-first Progressive Web App containing **31 philosophically and spiritually essential Bhagavad Gītā shlokas** in Devanagari Sanskrit with concise Nepali meanings (*bhāvartha*), rhythmic chanting cadence markers (`|` and `||`), per-verse memorization tips, a built-in voice recorder, a 14-day memorization tracker, and a full-screen presentation mode.

## Included Files
- `index.html` — Main PWA shell and semantic layout
- `styles.css` — Warm manuscript-inspired responsive styling
- `app.js` — Interactive flashcard, swipe, voice memo, tracker, and presentation logic
- `shlokas-data.js` — Complete structured dataset of all 31 shlokas, 7 themes, 14-day schedule, and 6 transition bridges
- `manifest.json` — Web App Manifest configured with app name **Bhagavad Gītā Ślokas** (`standalone` display)
- `sw.js` — Service Worker for full offline caching on mobile devices
- `icons/` — App icons (`icon-192.png`, `icon-512.png`, `apple-touch-icon.png`, `icon.svg`)

## Sattva Intelligence deployment

Serve this directory over HTTPS at the [Bhagavad Gītā Ślokas page](https://lokpokhrel11.github.io/Sattva-Intelligence.ai/bhagavad-gita-slokas/). Its manifest and service worker are scoped to this directory. Open it directly in Safari on iOS or Chrome on Android and use the browser’s Add to Home Screen or Install action. The first online visit installs the offline cache. Progress stays in browser storage and can be exported as JSON. The bundled Noto Devanagari fonts have their license files in `fonts/`.

## Version 2 — memorization lab
New कण्ठस्थ tab: chapter-filtered sequential sessions, new-verse limits, due reviews, five recall modes, typed comparison, self-rated spaced repetition and JSON progress backup/restore. Review intervals are heuristic, not a validated assessment of mastery. Existing 31-verse dataset and legacy progress remain unchanged. The new review records are separate. Full 700-verse corpus is not included; source verification is required before expansion. Serve via HTTPS or localhost for PWA functionality. No server or account is required for progress storage.

## V3 chanting studio
Original synthesized tanpura-style drone (Pa–Sa–Sa–Sa), selectable tonic and volume. Start the drone separately; optionally mix it digitally into microphone recordings. Use headphones to avoid acoustic bleed. Playback and download use the browser's actual recording MIME type. No microphone audio is uploaded by this module. Download before leaving the page; recordings are not automatically archived. Requires HTTPS or localhost, Web Audio and MediaRecorder. Test on target phones before release. The drone is synthetic, not an authentic recorded tanpura.
