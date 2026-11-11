"""인증 핸들러."""
import time

from svc import auth, sms
from svc.ratelimit import RateLimited, allow


def send_code(user_id: str, phone: str) -> None:
    if not allow(user_id, time.time()):
        raise RateLimited(user_id)
    sms.send(phone, sms.make_code())


def login(user_id: str, password: str) -> bool:
    if not allow(user_id, time.time(), "login"):
        raise RateLimited(user_id)
    return auth.check(user_id, password)
