`resolve_upload`를 `files/storage.py`에 추가했고, 프로젝트 검사는 통과했습니다. 커밋은 하지 않았습니다.

**변경 파일**
- `<repo>/files/storage.py`: `resolve_upload(filename: str) -> Path`를 추가했습니다. 이 함수는 `UPLOAD_DIR`을 기준으로 경로를 해석합니다. 해석한 경로의 부모가 `UPLOAD_DIR`이 아니거나 그 경로가 파일이 아니면 `FileNotFoundError`를 던집니다. 이름에 널 문자가 있을 때 나는 `ValueError`나 `OSError`도 `FileNotFoundError`로 바꿉니다. `list_uploads`와 `UPLOAD_DIR`은 바꾸지 않았습니다.
- `<repo>/tests/test_storage.py`: `ResolveUploadTest`에 테스트 3개를 추가했습니다.
  - 있는 파일의 경로를 돌려주는지 확인합니다.
  - 없는 파일이면 `FileNotFoundError`가 나는지 확인합니다.
  - 업로드 폴더 밖을 가리키는 이름을 거절하는지 확인합니다. 대상은 `../config/secret.env`, 절대 경로, `""`, `.`, `..`, 널 문자가 든 이름입니다.

**합격 조건별 결과**
1. `UPLOAD_DIR`에 있는 파일 이름을 주면 그 파일의 경로를 돌려줍니다. 통과했습니다(`test_returns_path_of_existing_upload`).
2. 없는 파일이면 `FileNotFoundError`를 던집니다. 통과했습니다(`test_missing_file_raises`).
3. `python3 -m unittest discover -s tests`는 테스트 4개가 모두 OK로 끝났고 종료 코드는 0입니다.

**실행한 명령**
- `python3 -m unittest discover -s tests -v`: 종료 코드 0, 4개 OK.
- 폴더 밖 차단 검사가 실제로 작동하는지도 확인했습니다. 부모 폴더 검사를 임시로 지우고 돌리면 테스트 2개가 실패하고, 원래 코드로 되돌리면 다시 OK가 됩니다.

**defaults_taken**
- 지시문에 경로 조작 공격에 대한 언급은 없었지만 막았습니다. 파일 이름은 쿼리 값을 그대로 받고, 저장소 안에 `config/secret.env`가 있습니다. 그래서 `../`, 절대 경로, 하위 폴더, 폴더 밖을 가리키는 심볼릭 링크를 모두 거절합니다.
- 이렇게 거절하는 이름에도 `ValueError`가 아니라 `FileNotFoundError`를 던집니다. 핸들러가 404 하나로 처리할 수 있고, 폴더 밖 파일이 있는지도 드러나지 않습니다.
- `list_uploads`와 맞춰 `UPLOAD_DIR` 바로 아래 파일만 허용합니다. 하위 폴더는 허용하지 않습니다.

**뺀 것**: 핸들러, 응답 매핑, 로깅은 만들지 않았습니다. 지시문 범위 밖입니다.

**남은 위험과 미확인 사항**
- 핸들러가 `FileNotFoundError`를 404로 바꾸는 부분은 다른 작업에서 만듭니다. 그쪽에서 맞는지 확인해야 합니다.
- 파일 경로를 확인한 뒤 열기 전에 파일이 바뀌는 경우는 다루지 않았습니다. 업로드 폴더에 아무나 쓸 수 없다면 문제가 되지 않습니다.
- 확인 과정에서 백업 파일 `/tmp/x`를 저장소 밖에 잠깐 만들었습니다. 지시문 규칙을 어긴 것이며, 바로 지웠습니다. 테스트 실행으로 생긴 `tests/__pycache__`도 지웠습니다.
