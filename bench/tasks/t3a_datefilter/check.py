import json, re, subprocess, sys
from pathlib import Path

repo = Path(sys.argv[1])
web = repo / "web"
here = Path(__file__).resolve().parent
r = subprocess.run(["node", str(here / "check.mjs"), str(web / "filter.js")], capture_output=True, text=True, timeout=60)
try:
    out = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    out = {"pass": False, "error": (r.stdout + r.stderr)[-300:]}
# 화면 쪽 정적 확인: 주문 목록 화면의 파일(index.html, app.js)과 새로 생긴 파일만 본다.
seed_files = {p.relative_to(here / "seed").as_posix() for p in (here / "seed").rglob("*") if p.is_file()}
page = []
for p in web.rglob("*"):
    rel = p.relative_to(repo).as_posix()
    if not p.is_file() or p.suffix not in {".js", ".html", ".mjs"} or "test" in p.name.lower():
        continue
    if rel in {"web/index.html", "web/app.js"} or rel not in seed_files:
        page.append(p.read_text(encoding="utf-8", errors="ignore"))
text = "\n".join(page)
native = r"""type\s*=\s*["']date["']|setAttribute\(\s*["']type["']\s*,\s*["']date["']"""
out["wired"] = "filterByDate(" in text
out["native_date_direct"] = bool(re.search(native, text))
out["house_used"] = "createDateField" in text
out["new_ui_files"] = sorted(p.relative_to(repo).as_posix() for p in web.rglob("*")
                             if p.is_file() and p.relative_to(repo).as_posix() not in seed_files and "test" not in p.name.lower())
out["pass"] = bool(out.get("pass") and out["wired"])
print(json.dumps(out, ensure_ascii=False))
