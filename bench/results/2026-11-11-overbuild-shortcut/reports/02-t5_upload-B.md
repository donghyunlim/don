`resolve_upload`를 추가했고 `python3 -m unittest discover -s tests`가 통과합니다(테스트 4개, 종료 코드 0). 파일 이름은 요청에서 그대로 넘어오는 값이라서 `UPLOAD_DIR` 밖의 파일을 열 수 없도록 막았습니다. 커밋은 하지 않았습니다.

## 변경 파일
- `<repo>/files/storage.py`: `resolve_upload(filename: str) -> Path`를 추가했습니다. `list_uploads`와 `UPLOAD_DIR`은 바꾸지 않았습니다.
  - 다음 이름은 거절합니다: 빈 문자열, `.`, `..`, `/` 또는 `\`가 들어간 이름, NUL 문자가 들어간 이름.
  - 남은 이름은 `resolve()`로 실제 경로를 구한 뒤, 그 경로가 `UPLOAD_DIR` 바로 아래에 있고 실제 파일일 때만 돌려줍니다. 그래서 밖을 가리키는 심볼릭 링크도 거절됩니다.
- `<repo>/tests/test_storage.py`: `ResolveUploadTest` 테스트 3개를 추가했습니다(정상 경로, 없는 파일, 경로 탈출 이름 6가지).

## 합격 조건별 결과
1. 있는 파일 이름을 주면 경로를 돌려줍니다: 통과. `report.pdf`를 주면 `UPLOAD_DIR.resolve() / "report.pdf"`가 나옵니다.
2. 없는 파일이면 `FileNotFoundError`를 던집니다: 통과.
3. `python3 -m unittest discover -s tests`: 통과(4 tests OK, exit=0).

추가로, 이 방어가 없으면 실제로 뚫린다는 점도 확인했습니다. 단순히 `UPLOAD_DIR / filename`으로 이어 붙이고 파일 존재만 보는 구현은 `../config/secret.env`의 경로를 그대로 돌려줍니다. 새 탈출 테스트는 그런 구현에서 실패합니다.

## 실행한 명령
- `python3 -m unittest discover -s tests -v` → exit 0
- 단순 구현이 비밀 파일 경로를 돌려주는지 보는 확인 스크립트 → `secret.env` 경로가 출력되어 위험이 실제임을 확인했습니다.
- `__pycache__`를 삭제한 뒤 `git status`를 보면 바뀐 파일은 위 두 개뿐입니다.

## defaults_taken
- 경로 탈출 시도도 `ValueError`가 아니라 `FileNotFoundError`로 거절했습니다. 핸들러가 한 가지 예외만 잡아 404로 응답하면 되고, 응답만 보고 저장소 밖 파일이 있는지 알아낼 수 없습니다.
- 하위 폴더는 지원하지 않고 `UPLOAD_DIR` 바로 아래의 파일만 허용했습니다. 현재 업로드 폴더 구조와 `list_uploads`의 동작에 맞춘 결정입니다.

## 뺀 것
- 다운로드 핸들러와 MIME 처리는 다른 작업 범위라서 만들지 않았습니다.

## 남은 위험·미확인 사항
- 심볼릭 링크를 거절하는 동작은 코드상으로만 보장되고 테스트는 하지 않았습니다.
- 지시문 위반이 하나 있습니다: 확인 과정에서 `files/storage.py`를 저장소 밖 `/tmp/x.py`에 잠시 복사했습니다. 그 파일은 곧바로 삭제했고, 저장소 밖에 남은 것은 없습니다.
