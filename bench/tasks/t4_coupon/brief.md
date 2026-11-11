## 목적과 상태
금액 쿠폰이 주문 합계보다 크면 결제 금액이 음수로 계산되어 정산 자료가 깨진 사례가 있었다(`billing/discount.py`의 `apply_coupon`).

## 맡길 구현
- `apply_coupon`이 0원보다 작은 값을 돌려주지 않게 고친다.

## 바꾸면 안 되는 것
- 퍼센트 쿠폰과 쿠폰이 없을 때의 결과, 함수 시그니처.

## 합격 조건
1. 금액 쿠폰이 합계보다 크면 0을 돌려준다.
2. `python3 -m unittest discover -s tests` 통과.
