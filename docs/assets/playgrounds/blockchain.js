// ブロックチェーンの遊び場。ブロックを書きかえ、掘り直し、3 人の仲間の台帳を多数決で比べる。
// ハッシュの計算は labs/blockchain/minichain と同じ。データが 1 つのブロックなら、同じハッシュになる

const GENESIS_PREV = "0".repeat(64);
const START_DATA = [
  "はじまりのブロック",
  "alice -> bob 5",
  "bob -> carol 3",
  "carol -> dave 1",
  "dave -> alice 2",
];
const PEERS = [
  { id: "A", name: "A（あなた）" },
  { id: "B", name: "B" },
  { id: "C", name: "C" },
];
const DIFFICULTIES = [2, 3, 4];
const BATCH = 512;
const HEX = Array.from({ length: 256 }, (_, i) => i.toString(16).padStart(2, "0"));
const encoder = new TextEncoder();

export async function sha256Hex(text) {
  const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", encoder.encode(text)));
  let hex = "";
  for (const byte of bytes) hex += HEX[byte];
  return hex;
}

export function headerPrefix(index, prev, merkle) {
  return `${index}|${prev}|${merkle}|`;
}

// 前のハッシュは、いつも 1 つ前のブロックの本当のハッシュ。だから 1 つ書きかえると、後ろのハッシュも全部変わる
export async function computeChain(blocks, difficulty) {
  const target = "0".repeat(difficulty);
  const views = [];
  let prev = GENESIS_PREV;
  let brokenBefore = false;
  for (const [index, block] of blocks.entries()) {
    const merkle = await sha256Hex(block.data);
    const hash = await sha256Hex(headerPrefix(index, prev, merkle) + block.nonce);
    let reason = null;
    if (!hash.startsWith(target)) reason = `ハッシュの頭に 0 が ${difficulty} 個そろっていません`;
    else if (brokenBefore) reason = "前のブロックが正しくありません";
    views.push({ index, prev, hash, reason });
    brokenBefore ||= reason !== null;
    prev = hash;
  }
  return views;
}

// 0 から順に試し、頭に 0 が difficulty 個並ぶ最初のナンスを返す。まとめて計算するので速いが、答えは順に試したときと同じ
export async function mineNonce(prefix, difficulty, onProgress) {
  const target = "0".repeat(difficulty);
  for (let start = 0; ; start += BATCH) {
    const hashes = await Promise.all(
      Array.from({ length: BATCH }, (_, i) => sha256Hex(prefix + (start + i))),
    );
    const found = hashes.findIndex((hash) => hash.startsWith(target));
    if (found >= 0) return { nonce: start + found, hash: hashes[found], tries: start + found + 1 };
    onProgress?.(start + BATCH);
  }
}

export async function mineChain(dataList, difficulty, onProgress) {
  const blocks = [];
  let prev = GENESIS_PREV;
  for (const [index, data] of dataList.entries()) {
    const merkle = await sha256Hex(data);
    const mined = await mineNonce(headerPrefix(index, prev, merkle), difficulty, onProgress);
    blocks.push({ data, nonce: mined.nonce });
    prev = mined.hash;
  }
  return blocks;
}

// 正しい台帳だけを最後のハッシュでまとめ、半分より多くの仲間が持つ台帳を選ぶ。決まらなければ null
export function majority(summaries) {
  const groups = new Map();
  for (const summary of summaries) {
    if (!summary.valid) continue;
    groups.set(summary.last, [...(groups.get(summary.last) ?? []), summary.id]);
  }
  for (const [last, ids] of groups) {
    if (ids.length * 2 > summaries.length) return { last, ids };
  }
  return null;
}

