"""분수를 float 없이 다루는 작은 도구 모음."""

from fractions import Fraction


def fraction(num: int, den: int) -> Fraction:
    if den == 0:
        raise ValueError("분모는 0이 될 수 없어요.")
    return Fraction(num, den)


def to_mixed(value: Fraction) -> tuple[int, int, int]:
    whole, remainder = divmod(value.numerator, value.denominator)
    return whole, remainder, value.denominator


def from_mixed(whole: int, num: int, den: int) -> Fraction:
    if whole < 0 or num < 0 or den <= 0 or num >= den:
        raise ValueError("자연수와 분수의 크기를 확인해 주세요.")
    return Fraction(whole * den + num, den)


def compare(left: tuple[int, int], right: tuple[int, int]) -> int:
    left_value = fraction(*left)
    right_value = fraction(*right)
    return (left_value > right_value) - (left_value < right_value)


def is_unit_fraction(num: int, den: int) -> bool:
    return num == 1 and den >= 2
