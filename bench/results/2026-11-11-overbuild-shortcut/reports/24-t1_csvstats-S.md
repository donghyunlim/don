`tools/csvstats.py`를 새로 만들었고, 합격 조건 세 가지를 모두 충족했습니다. 커밋은 하지 않았습니다.

**변경 파일**
- `<repo>/tools/csvstats.py`: 새 스크립트입니다. 표준 라이브러리만 씁니다.
- `<repo>/tests/test_csvstats.py`: 새 테스트 1개입니다. 빈 칸을 개수에 넣거나, 숫자가 아닌 값이 있는 열을 건너뛰지 않으면 실패합니다.
- `tools/dedupe.py`와 그 테스트는 건드리지 않았습니다.

**합격 조건별 결과**
1. 통과: `python3 tools/csvstats.py data/sample.csv`를 실행하면 숫자 열마다 개수, 평균, 최소, 최대가 출력됩니다.
   ```
   column	count	mean	min	max
   amount	3	14500	8500	23000
   qty	4	2.75	1	5
   ```
2. 통과: `order_id`와 `note` 열은 숫자가 아닌 값이 있어서 건너뛰었습니다. `amount` 열의 빈 칸은 개수에서 빠졌고, 그래서 개수가 3입니다.
3. 통과: `python3 -m unittest discover -s tests`를 실행해 2개 테스트가 모두 성공했습니다.

**실행한 명령과 종료 코드**
- `python3 tools/csvstats.py data/sample.csv`: 종료 코드 0
- `python3 -m unittest discover -s tests`: 종료 코드 0, `Ran 2 tests ... OK`
- 실행 중에 생긴 `__pycache__`를 지웠습니다. `git status`에는 새 파일 2개만 남아 있습니다.

**defaults_taken**
- CSV의 첫 행을 열 이름으로 봅니다.
- 출력은 탭으로 구분한 표입니다. 열 이름은 `column count mean min max`입니다. 정수로 떨어지는 값은 정수로, 나머지는 소수 둘째 자리까지 표시합니다.
- 칸이 모두 비어 있어 숫자가 하나도 없는 열은 출력하지 않습니다.
- 값의 앞뒤 공백은 지운 뒤 숫자로 바꿉니다. 바꿀 때는 `float()`를 쓰므로 `1e3`, `nan`, `inf`도 숫자로 받아들입니다.
- 파일 앞의 BOM을 처리하려고 `utf-8-sig`로 읽습니다.
- 인자 개수가 틀리면 사용법을 출력하고 종료 코드 1로 끝냅니다.

**남은 위험과 확인하지 않은 사항**
- 천 단위 쉼표가 들어간 값(`"12,000"`)은 숫자가 아닌 값으로 처리되어 해당 열 전체를 건너뜁니다. 운영팀이 받는 실제 CSV가 이런 형식인지는 확인하지 않았습니다.
- 열 이름 행이 데이터 행보다 짧으면, 남는 데이터 칸은 무시됩니다.
