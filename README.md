# blender-cartoon-video-setup

3D cartoon videos made with Python scripts and Blender, run in the background (no window).

## The World Keeper

The main project: a dark cartoon horror series. `CLAUDE.md` holds the plan and the style rules.

- `world_keeper/character_sheet.png`: the boy, full body and four moods
- `world_keeper/character.py`: the code that draws him. Needs `pip install cairocffi`, then run `python3 world_keeper/character.py`
- `world_keeper/globe_logo.json`: the globe on his hoodie (Natural Earth map data, public domain)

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
