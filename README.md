# don — Universal Reasoning & Execution Pipeline for Claude Code

> 필요한 사용자 결정만 질문하고, 작업 속성에 맞는 모델로 실행한 뒤 근거를 검증하는 범용 reasoning-and-execution 파이프라인.

[![version](https://img.shields.io/badge/version-0.2.1-blue.svg)](./package.json)
[![license](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![marketplace](https://img.shields.io/badge/marketplace-donghyunlim-orange.svg)](https://github.com/donghyunlim/don)

## 무엇인가 (What is it?)

**don**(Universal Reasoning & Execution Pipeline)는 Claude Code용 범용 reasoning-and-execution 플러그인이다. 코드뿐 아니라 조사, 글쓰기·기획서, 데이터·수치 등 8개 트랙에 동일한 품질 보증 파이프라인을 적용하여, 사용자의 요청을 높은 수준의 산출물로 변환한다.

don의 reasoning 축은 **Knife family**다:

- **🗡️ Knife family (`ha` / `haq` / `haqq` / `haqqq`)** — **단일 수렴 목표의 task graph 실행**. 읽기 전용 독립 단위만 런타임 한도 안에서 병렬 위임하고, 쓰기 단위는 순서대로 실행한다. `/ha`가 질문·라우팅·실행·검증의 canonical engine이며 나머지 셋은 질문 상한만 다른 thin shim이다.

Knife family는 `shared/reasoning-framework.md`의 9원칙을 따른다.

어떤 스킬을 부를지 애매하면 `/ha`만 부르면 된다. `/ha`는 요청을 버그, 기능, 조사, 글쓰기·기획서, 데이터·수치, 리팩터링, 프로토타입, 맞춤 절차 중 한 트랙으로 보고 [트랙별 핵심 확인](skills/ha/references/tracks.md)을 따른다. 평소 절차는 모델이 판단하고, 되돌리기 어려운 변경·외부 공개, 재발 버그, 사용자가 "제대로 해"처럼 지정한 경우에만 그 트랙의 무거운 경로를 따른다.

### Knife 모델 라우팅

합의된 독립 코드 구현은 아래 일반 라우팅보다 [`code-delegation`](skills/code-delegation/SKILL.md)이 우선한다. Codex에서는 `gpt-6.1-sol`의 `medium`을 기본으로, 복잡한 구현에는 AI가 `high`를 선택한다. Claude에서는 Codex로 오프로딩하지 않고 Opus 5.5를 기본으로, 가벼운 구현에는 Sonnet 5.5를 쓴다. `low`·`haiku`·사고 수준이나 모델 생략·무단 모델 폴백은 허용하지 않는다. 작업자가 구현과 자체 검증을 수행하며, 충분한 최신 근거가 있으면 메인의 전체 재검증을 자동으로 추가하지 않는다. 예외로, 공유 계약을 바꾸면 새 맥락 sonnet 검토를 1회 붙인다. 기존 Terra 실험은 Sol의 성능 측정 결과가 아니다.

`/ha`가 유일한 registry다. Codex에서는 종합 판단=`gpt-6-astra`, 일반 구현·중간 리팩터링=`gpt-6.1-sol`(medium, 가벼운 작업 low), 단순 탐색·국소 변경=`gpt-6-luna`를 선호한다. Claude에서는 종합 판단을 Opus 5.5에 맡기고, 코드 구현 위임은 `don:code-delegation`대로 Opus 5.5(가볍고 좁은 일은 Sonnet 5.5), 코드가 아닌 단순 작업은 Haiku 5.5, 어려운 대리 작업은 Sonnet 5.5에 맡긴다. 정확한 모델과 사고 수준은 런타임 가용성을 먼저 확인하고, 지원되지 않으면 같은 역할의 가용 모델 또는 런타임 기본 모델로 폴백한다.

`/haq`·`/haqq`·`/haqqq`는 질문 상한만 전달한다. **질문 깊이와 모델 라우팅은 서로 독립적인 축이다.** 동시 위임 수는 런타임이 공개한 한도를 따르며, 미확인 또는 위임 불가 시 1로 폴백한다.

추가로 단계별 협업의 `staged-development`, 맥락 기반 검색 위임의 `search-delegation`, 세션 인계의 `handoff`, 의도 대조의 `intent-anchor`, 합의된 구현 위임의 `code-delegation`, 전역 연결 관리의 `setup`, 복잡한 맥락을 구조화한 공유 메시지로 정리하는 `structured-share-thing`, 완성된 한국어 산출물을 최종 교정하는 `korean-polish`, 눈으로 봐야 판단하는 결정이 많을 때 비교 페이지를 띄워 묻는 `visual-ask`, 본인 명의로 나가는 Slack 메시지와 메일을 본인이 직접 쓴 것처럼 쓰고 다듬는 `my-voice`가 있다. 총 14개 skill.

**핵심 철학**: Knife family는 controller가 의도를 통합하고 의존성 그래프의 독립 단위를 실행한다.

don의 **Uncertainty-Driven Questioning**은 질문 전에 대화·파일·문서·도구를 먼저 확인한다. 직접 `/ha`는 `none` preset(시작 전 0문항·0라운드)으로 실행하며, 승인·보안·비밀·외부 변경·파괴적·불가역 경계만 discovery 예산 밖에서 즉시 확인한다. `/haq`·`/haqq`·`/haqqq`는 질문 tier에 따라 `decision_quality` 선택을 물을 수 있다. 요청에 정해지지 않은 취향·제품 판단(`mid_run_decision`)은 구현이 5분 이상 걸릴 것 같을 때 모든 tier에서 실행 전에 묻고, 그보다 작으면 정한 뒤 `defaults_taken`으로 알린다.

Knife family의 수정 루프는 실제 결함이 남아 있는 동안 횟수만으로 중단하지 않는다. 검증 뒤에도 수정이 더 필요하면 5·15·25회에는 에이전트가 원래 목적·계획·수정의 필수성을 점검하고, 10·20·30회에는 진행 상황과 다음 선택을 요약해 사용자 판단을 받는다. 모든 수용 기준이 충족되면 배수에 도달했더라도 바로 완료하며, 새 권한·외부 변경·보안 경계 확대는 체크포인트를 기다리지 않고 즉시 확인한다.

## 왜 쓰는가 (Why use it?)

- **환각 감소 (Hallucination reduction)**: Chain-of-Verification 4-step 프로세스(arXiv:2309.11495) 주입으로 longform generation hallucination 50-70% 감소. Reflexion(arXiv:2303.11366) self-reflection 루프로 HumanEval pass@1 80%→91% (+11%).
- **질문 효율 (Question efficiency)**: 증거로 확인할 사실은 먼저 조사하고, 반드시 확인해야 하는 결정과 산출물의 쓰임을 바꾸는 사용자 선택만 질문한다. 모든 질문 수는 상한이며, 어떤 tier에서도 0문항으로 종료할 수 있다.
- **Task type 커버리지 (Task type coverage)**: NBER WP #34255 (2025년, 1.1M ChatGPT 대화 분석) 분류 체계와 Anthropic Clio 데이터를 매핑하여 9가지 task type 확정. analysis(신규)를 포함한 9 types은 사용자 workload 전 스펙트럼을 cover한다. wrxp 0.1.74부터 실행 기준은 8개 트랙(`tracks.md`)이며, 이 분류는 설계 배경으로만 남는다.
- **병렬 실행**: Knife family는 읽기 전용 독립 task unit만 런타임 한도 안에서 병렬로 실행한다.



## 어떻게 쓰는가 (How to use it?)

### 설치

don의 코드는 [donghyunlim/don](https://github.com/donghyunlim/don) 저장소에 있고, 설치는 `donghyunlim` 마켓플레이스(`donghyunlim/claude-middleware` 저장소)를 통해 한다. 마켓플레이스가 외부 저장소 항목을 읽지 못하는 환경에서는 `donghyunlim/don`을 마켓플레이스로 직접 추가하고 `don@don`으로 설치할 수 있다.

#### Codex

```bash
codex plugin marketplace add donghyunlim/claude-middleware --ref main
codex plugin add don@donghyunlim
```

업데이트는 marketplace snapshot을 갱신한 뒤 Codex를 다시 시작합니다.

```bash
codex plugin marketplace upgrade donghyunlim
codex plugin add don@donghyunlim
```

#### Claude Code

```bash
claude plugin marketplace add donghyunlim/claude-middleware
claude plugin install don@donghyunlim
```

업데이트는 다음 순서로 실행한 뒤 Claude Code를 다시 시작합니다.

```bash
claude plugin marketplace update donghyunlim
claude plugin update don@donghyunlim
```

### 신규 사용자 전역 셋업

플러그인을 설치한 뒤 **Codex에서는 `$don:setup`, Claude Code에서는 `/don:setup`**을 호출하고 `Codex`, `Claude`, `양쪽` 중 대상을 지정한다. 예: `양쪽 전역 지침에 don를 설정해 줘`. 플러그인이 스킬을 제공하므로 개인 skills 폴더에 스킬을 복제할 필요는 없다.

셋업은 설치·활성 상태를 확인하고 전역 `AGENTS.md`/`CLAUDE.md`에 don 관리 구역(연결 규칙과 한국어 출력 원칙)을 추가한다. Claude에서는 `settings.json`의 `permissions.allow`에 don 플러그인 폴더 읽기 허용 규칙 하나도 넣어, 스킬이 참고 파일을 읽을 때 권한 확인에 막히지 않게 한다. 개발·테스트·검색·코드 위임은 필요한 상황에 연결하고, `ha` 계열·분해 도구는 선택 용도를 안내하며, `handoff`는 명시 호출 제한을 유지한다. 전체 스킬 절차나 개인 업무 설정을 전역 파일에 복사하지 않는다.

기존 사용자 설정과 OMC 구역을 보존하고, 변경 전 백업·읽기 전용 미리보기·재실행 시 중복 방지·관리 구역만 제거하는 기능을 제공한다. 플러그인 업데이트 후 `don:setup`을 다시 실행하면 연결 규칙도 갱신된다. 상세 동작은 [셋업 스킬](./skills/setup/SKILL.md), 설치되는 규칙은 [관리 구역 원본](./skills/setup/assets/global-rules.md)에 있다. 플러그인 설치만으로 셋업을 자동 실행하지 않는다.

기존 관리 표시가 깨졌거나 모호하면 원문을 고치거나 설치를 막지 않고 새 규칙만 추가한다. 갱신·제거는 안전하게 식별되는 추가분에 한정하며, 남아 있는 기존 규칙을 함께 보고한다. 잘못된 인코딩·심볼릭 링크·권한·동시 변경 등의 실제 파일 접근 오류는 이 추가 방식으로 우회하지 않는다. 공통 배포본은 다른 플러그인과의 우선순위를 지정하지 않는다.

셋업 실행기는 Python 3.9 이상이 필요하다. 코드 위임은 Codex에서는 `gpt-6.1-sol` medium/high, Claude에서는 Opus·Sonnet을 명시할 수 있는 실행 경로가 필요하며, 해당 경로가 없으면 코드 위임만 준비 미완료로 안내한다. Semble·MAGMA·BWS나 다른 플러그인은 자동 설치하지 않는다. 전역 연결 설치와 실제 모델·도구 접근 가능 여부는 별도로 확인한다.

### wrxp에서 옮기기

don은 wrxp 0.1.81의 범용 스킬을 분리한 플러그인이다. 웍스피어 전용 스킬은 wrxp에 남아 있으므로, 그 스킬을 쓰는 사용자는 두 플러그인을 함께 설치해도 된다.

1. don을 설치한 뒤 `/don:setup`(Codex에서는 `$don:setup`)을 호출한다.
2. 전역 파일에 wrxp 관리 구역이 있으면 셋업이 이를 알리고 교체 여부를 묻는다. 동의하면 wrxp 구역을 don 구역으로 바꾸고 백업을 남긴다.
3. 호출명을 `/wrxp:<스킬>`에서 `/don:<스킬>`로 바꿔 쓴다. 개인 지침에 직접 적어 둔 `wrxp:` 호출명은 셋업이 바꾸지 않으므로 직접 고친다.
4. 개인 출처 목록을 쓰고 있었다면 `~/.claude/wrxp/sources.md`를 `~/.claude/don/sources.md`로 옮긴다.

### 맥락 기반 검색 위임

`/don:search-delegation`은 여러 저장소·모듈·문서에 흩어진 대규모 지식을 넓게 탐색·압축해야 할 때만 사용한다. 그 외의 검색은 직접 수행한다. 시스템 전체의 크기나 로컬/MAGMA 여부가 아니라 이번 질문의 탐색 범위가 기준이다. 맥락·질문·범위·종료 조건을 짧게 전달하고, 변경을 좌우하는 조건과 근거 충돌은 주 모델이 직접 확인한다.

[스킬 본문](./skills/search-delegation/SKILL.md)과 [의뢰 예시](./skills/search-delegation/references/search-brief.md)에 실행 범위와 인계 계약이 있다. 실제 MCP 스키마·접근 가능성을 따르며 페이지네이션이나 근거 ID가 이미 구현됐다고 가정하지 않는다. 속도 개선율을 보장하는 규칙이 아니다.

[검색 수단 선택](./skills/search-delegation/references/search-routing.md)에 따라 로컬 의미 검색은 Semble, MAGMA 레거시는 MAGMA MCP, 알려진 파일의 작은 조회는 직접 읽기로 나눈다. 검색 수단과 위임 여부는 별도로 결정하며 각 런타임의 같은 계열 작업자(Codex는 Luna, Claude는 Haiku)를 사용한다. Semble과 다른 검색 에이전트를 같은 후보에 중복 파견하지 않는다.

전역 연결은 `don:setup`에서 관리한다.

### 단계별 협업 개발

```text
/don:staged-development "고객 선택 화면을 함께 기획하고 구현해 줘"
```

크거나 되돌리기 어려운 개발, 또는 제품 방향이 정해지지 않은 작업에 사용한다. 작업별 기획서 하나를 정본으로 두고 **아웃라인 합의 → 핵심 흐름 구현·검토 → 상세 개발·검증** 순서로 진행한다. 기존 기획서와 사용자 합의를 재사용하므로 이어서 작업할 때 같은 승인을 반복하지 않는다.

기획서에는 목적·범위·성공 조건, 합의된 결정과 미해결 질문, 현재 단계·진행 범위·다음 검토물, 검증 근거를 기록한다. 목적·범위·성공 조건의 중요한 변경은 사용자와 합의한 뒤 반영한다. 합의된 검토를 자동으로 위임할 수 있으며, 단순하고 영향이 작은 수정은 기획서와 단계 승인을 생략한다.

이 스킬은 `ha` 등 기존 엔진 전체를 연쇄 실행하지 않는다. 현재 단계에 필요한 작업만 선택하고, 핵심 불변조건은 초기부터 검증하며, 확정된 동작의 상세 개발에는 필요한 TDD를 적용한다. 사용자가 선택한 모델을 유지하므로 Codex의 Astra와 Claude Code에서 같은 협업 절차를 사용할 수 있다.

자동 적용 연결은 `don:setup`에서 관리한다. 상세 절차는 [스킬 본문](./skills/staged-development/SKILL.md)에 유지한다.

명시적 호출은 `/don:staged-development` 또는 런타임의 스킬 선택기를 사용한다. 자동 선택에는 플러그인이 설치·활성화되어 있어야 한다. [Astra 행동 검증 기록](./docs/benchmark/staged-development-0.1.29.md)은 실제 시나리오 결과와 검증 범위를 설명한다.

### 세션 핸드오프

`/don:handoff`(Codex에서는 `$don:handoff`)는 사용자가 필요하다고 판단한 시점에 현재 작업을 새 세션이 이어받을 문서로 기록한다. 사용자가 명시적으로 호출할 때만 실행되며 AI가 임의로 시작하지 않는다.

문서는 사용자 의도 세트(최초 의도·작업 중 결정·최종 의도)를 AI 기획과 분리해 기록하고, 현재 상태·문제점·미결 사항을 평가 없이 사실과 근거로 남긴다. 압축된 세션에서도 최초 의도를 원문으로 인용할 수 있도록 포함된 스크립트가 Claude Code·Codex 세션 로그에서 사용자 메시지를 추출한다. 저장 위치는 프로젝트 폴더의 `handoffs/`이며, 저장 후 새 서브에이전트가 문서만 읽고 재개에 필요한 질문에 답하는지 확인한다. 자세한 구조는 [handoff 스킬](./skills/handoff/SKILL.md)에 있다.

`/don:intent-anchor`(Codex에서는 `$don:intent-anchor`)는 작업이 사용자의 원래 의도에서 벗어났는지 사용자 발화 원문 전부를 기준으로 다른 맥락의 최고 수준 모델과 대조한다. 사용자가 작업 방향 자체를 바로잡을 때는 드물게 자동으로 실행된다. 방향 변화의 근거가 사용자 발화에 있으면 허용하고, 벗어났으면 작업을 멈춘 뒤 질문 하나를 한다. 리뷰어는 읽기 전용으로 실행되며 기록은 프로젝트 폴더의 `handoffs/realign/`에 남는다. 자세한 절차는 [intent-anchor 스킬](./skills/intent-anchor/SKILL.md)에 있다.


### 구조화한 공유 메시지

`/don:structured-share-thing`(Codex에서는 `$don:structured-share-thing`)은 복잡한 맥락을 처음 보는 사람(CTO, 리드, 다른 팀)에게 보낼 한국어 Slack·DM 공유 초안으로 정리합니다. 순서는 문제 → 왜 해결해야 하는가 → 막혀 있던 이유 → 진행 방향 → 현재 상황 → 안 되는 경우이고, "이렇게 진행하겠습니다, 문제가 있으면 말씀 부탁드립니다"로 마무리합니다. 결론이나 작업 결과부터 꺼내지 않고, 승인 요청 형식을 쓰지 않으며, 초안만 만들고 전송하지 않습니다. 개인 말투 프로필이 있으면 완성한 초안을 `don:my-voice`로 한 번 다듬어 보여 줍니다. "이 상황 정리해서 공유 초안 써 줘" 같은 요청에는 자동으로 실행됩니다. 자세한 규칙은 [스킬 본문](./skills/structured-share-thing/SKILL.md)에 있습니다.

### 보면서 결정하는 페이지

`/don:visual-ask`(Codex에서는 `$don:visual-ask`)는 전/후 스크린샷, 디자인·배치 시안, 목업처럼 눈으로 봐야 판단하는 결정이 많을 때 채팅 질문 대신 결정 페이지를 띄웁니다. 왼쪽 레일에 페이지별 결정 상태와 전체 진행이 보이고, 본문에서는 선택지를 같은 자리에서 바꿔 보거나 나란히 놓고 승인·수정 필요·기각 또는 A/B/C 중 하나를 고른 뒤 의견을 남깁니다. 고른 답은 바로 저장되어 에이전트가 읽고 반영합니다. Claude에서는 비공개 아티팩트로 게시하고, 아티팩트가 없으면(Codex 등) 이 컴퓨터에서만 열리는 로컬 서버로 띄워 `answers.json`에 모읍니다. `ha` 계열에서 이런 질문이 많아지면 자동으로 이 페이지를 씁니다. 자세한 절차는 [스킬 본문](./skills/visual-ask/SKILL.md)에 있습니다.

### 내 말투로 쓰기

`/don:my-voice`(Codex에서는 `$don:my-voice`)는 본인 명의로 나가는 Slack 메시지와 메일을 본인이 직접 쓴 것처럼 쓰거나, 다른 스킬이나 AI가 만든 초안을 보내기 직전에 본인 말투로 다듬습니다. "내 말투로 답장 써 줘", "이거 뭐라고 답하지" 같은 요청에는 자동으로 실행되고, 후단계로 쓸 때는 초안을 붙여 명시 호출합니다.

말투는 사람마다 다르므로 플러그인에는 방법만 있고, 개인 말투 프로필과 실제 메시지 표본은 `~/.claude/don/voice/`(`profile.md`, `samples.md`)에 둡니다. 처음 쓸 때 "내 말투 프로필 만들어 줘"라고 하면 본인이 보낸 메시지를 읽어 프로필을 만듭니다. 이 폴더에는 실명과 업무 내용이 들어가므로 저장소에 올리지 않습니다.

결과물은 세 단계로 확인합니다. 금지 문자 검사 스크립트가 긴 줄표, 가운뎃점, 직접 입력한 불릿 문자 같은 글자를 막고, 긴 글은 본문과 스레드 댓글로 나누며, 중요한 글은 내용을 모르는 서브에이전트가 표본과 비교해 어색한 구절을 짚습니다. Slack 목록은 `- `로 써서 메신저의 목록 서식이 되게 하고, 기본 전달 방식은 초안 저장이며 직접 전송은 지시받았을 때만 합니다. 자세한 절차는 [스킬 본문](./skills/my-voice/SKILL.md)에 있습니다.

### 🗡️ Knife family (runtime-bounded task graph)

#### /don:ha — 기본 knife (default)

```
/don:ha "이 함수의 off-by-one 버그 고쳐줘"
```

`none` preset은 시작 전 질문 0개·0라운드이며, 승인·보안 등 실행 통제 경계가 아니라면 바로 실행한다. 하나의 사고 갈래로 수렴하는 작업에 적합하다.

#### /don:haq — 빠른 knife

```
/don:haq "결제 실패 시 재시도 로직 추가"
```

`quick`, 질문 0~4개, 최대 1라운드. 한 번의 빠른 사용자 결정 확인이 필요할 때 사용한다.

#### /don:haqq — 중간 knife

```
/don:haqq "이 분석 쿼리의 성능 문제 진단하고 개선"
```

`standard`, 질문 0~8개, 최대 2라운드. 첫 답변 뒤 남은 결정을 다시 평가하는 표준 발견에 사용한다.

#### /don:haqqq — 심층 knife

```
/don:haqqq "이 migration이 prod에 안전한지 tier 최상급으로 검증"
```

`deep`, 질문 0~12개, 최대 3라운드. 한 라운드에는 최대 4개만 묻는다. 기본 상한을 넘길 때는 사용자 동의를 받아 절대 상한 20개·5라운드까지 확장한다. 비가역·고위험 단일 문제에 적합하다.

## Tier 비교표

### 🗡️ Knife family (runtime-bounded task graph)

| Tier | 질문 수 | Rounds | Fleet | 용도 |
|---|---|---|---|---|
| /don:ha (default) | 0 | 0 | runtime-bounded task graph | 시작 전 질문 없음. 승인·보안 게이트와 실행 중 판단(`mid_run_decision`)만 확인 |
| /don:haq | 0-4 | 1 | runtime-bounded task graph | 빠른 확인 |
| /don:haqq | 0-8 | 2 | runtime-bounded task graph | 표준 발견 |
| /don:haqqq | 0-12 (동의 시 max 20) | 3 (동의 시 5) | runtime-bounded task graph | 고위험 단일 문제 심층 확인 |

## 8 Tracks

`/ha`는 요청을 트랙 하나로 보고, 트랙마다 꼭 지킬 3~5줄(`skills/ha/references/tracks.md`)을 따른다. 평소 절차는 모델이 판단하고, 되돌리기 어려운 변경·외부 공개, 재발 버그, 사용자 지정일 때만 트랙의 "무거운 경로"를 따른다.

| 트랙 | 핵심 |
|---|---|
| 버그 | 직접 재현하고 처음 잘못된 지점을 최소 수정 |
| 기능 | 데이터 형태와 경계를 먼저 정하고 실제 실행 경로로 확인 |
| 조사 | 읽기 전용, 근거 위치를 붙이고 사실과 추론을 구분 |
| 글쓰기·기획서 | 독자·핵심 메시지·목차 먼저, 마지막에 `korean-polish` |
| 데이터·수치 | 정의·실제 계산·교차 확인을 실행으로 확인 |
| 리팩터링 | 동작 고정 장치를 먼저 두고 빼고 나서 더함 |
| 프로토타입 | 산출물은 결정, 저장소 밖에서 변형 2~3개 |
| 맞춤 절차 | 반증 가능한 완료 조건과 단계별 확인 방법 먼저 |

## 주요 feature

- **Pre-Q / Post-Q Deep Reasoning**: 15개 연구 논문 기반 (Self-Ask, ToT, Least-to-Most, Plan-and-Solve, Uncertainty of Thoughts, Reflexion, Self-Refine, Chain-of-Verification 등)
- **Uncertainty-Driven Questioning**: Bayesian OED 이론 + arXiv:2503.16419 "Stop Overthinking" skip gate + Cowan 4-chunk working memory 한계 준수
- **Decision-Gated Questions**: 직접 `/ha`는 실행을 막는 승인·보안 경계만 묻고, 질문 tier는 `decision_quality` 선택을 우선순위대로 질문
- **Track-Aware Verification**: 트랙마다 꼭 지킬 확인을 `skills/ha/references/tracks.md`에 둔다. 대체물로 확인한 결과와 결론이 안 난 결과는 통과로 보고하지 않는다(`inconclusive`).

## 상세 리서치 리포트

don의 모든 설계 결정은 publicly verifiable 연구에 근거한다. 구체적인 benchmark 수치(Self-Ask +42% Bamboogle, ToT 4%→74% Game of 24, Reflexion 80→91% HumanEval, CoVe 50-70% hallucination 감소, UoT +120% MedDG, EVPI 1.5-2.7x question reduction 등), Before/After 비교, 20개 이상의 arXiv citation, NBER 1.5M ChatGPT taxonomy 매핑, 19개 expert discovery protocol 분석은 별도 문서를 참조.

[**docs/RESEARCH_REPORT.md**](./docs/RESEARCH_REPORT.md) — Universal Reasoning-and-Execution Pipeline의 Evidence Base (10,000+ 단어, 포괄적)

## Composable usage

### 🗡️ Knife family (runtime-bounded task graph)

| 호출 | 실행 범위 | 사용 시점 |
|------|---------|---------|
| `/don:ha "요청"` | 공통 상태 흐름 + 시작 전 질문 0개/0라운드 | 승인·보안 경계가 아닌 한 즉시 실행 |
| `/don:haq "요청"` | 공통 상태 흐름 + 최대 1라운드 | 빠른 확인 |
| `/don:haqq "요청"` | 공통 상태 흐름 + 최대 2라운드 | 표준 발견 |
| `/don:haqqq "요청"` | 공통 상태 흐름 + 최대 3라운드(동의 시 5) | 고위험 단일 문제 심층 확인 |

### 선택 가이드

| 상황 | 권장 |
|---|---|
| 문제가 한 갈래로 수렴, 산출물 단일 | `/don:ha` 계열 (knife) |
| 크거나 되돌리기 어려운 개발, 제품 방향이 정해지지 않은 작업 | `/don:staged-development` |
| 본인 이름으로 보낼 Slack 메시지나 메일, 보내기 직전 초안 다듬기 | `/don:my-voice` |

## License

MIT — see `LICENSE`.
