"""renders/ の絵を tanuki_3d.png と tanuki_3d_around.png にまとめる"""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; o = Image.new('RGB', (1600, 1200))
for i, n in enumerate(('face', 'front', 'side', 'back')): o.paste(Image.open(H / f'renders/around/{n}.png').convert('RGB'), (i % 2 * 800, i // 2 * 600))
o.save(H / 'tanuki_3d_around.png'); Image.open(H / 'renders/final/q.png').convert('RGB').save(H / 'tanuki_3d.png')
