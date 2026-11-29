"""Build the app.
  dist/app.html  - page fragment (used for the hosted Artifact preview)
  index.html     - standalone page; open it directly or host it anywhere (GitHub Pages, Netlify)
Usage: python3 scripts/build.py"""
import json, pathlib, random, re
root = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((root / "data/sample.json").read_text())
random.seed(7)
pool = [w for w in d["works"] if w["t"] and 30 <= len(w["t"]) <= 115 and "<" not in w["t"]]
random.shuffle(pool)
bg, seen = [], set()
for w in pool:
    if w["v"] in seen and len(seen) < 30: continue
    seen.add(w["v"])
    bg.append({"t": w["t"], "v": w["v"] or "", "y": w["y"], "a": [a[0] for a in w["a"][:3]]})
    if len(bg) == 48: break
src = (root / "src/app.html").read_text()
frag = src.replace("/*BG_PAPERS*/[]", json.dumps(bg, ensure_ascii=False, separators=(",", ":")))
(root / "dist").mkdir(exist_ok=True)
(root / "dist/app.html").write_text(frag)
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
style_reset = "<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n"
body_start = frag.index("<canvas")
(root / "index.html").write_text(head + style_reset + frag[:body_start] + "</head>\n<body>\n" + frag[body_start:] + "\n</body>\n</html>\n")
print("bg papers", len(bg))
