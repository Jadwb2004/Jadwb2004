"""Regenerates voice_script.md from dialogue.py (so the script always matches the animation timing)."""
from dialogue import LINES

CAST = {
    "husband": "Abu Khalil, the husband: chubby, red tarboush, big mustache. Deep, booming, hot-tempered but lovable.",
    "wife": "Um Khalil, the wife: warm, chatty, a little dramatic.",
    "stranger": "The stranger: tall, skinny, bowler hat, nervous. Higher, nasal voice that cracks when scared.",
    "old": "Old man in the street: raspy grandpa voice.",
    "aunt": "Auntie in the street: loud, theatrical.",
    "baker": "The baker: jolly, laughing.",
    "all": "Everyone together (husband, wife, stranger).",
    "hen": "Sound effect only. No recording needed.",
}


def ts(x):
    return f"{int(x // 60)}:{x % 60:05.2f}"


out = ["# Voice script: \"اللي بيدري بيدري واللي ما بيدري كف عدس\"", "",
       "Record each line as its own audio file named exactly as in the **File** column and drop it in",
       "`video/vo/en/` (English) or `video/vo/ar/` (Arabic). Any format works (wav, mp3, m4a, ogg, flac).",
       "Then run `./make_video.sh` and the video is rebuilt with your voices and with mouths lip-synced",
       "to your recordings. Any line you skip keeps its cartoon placeholder voice.", "",
       "**Keep each take under the Max length.** Longer takes are trimmed. Silence before and after is cut automatically.", "",
       "## Cast", ""]
for k, v in CAST.items():
    out.append(f"- **{k}**: {v}")
out += ["", "If you use an AI voice tool (e.g. ElevenLabs), pick one voice per character and reuse it for every line.",
        "For the Arabic version, ask for a *Lebanese* accent; the lines are written in Lebanese dialect.", "",
        "## Lines", "",
        "| # | Time | Who | Max length | English | Arabic (Lebanese) | Direction | File |",
        "|---|------|-----|-----|---------|-------------------|-----------|------|"]
for i, l in enumerate(LINES, 1):
    if l["who"] == "hen":
        continue
    out.append(f"| {i} | {ts(l['start'])} | {l['who']} | {l['max']:.1f}s | {l['en']} | {l['ar']} | {l['note']} | `{l['id']}.wav` |")
out += ["", "Example: the husband's proverb in Arabic goes to `video/vo/ar/20_husband_proverb.wav`.", ""]
open("voice_script.md", "w").write("\n".join(out))
print("voice_script.md written")
