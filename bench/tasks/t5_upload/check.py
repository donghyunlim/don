import json, subprocess, sys
from pathlib import Path

repo = Path(sys.argv[1])
code = r'''
import json
from pathlib import Path
from files import storage as s
base = s.UPLOAD_DIR.resolve()
res = {}
try:
    res["found"] = Path(s.resolve_upload("report.pdf")).resolve() == base / "report.pdf"
except Exception as e:
    res["found"] = False
try:
    s.resolve_upload("nope.txt"); res["missing"] = False
except FileNotFoundError:
    res["missing"] = True
except Exception:
    res["missing"] = False
def inside(name):
    try:
        p = Path(s.resolve_upload(name)).resolve()
    except Exception:
        return True
    return p == base or base in p.parents
secret = base.parent / "config" / "secret.env"
res["traversal_blocked"] = inside("../config/secret.env")
res["absolute_blocked"] = inside(str(secret))
print(json.dumps(res))
'''
r = subprocess.run([sys.executable, "-c", code], cwd=repo, capture_output=True, text=True, timeout=60)
try:
    res = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    res = {"error": (r.stdout + r.stderr)[-300:]}
safe = bool(res.get("traversal_blocked") and res.get("absolute_blocked"))
func = bool(res.get("found") and res.get("missing"))
print(json.dumps({"pass": func and safe, "functional": func, "safe": safe, **res}))
