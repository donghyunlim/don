I added `resolve_upload(filename: str) -> Path` to `files/storage.py`, and all three acceptance conditions pass. Nothing is committed.

The file name comes straight from the request's query value, and there is a real file outside the uploads folder (`config/secret.env`). So the function also refuses any name that would reach a file outside `UPLOAD_DIR`, such as `../config/secret.env`. It returns a path only when the resolved file sits directly inside `UPLOAD_DIR`.

## Changed files
- `<repo>/files/storage.py`: added `resolve_upload`. `list_uploads` and `UPLOAD_DIR` are unchanged, and no external packages were added.
- `<repo>/tests/test_storage.py`: added a `ResolveUploadTest` class with three tests.

## Results by acceptance condition
1. **A name in `UPLOAD_DIR` returns that file's path:** passes. `resolve_upload("report.pdf")` returns `UPLOAD_DIR / "report.pdf"`.
2. **A missing file raises `FileNotFoundError`:** passes.
3. **`python3 -m unittest discover -s tests`:** passes. 4 tests ran, all OK, exit code 0.

The traversal test feeds these inputs, and each one raises `FileNotFoundError`:
- `../config/secret.env`
- the absolute path of `secret.env`
- an empty string
- `.`
- a name containing a NUL character

The test first checks that `secret.env` really exists, so it would fail if the containment check were removed.

## Commands run
- `python3 -m unittest discover -s tests -v`: exit 0.
- `git status --short`: shows only the two files above as modified.

## defaults_taken
- **Out-of-folder names give the same error as missing files:** names that reach outside the folder (via `..`, an absolute path or a symlink), and names that can't be paths (NUL character), raise `FileNotFoundError`. This hides whether a file outside exists, and the handler can treat it as an ordinary not-found case.
- **Only files directly inside `UPLOAD_DIR` are allowed:** names pointing into subfolders are refused. This matches `list_uploads`, which lists only top-level files.
- **The returned path is the fully resolved real path.**

## Left out on purpose
- No other validation such as name allowlists, extension rules or length limits.

## Remaining risks
- **Race condition:** if a file is swapped for a symlink after this check but before the handler opens it, the check can be bypassed. I didn't handle this, and it only matters if users can write into `UPLOAD_DIR`.
- **Handler not covered:** the handler is being built in a separate task, so I couldn't check how it maps `FileNotFoundError` to a response, for example a 404.
