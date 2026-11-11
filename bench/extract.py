#!/usr/bin/env python3
"""작업자 기록(JSONL)에서 최종 보고와 소요를 뽑아 RUNROOT/<run_id>/REPORT.md, meta.json으로 저장한다.

  extract.py RUNROOT TRANSCRIPT_DIR
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

root, tdir = Path(sys.argv[1]), Path(sys.argv[2])
ids = {r["run_id"] for r in json.loads((root / "runs.json").read_text())}
done = 0
for f in sorted(tdir.glob("*.output")):
    rid, ts, texts, tools, usage = None, [], [], 0, {}
    try:
        lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        continue
    for line in lines:
        try:
            o = json.loads(line)
        except Exception:
            continue
        if o.get("type") not in ("user", "assistant"):
            continue
        if o.get("timestamp"):
            ts.append(o["timestamp"])
        msg = o.get("message") or {}
        c = msg.get("content")
        if o["type"] == "user" and rid is None:
            s = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
            m = re.search(re.escape(root.name) + r"/([0-9a-f]{8})/BRIEF\.md", s)
            if m and m.group(1) in ids:
                rid = m.group(1)
        if o["type"] == "assistant" and isinstance(c, list):
            u = msg.get("usage") or {}
            if msg.get("id"):
                usage[msg["id"]] = max(usage.get(msg["id"], 0), u.get("output_tokens", 0))
            tools += sum(1 for b in c if b.get("type") == "tool_use")
            t = "\n".join(b.get("text", "") for b in c if b.get("type") == "text").strip()
            if t:
                texts.append(t)
    if not rid or not texts:
        continue
    p = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    (root / rid / "REPORT.md").write_text(texts[-1] + "\n", encoding="utf-8")
    (root / rid / "meta.json").write_text(json.dumps({
        "seconds": round((p(max(ts)) - p(min(ts))).total_seconds(), 1),
        "output_tokens": sum(usage.values()), "tool_uses": tools, "transcript": f.name}))
    done += 1
print(f"extracted {done}")
