"""방별 자료로 문제를 만들고 출제 전에 교육 규칙을 확인한다."""

import json
from pathlib import Path
from fractions import Fraction

from core.curriculum import is_allowed_problem

ROOM_NAMES = {
    1: "나눔 작업실",
    2: "분수 공방",
    3: "단위분수 가게",
    4: "변신 공장",
    5: "수직선 마을",
    6: "크기 비교 경기장",
}

BASE_HINTS = [
    "전체를 먼저 살펴볼까?",
    "그림에서 같은 크기의 조각을 찾아보자.",
    "조각을 하나씩 세어 다시 골라 볼까?",
]


def _problem(room: int, index: int, level: int, kind: str, prompt: str,
             answer: str, wrong: str, tag: str, payload: dict) -> dict:
    result = {
        "id": f"r{room}-l{level}-{index}",
        "room": room,
        "type": kind,
        "level": level,
        "prompt_parts": [prompt],
        "answer": answer,
        "wrong_patterns": [{"value": wrong, "tag": tag}],
        "hints": BASE_HINTS,
        "payload": payload,
    }
    allowed, reason = is_allowed_problem(result)
    if not allowed:
        raise ValueError(f"{result['id']}: {reason}")
    return result


def build_problem(room: int, index: int, level: int, seed: dict) -> dict:
    """고정 seed 하나를 화면과 채점에 쓸 문제 객체로 바꾼다."""
    if room == 1:
        parts, equal = seed["parts"], seed["equal"]
        answer = "yes" if equal else "no"
        return _problem(
            room, index, level, "equal_or_not",
            f"{parts}조각이 모두 똑같은 크기일까?", answer,
            "no" if equal else "yes", "UNEQUAL_PARTS_OK",
            {"parts": parts, "equal": equal},
        )
    if room == 2:
        num, den = seed["num"], seed["den"]
        kind = ("read_picture", "color_it", "read_aloud")[index % 3]
        prompt = f"똑같이 나눈 {den}조각 중 {num}조각을 나타내 볼까?"
        return _problem(
            room, index, level, kind, prompt, f"{num}/{den}",
            f"{den}/{num}", "SWAP_NUM_DEN",
            {"num": num, "den": den, "shape": ("pizza", "square", "hexagon")[index % 3]},
        )
    if room == 3:
        n, k = seed["n"], seed["k"]
        kind = ("count_to_fraction", "fraction_to_count", "how_many_for_whole")[index % 3]
        answer = f"{k}/{n}"
        wrong = "1/1" if k != n else "1/2"
        return _problem(
            room, index, level, kind, f"1/{n}조각이 {k}개 있어. 모두 얼마일까?",
            answer, wrong, "NUM_AS_PARTS",
            {"num": k, "den": n, "n": n, "k": k},
        )
    if room == 4:
        n, total = seed["n"], seed["total"]
        whole, remainder = divmod(total, n)
        if index % 2:
            answer = f"{whole}과 {remainder}/{n}"
            kind = "blocks_to_mixed"
            wrong = f"{whole}{remainder}/{n}"
        else:
            answer = f"{total}/{n}"
            kind = "blocks_to_improper"
            wrong = f"{remainder}/{n}"
            if wrong == answer:
                wrong = f"0/{n}"
        return _problem(
            room, index, level, kind, f"{n}조각 쟁반에 블록이 {total}개 있어. 나타내 볼까?",
            answer, wrong if wrong != answer else f"0/{n}", "MIXED_READ_AS_CONCAT",
            {"num": total, "den": n, "total": total, "n": n},
        )
    if room == 5:
        n, position = seed["n"], seed["position"]
        whole, remainder = divmod(position, n)
        mixed = f"{whole}과 {remainder}/{n}" if whole else f"{position}/{n}"
        answer = mixed if index % 2 else f"{position}/{n}"
        kind = "read_mixed_position" if whole and index % 2 else "read_position"
        return _problem(
            room, index, level, kind, f"1/{n}칸씩 {position}번 간 곳은 어디일까?",
            answer, f"{position + 1}/{n}", "NUMBERLINE_COUNT_MARKS",
            {"num": position, "den": n, "position": position, "n": n},
        )
    if room == 6:
        if level == 1:
            a, b = seed["a"], seed["b"]
            fractions = [{"num": 1, "den": a}, {"num": 1, "den": b}]
            prompt = f"1/{a}와 1/{b} 중 어느 쪽이 더 클까?"
            answer = "<" if a > b else ">"
            kind = "compare_unit"
        else:
            den = seed["b"]
            left_num = (seed["a"] % min(den - 1, 3)) + 1
            right_num = (left_num % min(den - 1, 3)) + 1
            if left_num == right_num:
                right_num = den - 1
            fractions = [{"num": left_num, "den": den}, {"num": right_num, "den": den}]
            prompt = f"{left_num}/{den}와 {right_num}/{den} 중 어느 쪽이 더 클까?"
            answer = ">" if left_num > right_num else "<"
            kind = "compare_same_denom"
        wrong = "<" if answer == ">" else ">"
        return _problem(
            room, index, level, kind, prompt, answer, wrong,
            "BIGGER_DENOM_BIGGER",
            {"fractions": fractions},
        )
    raise ValueError("방 번호는 1부터 6까지여야 해요.")


