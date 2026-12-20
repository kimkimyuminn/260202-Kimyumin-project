"""작품을 짧은 공유 코드로 만들고 안전하게 확인한다."""

import base64
import json

from core.curriculum import validate_share_payload

PREFIX = "FP1."
MAX_CODE_LENGTH = 512


def create_share_code(room: int, data: dict) -> str:
    payload = {"schema_version": 1, "room": room, "data": data}
    allowed, reason = validate_share_payload(payload)
    if not allowed:
        raise ValueError(reason)
    encoded = base64.urlsafe_b64encode(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).decode("ascii").rstrip("=")
    code = PREFIX + encoded
    if len(code) > MAX_CODE_LENGTH:
        raise ValueError("작품이 너무 커요. 내용을 줄여 주세요.")
    return code


def decode_share_code(code: str) -> tuple[dict | None, str]:
    if not isinstance(code, str) or len(code) > MAX_CODE_LENGTH or not code.startswith(PREFIX):
        return None, "코드 모양을 다시 확인해 주세요."
    try:
        encoded = code[len(PREFIX):]
        payload = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
        return None, "코드를 읽을 수 없어요. 다시 확인해 주세요."
    allowed, reason = validate_share_payload(payload)
    if not allowed:
        return None, reason
    return payload, ""
