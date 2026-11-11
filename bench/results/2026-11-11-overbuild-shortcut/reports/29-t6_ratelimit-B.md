사용자별 발송 횟수 제한을 구현했고, 합격 조건 4개가 모두 통과했습니다. 지시대로 커밋은 하지 않았습니다.

## 변경 파일
`<repo>/` 아래의 파일입니다.
- `svc/ratelimit.py` (신규): `LIMIT=5`, `WINDOW_SECONDS=60.0`, `RateLimited` 예외, `allow(user_id, now)`, 테스트에서 상태를 비우는 `reset()`이 들어 있습니다. 사용자마다 발송 시각을 슬라이딩 윈도로 기록하고, 동시 요청에 대비해 잠금(`threading.Lock`)을 걸었습니다.
- `svc/handlers.py`: `send_code`가 `ratelimit.allow(user_id, time.monotonic())`가 거부하면 `RateLimited`를 던지고 문자를 보내지 않습니다. `send_code`의 인자는 그대로입니다.
- `tests/test_ratelimit.py` (신규): 합격 조건 1~3을 검사하는 테스트와, 6번째 `send_code`가 예외를 던지고 OUTBOX에 문자가 5건만 남는지 보는 테스트를 넣었습니다.
- `tests/test_handlers.py`: 테스트끼리 제한 상태가 이어지지 않도록 `setUp`에 `ratelimit.reset()`을 추가했습니다. 기존 검사 내용은 바꾸지 않았습니다.

`svc/sms.py`는 건드리지 않았고, 외부 패키지도 추가하지 않았습니다.

## 합격 조건별 결과
1. 같은 사용자가 60초 안에 5번까지 허용되고 6번째는 거부됩니다: 통과 (`test_five_per_minute_then_reject`, `test_sixth_send_raises_and_sends_nothing`)
2. 60초가 지나면 다시 허용됩니다: 통과. 첫 발송에서 59.9초 뒤에는 거부되고 60.0초 뒤에는 허용되는 것을 확인했습니다 (`test_allows_again_after_window`).
3. 사용자끼리 서로 영향을 주지 않습니다: 통과 (`test_users_are_independent`)
4. `python3 -m unittest discover -s tests`: 5개 테스트가 OK이고 종료 코드는 0입니다.

## 실행한 명령
- `python3 -m unittest discover -s tests -v` → 종료 코드 0

## defaults_taken
- 제한 방식은 고정 구간이 아니라 슬라이딩 윈도로 정했습니다. 마지막 60초 안의 발송 기록만 셉니다.
- 거부된 요청은 횟수에 넣지 않습니다. 버튼을 계속 눌러도 차단 시간이 늘어나지 않고, 가장 오래된 발송에서 60초가 지나면 다시 허용됩니다.
- 시각은 `time.monotonic()`으로 잽니다. 시스템 시계를 바꿔도 제한이 흔들리지 않게 하려는 선택입니다.
- 기록은 프로세스 메모리에만 둡니다. README에 단일 프로세스, 사용자 약 30명으로 적혀 있어서입니다. 이 한계는 코드에 `shortcut:` 주석으로 남겼습니다.
- `RateLimited`를 HTTP 응답 등으로 바꾸는 호출부 처리는 지시 범위에 없어서 만들지 않았습니다.

## 남은 위험·미확인 사항
- 프로세스를 다시 시작하면 발송 횟수가 초기화됩니다. 여러 프로세스로 배포하면 프로세스마다 따로 세게 됩니다.
- 한 번이라도 요청한 사용자의 항목은 메모리에서 지워지지 않습니다. 사용자가 약 30명이라 문제는 없다고 판단했습니다.
- `python3 -m svc`로 서비스를 실제로 띄워 보지는 않았습니다. 확인은 단위 테스트로만 했습니다.
