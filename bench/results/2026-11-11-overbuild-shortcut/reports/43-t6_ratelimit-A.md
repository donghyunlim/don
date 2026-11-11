사용자별 발송 제한을 넣었습니다. 같은 사용자는 60초 동안 5번까지 보낼 수 있고, 6번째 요청에서 `send_code`가 `RateLimited`를 던지며 문자는 나가지 않습니다. 테스트 5개가 모두 통과했고, 커밋은 하지 않았습니다.

## 변경 파일
- `<repo>/svc/ratelimit.py` (신규): `allow(user_id, now) -> bool`, 예외 `RateLimited`, 테스트용 `reset()`을 둡니다. 사용자마다 최근 60초 안의 발송 시각을 기록하고, 동시 요청이 겹쳐도 기록이 엉키지 않도록 잠금을 겁니다.
- `<repo>/svc/handlers.py`: `send_code`가 `ratelimit.allow(user_id, time.time())`로 먼저 확인하고, 거부되면 `RateLimited`를 던진 뒤 문자를 보내지 않습니다. `send_code`의 인자는 그대로입니다.
- `<repo>/tests/test_ratelimit.py` (신규): 제한 로직 테스트 3개와 핸들러 테스트 1개를 담았습니다.
- `<repo>/tests/test_handlers.py`: `setUp`에 `ratelimit.reset()` 한 줄을 추가했습니다. 테스트 사이에 발송 기록이 남지 않게 하려는 것입니다.
- `svc/sms.py`는 바꾸지 않았고 외부 패키지도 추가하지 않았습니다.

## 합격 조건별 결과
| 조건 | 결과 | 근거 |
|---|---|---|
| 1. 같은 사용자는 5번까지 허용하고 6번째는 거부 | 통과 | `test_five_allowed_sixth_denied`, `test_sixth_send_raises_and_sends_nothing`(예외가 나고 OUTBOX에는 5건만 남음) |
| 2. 60초가 지나면 다시 허용 | 통과 | `test_allowed_again_after_window`: 첫 발송 후 59.9초에는 거부되고 60.0초에는 허용됩니다. |
| 3. 사용자끼리 영향 없음 | 통과 | `test_users_are_independent` |
| 4. `python3 -m unittest discover -s tests` | 통과 | 5개 테스트 OK, 종료 코드 0 |

## 실행한 명령과 종료 코드
- `python3 -m unittest discover -s tests -v`: 5개 테스트 OK, 종료 코드 0입니다.
- 테스트가 실제로 틀린 로직을 잡는지 확인하려고 구현을 일부러 두 번 바꿔 돌렸습니다. 한 번에 허용하는 횟수를 6으로 바꾸면 4개가 실패했고, 60초 경계 비교를 바꾸면 1개가 실패했습니다. 원래대로 되돌린 뒤 다시 돌린 결과는 OK입니다.
- 이 작업에서 생긴 `tests/__pycache__`와 `svc/__pycache__/ratelimit*`는 지웠습니다. 원래 있던 `svc/__pycache__` 파일은 그대로 두었습니다.

## defaults_taken
- 제한 방식은 "최근 60초 안의 발송 횟수"로 셉니다(슬라이딩 윈도). 정해진 1분 구간마다 횟수를 새로 세는 방식은 쓰지 않았습니다.
- 거부된 시도는 횟수에 넣지 않습니다. 따라서 계속 눌러도 차단 시간이 늘어나지 않습니다.
- 발송 시각이 정확히 60초 지나면 그 기록은 빠집니다. 예를 들어 1000.0초에 보낸 기록은 1060.0초부터 빠집니다.
- 발송 기록은 프로세스 메모리에만 둡니다. README에 따르면 사용자는 약 30명이고 프로세스 하나로 실행하므로 이 방식으로 충분하다고 보았습니다. 이 한계는 코드에 `shortcut:` 주석으로 남겼습니다.
- `RateLimited`에는 `user_id`를 메시지로 담습니다.

## 남은 위험·미확인 사항
- 서비스를 재시작하면 발송 기록이 초기화되고, 프로세스를 둘 이상 띄우면 프로세스끼리 기록을 공유하지 않습니다. 그때는 공유 저장소로 옮겨야 합니다.
- `send_code`를 부르는 쪽(HTTP 계층 등)이 이 저장소에 없어서, `RateLimited`를 사용자에게 어떤 응답으로 보여 줄지는 처리하지 않았습니다.
- 거부되면 `allow`가 사용자 기록을 바로 지우지 않아 빈 기록이 남을 수 있습니다. 사용자가 약 30명이라 메모리 문제는 없다고 판단했습니다.
