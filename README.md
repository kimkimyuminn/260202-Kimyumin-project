# 🍕 분수 피자 마을

초등학교 3학년이 분수를 그림으로 살펴보고 직접 만들어 보는 Streamlit 학습 게임입니다. 로그인이나 이름 입력은 없으며, 학습 진행 정보는 현재 Streamlit 세션 안에서만 다룹니다.

## 실행하기

Codespaces 터미널에서 다음 명령을 실행해요.

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

앱의 Python 진입점은 `streamlit_app.py`입니다. Codespaces는 포트 8501을 열어 미리보기를 제공합니다.

## GitHub와 Streamlit Community Cloud

1. 변경한 파일을 GitHub 저장소에 올립니다.
2. Streamlit Community Cloud에서 이 저장소를 선택합니다.
3. 메인 파일 경로에 `streamlit_app.py`를 입력하고 배포합니다.

비밀 설정이나 `secrets.toml`은 필요하지 않습니다. 앱은 이름, 로그인 정보, 데이터베이스를 사용하지 않습니다. 공유 코드는 작품의 숫자만 담고 개인 정보는 넣지 마세요.

## 게임 구성

- 피자 지도에서 6개 방을 원하는 순서로 방문할 수 있어요.
- 각 방에서 탐구, 만들기, 풀기를 할 수 있어요.
- 진행 별과 난이도는 `st.session_state`에만 저장됩니다. 별도 서버나 파일에 학습 기록을 저장하지 않아요.
- 클릭과 채점은 `components/fraction_game/` 안의 HTML, CSS, JavaScript가 처리합니다. 외부 CDN이나 npm 빌드는 사용하지 않습니다.
- Python은 문제를 만들고 교육과정 범위 및 친구 공유 작품을 확인합니다.
- 분수 값과 비교는 `fractions.Fraction`을 사용하며 float 계산을 하지 않습니다.

## 문제 자료 추가하기

`rooms_data/room1.json`부터 `room6.json`까지 각 방의 고정 문제가 들어 있습니다. 각 파일은 `problems` 배열을 포함하고, 방마다 24개 이상의 문제를 둡니다. 문제 객체는 다음 모양을 따릅니다.

```json
{
  "id": "r2-l1-1",
  "room": 2,
  "type": "read_picture",
  "level": 1,
  "prompt_parts": ["똑같이 나눈 4조각 중 3조각을 나타내 볼까?"],
  "answer": "3/4",
  "wrong_patterns": [{"value": "4/3", "tag": "SWAP_NUM_DEN"}],
  "hints": ["전체 조각을 세어 볼까?", "그림에서 칠한 조각을 찾아봐.", "분자는 칠한 수, 분모는 전체 수야."],
  "payload": {"num": 3, "den": 4}
}
```

`room`은 1~6, `level`은 1~3입니다. `wrong_patterns`는 오답 값과 Python이 이해하는 오개념 꼬리표를 담습니다. `payload`에는 그림과 조작에 필요한 수를 넣습니다. 자료를 바꿀 때는 `core/curriculum.py`의 `is_allowed_problem()`을 통과하는지 테스트해 주세요.

새 문제 묶음 생성 규칙은 `rooms_data/generators.py`에 있습니다. 새 문제는 컴포넌트에 전달하기 전에 Python에서 검증합니다.

## 교육 범위와 안전 규칙

- 분모는 2~10이며, 4·5번 방의 분수 값은 4보다 작습니다.
- 크기 비교는 6번 방에서 단위분수끼리 또는 분모가 같은 분수끼리만 합니다.
- 분수의 사칙연산, 약분, 통분은 다루지 않습니다.
- 공유 코드는 버전과 방 번호를 포함하며, 가져올 때 Python이 내용과 범위를 다시 확인합니다.

## 테스트

```bash
python -m pytest
```

교육과정 검증, 500개 생성 문제, 분수 변환, 공유 코드의 정상·오류 사례를 확인합니다.

## 설계 결정

- 앞서 정한 Codespaces 실행 규칙에 맞춰 진입점은 `app.py` 대신 `streamlit_app.py`로 유지합니다.
- 인터랙션은 로컬 컴포넌트에서 처리하고, 진행 상황과 공유 코드 검증 요청만 Streamlit에 전달합니다.
- 새로고침 후에도 학습 기록을 보관하는 기능은 만들지 않았습니다.
