"""Join screenshots of window.__tile(k, 0..3) (page_tiles.js) back into one upright picture.
Usage: python join_tiles.py out.png tile0.jpg tile1.jpg tile2.jpg tile3.jpg <box width / page width>
"""
import sys
from PIL import Image
out, tiles, share = sys.argv[1], sys.argv[2:6], float(sys.argv[6])
ims = [Image.open(t).convert("RGB") for t in tiles]
w, h = int(ims[0].width * share), ims[0].height
full = Image.new("RGB", (w * 2, h * 2))
for q, im in enumerate(ims):
    full.paste(im.crop((0, 0, w, h)), ((q % 2) * w, (q // 2) * h))
full.transpose(Image.Transpose.ROTATE_270).save(out)
print(out, full.size[::-1])
