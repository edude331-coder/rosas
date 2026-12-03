# Export chosen Photos-library images to private/photos as full-size JPEGs (no metadata).
import sys, os
from PIL import Image, ImageOps
import pillow_heif
pillow_heif.register_heif_opener()
L = os.path.expanduser("~/Pictures/Photos Library.photoslibrary")
picks, outdir = sys.argv[1], sys.argv[2]
for line in open(picks):
    i, pk, uuid, d, fn, date, w, h, st, ders = line.rstrip("\n").split("|")
    cands = [f"{L}/resources/derivatives/{d}/{uuid}_1_102_o.jpeg", f"{L}/originals/{d}/{fn}", f"{L}/resources/derivatives/{d}/{uuid}_1_105_c.jpeg"]
    src = next(c for c in cands if os.path.exists(c))
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.thumbnail((2400, 2400), Image.LANCZOS)
    out = f"{outdir}/c{int(i):03d}.jpg"
    im.save(out, quality=90)
    print(i, os.path.basename(src)[-14:], im.size)
