# "اللي بيدري بيدري واللي ما بيدري كف عدس" — 60 s vertical cartoon (EN + AR)

| File | What it is |
|---|---|
| `lebanese_proverb_en.mp4`, `lebanese_proverb_ar.mp4` | Finished videos: flat modern cartoon, 720x1280, 30 s, spoken & lip-synced dialogue |
| `voice_script.md` | Every spoken line, timing, max length, both languages, file names for recording |
| `ai_video_prompts.md` | Pixar-quality route: character sheet + shot prompts for AI video tools |

## Rebuild
```bash
./make_video.sh          # voices -> frames -> both mp4s (about 2 minutes)
./make_video.sh ar       # one language only
STYLE=paper ./make_video.sh  # paper cut-out look instead (STYLE=clay: shaded 3D-ish look)
```
Needs Python 3 with Pillow (with libraqm), numpy, scipy, plus ffmpeg.

## Spoken voices
English: `python3 make_tts.py` (Kokoro neural TTS; model files from the kokoro-onnx GitHub release into `_models/`).
Arabic: `python3 make_tts_ar.py` (espeak-ng, fully vowelled Lebanese lines in `ar_spoken.py`), or the
higher-quality `make_tts_ar_neural.py` (setup steps in that file). Output goes to `vo_tts/<lang>/`.

## Add your own recordings
Record the lines in `voice_script.md` into `vo/en/` and `vo/ar/` (e.g. `vo/ar/20_husband_proverb.m4a`),
then run `./make_video.sh`. Mouths lip-sync to your recordings automatically; missing lines keep
the cartoon placeholder voice.

## Use AI-generated (Pixar-like) shots instead
Put clips in `ai_clips/s1.mp4 … s5.mp4` and run `python3 assemble_ai.py en` / `ar`
(`--clip-audio` keeps the AI tool's own dialogue). See `ai_video_prompts.md`.

## Code
`dialogue.py` (lines & timing) · `build_audio.py` (voices, lip-sync data, music, sfx) ·
`timeline.py` (30 s cut) · `paper.py` / `paper_bg.py` (flat + paper cut-out characters & sets) · `gfx.py` / `bg.py` (clay look) · `scenes.py` (animation & captions) · `render_all.py`
