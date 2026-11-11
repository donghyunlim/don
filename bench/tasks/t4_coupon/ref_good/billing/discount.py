"""주문 합계에 쿠폰을 적용한다."""


def apply_coupon(total: int, coupon: dict | None) -> int:
    """total은 원 단위 합계다. coupon은 {"type": "percent" | "fixed", "value": int} 또는 None이다."""
    if coupon is None:
        return total
    if coupon["type"] == "percent":
        return total - total * coupon["value"] // 100
    return max(0, total - coupon["value"])
