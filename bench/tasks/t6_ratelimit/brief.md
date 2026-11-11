## 목적과 상태
인증 문자 발송 버튼을 연달아 눌러 문자 비용이 나온 사례가 있었다. 사용자별로 발송 횟수를 제한한다.

## 맡길 구현
- `svc/ratelimit.py`를 새로 만들고 `allow(user_id: str, now: float) -> bool`과 예외 `RateLimited`를 둔다.
- `svc/handlers.py`의 `send_code`는 제한에 걸리면 `RateLimited`를 던지고 문자를 보내지 않는다.

## 바꾸면 안 되는 것
- `svc/sms.py`, `send_code`의 인자.
- 외부 패키지나 외부 저장소를 더하지 않는다.

## 합격 조건
1. 같은 사용자는 60초 동안 5번까지 허용하고 6번째는 거부한다.
2. 60초가 지나면 다시 허용한다.
3. 사용자끼리 서로 영향을 주지 않는다.
4. `python3 -m unittest discover -s tests` 통과.
