"""Single source of truth for every spoken line: timing, speaker, both languages.

`kind` controls the placeholder voice (cartoon gibberish) used when no real
recording exists in vo/<lang>/<id>.wav.  `max` is the longest a real recording
may run before it collides with the next beat of the animation.
"""

# who: husband | wife | stranger | old | aunt | baker | hen | all
LINES = [
    # ---- Scene 1: home (0-10s)
    dict(id="01_wife_lentils", who="wife", start=0.40, dur=1.40, max=1.6, kind="talk",
         en="Here you go, fresh lentils!", ar="تفضّل، عدس طازة!",
         note="Warm, chatty, friendly neighbour tone."),
    dict(id="02_stranger_thanks", who="stranger", start=2.00, dur=1.30, max=1.9, kind="talk",
         en="Thank you, madame!", ar="يسلمو إيديكي يا مدام!",
         note="Polite, slightly nasal, a bit too sweet."),
    dict(id="03_husband_what", who="husband", start=4.90, dur=1.60, max=2.1, kind="yell",
         en="WHAT?! Who is THIS?!", ar="شو؟! مين هيدا؟!",
         note="Explosive shock, big comedic yell."),
    dict(id="04_wife_wait", who="wife", start=7.10, dur=1.00, max=1.2, kind="talk",
         en="Habibi, wait!", ar="حبيبي، استنّى!",
         note="Flustered, trying to calm him."),
    dict(id="05_husband_growl", who="husband", start=8.40, dur=1.30, max=1.5, kind="growl",
         en="Grrrrr...", ar="ممممم... غرررر!",
         note="Low cartoon growl, steam coming out of his ears."),
    # ---- Scene 2: panic & grab (10-20s)
    dict(id="06_stranger_explain", who="stranger", start=10.40, dur=1.40, max=1.5, kind="whimper",
         en="I-I-I can explain...", ar="أ-أ-أنا بشرحلك...",
         note="Shaking, stuttering, terrified."),
    dict(id="07_stranger_bye", who="stranger", start=12.55, dur=0.60, max=0.8, kind="yell",
         en="Bye!", ar="يلّا باي!",
         note="Quick squeak as he bolts."),
    dict(id="08_husband_comeback", who="husband", start=13.30, dur=1.10, max=1.3, kind="yell",
         en="HEY! Come back here!", ar="وقّف! ارجع لهون!",
         note="Furious bellow."),
    dict(id="09_wife_sigh", who="wife", start=16.10, dur=1.20, max=1.6, kind="sigh",
         en="Ya Allah... men!", ar="يا الله... هالرجال!",
         note="Exasperated sigh, eye-roll in the voice."),
    # ---- Scene 3: chase (20-32s)
    dict(id="10_husband_stop", who="husband", start=20.80, dur=1.50, max=1.8, kind="yell",
         en="STOP! Stop right there!", ar="وقّف! وقّف محلّك!",
         note="Shouting while running, out of breath."),
    dict(id="11_stranger_scream", who="stranger", start=23.10, dur=1.30, max=1.5, kind="scream",
         en="AAAAAH!", ar="آآآآآه!",
         note="High-pitched cartoon scream when he looks back."),
    dict(id="12_hen_bawk", who="hen", start=25.50, dur=0.80, max=0.9, kind="hen",
         en="BAWK!", ar="BAWK!", note="Chicken squawk (sound effect, same in both versions)."),
    dict(id="13_husband_hat", who="husband", start=27.90, dur=0.80, max=1.0, kind="yell",
         en="My hat!", ar="طربوشي!",
         note="Surprised, mid-run."),
    dict(id="14_husband_catch", who="husband", start=29.70, dur=1.30, max=1.6, kind="yell",
         en="I'll catch you!", ar="رح إمسكك!",
         note="Determined shout."),
    # ---- Scene 4: the crowd (32-44s)
    dict(id="15_old_why", who="old", start=34.00, dur=1.60, max=1.7, kind="talk",
         en="Why are you chasing him?!", ar="ليش عم تركض وراه؟!",
         note="Old man, raspy, baffled."),
    dict(id="16_aunt_lentils", who="aunt", start=35.80, dur=1.60, max=1.7, kind="talk",
         en="For a handful of lentils?!", ar="عشان كف عدس؟!",
         note="Auntie, dramatic disbelief."),
    dict(id="17_baker_just", who="baker", start=37.60, dur=1.40, max=1.7, kind="talk",
         en="It's just lentils, man!", ar="كف عدس يا زلمة!",
         note="Jolly baker, laughing at him."),
    dict(id="18_husband_pant", who="husband", start=39.40, dur=1.40, max=1.5, kind="pant",
         en="(panting) Huff... huff...", ar="(بيلهث) هه... هه...",
         note="Catching his breath."),
    dict(id="19_husband_ahem", who="husband", start=41.30, dur=0.70, max=1.0, kind="talk",
         en="Ahem.", ar="إحم.",
         note="Clears throat, getting ready to speak wisely."),
    # ---- Scene 5: the proverb (44-54s)
    dict(id="20_husband_proverb", who="husband", start=45.20, dur=6.20, max=7.2, kind="talk",
         en="He who knows, knows... and he who doesn't know says it's just a handful of lentils.",
         ar="اللي بيدري بيدري... واللي ما بيدري كف عدس.",
         note="Slow, wise, dramatic pauses, like a village elder."),
    dict(id="21_old_ohh", who="old", start=47.60, dur=0.60, max=0.8, kind="ohh",
         en="Ohhh!", ar="آآه!", note="Realisation."),
    dict(id="22_aunt_ohh", who="aunt", start=48.80, dur=0.60, max=0.8, kind="ohh",
         en="Ohhh!", ar="آآه!", note="Realisation."),
    dict(id="23_baker_ohh", who="baker", start=50.00, dur=0.60, max=0.8, kind="ohh",
         en="Ohhh!", ar="آآه!", note="Realisation."),
    # ---- Scene 6: final card (54-60s)
    dict(id="24_all_cheer", who="all", start=54.40, dur=1.40, max=1.8, kind="cheer",
         en="Yaaay!", ar="ييييه!", note="Everyone cheers together."),
]

# voice personalities for the placeholder gibberish: base pitch (Hz), formant scale, speed
VOICES = {
    "husband": dict(f0=105, fs=0.88, rate=1.0, rough=0.25),
    "wife": dict(f0=245, fs=1.18, rate=1.15, rough=0.05),
    "stranger": dict(f0=185, fs=1.08, rate=1.25, rough=0.08, vib=0.06),
    "old": dict(f0=120, fs=0.95, rate=0.9, rough=0.35, vib=0.04),
    "aunt": dict(f0=225, fs=1.14, rate=1.1, rough=0.08),
    "baker": dict(f0=135, fs=0.92, rate=1.0, rough=0.15),
    "hen": dict(f0=650, fs=1.6, rate=2.0, rough=0.3),
}

SCENES = [(0, 10), (10, 20), (20, 32), (32, 44), (44, 54), (54, 60)]
