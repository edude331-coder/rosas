import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
P = sys.argv[1]
m = json.load(open(f"{P}/private/manifest.json"))
items = [(pid, cap) for ch in m["chapters"] for pid, cap in ch["photos"]]
items += [(pid, "alt") for pid in m["alternates"]]
cols, tw, th, cap_h = 5, 300, 380, 34
rows = (len(items)+cols-1)//cols
sheet = Image.new("RGB", (cols*tw, rows*(th+cap_h)), (255, 240, 244))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 20)
fs = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 16)
for n, (pid, cap) in enumerate(items):
    im = Image.open(f"{P}/private/photos/{pid}.jpg"); im.thumbnail((tw-8, th-8))
    x, y = (n % cols)*tw, (n//cols)*(th+cap_h)
    sheet.paste(im, (x+(tw-im.width)//2, y+4+(th-8-im.height)//2))
    lab = f"{n+1}" if cap != "alt" else f"alt {n+1}"
    d.rectangle([x+6, y+6, x+16+12*len(lab), y+32], fill=(176, 35, 79))
    d.text((x+11, y+7), lab, fill="white", font=f)
    d.text((x+8, y+th+4), cap[:34], fill=(90, 20, 45), font=fs)
sheet.save(f"{P}/private/picks_contact_sheet.jpg", quality=82)
print(sheet.size, len(items))
