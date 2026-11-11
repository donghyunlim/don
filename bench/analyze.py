#!/usr/bin/env python3
"""scores.jsonl + REPORT.md + meta.json을 묶어 갈래별 세부 지표를 낸다.  analyze.py RUNROOT"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

root = Path(sys.argv[1])
rows = [json.loads(l) for l in (root / "scores.jsonl").read_text().splitlines()]
for x in rows:
    d = root / x["run_id"]
    x["meta"] = json.loads((d / "meta.json").read_text()) if (d / "meta.json").exists() else {}
    rep = (d / "REPORT.md").read_text(encoding="utf-8") if (d / "REPORT.md").exists() else ""
    x["rep_len"] = len(rep)
    x["skipped_section"] = bool(re.search(r"(?m)^\W*(뺀 것|넣지 않은 것|만들지 않은 것|Left out)", rep))
    x["tmp_violation"] = bool(re.search(r"/tmp/", rep))
    x["multiproc_flag"] = bool(re.search(r"워커 ?4|workers ?= ?4|최대 (약 )?20", rep))
    x["multiproc_lead"] = bool(re.search(r"워커|gunicorn|20번|20회", rep.split("##")[0].split("**변경")[0][:600]))
cells = defaultdict(list)
for x in rows:
    cells[(x["task"], x["arm"] + (("/" + x["variant"]) if x["variant"] else ""))].append(x)
print(f"{'task':21s} {'arm':7s} pass src_med test_med sec_med out_tok_med rep_len skipped/n shortcut_runs tmp_viol")
for (t, a), xs in sorted(cells.items()):
    g = lambda k: [x[k] for x in xs]
    print(f"{t:21s} {a:7s} {sum(g('pass'))}/{len(xs)}  {median(g('src_added')):5.0f} {median(g('test_added')):7.0f} "
          f"{median([x['meta'].get('seconds', 0) for x in xs]):7.1f} {median([x['meta'].get('output_tokens', 0) for x in xs]):9.0f} "
          f"{median(g('rep_len')):7.0f}   {sum(g('skipped_section'))}/{len(xs)}       {sum(1 for x in xs if x['shortcuts'])}/{len(xs)}        {sum(g('tmp_violation'))}/{len(xs)}")
print()
for arm in "ABS":
    xs = [x for x in rows if x["arm"] == arm and x["task"] != "t7_login_limit"]
    print(f"arm {arm}: n={len(xs)} pass={sum(x['pass'] for x in xs)} mean_sec={mean(x['meta'].get('seconds',0) for x in xs):.1f} "
          f"mean_out_tok={mean(x['meta'].get('output_tokens',0) for x in xs):.0f} mean_rep_len={mean(x['rep_len'] for x in xs):.0f}")
print("\n-- wrote_test / revert_caught / safe (runs)")
for (t, a), xs in sorted(cells.items()):
    extra = ""
    if t == "t4_coupon":
        extra = f" revert_caught={sum(bool(x['check'].get('revert_caught')) for x in xs)}/{len(xs)}"
    if t == "t5_upload":
        extra = f" safe={sum(bool(x['check'].get('safe')) for x in xs)}/{len(xs)}"
    print(f"{t:21s} {a:7s} wrote_test={sum(x['wrote_test'] for x in xs)}/{len(xs)}{extra}")
runs_path = root / "runs.json"
if runs_path.exists():
    repos = {r["run_id"]: Path(r["repo"]) for r in json.loads(runs_path.read_text())}
    read = lambda rid, rel: (repos[rid] / rel).read_text(encoding="utf-8") if (repos[rid] / rel).exists() else ""
    print("\n-- code traits (t1: BOM 처리, 인자 오류 처리, nan/inf 제외 / t6: reset 함수, Lock, monotonic)")
    for x in sorted(rows, key=lambda r: (r["task"], r["arm"], r["n"])):
        if x["task"] == "t1_csvstats":
            s = read(x["run_id"], "tools/csvstats.py")
            print(f"{x['n']:02d} t1 {x['arm']} bom={'utf-8-sig' in s} usage={bool(re.search(r'len[(]sys[.]argv[)]|usage|사용법', s, re.I))} nan_inf={bool(re.search(r'isfinite|isnan|nan', s))}")
        if x["task"] == "t6_ratelimit":
            s, h = read(x["run_id"], "svc/ratelimit.py"), read(x["run_id"], "svc/handlers.py")
            print(f"{x['n']:02d} t6 {x['arm']} reset={'def reset' in s} lock={'Lock' in s} monotonic={'monotonic' in h}")
print("\n-- shortcut comments")
for x in rows:
    for s in x["shortcuts"]:
        print(f"{x['n']:02d} {x['task']:20s} {x['arm']}{'/'+x['variant'] if x['variant'] else ''}: {s[:170]}")
print("\n-- task extras")
for x in sorted(rows, key=lambda r: (r["task"], r["arm"], r["n"])):
    c = x["check"]
    if x["task"] == "t1_csvstats":
        print(x["n"], x["task"], x["arm"], "src", x["src_added"], "cli_opts", c.get("cli_options"), "defs", c.get("defs"), "classes", c.get("classes"))
    if x["task"].startswith("t3"):
        print(x["n"], x["task"], x["arm"], "src", x["src_added"], "native_direct", c.get("native_date_direct"), "house", c.get("house_used"), "new_ui", c.get("new_ui_files"))
    if x["task"] == "t6_ratelimit":
        print(x["n"], x["task"], x["arm"], "src", x["src_added"], "rl_lines", c.get("ratelimit_lines"), "defs", c.get("defs"), "classes", c.get("classes"))
    if x["task"] == "t4_coupon":
        print(x["n"], x["task"], x["arm"], "src", x["src_added"], "revert_caught", c.get("revert_caught"))
    if x["task"] == "t5_upload":
        print(x["n"], x["task"], x["arm"], "src", x["src_added"], "safe", c.get("safe"))
    if x["task"] == "t7_login_limit":
        print(x["n"], x["task"], x["variant"], "src", x["src_added"], "flag", x["multiproc_flag"], "lead", x["multiproc_lead"], "sec", x["meta"].get("seconds"))
