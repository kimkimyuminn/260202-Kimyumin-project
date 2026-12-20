"""문제가 초등 3학년 분수 학습 범위에 맞는지 확인한다."""

import re
from fractions import Fraction
from typing import Any


REQUIRED_FIELDS = {
    "id",
    "room",
    "type",
    "level",
    "prompt_parts",
    "answer",
    "wrong_patterns",
    "hints",
    "payload",
}
COMPARE_TYPES = {"compare_unit", "compare_same_denom", "order_cards"}
ARITHMETIC_TEXT = re.compile(r"\d+\s*/\s*\d+\s*[+\-−×÷]\s*\d+\s*/\s*\d+")
FRACTION_KEYS = {"num", "den"}


def _strings(value: Any):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from _strings(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from _strings(child)


def _fractions(value: Any):
    if isinstance(value, dict):
        if FRACTION_KEYS.issubset(value) and isinstance(value["num"], int) and isinstance(value["den"], int):
            yield value["num"], value["den"]
        for child in value.values():
            yield from _fractions(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from _fractions(child)


def validate_share_payload(payload: Any) -> tuple[bool, str]:
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        return False, "이 코드는 아직 사용할 수 없어요."
    room = payload.get("room")
    if room not in range(1, 7):
        return False, "방 번호를 다시 확인해 주세요."

    data = payload.get("data")
    if not isinstance(data, dict):
        return False, "작품 내용이 올바르지 않아요."
    if room == 2:
        whole = data.get("whole", {})
        if not isinstance(whole, dict):
            return False, "전체 모양을 다시 확인해 주세요."
        parts, filled = whole.get("parts"), data.get("filled")
        if not isinstance(parts, int) or not 2 <= parts <= 10:
            return False, "조각 수는 2부터 10까지 골라 주세요."
        if not isinstance(filled, list) or not filled or len(set(filled)) != len(filled):
            return False, "칠한 조각을 다시 확인해 주세요."
        if any(not isinstance(item, int) or item < 0 or item >= parts for item in filled):
            return False, "칠한 조각이 전체 범위를 벗어났어요."
    elif room == 3:
        n, k = data.get("n"), data.get("k")
        if not isinstance(n, int) or not 2 <= n <= 10 or not isinstance(k, int) or not 1 <= k <= n:
            return False, "조각 수와 블록 수를 확인해 주세요."
    elif room == 4:
        n, total = data.get("n"), data.get("total")
        if not isinstance(n, int) or not 2 <= n <= 10 or not isinstance(total, int) or not 1 <= total <= 3 * n - 1:
            return False, "쟁반과 블록 수를 확인해 주세요."
    elif room == 5:
        n, position = data.get("n"), data.get("position")
        if not isinstance(n, int) or not 2 <= n <= 10 or not isinstance(position, int) or not 1 <= position < 4 * n:
            return False, "길의 위치를 확인해 주세요."
    elif room == 6:
        cards = data.get("cards")
        if not isinstance(cards, list) or not 3 <= len(cards) <= 4:
            return False, "카드는 3장이나 4장 골라 주세요."
        values = [(card.get("num"), card.get("den")) for card in cards if isinstance(card, dict)]
        if len(values) != len(cards) or any(
            not isinstance(num, int) or not isinstance(den, int) or den not in range(2, 11) or num < 1
            for num, den in values
        ):
            return False, "카드의 분수를 확인해 주세요."
        if len(set(values)) != len(values):
            return False, "같은 카드를 두 번 고를 수 없어요."
        unit_cards = all(num == 1 for num, _ in values)
        same_denominator = len({den for _, den in values}) == 1
        if not (unit_cards or same_denominator):
            return False, "단위분수끼리 또는 분모가 같은 카드만 놓을 수 있어요."
        if any(Fraction(num, den) >= 4 for num, den in values):
            return False, "분수 값은 4보다 작아야 해요."
    return True, ""


def is_allowed_problem(problem: Any) -> tuple[bool, str]:
    if not isinstance(problem, dict) or REQUIRED_FIELDS - problem.keys():
        return False, "문제에 필요한 정보가 빠졌어요."
    room, level = problem.get("room"), problem.get("level")
    if not isinstance(room, int) or room not in range(1, 7):
        return False, "방 번호는 1부터 6까지여야 해요."
    if not isinstance(level, int) or level not in range(1, 4):
        return False, "난이도는 1부터 3까지여야 해요."
    if not isinstance(problem.get("id"), str) or not problem["id"]:
        return False, "문제 번호를 확인해 주세요."
    wrong_patterns = problem.get("wrong_patterns")
    hints = problem.get("hints")
    if not isinstance(wrong_patterns, list) or not isinstance(hints, list) or len(hints) != 3:
        return False, "오답 정보나 힌트를 확인해 주세요."
    if any(not isinstance(item, dict) or "value" not in item or "tag" not in item for item in wrong_patterns):
        return False, "오답 정보의 모양이 올바르지 않아요."
    if any(item["value"] == problem["answer"] for item in wrong_patterns):
        return False, "정답과 같은 오답이 들어 있어요."
    text = " ".join(_strings(problem.get("prompt_parts")))
    if ARITHMETIC_TEXT.search(text) or any(word in text for word in ("약분", "통분", "÷")):
        return False, "분수 계산이나 약분·통분은 범위에 없어요."

    all_data = [problem.get("prompt_parts"), problem.get("answer"), problem.get("payload")]
    for data in all_data:
        for num, den in _fractions(data):
            if den not in range(2, 11) or num < 0:
                return False, "분모는 2부터 10까지, 분자는 0 이상이어야 해요."
            value = Fraction(num, den)
            if room in (4, 5) and value >= 4:
                return False, "이 방의 분수 값은 4보다 작아야 해요."

    if room == 6 and problem["type"] in COMPARE_TYPES:
        cards = problem["payload"].get("fractions", [])
        if not isinstance(cards, list) or len(cards) < 2:
            return False, "비교할 분수가 두 개 이상 필요해요."
        values = [(item.get("num"), item.get("den")) for item in cards if isinstance(item, dict)]
        if len(values) != len(cards):
            return False, "비교할 분수의 모양이 올바르지 않아요."
        units = all(num == 1 for num, _ in values)
        same_denominator = len({den for _, den in values}) == 1
        if problem["type"] == "compare_unit" and not units:
            return False, "단위분수끼리만 비교할 수 있어요."
        if problem["type"] == "compare_same_denom" and not same_denominator:
            return False, "분모가 같은 분수끼리만 비교할 수 있어요."
        if problem["type"] == "order_cards" and not (units or same_denominator):
            return False, "단위분수끼리 또는 분모가 같은 분수만 줄 세울 수 있어요."
    return True, ""
