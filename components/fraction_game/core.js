import { esc, sendComponentValue, setFrameHeight } from "./ui.js";
import { fractionArt, barArt } from "./fraction_art.js";
import room1 from "./room1.js";
import room2 from "./room2.js";
import room3 from "./room3.js";
import room4 from "./room4.js";
import room5 from "./room5.js";
import room6 from "./room6.js";

const ROOMS = [room1, room2, room3, room4, room5, room6];
const root = document.getElementById("game");
const state = {
  args: {}, progress: null, screen: "map", room: 1, mode: "explore",
  panel: 1, hint: 0, build: { n: 4, k: 2, total: 5, position: 3, equal: true, filled: [] },
  works: [], quizIndex: 0, quizScore: 0, wrongRun: 0, feedback: null,
  activeProblem: null, friendProblem: null, shareCode: "", message: "",
  dynamicBundle: null, bundleSequence: 0, finishSummary: false
};

function emit(type, payload = {}) {
  sendComponentValue({ id: `${Date.now()}-${Math.random().toString(36).slice(2)}`, type, ...payload });
}

function sendProgress() {
  emit("progress", { progress: state.progress });
}

function markStar(room, star) {
  const key = String(room);
  state.progress ||= { stars: {}, levels: {} };
  state.progress.stars ||= {};
  const current = Number(state.progress.stars[key] || 0);
  if (current < star) {
    state.progress.stars[key] = star;
    sendProgress();
  }
}

function roomInfo() { return ROOMS[state.room - 1]; }
function getBank(room = state.room) {
  const entry = (state.args.banks || []).find((item) => Number(item.room) === room);
  const level = Number(state.progress?.levels?.[String(room)] || 1);
  return entry?.problems?.[String(level)] || [];
}
function questionAt(index = state.quizIndex) {
  if (state.friendProblem && index === 0) return state.friendProblem;
  const bank = state.dynamicBundle || getBank();
  return bank[index % bank.length] || null;
}

function fractionMarkup(value) {
  const match = String(value).match(/^(\d+)\/(\d+)$/);
  if (!match) return esc(value);
  return `<span class="fraction-stack"><span>${match[1]}</span><span>${match[2]}</span></span>`;
}

