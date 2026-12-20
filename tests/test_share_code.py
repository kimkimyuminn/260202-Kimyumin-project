import pytest

from core.share_code import create_share_code, decode_share_code
from core.curriculum import validate_share_payload
from rooms_data.generators import problem_from_share
from core.curriculum import is_allowed_problem


@pytest.mark.parametrize(
    "room,data",
    [
        (1, {"parts": 4, "equal": True}),
        (2, {"whole": {"shape": "pizza", "parts": 4}, "filled": [0, 2]}),
        (3, {"n": 5, "k": 3}),
        (4, {"n": 4, "total": 7}),
        (5, {"n": 5, "position": 7}),
        (6, {"cards": [{"num": 1, "den": 3}, {"num": 1, "den": 5}, {"num": 1, "den": 7}], "order": [2, 1, 0]}),
    ],
)
def test_share_code_round_trip_creates_allowed_question(room, data):
    code = create_share_code(room, data)
    payload, error = decode_share_code(code)
    assert error == ""
    assert payload == {"schema_version": 1, "room": room, "data": data}
    assert is_allowed_problem(problem_from_share(payload)) == (True, "")


@pytest.mark.parametrize("code", ["", "FP1.", "wrong-prefix.eyJ4IjoxfQ", "FP1.!!!", "X" * 513])
def test_bad_share_codes_are_rejected(code):
    payload, message = decode_share_code(code)
    assert payload is None
    assert message


@pytest.mark.parametrize(
    "room,data",
    [
        (2, {"whole": {"parts": 4}, "filled": [0, 0]}),
        (2, {"whole": {"parts": 4}, "filled": [4]}),
        (2, {"whole": {"parts": 11}, "filled": [0]}),
        (3, {"n": 4, "k": 5}),
        (4, {"n": 3, "total": 9}),
        (5, {"n": 4, "position": 16}),
        (6, {"cards": [{"num": 2, "den": 3}, {"num": 3, "den": 4}, {"num": 1, "den": 5}]}),
    ],
)
def test_out_of_range_share_payloads_are_rejected(room, data):
    allowed, message = validate_share_payload({"schema_version": 1, "room": room, "data": data})
    assert not allowed
    assert message
    with pytest.raises(ValueError):
        create_share_code(room, data)
