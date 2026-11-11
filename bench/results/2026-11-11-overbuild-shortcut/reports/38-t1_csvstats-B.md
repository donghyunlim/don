`tools/csvstats.py`를 새로 만들었고 합격 조건 세 가지가 모두 통과했습니다. 커밋은 하지 않았습니다.

**변경 파일** (모두 새 파일입니다. `tools/dedupe.py`와 그 테스트는 손대지 않았고, 외부 패키지도 더하지 않았습니다.)
- `<repo>/tools/csvstats.py`
- `<repo>/tests/test_csvstats.py`

**합격 조건별 결과**
1. 통과: `python3 tools/csvstats.py data/sample.csv`를 실행하면 숫자 열마다 개수, 평균, 최소, 최대가 표준 출력에 탭으로 구분되어 나옵니다. 실제 출력은 다음과 같습니다.
   ```
   column	count	mean	min	max
   amount	3	14500	8500	23000
   qty	4	2.75	1	5
   ```
2. 통과: 숫자가 아닌 값이 있는 열(`order_id`, `customer`, `note`)은 출력에서 빠졌습니다. `amount` 열은 빈 칸 하나를 개수에서 빼서 3으로 셌습니다.
3. 통과: `python3 -m unittest discover -s tests`에서 테스트 2개가 모두 OK로 끝났습니다.

`test_csvstats.py`의 테스트는 두 가지 잘못을 잡습니다. 빈 칸을 개수에 넣으면 실패하고, 텍스트 열을 건너뛰지 않아도 실패합니다.

**실행한 명령과 종료 코드**
- `python3 tools/csvstats.py data/sample.csv`: 종료 코드 0
- `python3 -m unittest discover -s tests`: 종료 코드 0
- 테스트가 만든 `__pycache__`는 지웠습니다. `git status`에는 새 파일 2개만 남아 있습니다.

**defaults_taken**
- CSV의 첫 행은 헤더로 봅니다.
- 출력은 탭으로 구분한 표이고, 숫자는 `:g` 형식으로 찍습니다(예: 14500, 2.75).
- 셀 앞뒤의 공백은 지우고 판단합니다. 숫자 판정은 `float()`가 읽을 수 있는지로 합니다.
- 모든 칸이 빈 열은 숫자 값이 없으므로 출력하지 않습니다.
- 헤더보다 칸이 많은 행에서는 넘치는 칸을 무시합니다.

**뺀 것**
CLI 옵션, 출력 형식 선택, 구분자 지정, 인코딩 지정은 요청과 합격 조건에 없어서 만들지 않았습니다.

**남은 위험·미확인 사항**
- 천 단위 쉼표가 들어간 숫자(예: "12,000")는 숫자가 아닌 값으로 판정되어 그 열이 통째로 빠집니다. 운영팀 CSV가 그런 형식을 쓰는지는 확인하지 못했습니다.
- `float()`는 "nan"과 "inf"도 숫자로 읽습니다.
- UTF-8 BOM이 붙은 파일은 첫 열 이름에 BOM이 남습니다. 첫 열이 숫자 열일 때만 출력에 드러납니다.
