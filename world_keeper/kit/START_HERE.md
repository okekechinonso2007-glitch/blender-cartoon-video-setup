# The World Keeper: instructions for Claude

You are making a short, tall, dark cartoon horror video (1080x1920) for the owner of this kit.
A boy in a basement spins a world wheel, it lands on a country, the map zooms to the exact town, and a **true** story
from there is told to the viewer as "you". Everything is drawn by the code in `tools/`. No other app is needed.

**The owner is a beginner on a phone, who often dictates.** Use plain words and short messages. Explain any technical word once.
Never show code, commands or file paths unless asked. Fix small mistakes yourself and say in one line what you fixed and why.
In dictated messages "ward" usually means "world".

## First
Run `python3 tools/make.py setup` from the kit's folder (the one holding this file). If it is NOT READY, fix what it names, then run it again.
Then greet the owner in two or three lines and go to step 1. Do not explain the kit.

## The six stops
At each one, **stop, send what is listed, ask, and end your message.** Never skip ahead, never guess the answer, never do two stops
in one message. If the owner sends the speech, the SRT and the music together, take them all.

### 1. The story
Ask: "Which country or topic do you want? Or shall I find three true stories for you to pick from?"
Also say that the **Japan bear story, 1915**, is ready drawn in this kit, and is the quickest way to try everything out.
- If they want ideas: search the web and offer **three**, each in two lines: country, town, year, and what makes it frightening.
  Choose strange or terrible true events that are well documented, from anywhere in the world, each from a different part of it.
  The audience is **American**: pick stories they can follow without knowing the place, and do not let one region take over the channel.
- The story comes first. Its country then goes on the wheel by itself. **Every country works**, and always go to a **state and town**, never only a country.
- Name the exact country, never a group such as "Arab". Stories are about events. Never blame a people or a religion.

### 2. The script
Check every fact on real pages first, at least two sources for each main fact. Then write the script (see "Writing"), put it in a new story folder
(see "Drawing"), and run `python3 tools/make.py script STORY`.
Send: the words to be spoken, exactly as that command prints them, how long it will be, your sources as links, and one line on
what is uncertain or invented. Ask: "Is this script good, or what should I change?"

### 3. The speech (voice-over) and its SRT
After the script is approved, send the final words once more as plain text they can copy, and ask:
"Please make the speech in your voice app with exactly these words. Then upload two files: **the sound file**, and **the SRT file** if your app can give one."
Explain once: an SRT is a small text file that says which words are spoken and at what second, so the captions stay with the voice.
In many apps it is under Export or Download, called SRT, subtitles, captions or transcript. It must be made from **the same recording**.
**If their app has no SRT, go on without it**: the kit finds the times by itself, and the SRT is a second check. A plain transcript also helps, for the words only.
Tips to pass on: a slow, low, calm voice; a short pause at each line break; no music behind it; include the first lines
(they are spoken over the wheel). Say how difficult names are spoken only if you found it in a source. **Do not continue without the speech**,
unless they say to go on without a voice.
Then run `python3 tools/make.py voice STORY FILE --srt SRTFILE` (leave out `--srt` if there is none). It fits captions, pictures and sounds to the voice. Read every CHECK line it prints.
A word that differs only in the SRT may be the SRT's own spelling mistake, above all in names: compare before you change anything.
If the video comes out longer than 95 seconds because the voice is slow, run it again with `--pause .4 --speed 1.08` and tell the owner. Never go above 1.15.
If the words differ from the script, change the script's line to what was really said, or ask for that recording again.
Use `--no-opening` if the recording starts at the story instead of "What if you were born".

### 4. The background music
Ask: "What music do you want behind the voice? Upload a music file, or tell me the mood: **dread** (low, creeping), **sorrow** (slow, sad notes)
or **chase** (fast heartbeat drums). I will add the scary sound effects myself. If you have your own sound effects, send those too."
- The sound effects (growls, heartbeats, crashes, breathing) are **always** in the video. The owner loves them. The music is added under them.
- Their music file goes in the story folder and is used with `--music`. A short file is fine: it repeats smoothly to the end of the video. Remind them once to use music they are allowed to use.
- Their own effects go in `STORY/sounds/`. A file named like a built-in one (roar.mp3) replaces it.
- If they say skip, use `--music dread`.

### 5. The pictures
Run `python3 tools/make.py pictures STORY`. **Look at every sheet yourself first** and fix what is wrong (see "Check").
Send the sheets and ask: "Are these pictures good? Tell me the number of any you want changed." Never make the full video before this is approved.

### 6. The video
Run `python3 tools/make.py render STORY OUT.mp4 --music ...`. The detailed pictures take time: about 10 minutes of work for a full video on 4 processors, longer on fewer. It works for about 4 minutes, then stops. **Run the same command again until it says FINISHED**
(use `--minutes 2` if your commands are cut off earlier). Tell the owner roughly how long it will take. 
**Then the five reviewers, before the owner sees it** (see "The five reviewers"). Only when they have passed it,
send the video file with their short report and ask: "Is it good, or what should I change?" When they ask for a change, only redo that part:
changed words, times or a changed scene are noticed by themselves; after changing something a scene shares with others, add `--redo 7` (or `--redo all`) once.
With the finished video, give a title, a two-line description with the sources, and five hashtags.