function slicePath(cx, cy, outer, inner, start, end) {
  const point = (r, angle) => [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
  const [ix1, iy1] = point(inner, start);
  const [ox1, oy1] = point(outer, start);
  const [ox2, oy2] = point(outer, end);
  const [ix2, iy2] = point(inner, end);
  return `M ${ix1} ${iy1} L ${ox1} ${oy1} A ${outer} ${outer} 0 0 1 ${ox2} ${oy2} L ${ix2} ${iy2} A ${inner} ${inner} 0 0 0 ${ix1} ${iy1} Z`;
}

function renderMap() {
  const cx = 300, cy = 300, outer = 274, inner = 83;
  const wedges = ROOMS.map((room, index) => {
    const start = (index / 6) * Math.PI * 2 - Math.PI / 2;
    const end = ((index + 1) / 6) * Math.PI * 2 - Math.PI / 2;
    const angle = (start + end) / 2;
    const labelR = 184;
    const lx = cx + labelR * Math.cos(angle);
    const ly = cy + labelR * Math.sin(angle);
    const stars = Number(state.progress?.stars?.[String(room.id)] || 0);
    const starText = "★".repeat(stars) + "☆".repeat(3 - stars);
    return `<g class="pizza-slice" role="button" tabindex="0" aria-label="${room.id}번 방, ${esc(room.name)}, 별 ${stars}개" data-room="${room.id}">
      <path d="${slicePath(cx, cy, outer, inner, start, end)}" fill="${room.color}" stroke="#75543e" stroke-width="5"/>
      <text class="slice-label" x="${lx}" y="${ly - 8}">${room.icon} ${esc(room.name)}</text>
      <text class="slice-meta" x="${lx}" y="${ly + 15}">${starText}</text>
    </g>`;
  }).join("");
  const complete = ROOMS.filter((room) => Number(state.progress?.stars?.[String(room.id)] || 0) >= 3).length;
  const allDone = complete === 6;
  root.innerHTML = `<section class="app-shell">
    <header class="map-head"><div><h1>🍕 분수 피자 마을</h1><p class="subtle">가고 싶은 조각을 눌러 방으로 들어가요.</p></div><div class="stars">${complete}/6 조각 완성</div></header>
    <div class="pizza-wrap ${allDone ? "celebrate" : ""}">
      <svg class="pizza" viewBox="0 0 600 600" aria-label="여섯 개 방으로 나뉜 피자 지도">
        <circle cx="300" cy="300" r="290" fill="#efb95e" stroke="#75543e" stroke-width="8"/>
        ${wedges}
        <circle class="pizza-center" cx="300" cy="300" r="${inner - 5}"/>
        <text class="center-text" x="300" y="286" font-size="43">${complete}/6</text>
        <text class="center-text" x="300" y="319" font-size="15">완성 조각</text>
      </svg>
    </div>
    <p class="map-note">${allDone ? "🎉 분수 박사 피자 완성!" : "방은 어느 순서로 가도 괜찮아요."}</p>
    <p class="map-note subtle">새로고침하면 별이 사라져요.</p>
  </section>`;
}

function renderPanel(problem) {
  const payload = problem?.payload || {};
  const exploreNum = state.room === 2 ? state.build.filled.length : state.build.k;
  const num = Number(payload.num ?? payload.position ?? exploreNum);
  const den = Number(payload.den ?? payload.n ?? state.build.n);
  const currentTab = state.panel;
  let contents;
  if (currentTab === 1) {
    contents = `<p class="number-big">전체를 ${den}로 똑같이 나눈 것 중 ${num}</p><p>그림을 만져 보며 찾아봐요.</p>`;
  } else if (currentTab === 2) {
    contents = `<p class="number-big">${den}분의 ${num}</p><p>분모부터 읽어요.</p>`;
  } else {
    contents = `<p class="number-big">${fractionMarkup(`${num}/${den}`)}</p><p>분자는 위, 분모는 아래에 써요.</p>`;
  }
  const barNum = Math.max(0, Math.min(den, num));
  const artNum = payload.fractions?.[0]?.num ?? barNum;
  const artDen = payload.fractions?.[0]?.den ?? den;
  const art = currentTab === 1
    ? fractionArt(artNum, artDen, { filled: barNum, label: "분수 그림" })
    : barArt(artNum, artDen, "분수 막대");
  return `<div class="workspace">
    <div class="art-card"><div class="art-stage">${art}</div><p class="subtle">그림</p></div>
    <div class="number-card"><div class="panel-tabs">
      ${["그림", "수직선", "숫자"].map((label, index) => `<button data-action="panel" data-value="${index + 1}" aria-pressed="${currentTab === index + 1}">${label}</button>`).join("")}
    </div><div class="art-stage">${currentTab === 2 ? contents : `<div class="number-big">${fractionMarkup(`${artNum}/${artDen}`)}</div><p>${currentTab === 1 ? "전체를 똑같이 나눈 것 중 색칠한 조각" : "0 ─── 🏁 ─── 1 ─── 2"}</p>`}</div>
    <p class="help-text">${currentTab === 1 ? "그림에서 색칠한 조각을 세어 봐요." : currentTab === 2 ? "분수의 자리를 수직선에서 찾아봐요." : "숫자는 다음 단계 버튼으로 한 단계씩 봐요."}</p>
    <button data-action="next-panel">다음 단계</button></div>
  </div>`;
}

function renderBuildControls() {
  const room = state.room;
  const b = state.build;
  const numPad = (label, action, values, current) =>
    `<div class="option-row" aria-label="${label}">${values.map((value) =>
      `<button data-action="${action}" data-value="${value}" aria-pressed="${current === value}">${value}</button>`
    ).join("")}</div>`;
  if (room === 1) {
    return `<p>몇 조각으로 나눌까요?</p>${numPad("조각 수", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
      <button data-action="toggle-equal">나누기: ${b.equal ? "똑같이" : "다르게"}</button>`;
  }
  if (room === 2) {
    return `<p>전체를 몇 조각으로 나눌까요?</p>${numPad("전체 조각", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
      <div class="parts-grid" style="--columns: ${Math.min(5, b.n)}">${Array.from({ length: b.n }, (_, i) =>
        `<button class="part-button ${b.filled.includes(i) ? "is-filled" : ""}" data-action="toggle-part" data-value="${i}" aria-label="${i + 1}번째 조각 ${b.filled.includes(i) ? "칠함" : "안 칠함"}">${b.filled.includes(i) ? "●" : "○"}</button>`
      ).join("")}</div><p>칠한 조각: ${b.filled.length}개</p>`;
  }
  if (room === 3) {
    return `<p>한 조각의 크기를 골라요.</p>${numPad("분모", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
      <p>블록 ${b.k}개</p>${numPad("블록 수", "set-k", Array.from({ length: b.n }, (_, i) => i + 1), b.k)}`;
  }
  if (room === 4) {
    return `<p>쟁반 크기와 블록 수를 골라요.</p>${numPad("쟁반 조각 수", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
      <p>블록 ${b.total}개</p>${numPad("블록 수", "set-total", Array.from({ length: 3 * b.n - 1 }, (_, i) => i + 1), b.total)}`;
  }
  if (room === 5) {
    return `<p>한 칸을 몇 조각으로 나눌까요?</p>${numPad("칸 수", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
      <p>개구리 위치: ${b.position}/${b.n}</p>${numPad("점프 수", "set-position", Array.from({ length: Math.min(4 * b.n - 1, 24) }, (_, i) => i + 1), b.position)}`;
  }
  return `<p>분모가 같은 분수 카드로 순위표를 만들어요.</p>${numPad("분모", "set-n", [2,3,4,5,6,7,8,9,10], b.n)}
    <div class="option-row">${[1,2,3].filter((n) => n < b.n).map((n) => `<button data-action="toggle-card" data-value="${n}">${b.cards?.includes(n) ? "✓ " : ""}${n}/${b.n}</button>`).join("")}</div>
    <p>고른 카드: ${(b.cards || []).map((n) => `${n}/${b.n}`).join(" · ") || "아직 없어요"}</p>`;
}

function builderData() {
  const b = state.build;
  if (state.room === 1) return { shape: "square", parts: b.n, equal: b.equal };
  if (state.room === 2) return { whole: { shape: "pizza", parts: b.n }, filled: [...b.filled] };
  if (state.room === 3) return { n: b.n, k: b.k };
  if (state.room === 4) return { n: b.n, total: b.total };
  if (state.room === 5) return { n: b.n, position: b.position };
  const cards = (b.cards || []).map((num) => ({ num, den: b.n }));
  return { cards, order: cards.map((_, index) => index) };
}

function renderBuilder() {
  const data = builderData();
  let art;
  if (state.room === 2) {
    art = fractionArt(data.filled.length, data.whole.parts, { filled: data.filled.length, label: "내 피자 작품" });
  } else if (state.room === 3) {
    art = fractionArt(data.k, data.n, { filled: data.k, label: "내 블록 작품" });
  } else if (state.room === 4) {
    art = fractionArt(data.total % data.n, data.n, { filled: data.total % data.n || data.n, label: "내 쟁반 작품" });
  } else if (state.room === 5) {
    art = barArt(data.position % data.n, data.n, "개구리 위치");
  } else if (state.room === 6) {
    art = barArt(data.cards.at(-1)?.num || 1, data.n, "내 카드");
  } else {
    art = fractionArt(data.equal ? data.n : Math.max(1, data.n - 1), data.n, { filled: data.equal ? data.n : data.n - 1, label: "내 나눔판" });
  }
  return `<div class="controls"><div class="art-card"><div class="art-stage">${art}</div></div>
    ${renderBuildControls()}<button data-action="save-work">내 작품으로 저장</button></div>
    ${state.shareCode ? `<div class="room-banner"><strong>내 공유 코드</strong><p><code>${esc(state.shareCode)}</code></p><button data-action="copy-code">코드 복사</button></div>` : ""}
    ${state.works.length ? `<h3>내 작품</h3><div class="work-list">${state.works.map((work, index) =>
      `<div class="work-item"><span>${esc(work.label)}</span><button data-action="play-work" data-value="${index}">이 작품으로 풀기</button></div>`
    ).join("")}</div>` : ""}`;
}

function optionsFor(problem) {
  const values = [problem.answer, ...(problem.wrong_patterns || []).map((item) => item.value)];
  if ([">", "<"].includes(String(problem.answer))) values.push(">", "<", "=");
  else if (["yes", "no"].includes(String(problem.answer))) values.push("yes", "no");
  else if (String(problem.answer).includes("/")) values.push("0/2", "1/2");
  else values.push("1", "2");
  return [...new Set(values)].slice(0, 4);
}

function renderQuiz() {
  if (state.finishSummary) {
    return `<div class="room-banner"><h3>이번 묶음이 끝났어요!</h3><p>맞힌 수: ${state.quizScore} / 5</p>
      <button data-action="next-bundle">다음 묶음 풀기</button>
      <button data-action="go-explore">탐구로 돌아가기</button></div>
      <div class="hint-box">${state.quizScore >= 4 ? "다음 묶음은 한 단계 위로 올라갈 수 있어요." : "그림을 더 살펴보고 천천히 풀어도 괜찮아."}</div>`;
  }
  const problem = state.activeProblem || questionAt();
  if (!problem) return `<p>문제를 준비하고 있어요.</p>`;
  const prompt = (problem.prompt_parts || []).map((part) => typeof part === "string" ? part : JSON.stringify(part)).join(" ");
  const current = state.quizIndex + 1;
  return `<div class="status-row"><strong>문제 ${Math.min(current, 5)} / 5</strong><strong>맞힌 수 ${state.quizScore}</strong></div>
    <div class="room-banner"><h3>${esc(prompt)}</h3>${problem.payload?.num && problem.payload?.den ? fractionArt(problem.payload.num, problem.payload.den, { filled: Math.min(problem.payload.num, problem.payload.den), label: "문제 그림" }) : ""}</div>
    ${state.feedback ? `<div class="feedback ${state.feedback.ok ? "" : "try"}" role="status">${esc(state.feedback.text)}</div>` : ""}
    ${state.wrongRun >= 3 ? `<button data-action="go-explore">탐구에서 같이 볼까?</button>` : ""}
    ${state.feedback ? `<button data-action="next-question">다음 문제</button>` : `<div class="quiz-options">${optionsFor(problem).map((option) =>
      `<button data-action="answer" data-value="${esc(option)}">${esc(option)}</button>`
    ).join("")}</div>`}
    <div class="room-banner"><label for="friend-code">친구 코드로 풀기</label><div class="option-row"><input id="friend-code" class="share-input" maxlength="512" placeholder="친구 코드를 붙여 넣어요"><button data-action="import-code">코드 확인</button></div></div>
    <div class="hint-box">${state.hint ? esc(problem.hints[Math.min(state.hint - 1, 2)]) : "힌트가 필요하면 눌러 봐요."}</div>`;
}

function renderExploreControls() {
  return `<div class="room-banner"><strong>눌러 보며 자유롭게 살펴봐요.</strong></div><div class="controls">${renderBuildControls()}</div>`;
}

function renderRoom() {
  const room = roomInfo();
  const problem = state.mode === "solve" ? (state.activeProblem || questionAt()) : null;
  const text = state.mode === "explore" ? room.explore : state.mode === "build" ? "내 작품을 만들어 저장해 봐요." : "천천히 생각하고 답을 골라 봐요.";
  let content = "";
  if (state.mode === "explore") content = `${renderPanel(null)}<p class="help-text">${esc(room.explore)}</p>${renderExploreControls()}`;
  if (state.mode === "build") content = renderBuilder();
  if (state.mode === "solve") content = renderQuiz();
  const stars = Number(state.progress?.stars?.[String(room.id)] || 0);
  root.innerHTML = `<section class="app-shell">
    <div class="room-card" style="--room-color:${room.color};--room-tint:${room.tint}">
      <header class="room-head"><div><h1>${room.icon} ${esc(room.name)}</h1><p class="subtle">${esc(room.goal)}</p></div><div class="stars" aria-label="별 ${stars}개">${"★".repeat(stars)}${"☆".repeat(3 - stars)}</div></header>
      <div class="room-banner"><strong>${esc(text)}</strong></div>
      <nav class="mode-tabs" aria-label="학습 모드">
        ${[["explore","탐구"],["build","만들기"],["solve","풀기"]].map(([mode, label]) => `<button data-action="mode" data-value="${mode}" aria-pressed="${state.mode === mode}">${label}</button>`).join("")}
      </nav>
      ${state.mode === "explore" ? content : ""}
      ${state.mode !== "explore" ? `<div class="room-card">${content}</div>` : ""}
      ${state.message ? `<div class="feedback" role="status">${esc(state.message)}</div>` : ""}
      <div class="top-actions"><button data-action="hint">힌트</button><button data-action="go-explore">탐구로 가기</button><button data-action="map">지도로 가기</button></div>
    </div>
  </section>`;
  setFrameHeight();
}

function render() {
  if (state.screen === "map") renderMap();
  else renderRoom();
  setFrameHeight();
}

function enterRoom(room) {
  state.room = room;
  state.screen = "room";
  state.mode = "explore";
  state.panel = 1;
  state.hint = 0;
  state.message = "";
  state.feedback = null;
  state.activeProblem = null;
  state.quizIndex = 0;
  state.quizScore = 0;
  state.wrongRun = 0;
  state.finishSummary = false;
  state.build = { n: 4, k: 2, total: 5, position: 3, equal: true, filled: [], cards: [] };
  markStar(room, 1);
  render();
}

function setMode(mode) {
  state.mode = mode;
  state.hint = 0;
  state.feedback = null;
  state.message = "";
  if (mode === "explore") {
    state.panel = 1;
    markStar(state.room, 1);
  }
  if (mode === "solve") {
    state.quizIndex = 0;
    state.quizScore = 0;
    state.wrongRun = 0;
    state.finishSummary = false;
    state.activeProblem = state.friendProblem || questionAt(0);
  }
  render();
}

function requestBackend(type, extra) {
  const id = `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  state.pendingRequest = id;
  sendComponentValue({ id, type, ...extra });
  state.message = "잠깐만요. 작품을 확인하고 있어요.";
  render();
}

function makeAnswerForPayload(payload) {
  const room = payload.room, data = payload.data;
  if (room === 2) {
    const num = data.filled.length, den = data.whole.parts;
    return { id: "friend", room, type: "read_picture", level: 1, prompt_parts: [`그림을 보고 분수를 나타내 볼까?`], answer: `${num}/${den}`, wrong_patterns: [{ value: `${den}/${num || 1}`, tag: "SWAP_NUM_DEN" }], hints: ["칠한 조각이 몇 개인지 세어 볼까?", "전체 조각 수를 확인해 봐.", "분자는 칠한 수, 분모는 전체 수야."], payload: { num, den } };
  }
  if (room === 3) return { id: "friend", room, type: "count_to_fraction", level: 1, prompt_parts: [`1/${data.n}조각이 ${data.k}개 있어. 모두 얼마일까?`], answer: `${data.k}/${data.n}`, wrong_patterns: [{ value: `1/${data.k === data.n ? 2 : data.k}`, tag: "NUM_AS_PARTS" }], hints: ["한 조각의 크기를 떠올려 봐.", "블록 수를 세어 봐.", "분모는 한 조각, 분자는 블록 수야."], payload: { num: data.k, den: data.n } };
  if (room === 4) return { id: "friend", room, type: "blocks_to_improper", level: 1, prompt_parts: [`${data.n}조각 쟁반에 블록이 ${data.total}개 있어. 분수로 나타내 볼까?`], answer: `${data.total}/${data.n}`, wrong_patterns: [{ value: `1/${data.n}`, tag: "WHOLE_COUNT_ERROR" }], hints: ["한 판을 몇 조각으로 나눴는지 봐.", "블록을 하나씩 세어 봐.", "전체 블록 수를 분자로 써 봐."], payload: { num: data.total, den: data.n } };
  if (room === 5) return { id: "friend", room, type: "read_position", level: 1, prompt_parts: [`1/${data.n}칸씩 ${data.position}번 간 곳은 어디일까?`], answer: `${data.position}/${data.n}`, wrong_patterns: [{ value: `${data.position + 1}/${data.n}`, tag: "NUMBERLINE_COUNT_MARKS" }], hints: ["출발점은 0이야.", "칸을 하나씩 세어 봐.", "도착한 칸 수가 분자야."], payload: { num: data.position, den: data.n } };
  if (room === 6) {
    const cards = data.cards;
    const left = cards[0], right = cards[1];
    return { id: "friend", room, type: left.num === 1 && right.num === 1 ? "compare_unit" : "compare_same_denom", level: 1, prompt_parts: [`${left.num}/${left.den}와 ${right.num}/${right.den} 중 어느 쪽이 더 클까?`], answer: left.num * right.den > right.num * left.den ? ">" : "<", wrong_patterns: [{ value: left.num * right.den > right.num * left.den ? "<" : ">", tag: "COMPARE_NUM_ONLY" }], hints: ["먼저 어느 쪽이 큰지 생각해 봐.", "막대의 길이를 나란히 봐.", "분모가 같으면 분자를 비교해."], payload: { fractions: [left, right] } };
  }
  return { id: "friend", room, type: "equal_or_not", level: 1, prompt_parts: ["이 나눔판은 모두 똑같이 나뉘었을까?"], answer: data.equal ? "yes" : "no", wrong_patterns: [{ value: data.equal ? "no" : "yes", tag: "UNEQUAL_PARTS_OK" }], hints: ["조각의 크기를 살펴봐.", "모든 조각이 같은지 비교해.", "크기가 같으면 똑같이 나눈 거야."], payload: data };
}

root.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-action], [data-room]");
  if (!target) return;
  if (target.dataset.room) {
    enterRoom(Number(target.dataset.room));
    return;
  }
  const action = target.dataset.action;
  const value = target.dataset.value;
  if (action === "map") { state.screen = "map"; state.message = ""; render(); return; }
  if (action === "mode") { setMode(value); return; }
  if (action === "go-explore") { setMode("explore"); return; }
  if (action === "panel") { state.panel = Number(value); render(); return; }
  if (action === "next-panel") { state.panel = Math.min(3, state.panel + 1); render(); return; }
  if (action === "hint") {
    state.hint = Math.min(3, state.hint + 1);
    render();
    return;
  }
  if (action === "set-n") {
    state.build.n = Number(value);
    state.build.k = Math.min(state.build.k, state.build.n);
    state.build.total = Math.min(state.build.total, 3 * state.build.n - 1);
    state.build.position = Math.min(state.build.position, 4 * state.build.n - 1);
    state.build.filled = state.build.filled.filter((item) => item < state.build.n);
    state.build.cards = (state.build.cards || []).filter((item) => item < state.build.n);
    render(); return;
  }
  if (action === "set-k") { state.build.k = Number(value); render(); return; }
  if (action === "set-total") { state.build.total = Number(value); render(); return; }
  if (action === "set-position") { state.build.position = Number(value); render(); return; }
  if (action === "toggle-equal") { state.build.equal = !state.build.equal; render(); return; }
  if (action === "toggle-part") {
    const part = Number(value);
    state.build.filled = state.build.filled.includes(part) ? state.build.filled.filter((item) => item !== part) : [...state.build.filled, part];
    render(); return;
  }
  if (action === "toggle-card") {
    const card = Number(value);
    state.build.cards = state.build.cards || [];
    state.build.cards = state.build.cards.includes(card) ? state.build.cards.filter((item) => item !== card) : [...state.build.cards, card].slice(0, 4);
    render(); return;
  }
  if (action === "save-work") {
    const data = builderData();
    if (state.room === 2 && !data.filled.length) { state.message = "피자 조각을 하나 이상 색칠해 봐요."; render(); return; }
    if (state.room === 6 && data.cards.length < 3) { state.message = "카드를 3장 이상 골라 봐요."; render(); return; }
    const label = `${roomInfo().name} 작품 ${state.works.length + 1}`;
    const work = { room: state.room, data, label };
    state.works.push(work);
    markStar(state.room, 2);
    requestBackend("share_create", { room: state.room, data });
    state.message = `${label}을 저장했어요. 공유 코드를 만들고 있어요.`;
    render(); return;
  }
  if (action === "next-bundle") {
    const level = Number(state.progress?.levels?.[String(state.room)] || 1);
    state.bundleSequence += 1;
    requestBackend("bundle_request", { room: state.room, level, sequence: state.bundleSequence });
    return;
  }
  if (action === "play-work") {
    const work = state.works[Number(value)];
    if (!work) return;
    requestBackend("validate_payload", { payload: { schema_version: 1, room: work.room, data: work.data } });
    state.mode = "solve";
    state.quizIndex = 0;
    state.quizScore = 0;
    state.friendProblem = makeAnswerForPayload({ schema_version: 1, ...work });
    state.activeProblem = state.friendProblem;
    render(); return;
  }
  if (action === "answer") {
    const problem = state.activeProblem || questionAt();
    const correct = String(value) === String(problem?.answer);
    if (correct) {
      state.quizScore += 1;
      state.wrongRun = 0;
      state.feedback = { ok: true, text: "잘했어! 그림과 숫자가 잘 맞았어." };
    } else {
      state.wrongRun += 1;
      const wrong = (problem?.wrong_patterns || []).find((item) => String(item.value) === String(value));
      const gentle = wrong?.tag === "SWAP_NUM_DEN" ? "분자와 분모의 자리를 다시 살펴볼까?" : "다시 해볼까? 그림을 천천히 살펴봐.";
      state.feedback = { ok: false, text: gentle };
      state.hint = Math.max(state.hint, 1);
    }
    render(); return;
  }
  if (action === "next-question") {
    state.quizIndex += 1;
    state.feedback = null;
    state.hint = 0;
    state.activeProblem = state.quizIndex === 0 && state.friendProblem ? state.friendProblem : questionAt(state.quizIndex);
    if (state.quizIndex >= 5) {
      if (state.quizScore >= 4) {
        markStar(state.room, 3);
        const key = String(state.room);
        const currentLevel = Number(state.progress?.levels?.[key] || 1);
        state.progress.levels ||= {};
        state.progress.levels[key] = Math.min(3, currentLevel + 1);
        sendProgress();
      }
      state.finishSummary = true;
    }
    render(); return;
  }
  if (action === "import-code") {
    const input = root.querySelector("#friend-code");
    requestBackend("share_validate", { code: input?.value.trim() || "" });
    return;
  }
  if (action === "copy-code") {
    try {
      await navigator.clipboard.writeText(state.shareCode);
      state.message = "공유 코드를 복사했어요.";
    } catch {
      state.message = "코드를 길게 눌러 복사해 주세요.";
    }
    render();
  }
});

window.addEventListener("message", (event) => {
  if (event.data?.type !== "streamlit:render") return;
  state.args = event.data.args || {};
  state.progress = state.args.progress || state.progress || { stars: {}, levels: {} };
  const response = state.args.response;
  if (response && response.id && response.id === state.pendingRequest && !state.handledResponse) {
    state.handledResponse = response.id;
    if (response.ok && response.action === "create") {
      state.shareCode = response.code || "";
      state.message = "공유 코드를 만들었어요. 친구에게 알려 줘요.";
    } else if (response.ok && response.action === "validate") {
      state.friendProblem = response.problem;
      state.activeProblem = response.problem;
      state.mode = "solve";
      state.quizIndex = 0;
      state.quizScore = 0;
      state.message = "친구 작품을 확인했어요. 풀기 시작해요!";
    } else if (response.ok && response.action === "bundle") {
      state.dynamicBundle = response.bundle;
      state.finishSummary = false;
      state.quizIndex = 0;
      state.quizScore = 0;
      state.wrongRun = 0;
      state.feedback = null;
      state.activeProblem = state.dynamicBundle?.[0] || questionAt(0);
      state.message = "새 문제 다섯 개를 준비했어요!";
    } else if (!response.ok) {
      state.message = response.message || "작품을 다시 확인해 주세요.";
    }
    state.pendingRequest = null;
  }
  render();
});

window.addEventListener("resize", setFrameHeight);
window.parent.postMessage({ isStreamlitMessage: true, type: "streamlit:componentReady", apiVersion: 1 }, "*");