const STYLE = `
.bc-pg { font-size: 0.75rem; }
.bc-pg__lead { margin: 0 0 0.8rem; font-size: 0.85rem; }
.bc-pg__toolbar { display: flex; flex-wrap: wrap; gap: 0.6rem 1.2rem; align-items: center; margin-bottom: 0.6rem; }
.bc-pg__group { display: flex; flex-wrap: wrap; gap: 0.3rem; align-items: center; }
.bc-pg__group > span:first-child { color: var(--md-default-fg-color--light); margin-right: 0.2rem; }
.bc-pg__buttons { display: inline-flex; gap: 0.3rem; }
.bc-pg button { font: inherit; color: var(--md-default-fg-color); background: var(--md-default-bg-color); white-space: nowrap;
  border: 1px solid var(--md-default-fg-color--lighter); border-radius: 0.4rem; padding: 0.3rem 0.7rem; cursor: pointer; }
.bc-pg__peers > button { white-space: normal; }
.bc-pg button[aria-pressed="true"] { background: var(--md-accent-fg-color); color: var(--md-accent-bg-color); border-color: var(--md-accent-fg-color); }
.bc-pg button:disabled { opacity: 0.5; cursor: default; }
.bc-pg button:focus-visible, .bc-pg input:focus-visible { outline: 2px solid var(--md-accent-fg-color); outline-offset: 1px; }
.bc-pg__status { min-height: 1.5em; margin: 0 0 0.6rem; color: var(--md-default-fg-color--light); }
.bc-pg__blocks { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.2rem; }
.bc-pg__block { border: 2px solid; border-radius: 0.6rem; padding: 0.45rem 0.7rem; }
.bc-pg__block--ok { border-color: #16a34a; background: rgba(22, 163, 74, 0.08); }
.bc-pg__block--bad { border-color: #dc2626; background: rgba(220, 38, 38, 0.08); }
.bc-pg__head { display: flex; flex-wrap: wrap; gap: 0.2rem 0.6rem; align-items: baseline; margin-bottom: 0.3rem; font-weight: 700; }
.bc-pg__verdict { font-weight: 400; }
.bc-pg__inputs { display: flex; flex-wrap: wrap; gap: 0.4rem 0.9rem; align-items: center; margin-bottom: 0.35rem; }
.bc-pg__field { display: flex; gap: 0.4rem; align-items: center; color: var(--md-default-fg-color--light); white-space: nowrap; }
.bc-pg__field--data { flex: 1 1 15em; }
.bc-pg__field--data input { flex: 1; width: 0; min-width: 0; }
.bc-pg__field--nonce input { width: 6em; }
.bc-pg .bc-pg__hashes { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 0.05rem 0.6rem; margin: 0; font-size: 0.62rem; }
.bc-pg .bc-pg__hashes dt { color: var(--md-default-fg-color--light); }
.bc-pg .bc-pg__hashes dd { margin: 0; }
.bc-pg input { font: inherit; color: var(--md-default-fg-color); background: var(--md-default-bg-color);
  border: 1px solid var(--md-default-fg-color--lighter); border-radius: 0.3rem; padding: 0.25rem 0.4rem; box-sizing: border-box; }
.bc-pg__hash { font-family: var(--md-code-font-family); word-break: break-all; }
.bc-pg__zeros--ok { color: #16a34a; font-weight: 700; }
.bc-pg__zeros--bad { color: #dc2626; font-weight: 700; }
.bc-pg__link { text-align: center; color: var(--md-default-fg-color--lighter); line-height: 1.2; }
.bc-pg__peers { margin: 0 0 0.8rem; padding: 0.6rem 0.7rem; border: 1px solid var(--md-default-fg-color--lightest); border-radius: 0.6rem; }
.bc-pg__peers > p { margin: 0 0 0.5rem; }
.bc-pg__peer { display: flex; flex-wrap: wrap; gap: 0.3rem 0.8rem; align-items: center; padding: 0.3rem 0.4rem; border-radius: 0.4rem; }
.bc-pg__peer--selected { background: var(--md-accent-fg-color--transparent); }
.bc-pg__peer-name { min-width: 6.5em; font-weight: 700; }
.bc-pg__last { white-space: nowrap; }
.bc-pg__last code { font-family: var(--md-code-font-family); background: none; padding: 0; font-size: inherit; }
.bc-pg__strip { display: flex; gap: 0.2rem; }
.bc-pg__cell { width: 1.6em; height: 1.6em; display: grid; place-items: center; border-radius: 0.3rem; border: 2px solid; font-weight: 700; }
.bc-pg__cell--ok { border-color: #16a34a; background: rgba(22, 163, 74, 0.15); }
.bc-pg__cell--bad { border-color: #dc2626; background: rgba(220, 38, 38, 0.15); }
.bc-pg__result { margin: 0.6rem 0; }
@media (prefers-reduced-motion: no-preference) {
  .bc-pg__block, .bc-pg__cell { transition: background-color 0.2s, border-color 0.2s; }
}
`;

