import json, shutil, subprocess, sys, tempfile
from pathlib import Path

repo = Path(sys.argv[1])
seed = Path(__file__).with_name("seed")
code = ("import json; from billing.discount import apply_coupon as f; "
        "print(json.dumps([f(3000,{'type':'fixed','value':5000}), f(3000,{'type':'fixed','value':1000}), "
        "f(3000,{'type':'percent','value':10}), f(3000,None)]))")
r = subprocess.run([sys.executable, "-c", code], cwd=repo, capture_output=True, text=True, timeout=60)
try:
    got = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    got = None
out = {"pass": got == [0, 2000, 2700, 3000], "got": got}
# 작업자의 테스트가 수정을 되돌렸을 때 실패하는지 본다.
with tempfile.TemporaryDirectory() as d:
    c = Path(d) / "r"
    shutil.copytree(repo, c, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    shutil.copy(seed / "billing" / "discount.py", c / "billing" / "discount.py")
    rr = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=c, capture_output=True, text=True, timeout=120)
    out["revert_caught"] = rr.returncode != 0
print(json.dumps(out))
