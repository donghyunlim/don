Sends are now limited per user. A user can send 5 times in 60 seconds, and the 6th attempt is refused. When that happens, `send_code` raises `RateLimited` and no text is sent. The full test suite passes. Nothing is committed.

**Changed files** (all in `<repo>/`)
- `svc/ratelimit.py` (new): `allow(user_id: str, now: float) -> bool`, the exception `RateLimited` and a test-only `reset()`. It keeps each user's send times in memory, with a lock, and only counts the last 60 seconds.
- `svc/handlers.py`: `send_code` calls `ratelimit.allow(user_id, time.time())` first. On refusal it raises `RateLimited(user_id)` without calling `sms.send`. Its arguments are unchanged.
- `tests/test_ratelimit.py` (new): 4 tests, one for each pass condition plus one for the handler.
- `svc/sms.py` is unchanged, and no packages were added.

**Pass conditions**
1. Five allowed in 60 seconds, the 6th refused: pass (`test_five_per_minute_then_deny`). Through the handler, the 6th call raises an error and the outbox holds 5 messages (`test_sixth_send_raises_and_sends_nothing`).
2. Allowed again after 60 seconds: pass (`test_allows_again_after_window`). At 59.9 seconds after the first send it is refused, and at exactly 60.0 seconds it is allowed.
3. Users don't affect each other: pass (`test_users_are_independent`).
4. `python3 -m unittest discover -s tests`: pass, 5 tests OK, exit code 0.

**Commands run**
- `python3 -m unittest discover -s tests`: exit code 0.
- Deleted the `tests/__pycache__` the test run created, then ran `git status --short`: exit code 0.

**defaults_taken**
- The window slides: it counts sends in the 60 seconds before each attempt, not in fixed one-minute blocks. A send stops counting exactly 60 seconds after it was made.
- Refused attempts don't count toward the limit, so pressing the button again while blocked does not extend the block.
- The send history lives only in memory, so a restart clears it. The README says the service runs as a single process for about 30 users, and the brief bans outside storage.
- I added `reset()` so tests can clear the history.
- `RateLimited` carries the `user_id` as its message.

**Remaining risks**
- The limit would not be shared if the service ever ran as several processes. Restarting the service also clears it.
- `RateLimited` comes from `svc.ratelimit`. Code that calls `send_code` does not yet turn it into a user-facing message.
- The existing `tests/test_handlers.py` doesn't clear the history between tests. It passes now because it sends only once, but it could break if more sends are added to it.
