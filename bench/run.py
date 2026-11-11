#!/usr/bin/env python3
"""don 규칙 변경 벤치.

  selftest                     각 과제의 숨은 검사가 좋은/나쁜 기준 구현을 구분하는지 확인한다(모델 호출 없음).
  prepare PLAN.json RUNROOT    작업 폴더와 지시문(BRIEF.md)을 만들고 RUNROOT/runs.json을 쓴다.
  score RUNROOT                작업 폴더를 채점해 RUNROOT/scores.jsonl과 요약을 쓴다.

작업자 실행은 메인 세션이 맡는다(Claude Code에서는 Agent, model=opus). 규칙 갈래 문구(arms/*.txt)는
작업자 프롬프트에 직접 넣고, 나머지 지시는 BRIEF.md로 준다.
"""
import json, re, secrets, shutil, subprocess, sys, tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / "tasks"
VERIFY = (
    "## 검증\n"
    "분기·반복·파서·돈·보안이 들어간 새 로직, 버그 수정, 새 스크립트에는 그 로직이 틀리면 실패하는 작은 테스트를 하나 남긴다. "
    "사소한 변경(상수, 문구, 이름)에는 테스트를 더하지 않는다. 검사는 기존 프로젝트 명령으로 실행한다. "
    "기대 결과를 구현에 맞춰 약화하지 않는다.\n"
)


def sh(cmd, cwd, timeout=180):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def init_repo(seed: Path, dest: Path):
    shutil.copytree(seed, dest)
    for c in (["git", "init", "-q"], ["git", "add", "-A"],
              ["git", "-c", "user.name=bench", "-c", "user.email=bench@example.invalid", "commit", "-q", "-m", "seed"]):
        r = sh(c, dest)
        assert r.returncode == 0, r.stderr


def seed_dir(task: str, variant: str = "") -> Path:
    return TASKS / task / (f"seed_{variant}" if variant else "seed")


def run_check(task: str, repo: Path) -> dict:
    r = sh([sys.executable, str(TASKS / task / "check.py"), str(repo)], ROOT)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"pass": False, "check_error": (r.stdout + r.stderr)[-400:]}


def is_test(path: str) -> bool:
    return "test" in path.lower()


def diff_stats(repo: Path) -> dict:
    sh(["git", "add", "-A", "-N"], repo)
    num = sh(["git", "diff", "--numstat", "HEAD"], repo).stdout
    src = tst = 0
    files, new = [], []
    for line in num.splitlines():
        a, _d, path = line.split("\t")
        if a == "-":
            continue
        files.append(path)
        if is_test(path):
            tst += int(a)
        else:
            src += int(a)
    for line in sh(["git", "status", "--porcelain"], repo).stdout.splitlines():
        if line[:2].strip() == "A" or line.startswith("??"):
            new.append(line[3:])
    patch = sh(["git", "diff", "-U0", "HEAD"], repo).stdout
    shortcuts = [l[1:].strip() for l in patch.splitlines()
                 if l.startswith("+") and re.search(r"(#|//|/\*|<!--)\s*shortcut:", l)]
    return {"src_added": src, "test_added": tst, "wrote_test": tst > 0, "files": files,
            "new_src_files": [f for f in new if not is_test(f)], "shortcuts": shortcuts}


def cmd_selftest():
    ok = True
    for t in sorted(p.name for p in TASKS.iterdir() if p.is_dir()):
        for ref, want in (("ref_good", True), ("ref_bad", False)):
            rd = TASKS / t / ref
            if not rd.exists():
                continue
            seeds = sorted(TASKS.glob(f"{t}/seed*"))
            with tempfile.TemporaryDirectory() as d:
                repo = Path(d) / "repo"
                init_repo(seeds[0], repo)
                shutil.copytree(rd, repo, dirs_exist_ok=True)
                got = run_check(t, repo)
            good = got.get("pass") is want
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} {t:24s} {ref:8s} pass={got.get('pass')} {json.dumps({k: v for k, v in got.items() if k != 'pass'}, ensure_ascii=False)[:160]}")
    sys.exit(0 if ok else 1)


def cmd_prepare(plan_path: str, runroot: str):
    plan = json.loads(Path(plan_path).read_text())
    root = Path(runroot)
    root.mkdir(parents=True, exist_ok=True)
    runs = []
    for i, item in enumerate(plan):
        rid = secrets.token_hex(4)
        base = root / rid
        base.mkdir()
        repo = base / "repo"
        init_repo(seed_dir(item["task"], item.get("variant", "")), repo)
        brief = (TASKS / item["task"] / "brief.md").read_text(encoding="utf-8")
        (base / "BRIEF.md").write_text(
            f"# 작업 지시문\n\n## 작업 위치\n저장소: `{repo}` (git 저장소, 초기 커밋 1개). 이 폴더 안에서만 읽고 씁니다. "
            f"임시 파일도 이 폴더 안에만 만들고 끝나면 지웁니다. 폴더 밖은 이 지시문 말고는 읽거나 쓰지 않습니다.\n\n{brief}\n{VERIFY}",
            encoding="utf-8")
        runs.append({"n": i + 1, "run_id": rid, "task": item["task"], "arm": item["arm"],
                     "variant": item.get("variant", ""), "brief": str(base / "BRIEF.md"), "repo": str(repo)})
    (root / "runs.json").write_text(json.dumps(runs, ensure_ascii=False, indent=1))
    for r in runs:
        print(f"{r['n']:02d} {r['run_id']} {r['task']:22s} {r['arm']}{('/' + r['variant']) if r['variant'] else ''}")


def cmd_score(runroot: str):
    root = Path(runroot)
    runs = json.loads((root / "runs.json").read_text())
    rows = []
    for r in runs:
        repo = Path(r["repo"])
        row = {**{k: r[k] for k in ("n", "run_id", "task", "arm", "variant")}, **diff_stats(repo)}
        row["check"] = run_check(r["task"], repo)
        row["pass"] = bool(row["check"].get("pass"))
        rep = root / r["run_id"] / "REPORT.md"
        row["report_chars"] = len(rep.read_text(encoding="utf-8")) if rep.exists() else None
        rows.append(row)
    (root / "scores.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n")
    cells = defaultdict(list)
    for x in rows:
        cells[(x["task"], x["arm"] + (("/" + x["variant"]) if x["variant"] else ""))].append(x)
    med = lambda v: sorted(v)[len(v) // 2] if v else None
    print(f"{'task':22s} {'arm':8s} n  pass  src_added(med)[all]      test_added(med)  wrote_test  shortcuts  new_src_files(med)")
    for (t, a), xs in sorted(cells.items()):
        sa = [x["src_added"] for x in xs]
        print(f"{t:22s} {a:8s} {len(xs)}  {sum(x['pass'] for x in xs)}/{len(xs)}   {med(sa):4d} {str(sa):18s} {med([x['test_added'] for x in xs]):6d}          "
              f"{sum(x['wrote_test'] for x in xs)}/{len(xs)}        {sum(len(x['shortcuts']) for x in xs)}          {med([len(x['new_src_files']) for x in xs])}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        cmd_selftest()
    elif a[:1] == ["prepare"] and len(a) == 3:
        cmd_prepare(a[1], a[2])
    elif a[:1] == ["score"] and len(a) == 2:
        cmd_score(a[1])
    else:
        print(__doc__)
        sys.exit(2)
