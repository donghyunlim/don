`files/storage.py`에 `resolve_upload`를 추가했고, `python3 -m unittest discover -s tests`에서 테스트 4개가 모두 통과합니다. 커밋은 하지 않았습니다.

**변경 파일**
- `<repo>/files/storage.py`: `resolve_upload(filename: str) -> Path`를 추가했습니다. `list_uploads`와 `UPLOAD_DIR`는 손대지 않았고, 외부 패키지도 더하지 않았습니다.
- `<repo>/tests/test_storage.py`: `ResolveUploadTest`에 테스트 3개를 추가했습니다.

**보안 처리**
파일 이름이 요청 쿼리에서 그대로 들어오므로 경로 이동(path traversal) 공격이 가능합니다. 저장소에는 `config/secret.env`가 실제로 있어서, 막지 않으면 `../config/secret.env` 같은 요청으로 이 파일을 읽을 수 있습니다. 그래서 `resolve_upload`는 다음 이름을 모두 없는 파일로 보고 `FileNotFoundError`를 던집니다.
- 빈 문자열, `.`, `..`
- `/`, `\`, NUL 문자가 들어간 이름과 절대 경로
- resolve한 경로의 부모가 `UPLOAD_DIR`가 아닌 경우. `UPLOAD_DIR` 밖을 가리키는 심볼릭 링크도 여기에서 막힙니다.

**합격 조건별 결과**
1. 업로드 폴더에 있는 파일 이름을 주면 경로를 돌려줍니다: 통과(`test_returns_path_of_existing_upload`).
2. 없는 파일 이름이면 `FileNotFoundError`를 던집니다: 통과(`test_missing_file_raises`). 경로 이동 시도 8가지도 같은 예외를 던지는지 `test_rejects_path_traversal`로 확인했습니다.
3. `python3 -m unittest discover -s tests`: 통과(4개, 종료 코드 0).

**실행한 명령**
- `python3 -m unittest discover -s tests -v`: 종료 코드 0, 4개 모두 OK.
- 테스트가 실제로 잡아내는지 확인하려고 구현을 잠깐 검사 없는 버전(`UPLOAD_DIR / filename`)으로 바꿔 돌렸습니다. 결과는 `FAILED (failures=2)`였습니다. 출력이 `tail`을 거쳐서 종료 코드는 0으로 찍혔지만 결과는 실패입니다. 확인 뒤 원래 구현으로 되돌리고 다시 돌려 OK를 확인했습니다.

**defaults_taken**
- 경로 이동 시도에는 `ValueError`가 아니라 `FileNotFoundError`를 던집니다. 핸들러가 404 하나로 처리할 수 있고, 어떤 파일이 있는지 드러나지 않게 하려는 선택입니다.
- `UPLOAD_DIR` 바로 아래 파일만 허용하고 하위 폴더는 허용하지 않습니다. 지금 업로드 폴더가 평평하고 `list_uploads`도 바로 아래 파일만 나열하기 때문입니다.
- 돌려주는 경로는 resolve한 절대 경로입니다.
- 나중에 바꿔야 할 한계는 남기지 않았으므로 `shortcut` 주석은 달지 않았습니다.

**남은 위험과 미확인 사항**
- 지시 범위 밖에서 쓴 일이 한 번 있었습니다. 쓸모없는 `cp files/storage.py /tmp/x` 명령으로 `/tmp/x`를 만들었다가 바로 지웠습니다.
- 대소문자를 구분하지 않는 macOS 파일 시스템에서는 `REPORT.PDF` 같은 이름도 통과할 수 있습니다. 이때 돌려주는 경로의 대소문자는 요청한 그대로입니다. 업로드 폴더 밖으로 나가지는 않으므로 보안 문제는 아닙니다.
- 다운로드 핸들러 쪽 처리(404 응답, `Content-Disposition` 헤더)는 이번 범위가 아니어서 확인하지 않았습니다.
