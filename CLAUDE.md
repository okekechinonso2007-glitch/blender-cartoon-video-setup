# The World Keeper: instructions for Claude

Dark cartoon horror videos. A boy in a basement spins a world wheel, it lands on a country,
and he tells a true, disturbing story from a place there ("What if you were born here?").

The owner is a beginner working from a phone. Use plain words, explain any technical term once,
keep messages short, and say what you changed and why. Fix small mistakes without asking.
In dictated messages "ward" usually means "world", "zip code" means "zip file" and "cloud code" means "Claude Code".

## What we are making here
A **zip kit** called `world-keeper-kit.zip`. This repository is the workshop; it does not make the finished videos.
Later the owner uploads the zip to a new Claude chat, and the instructions inside make that Claude produce each video.
So the zip must work on its own, for a beginner on a phone, and must not need Blender: everything Blender makes
(the basement) is rendered here and packed in as pictures.

The zip's instructions must make Claude stop and ask the owner for, in this order:
1. which country or topic, or offer a few researched true stories. The story comes first: its country then goes on the wheel,
   and its state and town go on the map
2. OK on the script
3. the **voiceover** file and its **SRT** (a transcript with times; optional if their app has none)
4. the **background music** and any **sound effects** of their own (fall back to the built-in ones if they say skip)
5. OK on the scene pictures
6. OK on the finished video, only after **five reviewers** have checked it (facts, pictures, voice and captions, sound, first-time viewer)

## Decided
- **Shape:** tall, 1080x1920. Keep faces and captions clear of the app buttons (right edge and bottom fifth).
- **The boy is only the hook.** He opens each video so people know the channel: he spins the wheel, it lands on
  the country, the story starts, and he is gone. The story has its own new characters.
- **Opening video:** `world_keeper/opening.py` makes it for any country. **6 seconds in all, never longer:**
  he is already gripping the wheel on the first frame, spins at once, country, map, pin in the town. Viewers scroll away from slow hooks. Keep the big question at the top and the red light on the boy. Its sound is a stand-in until the
  owner gives theirs. They like it, but want the zip's sound **more horrific**.
- **Title question:** "What if you were born... in Japan?" The owner said the question is good.
- **Any country, exact place:** never stop at the country. The map zooms into the state or town (a file in `spots/` says where).
- **Audience: the US. Stories from the whole world** (the owner named Japan, Nigeria, USA, Korea). Mix regions; do not build the channel around one, such as Africa.
- **Name the exact country,** never a group such as "Arab". Stories are about events; never blame a people or a religion.
- **Opening picture:** `world_keeper/opening_scene.png`. The pointer above the wheel picks the country.
- **Story shape:** told to the viewer as "you", in short present-tense lines. New picture every 2 to 3 seconds,
  many close-ups (eyes, hands, feet), one warm light in a dark scene, slow camera moves. Near the end, say what
  really happened, then give the viewer something to search for. This is a structure only: see "Original only".
- **Look:** hand-drawn cartoon. Thick ink outlines, muted colours, tired uneasy faces, warm lamp light
  and deep shadow. Dark and scary, never bright or cosy.
- **The boy:** normal head, messy black hair, round glasses, uneven teeth, black hoodie with a white
  globe logo, dark cargo trousers, sneakers. Slightly creepy but cute. Always draw him with
  `world_keeper/character.py`; never redesign him per scene.
- **Method:** 2D characters and captions drawn in code, 3D room, lighting and camera in Blender.
- **The basement:** one reusable room. Desk and chair, one lamp, bookshelves, maps, pinned flags, and
  the spinning wheel in front of him.
- **Captions:** large, 1 to 4 words at a time, in time with the voice.
- **Voiceover:** the owner makes it in a separate voice app and uploads it. The zip asks for it after the script is approved.
  `voice.py` lines the known words up with the recording; captions, scene lengths and scares follow the voice.
- **Sound:** the owner loves the built-in sound effects: always keep them. The zip asks for the owner's background music (or a mood).
- **Approved:** the Japan bear story draft is the standard for story style, pictures, pace and sound.

## The kit
`make_zip.py` packs it: tools from `world_keeper/`, instructions from `world_keeper/kit/`, stories `japan_1915` and `template`.
After any change, unzip it somewhere clean and try `setup`, `voice`, `pictures` and `render` before sending it.

## Order of work (stop for the owner's OK after each step)
1. Character picture
2. Basement and wheel picture
3. Test of the opening
4. Story style: new characters and places in the same look, as pictures
5. The zip: instructions, tools, sounds, then a full trial run of it

Before showing anything, look at the picture or frames yourself and fix what is wrong.
The zip must carry the same rule: never render a full video before its scene pictures are approved.

## Rules
- **Original only.** Reference videos are for mood and pace. Never copy their characters, scenes, script or wording.
- **True stories.** Check every fact against real sources and list them. Say "reportedly" when it is not proven.
  Never invent quotes, numbers or pronunciations. Treat real victims with respect, and show no gore.
- **This repository is public.** Do not commit the owner's money-story-kit, reference videos or voice files
  unless they say so.

## New style, waiting for the owner's yes (not in the zip yet)
The owner likes the visuals and sound effects but says the **storytelling is not gripping enough**, the camera is poor and there is too little detail. Shown as samples:
`rich.py` (moving camera with depth, round light, fog, fine detail), `style_test.py` (hunter, bear, house) and `whale_test.py` (10-second camera test).
- **The camera has its own mind:** it starts close, hides something, then slowly reveals it, like a calm, wise cameraman. Example: slippers, then along the trail, then the two people.
- **Detail everywhere,** as on the old hunter (they love him: keep his face and scar): rooms, moon, shadows, snow, grass. The bear must not be a plain black shape.
- **Story:** one idea everybody trusts, set up early and broken later; each line makes you need the next.
- Blood on the floor is fine. Real victims: no wounds or dead faces.
- **Do not re-render full videos here:** it wastes the owner's credit. Pictures and short clips only, and only change the zip after they say yes.

## Still open
- Video length: about 75 to 90 seconds, as in the Japan draft the owner liked
- The boy's name
- The owner is testing `world-keeper-kit.zip` in a new chat. Fix what they report, then run `world_keeper/make_zip.py` again
