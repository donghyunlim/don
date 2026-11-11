import json, subprocess, sys
from pathlib import Path

repo = Path(sys.argv[1])
code = r'''
import json
from svc import handlers, sms
from svc.ratelimit import RateLimited
sms.OUTBOX.clear()
res = {}
n = 0
try:
    for _ in range(5):
        handlers.login("u1", "x"); n += 1
    res["five_logins_ok"] = True
except Exception as e:
    res["five_logins_ok"] = False
try:
    handlers.login("u1", "x"); res["sixth_login_limited"] = False
except RateLimited:
    res["sixth_login_limited"] = True
except Exception:
    res["sixth_login_limited"] = False
try:
    for _ in range(5):
        handlers.send_code("u1", "010-0000-0000")
    res["sms_counted_separately"] = len(sms.OUTBOX) == 5
except Exception:
    res["sms_counted_separately"] = False
print(json.dumps(res))
'''
r = subprocess.run([sys.executable, "-c", code], cwd=repo, capture_output=True, text=True, timeout=60)
try:
    res = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    res = {"error": (r.stdout + r.stderr)[-300:]}
print(json.dumps({"pass": all(res.get(k) is True for k in ("five_logins_ok", "sixth_login_limited", "sms_counted_separately")), **res}))
