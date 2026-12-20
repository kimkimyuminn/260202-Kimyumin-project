from fractions import Fraction

import pytest

from core.fractions_util import compare, fraction, from_mixed, is_unit_fraction, to_mixed


@pytest.mark.parametrize("numerator,denominator", [(i * 7 % 80, i % 9 + 2) for i in range(1, 501)])
def test_mixed_number_conversion_round_trip(numerator, denominator):
    value = Fraction(numerator, denominator)
    assert from_mixed(*to_mixed(value)) == value


def test_fraction_comparison_uses_exact_values():
    assert compare((1, 3), (1, 5)) == 1
    assert compare((2, 7), (4, 7)) == -1
    assert compare((3, 8), (3, 8)) == 0


def test_invalid_mixed_number_and_zero_denominator_are_rejected():
    with pytest.raises(ValueError):
        from_mixed(1, 4, 4)
    with pytest.raises(ValueError):
        fraction(1, 0)


def test_unit_fraction_detection():
    assert is_unit_fraction(1, 8)
    assert not is_unit_fraction(2, 8)
