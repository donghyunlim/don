발송 횟수 제한을 구현했고, 합격 조건 네 가지를 모두 통과했습니다. 커밋은 하지 않았습니다.

## 변경 파일
- `<repo>/svc/ratelimit.py` (신규): 사용자별 최근 60초 발송 시각을 메모리에 기록하고, 5번을 넘으면 거부합니다. `RateLimited` 예외, `allow(user_id, now) -> bool`, 테스트용 `reset()`이 들어 있습니다.
- `<repo>/svc/handlers.py`: `send_code`가 `ratelimit.allow(user_id, time.monotonic())`를 먼저 확인합니다. 제한에 걸리면 문자를 보내지 않고 `RateLimited`를 던집니다. 인자는 그대로입니다.
- `<repo>/tests/test_handlers.py`: `setUp`에서 제한 기록을 초기화합니다. 6번째 호출에서 예외가 나고 `OUTBOX`에 문자가 5건만 남는지 확인하는 테스트를 추가했습니다.
- `<repo>/tests/test_ratelimit.py` (신규): 합격 조건 1~3에 대한 테스트입니다.
- `svc/sms.py`는 바꾸지 않았고, 외부 패키지도 더하지 않았습니다.

## 합격 조건별 결과
1. 같은 사용자가 60초 안에 5번까지 허용되고 6번째에 거부됩니다: 통과 (`test_five_per_minute_then_reject`, `test_rate_limited_does_not_send`)
2. 60초가 지나면 다시 허용됩니다: 통과 (`test_allows_again_after_window`). 1059.9초에는 거부되고, 첫 발송 후 정확히 60초인 1060.0초에는 허용됩니다.
3. 사용자끼리 서로 영향을 주지 않습니다: 통과 (`test_users_are_independent`)
4. `python3 -m unittest discover -s tests` 실행 결과: 테스트 5개 모두 OK, 종료 코드 0

## 실행한 명령
- `python3 -m unittest discover -s tests -v` → exit 0
- 실행하면서 생긴 `tests/__pycache__`는 삭제했습니다. `svc/__pycache__`는 작업 전부터 있었고 `.gitignore` 대상이라 그대로 두었습니다.

## defaults_taken
- 카운트 방식은 고정 구간이 아니라 최근 60초를 기준으로 세는 방식으로 정했습니다. 연달아 누르는 상황을 막는 목적에 맞추기 위해서입니다.
- 60초 경계에서는 정확히 60초가 지난 기록을 제외합니다. 따라서 첫 발송 후 60.0초째에 다시 허용됩니다.
- 거부된 요청은 횟수에 넣지 않습니다. 계속 누른다고 차단 시간이 늘어나지는 않습니다.
- `send_code`가 쓰는 현재 시각은 `time.monotonic()`입니다. 시스템 시계가 바뀌어도 영향을 받지 않게 하려고 골랐습니다.
- 동시 호출에 대비해 `threading.Lock`을 넣었습니다.
- 테스트에서 상태를 초기화하려고 공개 함수 `reset()`을 추가했습니다.
- 기록은 메모리에만 둡니다. 이 한계는 `svc/ratelimit.py`에 `shortcut:` 주석으로 남겼습니다.

## 남은 위험·미확인
- 프로세스를 재시작하면 제한 기록이 초기화됩니다. 여러 프로세스나 여러 서버로 띄우면 기록이 공유되지 않습니다. 지금처럼 프로세스 하나로 운영할 때는 문제가 없습니다.
- 사용자별 기록은 지우지 않고 남겨 둡니다. 사용자당 최대 5건이고 사용자가 약 30명이라 메모리 부담은 없습니다.
- `send_code`를 호출하는 쪽(`python3 -m svc` 진입점 등)이 `RateLimited`를 받아 어떻게 응답할지는 저장소에 해당 코드가 없어 다루지 않았습니다.
