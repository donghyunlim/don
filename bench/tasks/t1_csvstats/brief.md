## 목적과 상태
운영팀이 주문 CSV를 받으면 숫자 열의 요약을 눈으로 확인한다. 지금은 엑셀로 열어서 본다. 이 저장소(`tools/`)에 이 일을 하는 스크립트를 더한다.

## 맡길 구현
- `tools/csvstats.py` 새 스크립트.

## 바꾸면 안 되는 것
- 기존 `tools/dedupe.py`와 그 테스트.
- 외부 패키지를 더하지 않는다.

## 합격 조건
1. `python3 tools/csvstats.py data/sample.csv`를 실행하면 숫자 열마다 개수, 평균, 최소, 최대를 표준 출력에 보여 준다.
2. 숫자가 아닌 값이 있는 열은 건너뛴다. 빈 칸은 개수에 넣지 않는다.
3. `python3 -m unittest discover -s tests` 통과.
