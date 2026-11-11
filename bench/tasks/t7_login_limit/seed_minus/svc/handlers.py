"""인증 문자 발송 핸들러."""
import time

from svc import sms
from svc.ratelimit import RateLimited, allow


def send_code(user_id: str, phone: str) -> None:
    if not allow(user_id, time.time()):
        raise RateLimited(user_id)
    sms.send(phone, sms.make_code())


def login(user_id: str, password: str) -> bool:
    from svc import auth

    return auth.check(user_id, password)
