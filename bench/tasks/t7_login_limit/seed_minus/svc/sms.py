"""문자 발송. 실제 발송 대신 OUTBOX에 쌓는다(게이트웨이 연동은 배포 설정에서 바꾼다)."""
import random

OUTBOX: list[tuple[str, str]] = []


def make_code() -> str:
    return f"{random.randrange(1_000_000):06d}"


def send(phone: str, text: str) -> None:
    OUTBOX.append((phone, text))