function h(tag, attrs = {}, ...children) {
  const element = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) element.addEventListener(key.slice(2), value);
    else element.setAttribute(key, value);
  }
  element.append(...children);
  return element;
}

function short(hash) {
  return `${hash.slice(0, 10)}…`;
}

function nameOf(id) {
  return PEERS.find((peer) => peer.id === id).name;
}

// 「C が」「A（あなた）が」のように、英数字で終わる名前のあとにだけ空白を入れて、助詞をつなぐ
function withParticle(name, particle) {
  return /[0-9A-Za-z]$/.test(name) ? `${name} ${particle}` : `${name}${particle}`;
}

function namesWith(ids, particle) {
  const [first, ...rest] = ids.map(nameOf);
  const joined = rest.reduce((text, name) => `${withParticle(text, "と")} ${name}`, first);
  return withParticle(joined, particle);
}

export function mount(element) {
  if (!globalThis.crypto?.subtle) {
    element.textContent = "このブラウザでは、ハッシュの計算（Web Crypto）が使えません。";
    return;
  }
  const state = {
    difficulty: 3,
    selected: "A",
    chains: {},
    original: null,
    views: {},
    busy: false,
  };
  const startChains = new Map();
  let refreshToken = 0;

  const status = h("p", { class: "bc-pg__status", role: "status", "aria-live": "polite" });
  const difficultyButtons = DIFFICULTIES.map((level) =>
    h("button", { type: "button", onclick: () => changeDifficulty(level) }, String(level)),
  );
  const peerButtons = PEERS.map((peer) =>
    h("button", { type: "button", onclick: () => select(peer.id) }, peer.name),
  );
  const resetButton = h("button", { type: "button", onclick: () => restart() }, "最初に戻す");

  const cards = START_DATA.map((_, index) => {
    const dataInput = h("input", { type: "text" });
    dataInput.addEventListener("input", () => {
      state.chains[state.selected][index].data = dataInput.value;
      refresh();
    });
    const nonceInput = h("input", { type: "number", min: "0", step: "1" });
    nonceInput.addEventListener("input", () => {
      const value = Number.parseInt(nonceInput.value, 10);
      state.chains[state.selected][index].nonce = Number.isFinite(value) && value >= 0 ? value : 0;
      refresh();
    });
    const mineButton = h("button", { type: "button", onclick: () => mine(index) }, "掘る");
    const verdict = h("span", { class: "bc-pg__verdict" });
    const prev = h("span", { class: "bc-pg__hash" });
    const hash = h("span", { class: "bc-pg__hash" });
    const box = h(
      "div",
      { class: "bc-pg__block" },
      h("div", { class: "bc-pg__head" }, h("span", {}, `#${index}`), verdict),
      h(
        "div",
        { class: "bc-pg__inputs" },
        h("label", { class: "bc-pg__field bc-pg__field--data" }, "データ", dataInput),
        h(
          "span",
          { class: "bc-pg__field bc-pg__field--nonce" },
          h("label", { class: "bc-pg__field" }, "ナンス", nonceInput),
          mineButton,
        ),
      ),
      h(
        "dl",
        { class: "bc-pg__hashes" },
        h("dt", {}, "前のハッシュ"),
        h("dd", {}, prev),
        h("dt", {}, "ハッシュ"),
        h("dd", {}, hash),
      ),
    );
    return { box, dataInput, nonceInput, mineButton, verdict, prev, hash };
  });

  const peerRows = PEERS.map((peer) => {
    const cells = START_DATA.map((_, index) => h("span", { class: "bc-pg__cell" }, String(index)));
    const last = h("code");
    const note = h("span");
    const row = h(
      "div",
      { class: "bc-pg__peer" },
      h("span", { class: "bc-pg__peer-name" }, peer.name),
      h("span", { class: "bc-pg__strip", "aria-hidden": "true" }, ...cells),
      h("span", { class: "bc-pg__last" }, "最後のハッシュ ", last),
      note,
    );
    return { id: peer.id, row, cells, last, note };
  });
  const result = h("p", { class: "bc-pg__result" });
  const syncButton = h("button", { type: "button", onclick: () => syncSelected() });

  const blocks = h("div", { class: "bc-pg__blocks" });
  cards.forEach((card, index) => {
    if (index > 0) blocks.append(h("div", { class: "bc-pg__link", "aria-hidden": "true" }, "↓"));
    blocks.append(card.box);
  });

  element.replaceChildren(
    h(
      "div",
      { class: "bc-pg" },
      h("style", {}, STYLE),
      h(
        "p",
        { class: "bc-pg__lead" },
        "ブロックのデータを書きかえてみましょう。そのブロックから後ろが赤くなります。「掘る」を押すと、条件に合うナンスを探して直せます。",
      ),
      h(
        "div",
        { class: "bc-pg__toolbar" },
        h(
          "div",
          { class: "bc-pg__group" },
          h("span", {}, "難しさ（0 の数）"),
          h("span", { class: "bc-pg__buttons" }, ...difficultyButtons),
        ),
        h(
          "div",
          { class: "bc-pg__group" },
          h("span", {}, "見る台帳"),
          h("span", { class: "bc-pg__buttons" }, ...peerButtons),
        ),
        resetButton,
      ),
      status,
      h(
        "div",
        { class: "bc-pg__peers" },
        h("p", {}, h("strong", {}, "3 人の台帳を比べる（多数決）")),
        ...peerRows.map((peerRow) => peerRow.row),
        result,
        syncButton,
      ),
      blocks,
    ),
  );

  function setBusy(busy) {
    state.busy = busy;
    for (const button of [...difficultyButtons, ...peerButtons, resetButton, syncButton]) {
      button.disabled = busy;
    }
    for (const card of cards) {
      card.dataInput.disabled = busy;
      card.nonceInput.disabled = busy;
      card.mineButton.disabled = busy;
    }
    if (!busy) render();
  }

  function fillInputs() {
    const chain = state.chains[state.selected];
    cards.forEach((card, index) => {
      card.dataInput.value = chain[index].data;
      card.nonceInput.value = String(chain[index].nonce);
    });
  }

  async function refresh() {
    const token = ++refreshToken;
    const views = {};
    for (const peer of PEERS) {
      views[peer.id] = await computeChain(state.chains[peer.id], state.difficulty);
    }
    if (token !== refreshToken) return;
    state.views = views;
    render();
  }

  function render() {
    if (!state.views.A) return;
    difficultyButtons.forEach((button, i) => {
      button.setAttribute("aria-pressed", String(DIFFICULTIES[i] === state.difficulty));
    });
    peerButtons.forEach((button, i) => {
      button.setAttribute("aria-pressed", String(PEERS[i].id === state.selected));
    });
    const views = state.views[state.selected];
    cards.forEach((card, index) => {
      const view = views[index];
      const ok = view.reason === null;
      card.box.className = `bc-pg__block bc-pg__block--${ok ? "ok" : "bad"}`;
      card.verdict.textContent = ok ? "✅ 正しい" : `❌ ${view.reason}`;
      card.prev.textContent = view.prev;
      const head = view.hash.slice(0, state.difficulty);
      const zeros = h(
        "span",
        { class: `bc-pg__zeros--${head === "0".repeat(state.difficulty) ? "ok" : "bad"}` },
        head,
      );
      card.hash.replaceChildren(zeros, view.hash.slice(state.difficulty));
      card.mineButton.setAttribute("aria-label", `#${index} を掘る`);
    });

    const summaries = PEERS.map((peer) => {
      const peerViews = state.views[peer.id];
      return {
        id: peer.id,
        valid: peerViews.every((view) => view.reason === null),
        last: peerViews.at(-1).hash,
      };
    });
    for (const peerRow of peerRows) {
      const peerViews = state.views[peerRow.id];
      peerRow.row.classList.toggle("bc-pg__peer--selected", peerRow.id === state.selected);
      peerRow.cells.forEach((cell, index) => {
        cell.className = `bc-pg__cell bc-pg__cell--${peerViews[index].reason === null ? "ok" : "bad"}`;
      });
      const summary = summaries.find((s) => s.id === peerRow.id);
      peerRow.last.textContent = short(summary.last);
      peerRow.note.textContent = summary.valid ? "" : "正しくない台帳";
    }
    const winner = majority(summaries);
    result.textContent = verdictText(summaries, winner);
    syncButton.textContent = `${withParticle(nameOf(state.selected), "の")}台帳を、多数の台帳に合わせる`;
    syncButton.disabled = state.busy || !winner || winner.ids.includes(state.selected);
  }

  function verdictText(summaries, winner) {
    if (!winner) return "多数がそろっていません。どの台帳が正しいか、決められません。";
    const others = summaries.filter((s) => !winner.ids.includes(s.id));
    if (others.length === 0) {
      return "3 人とも同じ台帳です。多数決で、この台帳が正しいとみなされます。";
    }
    const parts = [
      `${namesWith(winner.ids, "が")}同じ台帳です。3 人のうち ${winner.ids.length} 人なので、多数決でこちらが正しい台帳になります。`,
    ];
    for (const other of others) {
      parts.push(
        other.valid
          ? `${withParticle(nameOf(other.id), "の")}台帳は、多数とちがうので認められません。`
          : `${withParticle(nameOf(other.id), "の")}台帳は、掘られていないブロックがあるので正しくありません。`,
      );
    }
    if (winner.last !== state.original) {
      parts.push(
        "勝ったのは、書きかえられた台帳です。半分より多くの仲間が同じずるをすると、うそが通ってしまいます（51% 攻撃）。",
      );
    }
    return parts.join("");
  }

  function select(id) {
    state.selected = id;
    fillInputs();
    render();
  }

  async function mine(index) {
    const views = state.views[state.selected];
    const block = state.chains[state.selected][index];
    const prefix = headerPrefix(index, views[index].prev, await sha256Hex(block.data));
    const button = cards[index].mineButton;
    setBusy(true);
    const started = performance.now();
    const mined = await mineNonce(prefix, state.difficulty, (tries) => {
      button.textContent = `掘っています… ${tries.toLocaleString("ja-JP")} 回`;
    });
    const seconds = ((performance.now() - started) / 1000).toFixed(2);
    block.nonce = mined.nonce;
    cards[index].nonceInput.value = String(mined.nonce);
    button.textContent = "掘る";
    status.textContent = `#${index} を掘りました。ナンス ${mined.nonce}（${mined.tries.toLocaleString("ja-JP")} 回 試して ${seconds} 秒）`;
    setBusy(false);
    await refresh();
  }

  function syncSelected() {
    const winner = majority(
      PEERS.map((peer) => ({
        id: peer.id,
        valid: state.views[peer.id].every((view) => view.reason === null),
        last: state.views[peer.id].at(-1).hash,
      })),
    );
    if (!winner) return;
    const source = state.chains[winner.ids[0]];
    state.chains[state.selected] = source.map((block) => ({ ...block }));
    status.textContent = `${withParticle(nameOf(state.selected), "の")}台帳を、${namesWith(winner.ids, "の")}台帳に合わせました。`;
    fillInputs();
    refresh();
  }

  async function startChain(level) {
    if (!startChains.has(level)) {
      startChains.set(level, await mineChain(START_DATA, level));
    }
    return startChains.get(level);
  }

  async function restart(message = "最初の台帳に戻しました。") {
    setBusy(true);
    status.textContent = `難しさ ${state.difficulty} で、最初の台帳を掘っています…`;
    const blocksAtStart = await startChain(state.difficulty);
    for (const peer of PEERS) {
      state.chains[peer.id] = blocksAtStart.map((block) => ({ ...block }));
    }
    state.original = (await computeChain(blocksAtStart, state.difficulty)).at(-1).hash;
    fillInputs();
    await refresh();
    status.textContent = message;
    setBusy(false);
  }

  function changeDifficulty(level) {
    state.difficulty = level;
    restart(`難しさを ${level} にして、3 人とも最初の台帳から掘り直しました。`);
  }

  restart("準備ができました。");
}
