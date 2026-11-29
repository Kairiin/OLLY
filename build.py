"""Build index.html (images embedded as data URIs) from index.src.html.

Run from this folder:  python3 build.py
Image references in index.src.html:
  https://meedia.olly.ee/...  -> looked up by file name in small/
  gal/g-*.jpg                 -> gal/
  small/*.jpg                 -> small/
Output must stay under 16 MB for the artifact viewer.
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "index.src.html"), encoding="utf-8").read()


def embed(m):
    ref = m.group(0)
    name = os.path.basename(ref)
    folder = "gal" if ref.startswith("gal/") else "small"
    mime = "image/png" if name.endswith(".png") else "image/jpeg"
    data = open(os.path.join(HERE, folder, name), "rb").read()
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


out = re.sub(r'(?:https://meedia\.olly\.ee/[^")\s]+|gal/g-[^")\s]+|small/[^")\s]+)', embed, src)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
print(f"index.html written, {len(out) / 1e6:.1f} MB")
