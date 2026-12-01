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
| 1 | 0:00.40 | wife | 1.6s | Here you go, fresh lentils! | تفضّل، عدس طازة! | Warm, chatty, friendly neighbour tone. | `01_wife_lentils.wav` |
| 2 | 0:02.00 | stranger | 1.9s | Thank you, madame! | يسلمو إيديكي يا مدام! | Polite, slightly nasal, a bit too sweet. | `02_stranger_thanks.wav` |
| 3 | 0:04.90 | husband | 2.1s | WHAT?! Who is THIS?! | شو؟! مين هيدا؟! | Explosive shock, big comedic yell. | `03_husband_what.wav` |
| 4 | 0:07.10 | wife | 1.2s | Habibi, wait! | حبيبي، استنّى! | Flustered, trying to calm him. | `04_wife_wait.wav` |
| 5 | 0:08.40 | husband | 1.5s | Grrrrr... | ممممم... غرررر! | Low cartoon growl, steam coming out of his ears. | `05_husband_growl.wav` |
| 6 | 0:10.40 | stranger | 1.5s | I-I-I can explain... | أ-أ-أنا بشرحلك... | Shaking, stuttering, terrified. | `06_stranger_explain.wav` |
| 7 | 0:12.55 | stranger | 0.8s | Bye! | يلّا باي! | Quick squeak as he bolts. | `07_stranger_bye.wav` |
| 8 | 0:13.30 | husband | 1.3s | HEY! Come back here! | وقّف! ارجع لهون! | Furious bellow. | `08_husband_comeback.wav` |
| 9 | 0:16.10 | wife | 1.6s | Ya Allah... men! | يا الله... هالرجال! | Exasperated sigh, eye-roll in the voice. | `09_wife_sigh.wav` |
| 10 | 0:20.80 | husband | 1.8s | STOP! Stop right there! | وقّف! وقّف محلّك! | Shouting while running, out of breath. | `10_husband_stop.wav` |
| 11 | 0:23.10 | stranger | 1.5s | AAAAAH! | آآآآآه! | High-pitched cartoon scream when he looks back. | `11_stranger_scream.wav` |
| 13 | 0:27.90 | husband | 1.0s | My hat! | طربوشي! | Surprised, mid-run. | `13_husband_hat.wav` |
| 14 | 0:29.70 | husband | 1.6s | I'll catch you! | رح إمسكك! | Determined shout. | `14_husband_catch.wav` |
| 15 | 0:34.00 | old | 1.7s | Why are you chasing him?! | ليش عم تركض وراه؟! | Old man, raspy, baffled. | `15_old_why.wav` |
| 16 | 0:35.80 | aunt | 1.7s | For a handful of lentils?! | عشان كف عدس؟! | Auntie, dramatic disbelief. | `16_aunt_lentils.wav` |
| 17 | 0:37.60 | baker | 1.7s | It's just lentils, man! | كف عدس يا زلمة! | Jolly baker, laughing at him. | `17_baker_just.wav` |
| 18 | 0:39.40 | husband | 1.5s | (panting) Huff... huff... | (بيلهث) هه... هه... | Catching his breath. | `18_husband_pant.wav` |
| 19 | 0:41.30 | husband | 1.0s | Ahem. | إحم. | Clears throat, getting ready to speak wisely. | `19_husband_ahem.wav` |
| 20 | 0:45.20 | husband | 7.2s | He who knows, knows... and he who doesn't know says it's just a handful of lentils. | اللي بيدري بيدري... واللي ما بيدري كف عدس. | Slow, wise, dramatic pauses, like a village elder. | `20_husband_proverb.wav` |
| 21 | 0:47.60 | old | 0.8s | Ohhh! | آآه! | Realisation. | `21_old_ohh.wav` |
| 22 | 0:48.80 | aunt | 0.8s | Ohhh! | آآه! | Realisation. | `22_aunt_ohh.wav` |
| 23 | 0:50.00 | baker | 0.8s | Ohhh! | آآه! | Realisation. | `23_baker_ohh.wav` |
| 24 | 0:54.40 | all | 1.8s | Yaaay! | ييييه! | Everyone cheers together. | `24_all_cheer.wav` |

Example: the husband's proverb in Arabic goes to `video/vo/ar/20_husband_proverb.wav`.
