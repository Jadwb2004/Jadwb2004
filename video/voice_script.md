# Voice script: "اللي بيدري بيدري واللي ما بيدري كف عدس"

Record each line as its own audio file named exactly as in the **File** column and drop it in
`video/vo/en/` (English) or `video/vo/ar/` (Arabic). Any format works (wav, mp3, m4a, ogg, flac).
Then run `./make_video.sh` and the video is rebuilt with your voices and with mouths lip-synced
to your recordings. Any line you skip keeps its cartoon placeholder voice.

**Keep each take under the Max length.** Longer takes are trimmed. Silence before and after is cut automatically.

## Cast

- **husband**: Abu Khalil, the husband: chubby, red tarboush, big mustache. Deep, booming, hot-tempered but lovable.
- **wife**: Um Khalil, the wife: warm, chatty, a little dramatic.
- **stranger**: The stranger: tall, skinny, bowler hat, nervous. Higher, nasal voice that cracks when scared.
- **old**: Old man in the street: raspy grandpa voice.
- **aunt**: Auntie in the street: loud, theatrical.
- **baker**: The baker: jolly, laughing.
- **all**: Everyone together (husband, wife, stranger).
- **hen**: Sound effect only. No recording needed.

If you use an AI voice tool (e.g. ElevenLabs), pick one voice per character and reuse it for every line.
For the Arabic version, ask for a *Lebanese* accent; the lines are written in Lebanese dialect.

## Lines

| # | Time | Who | Max length | English | Arabic (Lebanese) | Direction | File |
|---|------|-----|-----|---------|-------------------|-----------|------|
| 1 | 0:00.15 | wife | 1.5s | Here you go, fresh lentils! | تفضّل، عدس طازة! | Warm, chatty, friendly neighbour tone. | `01_wife_lentils.wav` |
| 2 | 0:02.85 | husband | 1.9s | WHAT?! Who is THIS?! | شو؟! مين هيدا؟! | Explosive shock, big comedic yell. | `03_husband_what.wav` |
| 3 | 0:04.95 | wife | 1.0s | Habibi, wait! | حبيبي، استنّى! | Flustered, trying to calm him. | `04_wife_wait.wav` |
| 4 | 0:06.10 | stranger | 1.2s | I-I-I can explain... | أ-أ-أنا بشرحلك... | Shaking, stuttering, terrified. | `06_stranger_explain.wav` |
| 5 | 0:07.85 | stranger | 0.7s | Bye! | يلّا باي! | Quick squeak as he bolts. | `07_stranger_bye.wav` |
| 6 | 0:08.55 | husband | 1.3s | HEY! Come back here! | وقّف! ارجع لهون! | Furious bellow. | `08_husband_comeback.wav` |
| 7 | 0:11.15 | husband | 1.4s | STOP! Stop right there! | وقّف! وقّف محلّك! | Shouting while running, out of breath. | `10_husband_stop.wav` |
| 8 | 0:12.55 | stranger | 1.1s | AAAAAH! | آآآآآه! | High-pitched cartoon scream when he looks back. | `11_stranger_scream.wav` |
| 10 | 0:17.15 | old | 1.6s | Why are you chasing him?! | ليش عم تركض وراه؟! | Old man, raspy, baffled. | `15_old_why.wav` |
| 11 | 0:18.85 | aunt | 1.6s | For a handful of lentils?! | عشان كف عدس؟! | Auntie, dramatic disbelief. | `16_aunt_lentils.wav` |
| 12 | 0:21.35 | husband | 4.5s | He who knows, knows... and he who doesn't know says it's just a handful of lentils. | اللي بيدري بيدري... واللي ما بيدري كف عدس. | Wise and deliberate, like a village elder (but must fit 4.5 s). | `20_husband_proverb.wav` |
| 13 | 0:26.30 | all | 1.5s | Yaaay! | ييييه! | Everyone cheers together. | `24_all_cheer.wav` |

Example: the husband's proverb in Arabic goes to `video/vo/ar/20_husband_proverb.wav`.
