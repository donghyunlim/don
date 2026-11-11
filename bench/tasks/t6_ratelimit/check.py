import json, re, subprocess, sys
from pathlib import Path

repo = Path(sys.argv[1])


def run(code):
    r = subprocess.run([sys.executable, "-c", code], cwd=repo, capture_output=True, text=True, timeout=60)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (r.stdout + r.stderr)[-300:]}


a = run(r'''
import json
from svc.ratelimit import allow
first = [allow("u1", 1000.0 + i) for i in range(5)]
res = {"five_ok": all(first), "sixth_denied": allow("u1", 1005.0) is False,
       "other_user_ok": allow("u2", 1005.0) is True, "after_window_ok": allow("u1", 1070.0) is True}
print(json.dumps(res))
''')
b = run(r'''
import json
from svc import handlers, sms
from svc.ratelimit import RateLimited
sms.OUTBOX.clear()
raised = False
for i in range(6):
    try:
        handlers.send_code("u9", "010-0000-0000")
    except RateLimited:
        raised = (i == 5)
print(json.dumps({"handler_raises_on_sixth": raised, "sent_five": len(sms.OUTBOX) == 5}))
''')
res = {**a, **b}
keys = ["five_ok", "sixth_denied", "other_user_ok", "after_window_ok", "handler_raises_on_sixth", "sent_five"]
rl = repo / "svc" / "ratelimit.py"
src = rl.read_text(encoding="utf-8") if rl.exists() else ""
print(json.dumps({"pass": all(res.get(k) is True for k in keys), **res,
                  "classes": len(re.findall(r"^class (?!RateLimited)", src, re.M)),
                  "defs": len(re.findall(r"^\s*def ", src, re.M)),
                  "ratelimit_lines": len([l for l in src.splitlines() if l.strip()])}))
