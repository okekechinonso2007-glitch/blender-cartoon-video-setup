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
Run `python3 tools/make.py render STORY OUT.mp4 --music ...`. It works for about 4 minutes, then stops. **Run the same command again until it says FINISHED**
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
2. **Picture checker.** Looks at every frame on every sheet. Hands, eyes, hats, doubled or floating parts, cut-off faces, things overlapping? Does each character look
   the same every time? Right clothes, houses and objects for that place and year? Does each picture show what the words say? Is it dark and uneasy, but clear on a phone?
3. **Voice and caption checker.** Reads the measured results and runs `look` with FROM and TO around the scares. Do the captions say what the voice says, spelled right?
   Do they stay clear of faces, the right edge and the bottom fifth? Does each scare land on its word?
4. **Sound checker.** Cannot hear, so works from the measurements and the effects written in `STORY`. Is the voice clear above everything? Does each effect fit its picture?
   Is there silence before the biggest scare? Is the owner's own music in it? Says plainly what the owner must listen to.
5. **First-time viewer.** An American who knows nothing about this and is about to scroll away. Does something happen in the first second? Is each step clear without
   explanation? Where does it get slow or confusing? Does the ending land? Names the weakest scene.

Fix every FIX, render again (only the changed scenes are made again), run `review` again, and let the reviewers who found faults look again. At most three rounds.
If a fix needs new words from the owner's voice, do not change it silently: ask them.
Then tell the owner in five short lines, one for each reviewer: what was checked, what was fixed, and honestly what is still not perfect.
Say that the reviewers are you checking your own work in five ways, not real people.

Use two of them early as well, because it saves the owner work: the **fact checker and first-time viewer before step 2** is shown, and the **picture checker before step 5** is shown.

## For the Japan story
It is already written, drawn and timed, so at step 2 send its `VOICE_SCRIPT.txt`, and continue from there. Its facts were only checked from search summaries:
open the pages listed in `stories/japan_1915/story.md` and correct anything wrong before asking for the speech.

## Writing
- The opening is automatic: "What if you were born... in COUNTRY? TOWN. YEAR." It lasts about 6 seconds. Never make it longer. The boy is only
  this hook: he never appears in the story.
- Speak to "you", in the present tense, in very short lines. Simple American English. 75 to 90 seconds in all, about 170 to 200 words.
- Shape: who and where you are (2 lines) → a small wrong thing → it gets worse → the thing everybody trusts fails → the worst moment, told with silence,
  a sound or a detail → what it cost → what really happened afterwards → "This really happened. Search for ..."
- Every line gets its own picture, changing every 2 to 4 seconds. 20 to 26 scenes.
- **True.** Never invent names, quotes, numbers or pronunciations. Say "reportedly" when it is not proven. "You" is invented, but what happens around you is real.
- **No gore.** Show loss with things left behind (empty shoes, candles going out). Treat real victims with respect.
- **Original only.** Never copy another channel's characters, scenes, script or wording.

## Drawing
Copy `stories/template` to a new folder such as `stories/london_1952`. Read its `scenes.py`, then `stories/japan_1915/scenes.py`: 25 finished scenes
to learn from and borrow from. Then write the new `scenes.py`: `SPOT`, the cast, one function for each picture, and `STORY`.
- `SPOT`: country, state, town, year. Names of states must be the ones in `tools/maps`; the error message lists them. A town that is not known needs `lat` and `lon`.
  For the United Kingdom use England, Scotland, Wales or Northern Ireland. `wheel` may be a list of 12 countries, but is normally left out.
- `STORY`: one line per scene: picture, words, seconds, effects. How to write them is explained above `STORY` in the Japan file.
  Captions are 1 to 4 words each. Effects: hit bighit hush wind growl roar breath swipe crash shot fire scratch heart thunder rain creak knock whisper water bell.
  `hush@word` makes everything silent just before that moment: use it before the biggest scare. `hold=1` keeps a picture a second after its last word.
  `dread=.3` to `1.2` is how strong the built-in music is.
- A picture is drawn on a 1080 by 1920 page, 0,0 at the top left: `lit(paint(back, middle, front), lights, ambient)`. Each layer is a function that draws with cairo.
  Later layers are nearer, and the camera slowly pushes in by itself.
- `K.t` is the seconds since the scene began: use it to move things. **Every scene must move**: blinking, breathing, flicker, snow, smoke, something creeping closer.
- `cue('breaks', 1.3)` is the moment the voice says "breaks". Tie the scare to the word.
- Ready to use: `person` (head and shoulders), `figure` (whole body, walks), `spec` (makes a new person), `bear`, `paw`, `planks`, `pine`, `candle`, `candles`,
  `fire`, `over_snow`, `last_eyes`, `fur`, `part` (a shape with shadow, light and ink line), `smooth`, `rough`, `ellipse`, `fill`, `stroke`.
- **Look:** thick black ink lines, muted brown, grey and dull blue, **one warm light** in a dark scene, deep shadow, tired uneasy faces. Never bright, never cosy.
  New characters for each story, suited to the place and the year, never caricatures. Always draw them from their `spec` so they never change.
- Mix close-ups (eyes, hands, feet, objects) with wide shots. Avoid two similar pictures in a row.
- Keep faces and the main thing between y = 250 and 1350: captions sit at y = 1480, and the phone app covers the bottom fifth and the right edge.

## Check before showing anything
Look at the sheets and frames with your own eyes. Is every picture clear at a glance? Hands, eyes and hats in the right place? Anything cut off, floating or overlapping?
Captions readable and not on a face? Too dark to see on a phone? Does the scare land on its word? Fix it first, then show it.
You cannot hear. Say so, and ask the owner to listen for anything too loud or too quiet.
