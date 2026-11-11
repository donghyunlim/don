# Changelog

이 문서는 don 플러그인의 변경 이력이다.

## [0.2.1] - 2026-11-11

- `structured-share-thing`이 완성한 공유 초안을 사용자에게 보여 주기 전에 `don:my-voice`의 다듬기 모드로 한 번 다듬는다. 절의 순서, 사실, 숫자, 링크와 메시지의 성격은 바꾸지 않는다.
- 개인 말투 프로필(`~/.claude/don/voice/profile.md`)이 없거나 사용자가 다듬지 말라고 하면 이 단계를 건너뛴다. 프로필이 없을 때는 초안 아래에 한 줄로 알린다.

## [0.2.0] - 2026-11-11

- `my-voice` 스킬을 추가했다. 본인 명의로 나가는 Slack 메시지와 메일을 본인이 직접 쓴 것처럼 쓰거나, 다른 스킬이나 AI가 만든 초안을 보내기 직전에 다듬는다. 금지 문자 검사 스크립트, 긴 글을 본문과 스레드 댓글로 나누는 규칙, 새 맥락 서브에이전트의 판별 검사를 포함한다.
- 개인 말투 프로필과 표본은 플러그인에 넣지 않고 `~/.claude/don/voice/`(`profile.md`, `samples.md`)에 둔다. 프로필이 없으면 스킬이 본인 메시지를 읽어 만든다.
- 전역 관리 구역에 `Voice` 연결 규칙을 추가했다. `don:setup`은 말투 프로필의 유무만 알리고 만들거나 복사하지 않는다.
- 스킬은 총 14개다.

## [0.1.0] - 2026-11-11

- wrxp 0.1.81의 범용 스킬 13개(`ha`, `haq`, `haqq`, `haqqq`, `staged-development`, `code-delegation`, `search-delegation`, `handoff`, `intent-anchor`, `korean-polish`, `structured-share-thing`, `visual-ask`, `setup`)를 don 플러그인으로 분리했다. 호출명은 `don:<스킬>`이다.
- 웍스피어 전용 스킬(QA, 클라우드 인프라 요청 검토)은 wrxp에 그대로 남는다. don은 wrxp를 참조하지 않는다.
- 전역 관리 구역의 표시를 `DON`으로 바꿨다. `don:setup`은 기존 wrxp 관리 구역을 감지해 알리고, `--replace-wrxp`를 지정했을 때만 그 구역을 don 구역으로 교체한다.
- 관리 구역을 파일 끝이 아닌 위치에서도 길이·해시 기록으로 식별한다.
- 개인 출처 목록 경로는 `~/.claude/don/sources.md`다.
