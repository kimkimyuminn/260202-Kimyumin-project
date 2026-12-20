"""오개념 코드를 어린이가 이해하기 쉬운 힌트로 바꾼다."""

MISCONCEPTION_HINTS = {
    "UNEQUAL_PARTS_OK": "조각의 크기도 모두 같은지 살펴볼까?",
    "COUNT_CUTS_AS_PARTS": "선이 아니라 만들어진 조각을 세어 볼까?",
    "COUNT_UNSHADED_AS_DENOM": "칠한 조각과 전체 조각을 따로 세어 볼까?",
    "SWAP_NUM_DEN": "아래에는 전체 조각 수, 위에는 칠한 수를 써 볼까?",
    "NUM_AS_PARTS": "분모는 한 조각의 크기를 알려 줘. 분자는 몇 조각인지 세어 봐.",
    "UNIT_FRACTION_MISREAD": "단위분수는 똑같이 나눈 것 중 한 조각이야.",
    "IMPROPER_NOT_FRACTION": "한 판보다 많아도 분수로 나타낼 수 있어.",
    "MIXED_READ_AS_CONCAT": "판 수와 남은 조각 수를 나누어 읽어 볼까?",
    "CONVERT_REMAINDER_DENOM": "남은 조각도 처음과 같은 크기야.",
    "WHOLE_COUNT_ERROR": "꽉 찬 판을 하나씩 세어 볼까?",
    "NUMBERLINE_COUNT_MARKS": "눈금 선 사이의 칸을 세어 볼까?",
    "ZERO_AS_FIRST_MARK": "출발점은 0이야. 첫 칸부터 세어 보자.",
    "RESTART_AFTER_ONE": "1을 지나도 같은 간격으로 계속 가면 돼.",
    "PARTS_PER_UNIT_MIXUP": "자연수 한 칸 안에 몇 칸이 있는지 살펴봐.",
    "BIGGER_DENOM_BIGGER": "같은 전체를 더 많이 나누면 한 조각은 작아져.",
    "COMPARE_NUM_ONLY": "자연수 부분과 남은 조각을 함께 살펴보자.",
    "UNIT_NUM_CONFUSION": "분자와 분모의 자리를 그림과 비교해 볼까?",
}


def hint_for(tag: str) -> str:
    return MISCONCEPTION_HINTS.get(tag, "그림을 천천히 살펴보고 다시 골라 볼까?")
