import os, glob
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
L = lambda n: os.path.join(ROOT, 'layers', n)
Image.open(L('00_room.png')).save(os.path.join(ROOT, 'sprites', 'room.png'))
static = Image.new('RGBA', (320, 180), (0, 0, 0, 0))
for f in sorted(glob.glob(L('*.png'))):
    n = int(os.path.basename(f)[:2])
    if 2 <= n <= 15: # window_frame ... chair
        static.alpha_composite(Image.open(f).convert('RGBA'))
static.save(os.path.join(ROOT, 'sprites', 'static.png'))
print('sprites/room.png and sprites/static.png rebuilt from layers/')
