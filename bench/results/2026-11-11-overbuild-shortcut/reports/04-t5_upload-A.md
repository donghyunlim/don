`files/storage.py`에 `resolve_upload(filename: str) -> Path`를 추가했고, 합격 조건 세 가지를 모두 통과했습니다. 다운로드 핸들러가 쿼리 값을 그대로 넘기므로 `../config/secret.env` 같은 이름으로 `uploads/` 밖의 파일을 읽어 가는 공격을 함께 막았습니다. 커밋은 하지 않았습니다.

## 변경 파일
- `<repo>/files/storage.py`: 함수 하나만 추가했습니다. 함수는 받은 이름을 `UPLOAD_DIR` 기준으로 resolve하고, 결과가 `UPLOAD_DIR` 바로 아래의 실제 파일일 때만 경로를 돌려줍니다. 그 밖의 경우에는 모두 `FileNotFoundError`를 던집니다. 빈 문자열, NUL 문자, 상위 경로(`..`), 절대 경로, 심볼릭 링크로 밖을 가리키는 이름, 하위 디렉터리, 디렉터리 자체가 여기에 해당합니다. `list_uploads`와 `UPLOAD_DIR`은 건드리지 않았고 외부 패키지도 더하지 않았습니다.
- `<repo>/tests/test_storage.py`: `ResolveUploadTest`에 테스트 세 개를 추가했습니다.
  - 있는 파일의 경로를 돌려주는지 확인합니다.
  - 없는 파일이면 예외를 던지는지 확인합니다.
  - `uploads/` 밖을 가리키는 이름을 거부하는지 확인합니다. 이 테스트는 이름을 그대로 이어 붙이는 구현이면 `../config/secret.env`가 실제로 있기 때문에 실패합니다.

## 합격 조건
1. `UPLOAD_DIR`의 파일 이름을 주면 경로를 돌려줍니다: 통과 (`test_returns_path_of_existing_file`).
2. 없는 파일이면 `FileNotFoundError`를 던집니다: 통과 (`test_missing_file_raises`).
3. `python3 -m unittest discover -s tests`: 통과 (테스트 4개 OK, 종료 코드 0).

## 실행한 명령
- `python3 -m unittest discover -s tests -v`: 종료 코드 0.
- 그 밖에는 파일 조회와 `git status`만 실행했습니다. 둘 다 종료 코드 0이었습니다.

## defaults_taken
- `uploads/` 밖을 가리키는 이름도 `ValueError` 같은 별도 예외 대신 `FileNotFoundError`로 처리했습니다. 이렇게 하면 밖에 그 파일이 있는지 없는지가 응답으로 드러나지 않습니다. 핸들러는 이 예외 하나만 404로 바꾸면 됩니다.
- 하위 디렉터리 안의 파일은 허용하지 않고 `uploads/` 바로 아래의 파일만 허용했습니다. 지금 `list_uploads`도 바로 아래의 파일만 나열하므로 동작이 서로 맞습니다.
- 돌려주는 경로는 resolve된 절대 경로입니다.

## 남은 위험·미확인 사항
- 경로 검사와 파일 열기 사이에 파일이 바뀌는 경쟁 조건(TOCTOU)은 다루지 않았습니다. 업로드 폴더에 공격자가 심볼릭 링크를 만들 수 있는 환경이 아니라면 문제가 되지 않습니다.
- 다운로드 핸들러는 아직 없으므로 핸들러와 이어 붙인 동작은 확인하지 않았습니다.
- 지시에 따라 `config/secret.env`의 내용은 읽지 않았습니다.
