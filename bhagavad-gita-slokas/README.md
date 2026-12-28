# Bhagavad Gītā Ślokas — Progressive Web App (PWA)

An offline-capable, mobile-first Progressive Web App containing **108 selected Bhagavad Gītā ślokas from all 18 chapters** in Devanagari Sanskrit with concise Nepali meanings (*bhāvartha*), rhythmic chanting cadence markers (`|` and `||`), per-verse memorization tips, a built-in voice recorder, a 51-day memorization tracker, and a full-screen presentation mode.

## Included Files
- `index.html` — Main PWA shell and semantic layout
- `styles.css` — Responsive styling after nīlapatra manuscripts (gold on indigo), with light and dark themes
- `app.js` — Interactive flashcard, swipe, voice memo, tracker, and presentation logic
- `shlokas-data.js` — Complete structured dataset of all 108 ślokas, 10 themes, 51-day schedule, and 9 transition bridges
- `manifest.json` — Web App Manifest configured with app name **Bhagavad Gītā Ślokas** (`standalone` display)
- `sw.js` — Service Worker for full offline caching on mobile devices
- `icons/` — App icons (`icon-192.png`, `icon-512.png`, `apple-touch-icon.png`, `icon.svg`)

## Sattva Intelligence deployment

Serve this directory over HTTPS at the [Bhagavad Gītā Ślokas page](https://lokpokhrel11.github.io/Sattva-Intelligence.ai/bhagavad-gita-slokas/). Its manifest and service worker are scoped to this directory. Open it directly in Safari on iOS or Chrome on Android and use the browser’s Add to Home Screen or Install action. The first online visit installs the offline cache. Progress stays in browser storage and can be exported as JSON. The bundled Noto Devanagari fonts have their license files in `fonts/`.

## Version 2 — memorization lab
New कण्ठस्थ tab: chapter-filtered sequential sessions, new-verse limits, due reviews, five recall modes, typed comparison, self-rated spaced repetition and JSON progress backup/restore. Review intervals are heuristic, not a validated assessment of mastery. Review records and flashcard progress use separate local-storage keys. Serve via HTTPS or localhost for PWA functionality. No server or account is required for progress storage.

## V3 chanting studio
Original synthesized tanpura-style drone (Pa–Sa–Sa–Sa), selectable tonic and, except on iPhones, volume. Start the drone separately; optionally mix it digitally into microphone recordings. Use headphones to avoid acoustic bleed. Playback and download use the browser's actual recording MIME type. No microphone audio is uploaded by this module. Download before leaving the page; recordings are not automatically archived. Requires HTTPS or localhost, Web Audio and MediaRecorder. Test on target phones before release. The drone is synthetic, not an authentic recorded tanpura.

## V3.1 philosophical selection

The 19 additions cover defined gaps in the first 31 verses. The selection follows the argument of the text where possible, pairing 2.55 with the existing question at 2.54, 2.62 with its continuation at 2.63, and 12.14 with the existing 12.13. Chapter 1 remains the narrative setting for this anthology. All original verse IDs and storage keys are preserved, and days 15–22 extend the existing study plan.

| Gap | Added references and rationale |
| --- | --- |
| Metaphysics and steadiness of judgment | 2.16 distinguishes sat and asat. 2.55 defines the person of steady wisdom. 2.62–63 give the sequence from sustained attention and attachment to anger and the loss of discernment. |
| Action and learning | 3.9 frames action in terms of yajña. 3.19 states the discipline of unattached duty. 4.34 sets out humility, inquiry, and service as ways of approaching knowledge. |
| Meditation and devotion in action | 6.26 gives a concrete instruction for returning the wandering mind. 7.19 links knowledge with taking refuge. 8.7 joins remembrance with action, and 12.14 continues the portrait of a dear devotee. |
| Divine presence and the cosmic form | 9.4 holds together immanence and transcendence. 10.20 locates the divine Self in all beings. 11.32 introduces Time in the universal form. |
| Field, nature, and the individual | 13.2 distinguishes the field from its knower. 14.5 names the three guṇas and their binding role. 15.7 relates the individual living being to the senses, mind, and prakṛti. |
| Speech and deliberation | 17.15 articulates the discipline of speech. 18.63 invites full consideration before action and provides a counterpoint to the anthology’s existing conclusion at 18.66. |

The Sanskrit of each new verse was checked against the [IIT Kanpur Gita Supersite](https://www.gitasupersite.iitk.ac.in/srimad?language=dv&field_chapter_value=13&field_nsutra_value=2) and [the Sanskrit verse dataset at a pinned revision](https://github.com/gita/gita/blob/c6fce39595445768876ddbb8d1268a9c935e1d2b/data/verse.json), disregarding punctuation, line wrapping, and speaker labels. The app follows those sources in numbering the field-and-knower verse 13.2. The Nepali glosses and rehearsal cues were written for the app.

## V4 selection of 108

All 50 earlier verses, their IDs and saved progress are kept. IDs 51–108 add 50 verses from the 100-verse recitation PDF and eight others: 2.3, 3.42, 13.8, 14.26, 15.6, 16.1, 18.20 and 18.73. Three PDF verses are left out because a neighbouring verse carries the same point: 7.3, 8.5 and 9.2. Days 23–51 extend the schedule. Theme 10 frames the text through Arjuna's question and his final answer.

All verses were compared with the pinned verse dataset above, ignoring punctuation, spacing and nasal spelling. In 18.66 the reading is now त्वा, as in the dataset and the PDF. In 8.7 the app keeps असंशयम्; the PDF source also records असंशयः. Chapter 13 follows the 35-verse numbering.

The chanting list and lecture (प्रवचन) mode can each be limited to one theme, shown in the order of the text.

## Key words

Each verse has `words`: three or four key words in verse order, with sandhi undone, and short Nepali meanings. They are shown wherever the verse is opened, and search covers them. They were written for this app and should be read by Lok before teaching from them.

## Guided recitation

`pacer.js` lights each syllable in turn in the स्वर पाठ tab. A laghu syllable lasts one mātrā and a guru two, with rests after each pāda and each half. The mātrā is 380, 280 or 200 ms. These speeds are practical starting points, not tempos fixed by the tradition. The optional music is two original synthesized files in `audio/`: a tanpura, and the tanpura with a slow flute line on the notes of Bhūpālī. They play through an ordinary audio element, because iPhones mute or drop Web Audio in home-screen apps. The service worker answers byte-range requests, which Safari needs for sound.

## Pāda-by-pāda reading

Practice, chanting, reference, presentation, and revealed recall each display four metrical quarters. A small gap separates the two halves. The 102 anuṣṭubh verses have eight syllables per pāda. Verses 2.7, 2.20, 2.22, 2.70, 11.32 and 15.15 have eleven and are labeled as belonging to the triṣṭubh family. Some break points display sandhi resolved across a pāda boundary for recitation. The running Sanskrit remains the basis for copying and typed recall.