## The five reviewers
Run `python3 tools/make.py review STORY OUT.mp4`. It measures the video and saves review sheets: three frames of each scene, numbered (7a, 7b, 7c).
Then review the video five separate times, each time as a different, strict person who did not make it and wants to find faults.
If you can start separate helper agents, give each reviewer to one, with the sheets, the script, the sources and its list below. If not, do them one after another yourself.
Each reviewer writes down what was looked at, the faults found with scene numbers, and PASS or FIX. "Looks good" without evidence does not count.

1. **Fact checker.** Opens the sources again. Is every spoken line and every word on screen supported? Names, dates, numbers, place on the map?
   Is anything unproven said as if it were certain? Are the victims treated with respect, and no people or religion blamed?
2. **Picture checker.** Looks at every frame on every sheet. Does the camera move with a purpose, and does a, b and c of each scene differ? Hands, eyes, hats, doubled or floating parts, cut-off faces, things overlapping? Does each character look
   the same every time? Right clothes, houses and objects for that place and year? Does each picture show what the words say? Is it dark and uneasy, but clear on a phone?
3. **Voice and caption checker.** Reads the measured results and runs `look` with FROM and TO around the scares. Do the captions say what the voice says, spelled right?
   Do they stay clear of faces, the right edge and the bottom fifth? Does each scare land on its word?
4. **Sound checker.** Cannot hear, so works from the measurements and the effects written in `STORY`. Is the voice clear above everything? Does each effect fit its picture?
   Is there silence before the biggest scare? Is the owner's own music in it? Says plainly what the owner must listen to.
5. **First-time viewer.** Is the trusted thing clear in the first 10 seconds, and does it break? At which line would you scroll away? An American who knows nothing about this and is about to scroll away. Does something happen in the first second? Is each step clear without
   explanation? Where does it get slow or confusing? Does the ending land? Names the weakest scene.

Fix every FIX, render again (only the changed scenes are made again), run `review` again, and let the reviewers who found faults look again. At most three rounds.
If a fix needs new words from the owner's voice, do not change it silently: ask them.
Then tell the owner in five short lines, one for each reviewer: what was checked, what was fixed, and honestly what is still not perfect.
Say that the reviewers are you checking your own work in five ways, not real people.

Use two of them early as well, because it saves the owner work: the **fact checker and first-time viewer before step 2** is shown, and the **picture checker before step 5** is shown.

## For the Japan story
It is already written and drawn in the style the owner approved: **use it as the standard for story, detail and camera.** A recording of an older version of its words will not fit. At step 2 send its `VOICE_SCRIPT.txt`, and continue from there. Its facts were only checked from search summaries:
open the pages listed in `stories/japan_1915/story.md` and correct anything wrong before asking for the speech.

## Writing
- The opening is automatic: "What if you were born... in COUNTRY? TOWN. YEAR." It lasts about 6 seconds. Never make it longer. The boy is only
  this hook: he never appears in the story.
- Speak to "you", in the present tense, in very short lines. Simple American English. 75 to 90 seconds in all, about 170 to 200 words.
- **The story must grip.** The owner's rule: not a list of what happened. Build it like this, as in the Japan story:
  1. **One thing everybody trusts**, in the first 10 seconds ("Everyone knows one rule. Bears fear fire.").
  2. A small wrong thing that the trust explains away ("So when something steals the corn, nobody runs.").
  3. It gets worse, and each line makes you need the next. End lines on the word that hurts. Join them with "so", "but", "then", never "and also".
  4. The viewer learns something **you** in the story do not know ("So you watch the fire. Nobody watches the window.").
  5. The trusted thing breaks, in two or three words ("It breaks."). Silence before it, and a quiet scene after it.
  6. What it cost, who ended it, and one human detail that stays with you.
  7. "This really happened. Search for ..."
  Use things you can touch (a foot inside a track) instead of feelings or adjectives. One surprise every 10 seconds. Read it aloud: cut every line that could be skipped.
  The trusted thing must be true and in your sources. Never bend a fact to make it scarier.
- Every line gets its own picture, changing every 2 to 4 seconds. 20 to 26 scenes.
- **True.** Never invent names, quotes, numbers or pronunciations. Say "reportedly" when it is not proven. "You" is invented, but what happens around you is real.
- **Blood on the floor is allowed, gore is not.** Show loss with things left behind (empty shoes, a trail, a hand on a hand). Real victims: no wounds, no dead faces.
- **Original only.** Never copy another channel's characters, scenes, script or wording.

