"""The 30-second cut: maps the final video's clock (new seconds) onto the
choreography clock used inside scenes.py (old seconds). Each scene keeps its
key beats but plays a tighter, faster window of the original animation."""

DUR = 30.0
FPS = 24

# (new_start, new_end, old_start, old_end)
SEGMENTS = [
    (0.0, 6.0, 1.2, 8.4),     # 1 husband comes home, shock
    (6.0, 11.0, 10.3, 16.3),  # 2 stranger panics, grabs lentils, runs; husband chases
    (11.0, 16.0, 21.5, 27.5), # 3 street chase, look-back, hen jump
    (16.0, 21.0, 32.0, 38.0), # 4 the crowd: "for a handful of lentils?!"
    (21.0, 26.0, 44.0, 51.5), # 5 the proverb
    (26.0, 30.0, 54.0, 60.0), # 6 proverb card
]
SCENE_STARTS = [s[0] for s in SEGMENTS]
LOCATION_CUTS = [11.0, 16.0, 26.0]  # iris-wipe transitions (house->street->crowd->card)


def new_to_old(t):
    for a, b, oa, ob in SEGMENTS:
        if a <= t < b or (b == DUR and t >= b):
            return oa + (min(t, b) - a) * (ob - oa) / (b - a)
    return SEGMENTS[-1][3]


def old_to_new(t):
    """None if that moment of the old animation was cut."""
    for a, b, oa, ob in SEGMENTS:
        if oa <= t < ob:
            return a + (t - oa) * (b - a) / (ob - oa)
    return None
