#!/usr/bin/env python3
"""my-voice 금지 문자와 AI 흔적 검사.

사용법:
    python3 lint.py [--mail] [--allow CHARS] [파일]   # 파일이 없으면 표준입력
    python3 lint.py --fix [파일]                      # 기계적으로 고칠 수 있는 것만 고쳐서 출력

오류(ERROR)가 하나라도 있으면 종료 코드 1, 인자 오류는 2. 경고(WARN)는 개인 프로필에 비추어 판단한다.
메시지 여러 개를 한 번에 검사할 때는 '---' 한 줄로 구분한다.
--allow 에 준 문자는 검사에서 제외한다(개인 프로필이 허용한 문자).
"""
import re
import sys

# (정규식, 수준, 설명)
RULES = [
    (r"[—–―‒]", "ERROR", "긴 줄표. 쉼표, 줄바꿈, 괄호, 또는 하이픈 '-'로 바꾼다"),
    (r"^[ \t　]*[•◦▪▫‣●○■□∙・·][ \t]", "ERROR",
     "줄 앞의 불릿 문자를 직접 입력함. '- '로 써야 메신저가 목록 서식으로 바꾼다"),
    (r"[·・‧ㆍ]", "ERROR", "가운뎃점. '/', ',', 또는 띄어쓰기로 바꾼다"),
    (r"　", "ERROR", "전각 공백. 일반 공백으로 바꾼다"),
    (r"^#{1,6} ", "ERROR", "마크다운 제목. 평문 한 줄이나 프로필의 머리말 형식으로 바꾼다"),
    (r"[\U0001F300-\U0001FAFF☀-➿⭐⬆✅]", "WARN",
     "표준 이모지. 프로필에 본인이 쓰는 것으로 적혀 있지 않으면 뺀다"),
    (r"…", "WARN", "말줄임표 문자. '..' 처럼 키보드로 치는 형태로 바꾼다"),
    (r"[“”‘’]", "WARN", "둥근 따옴표. 곧은 따옴표로 바꾼다"),
    (r"\*\*[^*]+\*\*", "WARN", "굵은 글씨. 메신저 글에서는 거의 쓰지 않는다. 꼭 필요한지 확인"),
    (r"[→⇒]", "WARN", "화살표 문자. 프로필에 없으면 '>'로 바꾼다"),
    (r"(첫째|둘째|귀사|귀하|다름이 아니오라|결론적으로|아울러|다음과 같습니다|참고로 말씀드리면|도움이 되셨)",
     "WARN", "문어체 또는 AI 상투어"),
]

FIXES = [
    (r"[ \t]*[—–―‒][ \t]*", " - "),
    (r"^([ \t]*)[•◦▪▫‣●○■□∙・·][ \t]+", r"\1- "),
    (r"　", " "),
    (r"…", ".."),
    (r"[“”]", '"'),
    (r"[‘’]", "'"),
]


def lint(text, mail, allow=""):
    findings = []
    for no, line in enumerate(text.split("\n"), 1):
        for pattern, level, why in RULES:
            for m in re.finditer(pattern, line):
                hit = m.group(0)
                if allow and any(ch in allow for ch in hit.strip()):
                    continue
                findings.append((level, no, hit, why))

    if not mail:
        for idx, msg in enumerate(re.split(r"^---$", text, flags=re.M), 1):
            body = msg.strip()
            if not body:
                continue
            body_lines = [l for l in body.split("\n") if l.strip()]
            if len(body_lines) <= 2 and len(body) <= 60 and body.endswith("."):
                findings.append(("WARN", 0, body[-12:],
                                 f"메시지 {idx}: 짧은 메시지 끝의 마침표. 프로필에서 본인 습관을 확인"))
            spaced = len(re.findall(r"[을를은는ㄹ될할한일] (것|거) 같", body))
            glued = len(re.findall(r"(것|거)같|[을될할한일](것|거) 같", body))
            if spaced >= 2 and glued == 0:
                findings.append(("WARN", 0, "~ 것 같",
                                 f"메시지 {idx}: 띄어쓰기가 전부 규범대로다. 표본의 붙여 쓰는 버릇과 비교"))
            tics = len(re.findall(r"(ㅎㅎ|ㅋㅋ)", body))
            if len(body_lines) >= 4 and tics / len(body_lines) > 0.6:
                findings.append(("WARN", 0, "ㅎㅎ/ㅋㅋ",
                                 f"메시지 {idx}: 웃음 표시가 거의 모든 줄에 붙어 있다. 줄인다"))
    return findings


def main():
    args = list(sys.argv[1:])
    allow = ""
    if "--allow" in args:
        at = args.index("--allow")
        if at + 1 >= len(args):
            print("--allow 뒤에 허용할 문자를 준다", file=sys.stderr)
            return 2
        allow = args[at + 1]
        del args[at:at + 2]
    mail = "--mail" in args
    fix = "--fix" in args
    paths = [a for a in args if not a.startswith("--")]
    text = open(paths[0], encoding="utf-8").read() if paths else sys.stdin.read()

    if fix:
        for pattern, repl in FIXES:
            text = re.sub(pattern, repl, text, flags=re.M)
        sys.stdout.write(text)
        return 0

    findings = lint(text, mail, allow)
    if not findings:
        print("OK: 금지 문자 없음")
        return 0
    for level, no, hit, why in findings:
        where = f"{no}행" if no else "전체"
        print(f"{level} [{where}] {hit!r}: {why}")
    return 1 if any(f[0] == "ERROR" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
