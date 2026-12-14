#!/usr/bin/env python3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
subprocess.run(["python3", "gen.py"], cwd=ROOT, check=True)
t = (ROOT / "template.html").read_text(encoding="utf-8")
b = (ROOT / "base.js").read_text(encoding="utf-8")
assert t.count("/*__BASE__*/") == 1, "Placeholder /*__BASE__*/ not found"
out = t.replace("/*__BASE__*/", b)
(ROOT / "index.html").write_text(out, encoding="utf-8")
print(f"Built index.html ({len(out)} chars)")
