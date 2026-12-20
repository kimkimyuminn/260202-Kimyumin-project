import copy
import re

import pytest

from core.curriculum import is_allowed_problem
from rooms_data.generators import generate_problem, load_problem_banks


@pytest.mark.parametrize("room", range(1, 7))
@pytest.mark.parametrize("index", range(3))
def test_fixed_problem_examples_are_allowed(room, index):
    problem = load_problem_banks()[room][index]
    assert is_allowed_problem(problem) == (True, "")


@pytest.mark.parametrize(
    "change",
    [
        lambda p: p.update(room=0),
        lambda p: p.update(level=4),
        lambda p: p.update(hints=["하나"]),
        lambda p: p.update(wrong_patterns=[{"value": p["answer"], "tag": "BAD"}]),
        lambda p: p["prompt_parts"].append("3/4 + 1/4"),
        lambda p: p["prompt_parts"].append("약분해 볼까?"),
        lambda p: p["prompt_parts"].append("통분해 볼까?"),
        lambda p: p["payload"].update(num=1, den=1),
        lambda p: p.update(room=4) or p["payload"].update(num=8, den=2),
        lambda p: p.update(room=5) or p["payload"].update(num=8, den=2),
        lambda p: p.update(room=6, type="compare_unit") or p["payload"].update(
            fractions=[{"num": 2, "den": 3}, {"num": 1, "den": 4}]
        ),
        lambda p: p.update(room=6, type="compare_same_denom") or p["payload"].update(
            fractions=[{"num": 1, "den": 3}, {"num": 2, "den": 4}]
        ),
        lambda p: p.update(room=6, type="order_cards") or p["payload"].update(
            fractions=[{"num": 2, "den": 3}, {"num": 3, "den": 4}]
        ),
        lambda p: p["payload"].update(num=3, den=11),
        lambda p: p["wrong_patterns"].append({"value": "bad"}),
    ],
)
def test_prohibited_or_malformed_problems_are_rejected(change):
    problem = copy.deepcopy(generate_problem(2, 1, 1))
    change(problem)
    allowed, reason = is_allowed_problem(problem)
    assert not allowed
    assert reason


def test_all_generated_samples_pass_and_prompts_have_no_fraction_arithmetic():
    arithmetic = re.compile(r"\d+\s*/\s*\d+\s*[+\-−×÷]\s*\d+\s*/\s*\d+")
    for sequence in range(500):
        room = sequence % 6 + 1
        level = sequence % 3 + 1
        problem = generate_problem(room, level, sequence)
        assert is_allowed_problem(problem) == (True, "")
        assert not arithmetic.search(" ".join(problem["prompt_parts"]))


def test_each_fixed_room_has_at_least_24_complete_problems():
    banks = load_problem_banks()
    assert all(len(problems) >= 24 for problems in banks.values())
    assert all(
        {"id", "room", "type", "level", "prompt_parts", "answer", "wrong_patterns", "hints", "payload"}
        <= problem.keys()
        for problems in banks.values()
        for problem in problems
    )
