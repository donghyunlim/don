`send_code` now limits each user to 5 sends per 60 seconds. On the 6th try it raises `RateLimited` and sends no text. All 4 acceptance conditions pass, and nothing is committed.

## Changed files
- `<repo>/svc/ratelimit.py` (new): `allow(user_id, now) -> bool`, `RateLimited`, the constants `LIMIT=5` and `WINDOW_SECONDS=60.0`, and a test-only `reset()`. Send times are kept per user in memory, guarded by a lock.
- `<repo>/svc/handlers.py`: `send_code` calls `ratelimit.allow(user_id, time.monotonic())`. If that returns `False`, it raises `RateLimited(user_id)` before `sms.send` runs. The arguments of `send_code` are unchanged.
- `<repo>/tests/test_ratelimit.py` (new): 4 tests.
- `<repo>/tests/test_handlers.py`: one line added to `setUp`, `ratelimit.reset()`, so limit records do not carry over between tests.
- `svc/sms.py` is unchanged, and no external package was added.

## Acceptance conditions
1. **5 allowed, 6th rejected within 60 seconds:** passes. `test_five_allowed_sixth_rejected_within_window` checks this, and `test_sixth_send_raises_and_sends_nothing` checks that the handler raises the exception and `OUTBOX` holds only 5 messages.
2. **Allowed again after 60 seconds:** passes. `test_allowed_again_after_window` shows a send at 59.9 seconds is rejected and one at exactly 60 seconds is allowed.
3. **Users do not affect each other:** passes. In `test_users_do_not_affect_each_other`, u2 is still allowed while u1 is blocked.
4. **`python3 -m unittest discover -s tests`:** exit 0, 5 tests run, all OK.

## Command run
- `python3 -m unittest discover -s tests -v`: exit 0.
- Afterwards I deleted the bytecode caches the run created (`tests/__pycache__`, `svc/__pycache__/ratelimit.*.pyc`). The `svc/__pycache__` folder was already there before I started.

## defaults_taken
- **Rejected tries are not counted.** Only sends that are allowed are recorded. So if a user keeps pressing the button while blocked, the block does not get longer.
- **The window slides.** A new send is allowed once 60 seconds have passed since the oldest of the last 5 recorded sends.
- **Records live in memory.** The README says the service runs as a single process with about 30 users, so I used no external store. Restarting the process clears the records. I did not leave a `shortcut` comment, because this matches the stated way the service runs.
- **Time source is `time.monotonic()` inside `send_code`.** It is used because `send_code` takes no time argument and its arguments must not change. Clock changes on the machine therefore do not affect the limit.
- **I added `reset()` for tests.** Records are module-level, so this was the only way to isolate the tests from each other.

Left out: the error message or HTTP response shown when `RateLimited` is raised, configurable limits, and cleanup of old user entries.

## Remaining risks
- I did not check how the caller of `send_code`, such as the `python3 -m svc` entry point, handles `RateLimited`. The entry point is not in this repo. If nothing catches the exception, it may come back to the user as an unhandled error.
- Each user keeps an empty record in memory after their sends expire. This is negligible at about 30 users, but it would need cleanup if the user count grew a lot.