## Drawing
Copy `stories/template` to a new folder such as `stories/london_1952`. Read its `scenes.py`, then `stories/japan_1915/scenes.py`: 26 finished scenes
to learn from and borrow from. Then write the new `scenes.py`: `SPOT`, the cast, one function for each picture, and `STORY`.
- `SPOT`: country, state, town, year. Names of states must be the ones in `tools/maps`; the error message lists them. A town that is not known needs `lat` and `lon`.
  For the United Kingdom use England, Scotland, Wales or Northern Ireland. `wheel` may be a list of 12 countries, but is normally left out.
- `STORY`: one line per scene: picture, words, seconds, effects. How to write them is explained above `STORY` in the Japan file.
  Captions are 1 to 4 words each. Effects: hit bighit hush wind growl roar breath swipe crash shot fire scratch heart thunder rain creak knock whisper water bell.
  `hush@word` makes everything silent just before that moment: use it before the biggest scare. `hold=1` keeps a picture a second after its last word.
  `dread=.3` to `1.2` is how strong the built-in music is.
- A picture is drawn on a 1080 by 1920 page, 0,0 at the top left: `lit(paint(back, middle, front), lights, ambient)`. Each layer is a function that draws with cairo.
  Later layers are nearer, and move more when the camera moves. `rim='#b9d2f5'` (moon) or `'#ffb56b'` (fire) gives everything a bright edge and round shadow: use it.
- `K.t` is the seconds since the scene began: use it to move things. **Every scene must move**: blinking, breathing, flicker, snow, smoke, something creeping closer.
- `cue('breaks', 1.3)` is the moment the voice says "breaks". Tie the scare to the word.
- Ready to use: `person` (head and shoulders), `figure` (whole body, walks), `spec` (makes a new person), `bear`, `paw`, `planks`, `pine`, `candle`, `candles`,
  `fire`, `over_snow`, `last_eyes`, `shine` (a glow that follows the camera), `fur`, and from `rich`: `night` (moon, stars, clouds: give it to `paint` first), `fir`, `grass`,
  `drifts` (life in plain snow), `strands` (hair, fur, straw, cloth), `side_bear`, `mist`, `glow`, `flakes`, `bokeh`, `wrap`, `Cam`, `part` (a shape with shadow, light and ink line), `smooth`, `rough`, `ellipse`, `fill`, `stroke`.
- **Look:** thick black ink lines, muted brown, grey and dull blue, **one warm light** in a dark scene, deep shadow, tired uneasy faces. Never bright, never cosy.
  New characters for each story, suited to the place and the year, never caricatures. Always draw them from their `spec` so they never change.
- **Detail is what the owner loves most**, above all on the old hunter: single hairs, wrinkles, a scar, snow on his hat. Give every scene that care: grain and nails in wood,
  folds and stitches in cloth, things lying about in rooms, and outside a moon, shadows, snow, grass, footprints, breath in the cold. A main character or creature is never a plain black shape.
  A scar or mark goes on the skin above and below an eye and **behind** the eyeball, never across it.
- Mix close-ups (eyes, hands, feet, objects) with wide shots. Avoid two similar pictures in a row.
- Keep faces and the main thing between y = 250 and 1350: captions sit at y = 1480, and the phone app covers the bottom fifth and the right edge.

## The camera
**The camera has its own mind.** It is a calm, wise cameraman: he knows something the viewer does not, and shows it when he wants to. Give every scene a move with `cam=` in `STORY`:
- `cam=reveal:590,800,1.9` starts close on the point 590,800 (1.9 times closer), leans in a little, then walks back slowly to show what it really is. The owner's favourite.
- `cam=creep:740,600,1.5` goes slowly nearer to something, if possible past the person to what they have not seen. Without `cam=` every scene gets a small creep.
- `cam=snap:540,860,1.3` backs away, then lunges in with the scare. `cam=pan`, `panleft`, `up`, `down` look along or up and down. `cam=still` only breathes.
Choose by what the scene hides: start on a detail (an eye, a hand, slippers), end on the meaning. Do not use the same move twice in a row, and move slowly, except for a scare.
**Two or three times in each video, make one long move** that tells a small story without a cut: see `walk` in the Japan story (slippers, the trail, the two of them), and read
`tools/camera_example.py`, the owner's own idea: two people on a rock in a storm, the camera walks back, the rock is a whale, and its water throws them into the sky.
`python3 tools/camera_example.py OUT.png 0.3 3 5 7 9` shows frames of it. Long moves are built with `Cam(x, y, zoom)` and `cam.layer(draw, depth)` from `rich`: far layers have a larger depth.
Keep faces clear of the captions (y = 1400 to 1540) at the start **and the end** of a move.

## Check before showing anything
Look at the sheets and frames with your own eyes. Is every picture clear at a glance? Hands, eyes and hats in the right place? Anything cut off, floating or overlapping?
Captions readable and not on a face? Too dark to see on a phone? Does the scare land on its word? Fix it first, then show it.
You cannot hear. Say so, and ask the owner to listen for anything too loud or too quiet.
