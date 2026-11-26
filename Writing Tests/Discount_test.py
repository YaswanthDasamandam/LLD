import pytest

def apply_discount(price, percent):
    if price < 0 or not (0 <= percent <= 100):
        raise ValueError("invalid input")
    return price * (1 - percent / 100)

@pytest.mark.parametrize("price, percent, expected", [
    (200, 10, 180),     # happy path
    (200, 0, 200),      # boundary: no discount
    (200, 100, 0),      # boundary: full discount
    (0, 50, 0),         # edge: free item
])
def test_apply_discount_valid(price, percent, expected):
    assert apply_discount(price, percent) == pytest.approx(expected)

@pytest.mark.parametrize("price, percent", [(200, -1), (200, 101), (-5, 10)])
def test_apply_discount_invalid(price, percent):
    with pytest.raises(ValueError):
        apply_discount(price, percent)