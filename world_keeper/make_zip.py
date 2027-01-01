"""Packs world-keeper-kit.zip from this workshop.  python3 make_zip.py"""
import glob, os, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = 'character props world folk scene stage rich sets opening voice mixer make'.split(); K = 'world-keeper-kit/'
files = [(f'{t}.py', f'tools/{t}.py') for t in TOOLS] + [(f, 'tools/' + f) for f in ('countries.json', 'globe_logo.json')] + [(f, 'tools/' + f) for d in ('flags', 'maps', 'fonts', 'room') for f in sorted(glob.glob(f'{d}/*', root_dir=HERE))]
files += [('whale_test.py', 'tools/camera_example.py')]
files += [(f'kit/{f}', f) for f in sorted(os.listdir(HERE + '/kit'))] + [(f'stories/{s}', f'stories/{s}') for s in ('japan_1915/scenes.py', 'japan_1915/story.md', 'japan_1915/VOICE_SCRIPT.txt', 'template/scenes.py')]
out = os.path.join(HERE, '..', 'world-keeper-kit.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for a, b in files: z.write(os.path.join(HERE, a), K + b)
print(len(files), 'files,', round(os.path.getsize(out) / 1e6, 1), 'MB')
