"""Assemble les six cumulus rendus par Cycles dans un atlas 2x3."""
from PIL import Image
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'game', 'assets')
a = Image.new('RGBA', (2048, 1920))
for i in range(6): a.paste(Image.open(f'/tmp/cloud_{i}.png'), ((i % 2) * 1024, (i // 2) * 640))
a.save(OUT + '/clouds.webp', quality=86, method=4, exact=True); print(os.path.getsize(OUT + '/clouds.webp') // 1024, 'Ko')
l = Image.open(OUT + '/leaves.png'); l.save(OUT + '/leaves.webp', quality=88, method=4, exact=True); print(os.path.getsize(OUT + '/leaves.webp') // 1024, 'Ko')
