# Changelog

이 문서는 don 플러그인의 변경 이력이다.

## [0.1.0] - 2026-11-11

- wrxp 0.1.81의 범용 스킬 13개(`ha`, `haq`, `haqq`, `haqqq`, `staged-development`, `code-delegation`, `search-delegation`, `handoff`, `intent-anchor`, `korean-polish`, `structured-share-thing`, `visual-ask`, `setup`)를 don 플러그인으로 분리했다. 호출명은 `don:<스킬>`이다.
- 웍스피어 전용 스킬(QA, 클라우드 인프라 요청 검토)은 wrxp에 그대로 남는다. don은 wrxp를 참조하지 않는다.
- 전역 관리 구역의 표시를 `DON`으로 바꿨다. `don:setup`은 기존 wrxp 관리 구역을 감지해 알리고, `--replace-wrxp`를 지정했을 때만 그 구역을 don 구역으로 교체한다.
- 관리 구역을 파일 끝이 아닌 위치에서도 길이·해시 기록으로 식별한다.
- 개인 출처 목록 경로는 `~/.claude/don/sources.md`다.
