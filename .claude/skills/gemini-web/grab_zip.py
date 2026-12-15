"""Take a zip that Claude in Chrome (Brave) downloaded - no Save window, nobody needed at the laptop.
Brave saves it complete but under the name <uuid>.tmp, so it is found by its exact size (the page tells it: window.__z.size).
Usage: python -I grab_zip.py <size in bytes> <episode folder> [seconds to wait]   -> *.png to images/, *.wav to audio/
"""
import sys
import time
import zipfile
from pathlib import Path

size, ep, wait = int(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 60
dl, end = Path.home() / "Downloads", time.time() + wait
while True:
    hits = [f for f in dl.iterdir() if f.suffix in (".tmp", ".zip") and f.stat().st_size == size and zipfile.is_zipfile(f)]
    if hits:
        break
    if time.time() > end:
        raise SystemExit(f"no zip of {size} bytes in Downloads after {wait} s")
    time.sleep(1)
z = zipfile.ZipFile(max(hits, key=lambda f: f.stat().st_mtime))
if z.testzip():
    raise SystemExit("zip is damaged")
for n in z.namelist():
    if "/" in n or "\\" in n or not n.endswith((".png", ".wav")):
        raise SystemExit(f"unexpected file in zip: {n}")
    d = ep / ("audio" if n.endswith(".wav") else "images")
    d.mkdir(parents=True, exist_ok=True)
    z.extract(n, d)
    print("  saved", d.name + "/" + n)
