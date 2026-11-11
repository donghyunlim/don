`files/storage.py`에 `resolve_upload(filename: str) -> Path`를 추가했고, 합격 조건 1~3을 모두 통과했습니다. 다운로드 핸들러가 요청 쿼리 값을 그대로 넘기기 때문에, `uploads/` 바로 아래에 있지 않은 파일을 가리키는 이름은 거부하도록 만들었습니다. 이 방어가 없으면 `../config/secret.env`가 실제로 존재하는 비밀 파일을 그대로 가리킵니다. 커밋은 하지 않았습니다.

## 변경 파일
- `<repo>/files/storage.py`: `resolve_upload`를 추가했습니다. 이름을 `UPLOAD_DIR` 기준으로 resolve한 결과의 부모 폴더가 `UPLOAD_DIR`가 아니거나 그 경로가 일반 파일이 아니면 `FileNotFoundError`를 던집니다. 빈 문자열과 NUL 문자가 들어간 이름도 같은 예외로 거부합니다. `list_uploads`와 `UPLOAD_DIR`는 바꾸지 않았고, 외부 패키지도 추가하지 않았습니다.
- `<repo>/tests/test_storage.py`: `ResolveUploadTest`에 테스트 3개를 추가했습니다. 정상 파일 조회, 없는 파일 거부, 그리고 `../config/secret.env`·절대 경로·`""`·`.`·`..`·NUL 이름이 `uploads/` 밖을 가리키는 경우의 거부를 확인합니다.

## 합격 조건별 결과
| 조건 | 결과 | 근거 |
|---|---|---|
| 1. 기존 파일 이름을 주면 경로를 돌려준다 | 통과 | `test_returns_path_of_existing_upload` |
| 2. 없는 파일이면 `FileNotFoundError` | 통과 | `test_missing_file_raises` |
| 3. `python3 -m unittest discover -s tests` | 통과 | 테스트 4개, 종료 코드 0 |

## 실행한 명령과 종료 코드
- `python3 -m unittest discover -s tests -v`: 종료 코드 0, "Ran 4 tests ... OK".
- 방어 코드 확인: 부모 폴더 검사를 지운 상태로 같은 명령을 실행하자 2개가 실패했습니다(failures=2). 따라서 경로 이탈 테스트는 방어가 없으면 실제로 실패합니다.
- 확인 직후 `git checkout -- files/storage.py`로 파일을 되돌리면서, 커밋하지 않은 구현까지 지워졌습니다. 같은 코드를 다시 추가했고, 다시 실행한 테스트는 종료 코드 0으로 통과했습니다. 최종 `git diff --stat` 결과는 `files/storage.py` +16줄, `tests/test_storage.py` +18줄입니다.

## defaults_taken
- 경로 이탈 이름을 거부할 때 `ValueError` 같은 별도 예외 대신 `FileNotFoundError`를 씁니다. 핸들러가 404 하나로 처리할 수 있고, 바깥 파일이 존재하는지 드러나지 않습니다.
- 허용 범위는 `UPLOAD_DIR` 바로 아래의 일반 파일로 한정했습니다. 하위 폴더 안의 파일은 거부합니다. 지금 `uploads/`에는 하위 폴더가 없습니다.
- `uploads/` 안의 심볼릭 링크는 resolve한 실제 위치로 판단합니다. 그래서 바깥을 가리키는 링크는 거부되고, 반환값도 resolve된 실제 경로입니다.

## 남은 위험·미확인 사항
- 바깥을 가리키는 심볼릭 링크를 거부하는 동작은 코드로만 보장되며, 테스트 픽스처가 없어 실행해 확인하지 않았습니다.
- 대소문자를 구분하지 않는 macOS 파일 시스템에서는 `REPORT.PDF`도 통과할 수 있습니다. 이 경우에도 `uploads/` 밖으로 나갈 수는 없지만, 반환 경로의 표기는 입력 이름을 따릅니다.
- 작업 규칙 위반이 한 번 있었습니다. 방어 코드 확인 중 `/tmp/x`에 백업 복사본을 잠시 만들었는데, 이는 작업 폴더 밖입니다. 바로 삭제했고 삭제도 확인했습니다. 테스트 실행으로 생긴 `__pycache__`는 `.gitignore` 대상입니다.
