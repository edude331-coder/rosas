"""Build docs/: resize photos, encrypt photos + text with AES-GCM.
The key lives only in private/key.txt and in the link (#fragment), never in the repo."""
import base64, io, json, os, secrets, shutil, sys
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

P = sys.argv[1]
priv, out = f"{P}/private", f"{P}/docs"
keyf = f"{priv}/key.txt"
if not os.path.exists(keyf):
    open(keyf, "w").write(base64.urlsafe_b64encode(secrets.token_bytes(16)).decode().rstrip("="))
k = open(keyf).read().strip()
aes = AESGCM(base64.urlsafe_b64decode(k + "=" * (-len(k) % 4)))
shutil.rmtree(f"{out}/d", ignore_errors=True)
os.makedirs(f"{out}/d")

def enc(data, name):
    iv = secrets.token_bytes(12)
    open(f"{out}/d/{name}", "wb").write(iv + aes.encrypt(iv, data, None))

def webp(im, edge, q):
    im = im.copy(); im.thumbnail((edge, edge), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6); return b.getvalue()

man = json.load(open(f"{priv}/manifest.json"))
content = json.load(open(f"{priv}/content.json"))
n, chapters, total = 0, [], 0
for ch in man["chapters"]:
    items = []
    for pid, cap in ch["photos"]:
        n += 1
        im = Image.open(f"{priv}/photos/{pid}.jpg").convert("RGB")
        avg = im.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
        t, l = webp(im, 960, 74), webp(im, 1800, 80)
        enc(t, f"{n:02d}t"); enc(l, f"{n:02d}l"); total += len(t)
        items.append({"n": n, "cap": cap, "r": round(im.height / im.width, 4), "c": "#%02x%02x%02x" % avg})
    chapters.append({"title": ch["title"], "sub": ch["sub"], "photos": items})
content["chapters"] = chapters
if man.get("note"):
    pid, cap = man["note"]; n += 1
    im = Image.open(f"{priv}/photos/{pid}.jpg").convert("RGB")
    avg = im.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    enc(webp(im, 960, 76), f"{n:02d}t"); enc(webp(im, 1800, 82), f"{n:02d}l")
    content["note"] = {"n": n, "cap": cap, "r": round(im.height / im.width, 4), "c": "#%02x%02x%02x" % avg}
enc(json.dumps(content, ensure_ascii=False).encode(), "c")
import re
html = open(f"{out}/index.html").read()
html = re.sub(r'var BUILD="[^"]*";', 'var BUILD="%s";' % secrets.token_hex(4), html)
open(f"{out}/index.html", "w").write(html)
print(f"{n} photos, thumbs total {total/1e6:.2f} MB")
print("KEY", k)
