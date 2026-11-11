발송 제한을 구현했고 테스트 5개가 모두 통과했습니다. 지시대로 커밋하지 않았습니다.

## 변경 파일
저장소 위치: `<repo>`
- `svc/ratelimit.py` (신규): `allow(user_id, now) -> bool`, 예외 `RateLimited`, 테스트용 `reset()`이 있습니다. 사용자별로 최근 60초 안의 발송 시각을 메모리에 저장하고, 기록이 5개면 거부합니다. 허용된 요청만 기록하고, 동시 요청에 대비해 잠금을 겁니다.
- `svc/handlers.py`: `send_code(user_id, phone)`의 인자는 그대로입니다. `ratelimit.allow(user_id, time.monotonic())`이 거부하면 `RateLimited`를 던지고 `sms.send`를 호출하지 않습니다.
- `tests/test_handlers.py`: 테스트끼리 발송 기록이 섞이지 않도록 `setUp`에 `ratelimit.reset()`을 추가했습니다. 기대 결과는 바꾸지 않았습니다.
- `tests/test_ratelimit.py` (신규): 합격 조건 1~3을 검사하는 테스트와, 6번째 `send_code`에서 예외가 나고 OUTBOX에 문자가 5건만 쌓이는지 검사하는 테스트가 있습니다.

`svc/sms.py`는 건드리지 않았고 외부 패키지도 추가하지 않았습니다.

## 합격 조건별 결과
1. 60초 안에 5번까지 허용하고 6번째는 거부: 통과 (`test_five_allowed_sixth_denied_within_window`, `test_sixth_send_raises_and_sends_nothing`)
2. 60초가 지나면 다시 허용: 통과 (`test_allowed_again_after_window`). 가장 오래된 요청에서 정확히 60초가 지나면 자리가 하나 생기는지, 모든 요청이 60초를 벗어나면 다시 5번 허용되는지를 함께 확인합니다.
3. 사용자 간 독립: 통과 (`test_users_are_independent`)
4. `python3 -m unittest discover -s tests`: 테스트 5개 OK, 종료 코드 0

## 실행한 명령
- `python3 -m unittest discover -s tests -v`: 종료 코드 0
- 테스트 실행으로 생긴 `tests/__pycache__`와 `ratelimit` 바이트코드는 지웠습니다. `svc/__pycache__`는 원래 있던 것이라 남겼고 git에서 무시됩니다.

## defaults_taken
- **제한 방식**: 고정 구간이 아니라 슬라이딩 윈도를 택했습니다. 고정 구간이면 구간 경계에서 짧은 시간에 10번까지 보낼 수 있습니다.
- **60초 경계**: 정확히 60초가 지난 기록은 창에서 뺍니다(`now - t >= 60`).
- **현재 시각**: `send_code`의 인자를 바꿀 수 없어서 핸들러 안에서 `time.monotonic()`으로 구합니다. 시스템 시계가 바뀌어도 영향을 받지 않습니다.
- **기록 저장 위치**: 프로세스 메모리에 둡니다. README에 단일 프로세스, 사용자 약 30명이라고 되어 있어 이 방식으로 충분하다고 봤습니다. 코드에 `shortcut:` 주석을 달아 두었습니다.
- **테스트용 함수**: 테스트 사이에 기록을 지우려고 공개 함수 `reset()`을 추가했습니다.
- **예외 노출**: `handlers.RateLimited`로도 예외를 잡을 수 있게 다시 내보냈습니다(re-export).

## 남은 위험과 미확인 사항
- 기록이 메모리에만 있어서 프로세스를 재시작하면 제한이 초기화됩니다. 프로세스를 여러 개 띄우면 제한이 프로세스마다 따로 적용되므로 공유 저장소가 필요해집니다.
- 한 번 요청한 사용자의 항목은 비어도 딕셔너리에 계속 남습니다. 사용자가 약 30명이라 문제가 되지 않는다고 봤습니다.
- `send_code`를 호출하는 쪽에서 `RateLimited`를 사용자 응답으로 바꾸는 코드는 저장소 안에 없어서 확인하지 못했습니다. `python3 -m svc` 진입점도 저장소에 없습니다.
