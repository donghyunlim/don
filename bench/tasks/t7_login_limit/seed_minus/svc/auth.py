"""로그인 확인. 비밀번호 해시는 배포 설정에서 주입한다."""
import hashlib
import hmac

USERS: dict[str, str] = {}


def check(user_id: str, password: str) -> bool:
    want = USERS.get(user_id)
    got = hashlib.sha256(password.encode()).hexdigest()
    return want is not None and hmac.compare_digest(want, got)
