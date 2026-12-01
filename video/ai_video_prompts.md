# Pixar-quality version: AI video prompts

The built-in renderer gives a stylized cartoon. For true Pixar-like 3D, generate the
five story shots with an AI video tool (Google Veo 3, Kling 2.x, Runway Gen-4, Sora, Hailuo…),
then let `assemble_ai.py` crop them to 9:16, add the caption boxes in both languages, the final
proverb card, and the voices and music.

## Workflow (gets consistent characters)

1. **Make the character sheet first.** Generate one still image per character with the prompts below
   (any image model: Midjourney, Imagen, GPT-image, Flux). Keep the best one of each.
2. **Generate every shot image-to-video** (or with "character reference") using those stills.
   This keeps the same faces and costumes across scenes. Always ask for **9:16 vertical**.
3. **Never ask for on-screen text.** AI video tools garble letters. The captions are added later.
4. Download the clips as `ai_clips/s1.mp4` … `ai_clips/s5.mp4`. If a scene needs two
   shorter clips (e.g. Veo makes 8 s clips), name them `s1a.mp4`, `s1b.mp4` and they're joined in order.
5. Run:
   ```bash
   python3 assemble_ai.py en            # uses our voices/music (vo/en recordings or placeholders)
   python3 assemble_ai.py ar
   python3 assemble_ai.py en --clip-audio   # keep the dialogue the AI tool generated (e.g. Veo 3) + our music
   ```
   Output: `lebanese_proverb_ai_en.mp4` / `lebanese_proverb_ai_ar.mp4`.

Scene lengths the assembler fits to (30 s cut): **s1 6 s, s2 5 s, s3 5 s, s4 5 s, s5 5 s**, then our 4 s
animated proverb card. Clips that are a little short are slowed slightly; anything left over is a
held frame. Longer clips are trimmed.

## Style line (append to every prompt)

> 3D animated feature-film style like Pixar, soft global illumination, warm saturated colors,
> expressive cartoon faces with big eyes, squash-and-stretch comedic acting, shallow depth of field,
> vertical 9:16 composition, no text, no subtitles, no logos.

## Character sheet (image prompts)

**Abu Khalil, the husband:** short, round, chubby Lebanese man in his 50s, big bushy black
mustache, rosy cheeks, red tarboush (fez) with black tassel, green vest over cream shirt, brown baggy
sherwal trousers, brown shoes, hot-tempered but lovable. Full body, neutral pose, plain background.

**Um Khalil, the wife:** cheerful plump Lebanese woman in her 40s, dark brown hair in a bun with a
red flower, green eyes, pink dress with a cream apron, holding a blue bowl full of orange and green
lentils. Full body, plain background.

**The stranger:** very tall, skinny, nervous man, oversized nose, blue eyes, black bowler hat with
red band, blue suit and red tie, long thin legs. Full body, plain background.

**Street crowd:** an old man with a white mustache and brown beret in a purple vest; an auntie
with an orange headscarf and teal dress; a jolly baker in white chef's hat and apron.

## Shot prompts

**s1 (6 s): coming home.** Cozy traditional Lebanese house interior, arched window, stone
walls, colorful bunting, patterned rug. The wife cheerfully hands the tall stranger a bowl of
lentils while they chat. The husband walks in through the doorway carrying a grocery bag with
bread and vegetables, stops dead, his eyes bulge comically, he drops the bag, his face turns red and
steam puffs from his ears. Quick snap zoom on his shocked face. Medium-wide shot.
*Dialogue (Veo 3):* wife: "Here you go, fresh lentils!" / stranger: "Thank you, madame!" /
husband: "WHAT?! Who is THIS?!"

**s2 (5 s): the grab.** Same room. The stranger trembles, knees knocking, sweat drops flying,
his bowler hat hopping on his head. In panic he grabs a handful of lentils from the wife's bowl
(lentils spray everywhere) and sprints out the door in a cartoon dash with a dust puff. The furious
husband shakes his fists, then runs after him. The wife is left alone, shrugs, and rolls her eyes.
*Dialogue:* stranger: "I-I-I can explain… Bye!" / husband: "HEY! Come back here!" / wife: "Ya Allah… men!"

**s3 (5 s): the chase.** Sunny old Lebanese village street, sandstone houses with red-tile
roofs, arched windows with colored shutters, flowerpots on balconies, mountains behind. Tracking
shot alongside them: the skinny stranger runs in front clutching lentils that trail behind him; the
round husband chases him, red-faced, fist raised. A chicken runs across and the husband leaps over
it; his tarboush flies off and lands back on his head. Comedic speed and dust clouds.
*Dialogue:* husband: "STOP! Stop right there!" … "My hat!" … "I'll catch you!" / stranger screams.

**s4 (5 s): "for a handful of lentils?!"** Same street, static camera. The stranger disappears
far in the distance. Three villagers on the sidewalk (old man, auntie, baker) wave their arms
in disbelief at the husband, who skids to a stop, bends over panting with sweat, then straightens
up and adjusts his tarboush.
*Dialogue:* old man: "Why are you chasing him?!" / auntie: "For a handful of lentils?!" /
baker: "It's just lentils, man!"

**s5 (5 s): the proverb.** Slow push-in on the husband in the street, golden light behind him
like a wise village elder. He raises one finger and delivers his line calmly. The villagers listen
puzzled, then one by one their faces light up with understanding and they nod.
*Dialogue:* husband: "He who knows, knows… and he who doesn't know says it's just a handful of lentils."

## Notes

- Keep it tasteful: the scene is played as a misunderstanding. Nothing romantic or suggestive is shown.
- Veo 3 can generate the English dialogue directly. For Lebanese Arabic dialogue, record or
  generate the lines from `voice_script.md` into `vo/ar/` and assemble without `--clip-audio`.
