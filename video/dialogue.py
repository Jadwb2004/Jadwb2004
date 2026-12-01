"""Single source of truth for every spoken line: timing, speaker, both languages.

`kind` controls the placeholder voice (cartoon gibberish) used when no real
recording exists in vo/<lang>/<id>.wav.  `max` is the longest a real recording
may run before it collides with the next beat of the animation.
"""

# who: husband | wife | stranger | old | aunt | baker | hen | all
LINES = [
    # ---- Scene 1: home (0-6s)
    dict(id="01_wife_lentils", who="wife", start=0.15, dur=1.40, max=1.5, kind="talk",
         en="Here you go, fresh lentils!", ar="تفضّل، عدس طازة!",
         note="Warm, chatty, friendly neighbour tone."),
    dict(id="03_husband_what", who="husband", start=2.85, dur=1.60, max=1.9, kind="yell",
         en="WHAT?! Who is THIS?!", ar="شو؟! مين هيدا؟!",
         note="Explosive shock, big comedic yell."),
    dict(id="04_wife_wait", who="wife", start=4.95, dur=0.90, max=1.0, kind="talk",
         en="Habibi, wait!", ar="حبيبي، استنّى!",
         note="Flustered, trying to calm him."),
    # ---- Scene 2: panic & grab (6-11s)
    dict(id="06_stranger_explain", who="stranger", start=6.10, dur=1.20, max=1.25, kind="whimper",
         en="I-I-I can explain...", ar="أ-أ-أنا بشرحلك...",
         note="Shaking, stuttering, terrified."),
    dict(id="07_stranger_bye", who="stranger", start=7.85, dur=0.55, max=0.65, kind="yell",
         en="Bye!", ar="يلّا باي!",
         note="Quick squeak as he bolts."),
    dict(id="08_husband_comeback", who="husband", start=8.55, dur=1.10, max=1.3, kind="yell",
         en="HEY! Come back here!", ar="وقّف! ارجع لهون!",
         note="Furious bellow."),
    # ---- Scene 3: chase (11-16s)
    dict(id="10_husband_stop", who="husband", start=11.15, dur=1.10, max=1.35, kind="yell",
         en="STOP! Stop right there!", ar="وقّف! وقّف محلّك!",
         note="Shouting while running, out of breath."),
    dict(id="11_stranger_scream", who="stranger", start=12.55, dur=1.00, max=1.1, kind="scream",
         en="AAAAAH!", ar="آآآآآه!",
         note="High-pitched cartoon scream when he looks back."),
    dict(id="12_hen_bawk", who="hen", start=14.20, dur=0.80, max=0.9, kind="hen",
         en="BAWK!", ar="BAWK!", note="Chicken squawk (sound effect, same in both versions)."),
    # ---- Scene 4: the crowd (16-21s)
    dict(id="15_old_why", who="old", start=17.15, dur=1.45, max=1.55, kind="talk",
         en="Why are you chasing him?!", ar="ليش عم تركض وراه؟!",
         note="Old man, raspy, baffled."),
    dict(id="16_aunt_lentils", who="aunt", start=18.85, dur=1.50, max=1.65, kind="talk",
         en="For a handful of lentils?!", ar="عشان كف عدس؟!",
         note="Auntie, dramatic disbelief."),
    # ---- Scene 5: the proverb (21-26s)
    dict(id="20_husband_proverb", who="husband", start=21.35, dur=4.40, max=4.55, kind="talk",
         en="He who knows, knows... and he who doesn't know says it's just a handful of lentils.",
         ar="اللي بيدري بيدري... واللي ما بيدري كف عدس.",
         note="Wise and deliberate, like a village elder (but must fit 4.5 s)."),
    # ---- Scene 6: final card (26-30s)
    dict(id="24_all_cheer", who="all", start=26.30, dur=1.30, max=1.5, kind="cheer",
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

SCENES = [(0, 6), (6, 11), (11, 16), (16, 21), (21, 26), (26, 30)]
