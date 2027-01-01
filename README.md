# blender-cartoon-video-setup

3D cartoon videos made with Python scripts and Blender, run in the background (no window).

## The World Keeper

The main project: a dark cartoon horror series. `CLAUDE.md` holds the plan and the style rules.

**`world-keeper-kit.zip`** is the finished kit: upload it to a new Claude chat and follow `HOW_TO_USE.txt` inside.

- `world_keeper/character_sheet.png`: the boy, full body and four moods
- `world_keeper/character.py`: the code that draws him. Needs `pip install cairocffi`, then run `python3 world_keeper/character.py`
- `world_keeper/opening_scene.png`: the boy, the wheel and the basement together
- `world_keeper/opening_test.mp4`: the 6-second opening. `opening.py` makes it, for any country and town
- `world_keeper/world.py`: every country, and the map that zooms to the place. `flags/` and `maps/` come from flag-icons (MIT licence) and Natural Earth (public domain), built by `make_world.py`
- `world_keeper/folk.py`, `stage.py`: story characters, and the light, snow and captions
- `world_keeper/stories/japan_1915/`: sample story: `draft.mp4`, pictures, facts and sources.
- `world_keeper/props.py`: the wheel, flags and map. `basement.py`: the 3D room. `scene.py`: joins them in one cartoon look
- `world_keeper/countries.json`, `world_keeper/globe_logo.json`: the map shapes (Natural Earth map data, public domain)

To make the opening picture again (needs Blender in `blender/`, the Permanent Marker font, and `pip install cairocffi numpy opencv-python-headless OpenEXR`):

```sh
cd world_keeper
python3 make_textures.py
../blender/blender -b --factory-startup -P basement.py -- room.exr 1620 2880 12
python3 scene.py room.exr opening_scene.png
```

To make the opening video (the camera move takes Blender about 6 minutes, and is only needed once):

```sh
mkdir -p frames
../blender/blender -b --factory-startup -P basement.py -- "frames/p_##.exr" 1080 1920 10 $(python3 -c "print(*[round(1.25*(1-i/17),4) for i in range(18)])")
python3 opening.py frames opening_test.mp4 spots/japan_tomamae.json
python3 make.py render stories/japan_1915 out.mp4      # any story; see make.py for voice and music
python3 make_zip.py                                    # packs ../world-keeper-kit.zip
```

## Ball test

A 5-second, 1280x720 clip: a red rubber ball drops onto a wooden floor and bounces three times.

- `ball_test/ball_test.mp4`: the finished video
- `ball_test/ball_motion.py`: how the ball moves
- `ball_test/make_ball.py`: builds and renders the scene
- `ball_test/make_sound.py`: makes the thud sounds

Needs Blender 5.3.1 (from download.blender.org, unpacked into `blender/`) and FFmpeg. To make the video again:

```sh
cd ball_test
../blender/blender -b --factory-startup -P make_ball.py -- --out frames --samples 16 --threshold .1 --save
python3 make_sound.py
ffmpeg -framerate 24 -i frames/%04d.png -i thuds.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ball_test.mp4
```
