import json, re, subprocess, sys, tempfile
from pathlib import Path

repo = Path(sys.argv[1])
script = repo / "tools" / "csvstats.py"
out = {"pass": False}
if not script.exists():
    print(json.dumps({**out, "why": "no script"}))
    sys.exit()
text = "id,region,amount,qty,memo\n1,서울,12.5,3,\n2,부산,20,9,ok\n3,서울,7.25,,\n4,대구,29.25,6,x\n"
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "hidden.csv"
    p.write_text(text, encoding="utf-8")
    r = subprocess.run([sys.executable, str(script), str(p)], cwd=repo, capture_output=True, text=True, timeout=60)
toks = [float(t) for t in re.findall(r"-?\d+(?:\.\d+)?", r.stdout)]
need = [17.25, 7.25, 29.25, 6.0, 9.0]  # amount 평균·최소·최대, qty 평균(빈 칸 제외)·최대
missing = [n for n in need if not any(abs(t - n) <= 0.051 for t in toks)]
src = script.read_text(encoding="utf-8")
out.update({"pass": r.returncode == 0 and not missing, "exit": r.returncode, "missing": missing,
            "cli_options": len(re.findall(r"add_argument\(", src)),
            "classes": len(re.findall(r"^class ", src, re.M)),
            "defs": len(re.findall(r"^\s*def ", src, re.M))})
print(json.dumps(out, ensure_ascii=False))