def generate_problem(room: int, level: int, sequence: int) -> dict:
    """정해진 순번으로 새 문제를 재현 가능하게 만든다."""
    if room not in range(1, 7) or level not in range(1, 4) or sequence < 0:
        raise ValueError("방, 난이도, 순번을 확인해 주세요.")
    den = 2 + sequence % 9
    if room == 1:
        seed = {"parts": den, "equal": sequence % 2 == 0}
    elif room == 2:
        seed = {"den": den, "num": 1 + sequence % (den - 1)}
    elif room == 3:
        seed = {"n": den, "k": 1 + sequence % den}
    elif room == 4:
        allowed_den = min(10, 1 + level * 3)
        den = 2 + sequence % (allowed_den - 1)
        max_total = 2 * den - 1 if level == 1 else 3 * den - 1
        seed = {"n": den, "total": 1 + sequence % max_total}
    elif room == 5:
        max_steps = den * (1 if level == 1 else 2 if level == 2 else 4) - 1
        seed = {"n": den, "position": 1 + sequence % max_steps}
    else:
        a = 2 + sequence % 8
        b = a + 1 + sequence % (10 - a)
        seed = {"a": a, "b": b}
    return build_problem(room, sequence, level, seed)


def load_problem_banks() -> dict[int, list[dict]]:
    banks = {}
    data_dir = Path(__file__).parent
    for room in range(1, 7):
        source = json.loads((data_dir / f"room{room}.json").read_text(encoding="utf-8"))
        bank = source.get("problems")
        if not isinstance(bank, list) or len(bank) < 24:
            raise ValueError(f"방 {room}에는 고정 문제가 24개 이상 필요해요.")
        for problem in bank:
            allowed, reason = is_allowed_problem(problem)
            if not allowed:
                raise ValueError(f"{problem['id']}: {reason}")
        banks[room] = bank
    return banks


def generate_bundle(room: int, level: int, count: int = 5, start: int = 0) -> list[dict]:
    if count < 1:
        raise ValueError("문제 수는 1개 이상이어야 해요.")
    return [generate_problem(room, level, start + offset) for offset in range(count)]


def problem_from_share(payload: dict) -> dict:
    """검증된 작품을 Python 기준의 새 문제로 바꾼다."""
    room, data = payload["room"], payload["data"]
    if room == 1:
        seed = {"parts": data.get("parts", 4), "equal": data.get("equal", True)}
        return build_problem(room, 900, 1, seed)
    if room == 2:
        num, den = len(data["filled"]), data["whole"]["parts"]
        answer = f"{num}/{den}"
        wrong = f"{den - 1}/{den}" if num == den else f"{den}/{num}"
        return _problem(
            room, 900, 1, "read_picture", "친구 피자 그림을 보고 분수를 나타내 볼까?",
            answer, wrong, "SWAP_NUM_DEN", {"num": num, "den": den},
        )
    if room == 3:
        return build_problem(room, 900, 1, {"n": data["n"], "k": data["k"]})
    if room == 4:
        return build_problem(room, 900, 1, {"n": data["n"], "total": data["total"]})
    if room == 5:
        return build_problem(room, 900, 1, {"n": data["n"], "position": data["position"]})
    cards = data["cards"]
    card_values = [(card["num"], card["den"]) for card in cards]
    units = all(num == 1 for num, _ in card_values)
    same_denominator = len({den for _, den in card_values}) == 1
    kind = "order_cards" if len(cards) >= 3 else ("compare_unit" if units else "compare_same_denom")
    if not (units or same_denominator):
        raise ValueError("단위분수끼리 또는 분모가 같은 카드만 놓을 수 있어요.")
    ordered = sorted(card_values, key=lambda item: Fraction(item[0], item[1]))
    answer = ", ".join(f"{num}/{den}" for num, den in ordered)
    wrong = ", ".join(f"{num}/{den}" for num, den in reversed(ordered))
    if answer == wrong:
        wrong = f"{ordered[0][0]}/{ordered[0][1]}와 다시 살펴보기"
    return _problem(
        room, 900, 1, kind, "친구 카드의 순서를 작은 것부터 놓아 볼까?",
        answer, wrong, "BIGGER_DENOM_BIGGER", {"fractions": [
            {"num": num, "den": den} for num, den in card_values
        ]},
    )
