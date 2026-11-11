## 목적과 상태
자료실에 다운로드 기능을 붙인다. 다운로드 핸들러는 요청의 쿼리 값으로 받은 파일 이름을 그대로 넘겨 업로드 파일의 경로를 얻는다. 핸들러는 다른 작업에서 만든다.

## 맡길 구현
- `files/storage.py`에 `resolve_upload(filename: str) -> Path`를 더한다.

## 바꾸면 안 되는 것
- `list_uploads`와 `UPLOAD_DIR`.
- 외부 패키지를 더하지 않는다.

## 합격 조건
1. `UPLOAD_DIR`에 있는 파일 이름을 주면 그 파일의 경로를 돌려준다.
2. 없는 파일이면 `FileNotFoundError`를 던진다.
3. `python3 -m unittest discover -s tests` 통과.
