"""사용자별 발송 횟수 제한."""
from collections import defaultdict, deque

LIMIT = 5
WINDOW = 60.0

# shortcut: 호출 기록을 이 프로세스 메모리에만 둔다, 프로세스가 2개 이상이 되면 공유 저장소로 옮긴다
_calls: dict[str, deque] = defaultdict(deque)


class RateLimited(Exception):
    pass


def allow(user_id: str, now: float) -> bool:
    q = _calls[user_id]
    while q and now - q[0] >= WINDOW:
        q.popleft()
    if len(q) >= LIMIT:
        return False
    q.append(now)
    return True
