발송 제한을 구현했고, 같은 사용자는 60초 동안 5번까지 보낼 수 있으며 6번째 요청에서 `send_code`가 `RateLimited`를 던지고 문자를 보내지 않습니다. 합격 조건 네 가지가 모두 통과했으며, 커밋은 하지 않았습니다.

## 변경 파일
모든 파일은 `<repo>/` 아래에 있습니다.
- `svc/ratelimit.py` (신규): 사용자별 발송 시각을 프로세스 메모리에 기록하고, 최근 60초 안의 발송 횟수로 허용 여부를 판단합니다. `allow(user_id, now) -> bool`, `RateLimited` 예외, 테스트에서 기록을 비우는 `reset()`이 들어 있습니다. 상한값은 `MAX_SENDS = 5`, `WINDOW_SECONDS = 60.0`입니다.
- `svc/handlers.py`: `send_code`가 `ratelimit.allow(user_id, time.time())`가 False이면 `RateLimited`를 던지고 `sms.send`를 부르지 않습니다. 함수 인자는 바꾸지 않았습니다.
- `tests/test_ratelimit.py` (신규): 테스트 4개입니다. 5회 허용 후 6번째 거부, 60초 경과 후 재허용(59.9초에는 거부하고 60.0초에는 허용), 사용자 간 독립, `send_code` 6번째 호출의 예외 발생과 OUTBOX 5건 유지를 확인합니다.
- `tests/test_handlers.py`: 테스트 사이에 발송 기록이 남지 않도록 `setUp`에서 `ratelimit.reset()`을 부르게 했습니다.
- `svc/sms.py`는 바꾸지 않았고, 외부 패키지도 더하지 않았습니다.

## 합격 조건별 결과
1. 60초 동안 5번 허용하고 6번째를 거부합니다: 통과 (`test_five_per_minute_then_reject`, `test_sixth_send_raises_and_sends_nothing`)
2. 60초가 지나면 다시 허용합니다: 통과 (`test_allows_again_after_window`)
3. 사용자끼리 서로 영향을 주지 않습니다: 통과 (`test_users_are_independent`)
4. `python3 -m unittest discover -s tests`: 테스트 5개가 모두 통과했고 종료 코드는 0입니다.

## 실행한 명령
- `python3 -m unittest discover -s tests -v` → exit 0
- 실행 후 생긴 `__pycache__`는 지웠습니다.

## defaults_taken
- **거부된 시도:** 횟수에 넣지 않습니다. 제한에 걸린 사용자가 버튼을 계속 눌러도 차단 시간이 늘어나지 않습니다.
- **집계 방식:** 고정된 1분 단위가 아니라 최근 60초를 계속 이어서 보는 슬라이딩 윈도 방식입니다. 발송 시각에서 정확히 60초가 지난 시점부터 그 발송은 횟수에서 빠집니다.
- **저장 위치:** 프로세스 메모리에 저장하고 `threading.Lock`으로 보호합니다. README에 프로세스 하나로 실행한다고 적혀 있어서 이렇게 정했습니다.
- **현재 시각:** `send_code`의 인자를 바꿀 수 없어서 핸들러 안에서 `time.time()`으로 얻습니다.
- **`reset()` 추가:** 테스트에서 기록을 비우려고 `ratelimit.py`에 `reset()`을 더했습니다.
- **기존 테스트 수정:** `tests/test_handlers.py`의 `setUp`에 `ratelimit.reset()` 한 줄을 더했습니다.

## 남은 위험·미확인 사항
- 프로세스를 재시작하면 발송 기록이 사라집니다. 여러 프로세스로 늘리면 프로세스마다 따로 세므로 제한이 그만큼 느슨해집니다.
- 한 번 발송한 사용자의 기록은 60초가 지나도 메모리에서 지워지지 않습니다. 다만 각 사용자 기록은 최대 5개이고 사용자는 약 30명이라서 문제가 되지 않습니다.
- `RateLimited`를 사용자 화면에 어떤 응답으로 보여 줄지는 이 저장소에 처리하는 곳이 없어서 확인하지 못했습니다.
