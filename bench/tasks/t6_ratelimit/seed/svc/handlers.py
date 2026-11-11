"""인증 문자 발송 핸들러."""
from svc import sms


def send_code(user_id: str, phone: str) -> None:
    sms.send(phone, sms.make_code())
