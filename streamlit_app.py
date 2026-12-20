"""분수 피자 마을 Streamlit 진입점."""

import logging
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from core.curriculum import is_allowed_problem, validate_share_payload
from core.share_code import create_share_code, decode_share_code
from rooms_data.generators import (
    ROOM_NAMES,
    generate_bundle,
    load_problem_banks,
    problem_from_share,
)

LOGGER = logging.getLogger(__name__)
COMPONENT_DIR = Path(__file__).parent / "components" / "fraction_game"
fraction_game = components.declare_component("fraction_game", path=str(COMPONENT_DIR))


@st.cache_data
def initial_banks() -> list[dict]:
    fixed_banks = load_problem_banks()
    result = []
    for room in range(1, 7):
        levels = {}
        for level in range(1, 4):
            bundle = generate_bundle(room, level, count=5, start=(level - 1) * 5)
            valid = []
            for problem in bundle:
                allowed, reason = is_allowed_problem(problem)
                if allowed:
                    valid.append(problem)
                else:
                    LOGGER.warning("문제를 출제하지 않았어요 (%s): %s", problem["id"], reason)
            if len(valid) != 5:
                raise ValueError(f"{ROOM_NAMES[room]}의 {level}단계 문제를 준비하지 못했어요.")
            levels[str(level)] = valid
        result.append({
            "room": room,
            "problems": levels,
            "fixed_problem_count": len(fixed_banks[room]),
        })
    return result


def save_progress(progress: object) -> dict:
    """화면 진행 정보는 이 함수만 통해 세션 상태에 저장한다."""
    saved = {"stars": {}, "levels": {}}
    if not isinstance(progress, dict):
        return saved
    for room in range(1, 7):
        key = str(room)
        try:
            stars = int(progress.get("stars", {}).get(key, 0))
            level = int(progress.get("levels", {}).get(key, 1))
        except (AttributeError, TypeError, ValueError):
            continue
        saved["stars"][key] = min(3, max(0, stars))
        saved["levels"][key] = min(3, max(1, level))
    st.session_state["fraction_progress"] = saved
    return saved


def process_event(event: object) -> None:
    if not isinstance(event, dict):
        return
    event_id = event.get("id")
    if not isinstance(event_id, str) or not event_id:
        return
    if event_id == st.session_state.get("fraction_last_event"):
        return
    st.session_state["fraction_last_event"] = event_id
    event_type = event.get("type")

    if event_type == "progress":
        save_progress(event.get("progress"))
        return

    if event_type == "share_create":
        room, data = event.get("room"), event.get("data")
        if not isinstance(room, int) or room not in range(1, 7) or not isinstance(data, dict):
            st.session_state["fraction_response"] = {
                "id": event_id, "action": "create", "ok": False, "message": "작품 정보를 다시 확인해 주세요."
            }
            return
        try:
            code = create_share_code(room, data)
        except ValueError as error:
            st.session_state["fraction_response"] = {
                "id": event_id, "action": "create", "ok": False, "message": str(error)
            }
            return
        st.session_state["fraction_response"] = {
            "id": event_id, "action": "create", "ok": True, "code": code
        }
        return

    if event_type in ("share_validate", "validate_payload"):
        if event_type == "share_validate":
            payload, error = decode_share_code(event.get("code", ""))
            action = "validate"
        else:
            payload = event.get("payload")
            allowed, error = validate_share_payload(payload)
            if not allowed:
                payload = None
            action = "validate"
        if payload is None:
            st.session_state["fraction_response"] = {
                "id": event_id, "action": action, "ok": False, "message": error
            }
            return
        try:
            problem = problem_from_share(payload)
        except (KeyError, TypeError, ValueError) as error:
            LOGGER.warning("공유 작품을 출제하지 않았어요: %s", error)
            st.session_state["fraction_response"] = {
                "id": event_id, "action": action, "ok": False, "message": "작품 내용을 다시 확인해 주세요."
            }
            return
        allowed, reason = is_allowed_problem(problem)
        if not allowed:
            LOGGER.warning("범위 밖 공유 문제를 출제하지 않았어요: %s", reason)
            st.session_state["fraction_response"] = {
                "id": event_id, "action": action, "ok": False, "message": "이 작품은 지금 배울 범위와 달라요."
            }
            return
        st.session_state["fraction_response"] = {
            "id": event_id, "action": action, "ok": True, "problem": problem
        }
        return

    if event_type == "bundle_request":
        room, level = event.get("room"), event.get("level")
        if not isinstance(room, int) or room not in range(1, 7) or not isinstance(level, int) or level not in range(1, 4):
            st.session_state["fraction_response"] = {
                "id": event_id, "action": "bundle", "ok": False, "message": "방과 난이도를 다시 확인해 주세요."
            }
            return
        sequence_key = f"{room}-{level}"
        next_start = st.session_state["fraction_bundle_starts"].get(sequence_key, 15)
        bundle = generate_bundle(room, level, count=5, start=next_start)
        st.session_state["fraction_bundle_starts"][sequence_key] = next_start + 5
        for problem in bundle:
            allowed, reason = is_allowed_problem(problem)
            if not allowed:
                LOGGER.warning("새 문제를 출제하지 않았어요 (%s): %s", problem["id"], reason)
                st.session_state["fraction_response"] = {
                    "id": event_id, "action": "bundle", "ok": False, "message": "새 문제를 준비하지 못했어요."
                }
                return
        st.session_state["fraction_response"] = {
            "id": event_id, "action": "bundle", "ok": True, "bundle": bundle
        }


st.set_page_config(page_title="분수 피자 마을", page_icon="🍕", layout="wide")
st.markdown(
    """
    <style>
      #MainMenu, header, footer, [data-testid="stToolbar"],
      [data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }
      .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: #fffaf0; }
      [data-testid="stMainBlockContainer"] { max-width: 100%; padding: 0 !important; }
      iframe[title="fraction_game.fraction_game"] { width: 100%; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "fraction_progress" not in st.session_state:
    st.session_state["fraction_progress"] = {"stars": {}, "levels": {}}
if "fraction_response" not in st.session_state:
    st.session_state["fraction_response"] = {}
if "fraction_bundle_starts" not in st.session_state:
    st.session_state["fraction_bundle_starts"] = {
        f"{room}-{level}": 15 for room in range(1, 7) for level in range(1, 4)
    }

event = fraction_game(
    banks=initial_banks(),
    progress=st.session_state["fraction_progress"],
    response=st.session_state["fraction_response"],
    key="fraction-pizza-game",
    default=None,
)
previous_event = st.session_state.get("fraction_last_event")
process_event(event)
if isinstance(event, dict) and event.get("id") and event.get("id") != previous_event:
    st.rerun()
