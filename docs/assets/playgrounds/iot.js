// MQTT の遊び場。ブラウザの中だけで動く小さなブローカーで、送ったメッセージがだれに届くかを動かして見せる
const SVG_NS = "http://www.w3.org/2000/svg";
const LOSS = 0.35;
const MAX_TRIES = 4;
const MAX_PUBLISHERS = 4;
const MAX_SUBSCRIBERS = 6;
const SHELF_LINES = 5;
const LOG_LINES = 40;
const WIDE = 600;

/* ---------- MQTT のきまり（画面とは切り離した計算） ---------- */

export function topicProblem(topic) {
  if (topic === "") return "トピックを書いてください";
  if (topic.includes("+") || topic.includes("#")) return "送るトピックには、+ と # を使えません";
  return "";
}

export function filterProblem(filter) {
  if (filter === "") return "フィルターを書いてください";
  const levels = filter.split("/");
  for (let i = 0; i < levels.length; i += 1) {
    const level = levels[i];
    if (level.includes("#") && (level !== "#" || i !== levels.length - 1)) {
      return "# は、最後の段に 1 文字だけで書きます（例: home/#）";
    }
    if (level.includes("+") && level !== "+") {
      return "+ は、1 段まるごとに書きます（例: home/+/temperature）";
    }
  }
  return "";
}

export function matches(filter, topic) {
  const want = filter.split("/");
  const got = topic.split("/");
  // $SYS のような $ で始まるトピックは、先頭のワイルドカードに合わない
  if (topic.startsWith("$") && (want[0] === "+" || want[0] === "#")) return false;
  for (let i = 0; i < want.length; i += 1) {
    if (want[i] === "#") return true;
    if (i >= got.length) return false;
    if (want[i] !== "+" && want[i] !== got[i]) return false;
  }
  return want.length === got.length;
}

// 1 つの区間で、QoS ごとにどんなパケットが行き来するかを決める。
// 電波が悪いと、パケットがときどき消える。消えたら送り直し、最後の 1 回は必ず届く
export function planHop(qos, lossy, random = Math.random) {
  const packets = [];
  let delivered = 0;
  const send = (kind, forward, lastTry) => {
    const lost = lossy && !lastTry && random() < LOSS;
    packets.push({ kind, forward, lost });
    return !lost;
  };
  if (qos === 0) {
    if (send("PUBLISH", true, false)) delivered = 1;
    return { packets, delivered };
  }
  if (qos === 1) {
    for (let attempt = 1; attempt <= MAX_TRIES; attempt += 1) {
      const last = attempt === MAX_TRIES;
      if (!send(attempt === 1 ? "PUBLISH" : "PUBLISH（再送）", true, last)) continue;
      delivered += 1;
      if (send("PUBACK", false, last)) break;
    }
    return { packets, delivered };
  }
  for (let attempt = 1; attempt <= MAX_TRIES; attempt += 1) {
    const last = attempt === MAX_TRIES;
    if (!send(attempt === 1 ? "PUBLISH" : "PUBLISH（再送）", true, last)) continue;
    // 同じ番号の PUBLISH を何度受け取っても、アプリに渡すのは 1 回だけ
    delivered = 1;
    if (send("PUBREC", false, last)) break;
  }
  for (let attempt = 1; attempt <= MAX_TRIES; attempt += 1) {
    const last = attempt === MAX_TRIES;
    if (!send(attempt === 1 ? "PUBREL" : "PUBREL（再送）", true, last)) continue;
    if (send("PUBCOMP", false, last)) break;
  }
  return { packets, delivered };
}

export function describePlan(plan) {
  return plan.packets.map((p) => `${p.kind}${p.lost ? "×" : ""}`).join(" → ");
}

// 広い画面は「送り手 | ブローカー | 受け手」の 3 列。せまい画面は上から順に 1 列に並べ、
// 線は左右の端の「線路」を通す（下の箱への線が、上の箱を突き抜けないように）
export function layout(width, counts) {
  const { publishers, subscribers, shelf } = counts;
  const shelfLines = Math.max(1, Math.min(shelf, SHELF_LINES) + (shelf > SHELF_LINES ? 1 : 0));
  const gap = 12;
  const pubs = [];
  const subs = [];
  if (width >= WIDE) {
    const pw = Math.min(140, width * 0.19);
    const bw = Math.min(270, width * 0.38);
    const sw = Math.min(240, width * 0.3);
    const between = (width - 4 - pw - bw - sw) / 2;
    const ph = 46;
    const sh = 64;
    const bh = 58 + shelfLines * 17;
    const column = Math.max(publishers * (ph + gap) - gap, subscribers * (sh + gap) - gap, bh);
    const top = 6;
    const broker = { x: 2 + pw + between, y: top + (column - bh) / 2, w: bw, h: bh };
    const pubTop = top + (column - (publishers * (ph + gap) - gap)) / 2;
    for (let i = 0; i < publishers; i += 1) {
      const box = { x: 2, y: pubTop + i * (ph + gap), w: pw, h: ph };
      const route = [
        { x: box.x + box.w, y: box.y + box.h / 2 },
        { x: broker.x, y: broker.y + broker.h / 2 },
      ];
      pubs.push({ box, route });
    }
    const subTop = top + (column - (subscribers * (sh + gap) - gap)) / 2;
    for (let i = 0; i < subscribers; i += 1) {
      const box = { x: broker.x + bw + between, y: subTop + i * (sh + gap), w: sw, h: sh };
      const route = [
        { x: broker.x + broker.w, y: broker.y + broker.h / 2 },
        { x: box.x, y: box.y + box.h / 2 },
      ];
      subs.push({ box, route });
    }
    return { width, height: column + top * 2, broker, pubs, subs };
  }
  const rail = 12;
  const ph = 40;
  const sh = 64;
  let y = 4;
  const pubBoxes = [];
  for (let i = 0; i < publishers; i += 1) {
    pubBoxes.push({ x: 2, y, w: width - rail * 2 - 8, h: ph });
    y += ph + gap;
  }
  y += 14;
  const broker = { x: 2, y, w: width - 4, h: 54 + shelfLines * 17 };
  y += broker.h + 20;
  for (const box of pubBoxes) {
    const right = width - rail;
    const route = [
      { x: box.x + box.w, y: box.y + box.h / 2 },
      { x: right, y: box.y + box.h / 2 },
      { x: right, y: broker.y },
    ];
    pubs.push({ box, route });
  }
  for (let i = 0; i < subscribers; i += 1) {
    const box = { x: rail * 2 + 4, y, w: width - rail * 2 - 6, h: sh };
    const route = [
      { x: rail, y: broker.y + broker.h },
      { x: rail, y: box.y + box.h / 2 },
      { x: box.x, y: box.y + box.h / 2 },
    ];
    subs.push({ box, route });
    y += sh + gap;
  }
  return { width, height: y, broker, pubs, subs };
}

// 折れ線の上で、はじめから share（0〜1）だけ進んだ点
export function pointOnRoute(route, share) {
  const lengths = route.slice(1).map((p, i) => Math.hypot(p.x - route[i].x, p.y - route[i].y));
  let left = lengths.reduce((sum, length) => sum + length, 0) * share;
  for (let i = 0; i < lengths.length; i += 1) {
    if (left <= lengths[i] || i === lengths.length - 1) {
      const k = lengths[i] === 0 ? 0 : Math.min(1, left / lengths[i]);
      return {
        x: route[i].x + (route[i + 1].x - route[i].x) * k,
        y: route[i].y + (route[i + 1].y - route[i].y) * k,
      };
    }
    left -= lengths[i];
  }
  return route[0];
}

function initialState() {
  return {
    publishers: [
      {
        id: 1,
        name: "温度センサー",
        topic: "home/living/temperature",
        payload: "23.5",
        will: "home/living/status",
        connected: true,
      },
      {
        id: 2,
        name: "ドアのセンサー",
        topic: "home/door/state",
        payload: "open",
        will: "home/door/status",
        connected: true,
      },
    ],
    subscribers: [
      { id: 3, name: "スマホ", filter: "home/#", qos: 1, last: null, count: 0 },
      { id: 4, name: "エアコン", filter: "home/+/temperature", qos: 0, last: null, count: 0 },
      { id: 5, name: "防犯ブザー", filter: "home/door/#", qos: 1, last: null, count: 0 },
    ],
    retained: new Map([
      ["home/living/status", { payload: "online", qos: 1 }],
      ["home/door/status", { payload: "online", qos: 1 }],
    ]),
    lossy: false,
    nextId: 6,
  };
}

/* ---------- 画面 ---------- */

const STYLE = `
.mqtt-pg { --pg-fg: var(--md-default-fg-color, #1f2937); --pg-muted: var(--md-default-fg-color--light, #6b7280);
  --pg-line: var(--md-default-fg-color--lighter, #9ca3af); --pg-faint: var(--md-default-fg-color--lightest, #e5e7eb);
  --pg-card: var(--md-code-bg-color, #f3f4f6); --pg-bg: var(--md-default-bg-color, #fff);
  --pg-accent: var(--md-accent-fg-color, #f59e0b); --pg-focus: var(--md-primary-fg-color, #3f51b5);
  --pg-mono: var(--md-code-font-family, ui-monospace, Menlo, Consolas, monospace);
  --pg-filter: #1e40af; --pg-ok: #15803d; --pg-ng: #b91c1c; --pg-ack: #3730a3; --pg-wire: #cbd5e1;
  display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.9rem; font-size: 0.75rem; line-height: 1.6;
  color: var(--pg-fg); }
.mqtt-pg > * { min-width: 0; }
[data-md-color-scheme="slate"] .mqtt-pg { --pg-filter: #93c5fd; --pg-ok: #4ade80; --pg-ng: #f87171;
  --pg-ack: #818cf8; --pg-wire: #475569; }
.mqtt-pg p { margin: 0; }
.mqtt-pg__lead { font-size: 0.85rem; font-weight: 700; }
.mqtt-pg__box { display: flex; flex-wrap: wrap; gap: 0.5rem 0.75rem; align-items: end; padding: 0.75rem;
  border: 1px solid var(--pg-faint); border-radius: 0.6rem; }
.mqtt-pg__title { width: 100%; font-weight: 700; }
.mqtt-pg label { display: inline-flex; flex-direction: column; gap: 0.15rem; color: var(--pg-muted); }
.mqtt-pg label.mqtt-pg__check { flex-direction: row; align-items: center; gap: 0.35rem; color: var(--pg-fg); }
.mqtt-pg input[type="text"], .mqtt-pg select { font: inherit; color: var(--pg-fg); background: var(--pg-bg);
  border: 1px solid var(--pg-line); border-radius: 0.4rem; padding: 0.3rem 0.45rem; min-width: 0; }
.mqtt-pg input.is-mono { font-family: var(--pg-mono); }
.mqtt-pg input[aria-invalid="true"] { border-color: var(--pg-ng); }
.mqtt-pg fieldset { display: inline-flex; align-items: center; gap: 0.5rem; border: 0; margin: 0; padding: 0; }
.mqtt-pg legend { color: var(--pg-muted); padding: 0; float: left; margin-right: 0.2rem; }
.mqtt-pg button { font: inherit; cursor: pointer; border-radius: 0.4rem; padding: 0.3rem 0.8rem;
  border: 1px solid var(--pg-line); background: var(--pg-bg); color: var(--pg-fg); }
.mqtt-pg button.is-main { background: var(--pg-accent); border-color: var(--pg-accent); color: #111827;
  font-weight: 700; padding: 0.3rem 1.4rem; }
.mqtt-pg button:focus-visible, .mqtt-pg input:focus-visible, .mqtt-pg select:focus-visible {
  outline: 2px solid var(--pg-focus); outline-offset: 2px; }
.mqtt-pg__error { width: 100%; color: var(--pg-ng); }
.mqtt-pg__error:empty { display: none; }
.mqtt-pg__stage { width: 100%; display: block; overflow: visible; }
.mqtt-pg__wire { stroke: var(--pg-wire); stroke-width: 2; fill: none; stroke-linejoin: round; }
.mqtt-pg__node rect { fill: var(--pg-card); stroke: var(--pg-line); stroke-width: 1.5; }
.mqtt-pg__node.is-broker rect { stroke: var(--pg-accent); stroke-width: 2.5; }
.mqtt-pg__node.is-hit rect { stroke: var(--pg-ok); stroke-width: 3; }
.mqtt-pg__node.is-miss { opacity: 0.45; }
.mqtt-pg__node.is-off rect { stroke-dasharray: 5 4; }
.mqtt-pg__node text { fill: var(--pg-fg); font-size: 12px; }
.mqtt-pg__node .t-name { font-weight: 700; font-size: 13px; }
.mqtt-pg__node .t-mono { font-family: var(--pg-mono); font-size: 11px; }
.mqtt-pg__node .t-muted { fill: var(--pg-muted); }
.mqtt-pg__node .t-filter { fill: var(--pg-filter); font-family: var(--pg-mono); font-size: 11px; }
.mqtt-pg__node .t-ok { fill: var(--pg-ok); font-weight: 700; }
.mqtt-pg__node .t-ng { fill: var(--pg-ng); font-weight: 700; }
.mqtt-pg__packet rect { fill: var(--pg-accent); }
.mqtt-pg__packet text { fill: #111827; font-size: 10px; font-weight: 700; font-family: var(--pg-mono); }
.mqtt-pg__packet.is-ack rect { fill: var(--pg-ack); }
.mqtt-pg__packet.is-ack text { fill: #fff; }
.mqtt-pg__packet.is-lost rect { fill: var(--pg-ng); }
.mqtt-pg__packet.is-lost text { fill: #fff; }
.mqtt-pg__list { list-style: none; margin: 0; padding: 0; width: 100%; display: grid; gap: 0.5rem; }
.mqtt-pg__list li { display: flex; flex-wrap: wrap; gap: 0.35rem 0.6rem; align-items: center; margin: 0; }
.mqtt-pg__name { font-weight: 700; min-width: 5.5em; }
.mqtt-pg__note { color: var(--pg-muted); font-family: var(--pg-mono); flex-basis: 100%; }
.mqtt-pg__log { list-style: none; margin: 0; padding: 0.6rem 0.75rem; height: 9.5rem; overflow: auto;
  border: 1px solid var(--pg-faint); border-radius: 0.6rem; font-size: 0.7rem; }
.mqtt-pg__log li { margin: 0.1rem 0; padding: 0; }
.mqtt-pg__log li.is-ok { color: var(--pg-ok); }
.mqtt-pg__log li.is-ng { color: var(--pg-ng); }
.mqtt-pg__log li.is-sub { color: var(--pg-muted); }
.mqtt-pg__list input[type="text"] { flex: 1 1 9em; }
@media (max-width: 30em) {
  .mqtt-pg label:not(.mqtt-pg__check) { flex: 1 1 100%; }
  .mqtt-pg label input[type="text"], .mqtt-pg label select { width: 100%; }
  .mqtt-pg__list .mqtt-pg__name { flex-basis: 100%; }
}
`;

let mountCount = 0;

function h(tag, attrs = {}, ...children) {
  const element = document.createElement(tag);
  setAttributes(element, attrs);
  element.append(...children.flat().filter((child) => child !== null && child !== false));
  return element;
}

function svg(tag, attrs = {}, ...children) {
  const element = document.createElementNS(SVG_NS, tag);
  setAttributes(element, attrs);
  element.append(...children.flat().filter((child) => child !== null && child !== false));
  return element;
}

function setAttributes(element, attrs) {
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) element.addEventListener(key.slice(2), value);
    else if (value === true) element.setAttribute(key, "");
    else if (value !== false && value !== null && value !== undefined) element.setAttribute(key, value);
  }
}

function textWidth(text, size) {
  let width = 0;
  for (const char of text) width += char.charCodeAt(0) > 0x2e7f ? size : size * 0.62;
  return width;
}

function fit(text, maxWidth, size) {
  if (textWidth(text, size) <= maxWidth) return text;
  let out = "";
  for (const char of text) {
    if (textWidth(`${out}${char}…`, size) > maxWidth) break;
    out += char;
  }
  return `${out}…`;
}

function shown(payload) {
  return payload === "" ? "（空）" : payload;
}

export function mount(root) {
  mountCount += 1;
  const listId = `mqtt-pg-topics-${mountCount}`;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const state = initialState();
  let geometry = null;
  let queue = Promise.resolve();
  let lastWidth = 0;

  const stage = svg("svg", { class: "mqtt-pg__stage", role: "img" });
  const wires = svg("g");
  const nodes = svg("g");
  const packets = svg("g");
  stage.append(
    svg("title", {}, "送り手・ブローカー・受け手のつながり。起きたことは、下の記録に文字でも出ます"),
    wires,
    nodes,
    packets,
  );

  const publisherSelect = h("select", { onchange: onPickPublisher });
  const topicInput = h("input", {
    type: "text",
    class: "is-mono",
    list: listId,
    autocomplete: "off",
    spellcheck: "false",
    size: "22",
  });
  const payloadInput = h("input", { type: "text", autocomplete: "off", size: "8" });
  const qosRadios = [0, 1, 2].map((q) =>
    h("input", { type: "radio", name: `mqtt-pg-qos-${mountCount}`, value: String(q), checked: q === 1 }),
  );
  const retainBox = h("input", { type: "checkbox" });
  const sendError = h("p", { class: "mqtt-pg__error", role: "alert" });
  const topicList = h("datalist", { id: listId });
  const sendForm = h(
    "form",
    { class: "mqtt-pg__box", onsubmit: onSend },
    h("label", {}, "送り手", publisherSelect),
    h("label", {}, "トピック", topicInput),
    h("label", {}, "中身", payloadInput),
    h(
      "fieldset",
      {},
      h("legend", {}, "QoS"),
      qosRadios.map((radio) => h("label", { class: "mqtt-pg__check" }, radio, radio.value)),
    ),
    h("label", { class: "mqtt-pg__check" }, retainBox, "保持（retain）"),
    h("button", { type: "submit", class: "is-main" }, "送る"),
    sendError,
    topicList,
  );

  const subList = h("ul", { class: "mqtt-pg__list" });
  const newSubName = h("input", { type: "text", size: "8" });
  const newSubFilter = h("input", {
    type: "text",
    class: "is-mono",
    value: "home/#",
    spellcheck: "false",
    size: "16",
  });
  const newSubError = h("p", { class: "mqtt-pg__error", role: "alert" });
  const subBox = h(
    "div",
    { class: "mqtt-pg__box" },
    h("p", { class: "mqtt-pg__title" }, "受け手（フィルターを書きかえて Enter）"),
    subList,
    h("label", {}, "足す受け手の名前", newSubName),
    h("label", {}, "フィルター", newSubFilter),
    h("button", { type: "button", onclick: onAddSubscriber }, "受け手を足す"),
    newSubError,
  );

  const pubList = h("ul", { class: "mqtt-pg__list" });
  const lossyBox = h("input", { type: "checkbox", onchange: onLossy });
  const pubBox = h(
    "div",
    { class: "mqtt-pg__box" },
    h("p", { class: "mqtt-pg__title" }, "送り手と遺言"),
    pubList,
    h("button", { type: "button", onclick: onAddPublisher }, "送り手を足す"),
    h(
      "label",
      { class: "mqtt-pg__check" },
      lossyBox,
      "電波を悪くする（ブローカーから受け手までで、パケットがときどき消える）",
    ),
    h("button", { type: "button", onclick: onReset }, "はじめに戻す"),
  );

  const log = h("ol", { class: "mqtt-pg__log", "aria-live": "polite", "aria-label": "ブローカーの記録" });

  root.classList.add("mqtt-pg");
  root.replaceChildren(
    h("style", {}, STYLE),
    h(
      "p",
      { class: "mqtt-pg__lead" },
      "「送る」を押すと、メッセージがブローカーを通り、フィルターが合う受け手にだけ届きます。",
    ),
    sendForm,
    stage,
    log,
    subBox,
    pubBox,
  );

  const observer = new ResizeObserver(() => {
    if (root.clientWidth !== lastWidth) renderStage();
  });
  observer.observe(root);
  renderPanels();
  fillSendForm(state.publishers[0]);
  addLog("ここに、ブローカーの中で起きたことが文字で出ます。", "sub");
  renderStage();

  /* ---- 動き ---- */

  function enqueue(task) {
    queue = queue.then(task).catch((error) => console.error(error));
  }

  function pubRoute(publisher) {
    return geometry.pubs[state.publishers.indexOf(publisher)].route;
  }

  function subRoute(subscriber) {
    return geometry.subs[state.subscribers.indexOf(subscriber)].route;
  }

  function animatePacket(route, packet) {
    return new Promise((resolve) => {
      const duration = reduceMotion.matches ? 0 : packet.forward ? 750 : 560;
      if (duration === 0 || !root.isConnected) {
        resolve();
        return;
      }
      const path = packet.forward ? route : [...route].reverse();
      const label = packet.kind;
      const width = textWidth(label, 10) + 14;
      const text = svg("text", { "text-anchor": "middle", y: "3.5" }, label);
      const group = svg(
        "g",
        { class: `mqtt-pg__packet${packet.forward ? "" : " is-ack"}` },
        svg("rect", { x: -width / 2, y: "-9", width, height: "18", rx: "9" }),
        text,
      );
      packets.append(group);
      const reach = packet.lost ? 0.55 : 1;
      const start = performance.now();
      const step = (now) => {
        const t = Math.min(1, (now - start) / duration);
        const at = pointOnRoute(path, t * reach);
        group.setAttribute("transform", `translate(${at.x} ${at.y})`);
        if (t < 1) {
          requestAnimationFrame(step);
          return;
        }
        if (!packet.lost) {
          group.remove();
          resolve();
          return;
        }
        group.classList.add("is-lost");
        text.textContent = `× ${label}`;
        setTimeout(() => {
          group.remove();
          resolve();
        }, 500);
      };
      requestAnimationFrame(step);
    });
  }

  async function playHop(route, plan) {
    for (const packet of plan.packets) await animatePacket(route(), packet);
  }

  async function publishFrom(publisher, message) {
    await playHop(() => pubRoute(publisher), planHop(message.qos, false));
    await route(message);
  }

  async function route(message) {
    if (message.retain) {
      if (message.payload === "") {
        state.retained.delete(message.topic);
        addLog(`保持の棚から ${message.topic} を消しました。`, "sub");
      } else {
        state.retained.set(message.topic, { payload: message.payload, qos: message.qos });
        addLog(`保持の棚に ${message.topic} を置きました。`, "sub");
      }
      renderStage();
    }
    const deliveries = [];
    for (const subscriber of state.subscribers) {
      if (matches(subscriber.filter, message.topic)) {
        deliveries.push(deliver(subscriber, message, false));
      } else {
        addLog(`× ${subscriber.name} には届きません（${subscriber.filter} に合わない）`, "sub");
        mark(subscriber, "miss");
      }
    }
    if (deliveries.length === 0) addLog("どの受け手のフィルターにも合わないので、だれにも届きません。", "ng");
    await Promise.all(deliveries);
  }

  async function deliver(subscriber, message, fromShelf) {
    const qos = Math.min(message.qos, subscriber.qos);
    const plan = planHop(qos, state.lossy);
    // 届く途中で受け手が消されても、最後に引いた線の上で動きを終える
    let known = subRoute(subscriber);
    await playHop(() => {
      if (state.subscribers.includes(subscriber)) known = subRoute(subscriber);
      return known;
    }, plan);
    if (!state.subscribers.includes(subscriber)) return;
    const how = `QoS ${qos}：${describePlan(plan)}`;
    if (plan.delivered === 0) {
      addLog(`× ${subscriber.name} には、電波が悪くて届きませんでした（${how}）。QoS 0 は送り直しません。`, "ng");
      return;
    }
    subscriber.count += plan.delivered;
    subscriber.last = { topic: message.topic, payload: message.payload };
    const times = plan.delivered > 1 ? `、${plan.delivered} 回届いた` : "";
    const shelf = fromShelf ? "、保持の棚から" : "";
    addLog(`→ ${subscriber.name} に届きました（${subscriber.filter} に合う${shelf}、${how}${times}）`, "ok");
    mark(subscriber, "hit");
  }

  async function subscribe(subscriber) {
    const hits = [...state.retained.entries()].filter(([topic]) => matches(subscriber.filter, topic));
    const note =
      hits.length > 0 ? `保持の棚から ${hits.length} 個が、すぐに届きます。` : "保持の棚に合うものはありません。";
    addLog(`${subscriber.name} が ${subscriber.filter} を購読しました。${note}`);
    for (const [topic, kept] of hits) {
      await deliver(subscriber, { topic, payload: kept.payload, qos: kept.qos }, true);
    }
  }

  async function pullBattery(publisher) {
    publisher.connected = false;
    renderPanels();
    renderStage();
    addLog(
      `${publisher.name} の電池が切れました。あいさつが無いので、ブローカーが遺言（${publisher.will} に offline）を出します。`,
    );
    await route({ topic: publisher.will, payload: "offline", qos: 1, retain: true });
  }

  function sayGoodbye(publisher) {
    publisher.connected = false;
    renderPanels();
    renderStage();
    addLog(
      `${publisher.name} は、あいさつ（DISCONNECT）をして切りました。遺言は出ないので、保持の棚の様子は前のままです。`,
    );
  }

  async function connect(publisher) {
    publisher.connected = true;
    renderPanels();
    renderStage();
    addLog(`${publisher.name} がつながりました。遺言を預け、${publisher.will} に online を保持で出します。`);
    await publishFrom(publisher, { topic: publisher.will, payload: "online", qos: 1, retain: true });
  }

  /* ---- 操作 ---- */

  function onPickPublisher() {
    fillSendForm(state.publishers.find((p) => String(p.id) === publisherSelect.value));
  }

  function onSend(event) {
    event.preventDefault();
    const publisher = state.publishers.find((p) => String(p.id) === publisherSelect.value);
    const topic = topicInput.value.trim();
    const offline = !publisher.connected;
    const problem = offline
      ? `${publisher.name} はつながっていません。下の「つなぐ」を押してください`
      : topicProblem(topic);
    sendError.textContent = problem;
    topicInput.setAttribute("aria-invalid", problem && !offline ? "true" : "false");
    if (problem) return;
    const message = {
      topic,
      payload: payloadInput.value,
      qos: Number(qosRadios.find((radio) => radio.checked).value),
      retain: retainBox.checked,
    };
    const flags = `QoS ${message.qos}${message.retain ? "、保持" : ""}`;
    addLog(`${publisher.name} が ${topic} に「${shown(message.payload)}」を送りました（${flags}）`);
    enqueue(() => publishFrom(publisher, message));
  }

  function onAddSubscriber() {
    const filter = newSubFilter.value.trim();
    const problem =
      state.subscribers.length >= MAX_SUBSCRIBERS
        ? `受け手は ${MAX_SUBSCRIBERS} つまでです。「消す」で減らしてください`
        : filterProblem(filter);
    newSubError.textContent = problem;
    newSubFilter.setAttribute("aria-invalid", problem ? "true" : "false");
    if (problem) return;
    const id = state.nextId++;
    const name = newSubName.value.trim() || `受け手 ${id}`;
    const subscriber = { id, name, filter, qos: 1, last: null, count: 0 };
    state.subscribers.push(subscriber);
    newSubName.value = "";
    renderPanels();
    renderStage();
    enqueue(() => subscribe(subscriber));
  }

  function onAddPublisher() {
    if (state.publishers.length >= MAX_PUBLISHERS) {
      addLog(`送り手は ${MAX_PUBLISHERS} つまでです。`, "ng");
      return;
    }
    const id = state.nextId++;
    const publisher = {
      id,
      name: `センサー ${id}`,
      topic: `home/room${id}/temperature`,
      payload: "21.0",
      will: `home/room${id}/status`,
      connected: false,
    };
    state.publishers.push(publisher);
    renderPanels();
    renderStage();
    enqueue(() => connect(publisher));
  }

  function onLossy() {
    state.lossy = lossyBox.checked;
    addLog(
      state.lossy
        ? "電波を悪くしました。ブローカーから受け手までのパケットが、ときどき消えます。"
        : "電波をもとに戻しました。",
    );
  }

  function onReset() {
    // 動いている途中のものも含めて、すべてを作り直す
    observer.disconnect();
    mount(root);
  }

  function fillSendForm(publisher) {
    publisherSelect.value = String(publisher.id);
    topicInput.value = publisher.topic;
    payloadInput.value = publisher.payload;
    sendError.textContent = "";
    topicInput.setAttribute("aria-invalid", "false");
  }

  /* ---- 描く ---- */

  function mark(subscriber, kind) {
    subscriber.mark = kind;
    subscriber.markUntil = performance.now() + 1100;
    renderStage();
    setTimeout(renderStage, 1150);
  }

  function addLog(text, kind = "") {
    log.append(h("li", { class: kind ? `is-${kind}` : null }, text));
    while (log.children.length > LOG_LINES) log.firstChild.remove();
    log.scrollTop = log.scrollHeight;
  }

  function renderPanels() {
    const picked = publisherSelect.value;
    publisherSelect.replaceChildren(
      ...state.publishers.map((p) => h("option", { value: String(p.id) }, p.name)),
    );
    if (picked) publisherSelect.value = picked;
    const topics = new Set(state.publishers.flatMap((p) => [p.topic, p.will]));
    topicList.replaceChildren(...[...topics].map((topic) => h("option", { value: topic })));
    subList.replaceChildren(...state.subscribers.map(subscriberRow));
    pubList.replaceChildren(...state.publishers.map(publisherRow));
  }

  function subscriberRow(subscriber) {
    const error = h("p", { class: "mqtt-pg__error", role: "alert" });
    const filter = h("input", {
      type: "text",
      class: "is-mono",
      value: subscriber.filter,
      spellcheck: "false",
      size: "18",
      "aria-label": `${subscriber.name}のフィルター`,
      onchange: (event) => {
        const value = event.target.value.trim();
        const problem = filterProblem(value);
        error.textContent = problem;
        event.target.setAttribute("aria-invalid", problem ? "true" : "false");
        if (problem) return;
        subscriber.filter = value;
        renderStage();
        enqueue(() => subscribe(subscriber));
      },
    });
    const qos = h(
      "select",
      {
        "aria-label": `${subscriber.name}の QoS`,
        onchange: (event) => {
          subscriber.qos = Number(event.target.value);
          enqueue(() => subscribe(subscriber));
        },
      },
      [0, 1, 2].map((q) => h("option", { value: String(q), selected: q === subscriber.qos }, `QoS ${q}`)),
    );
    const remove = h(
      "button",
      {
        type: "button",
        "aria-label": `${subscriber.name}を消す`,
        onclick: () => {
          state.subscribers = state.subscribers.filter((s) => s !== subscriber);
          addLog(`${subscriber.name} を消しました。`, "sub");
          renderPanels();
          renderStage();
        },
      },
      "消す",
    );
    return h("li", {}, h("span", { class: "mqtt-pg__name" }, subscriber.name), filter, qos, remove, error);
  }

  function publisherRow(publisher) {
    const buttons = publisher.connected
      ? [
          h("button", { type: "button", onclick: () => enqueue(() => pullBattery(publisher)) }, "電池を抜く"),
          h(
            "button",
            { type: "button", onclick: () => enqueue(() => sayGoodbye(publisher)) },
            "あいさつして切る",
          ),
        ]
      : [h("button", { type: "button", onclick: () => enqueue(() => connect(publisher)) }, "つなぐ")];
    return h(
      "li",
      {},
      h("span", { class: "mqtt-pg__name" }, publisher.name),
      buttons,
      h("span", { class: "mqtt-pg__note" }, `遺言: ${publisher.will} = offline`),
    );
  }

  function renderStage() {
    lastWidth = root.clientWidth;
    const width = Math.max(240, Math.floor(stage.getBoundingClientRect().width || lastWidth || 600));
    geometry = layout(width, {
      publishers: state.publishers.length,
      subscribers: state.subscribers.length,
      shelf: state.retained.size,
    });
    stage.setAttribute("viewBox", `0 0 ${geometry.width} ${geometry.height}`);
    stage.setAttribute("height", String(geometry.height));
    wires.replaceChildren(
      ...[...geometry.pubs, ...geometry.subs].map(({ route }) =>
        svg("polyline", { class: "mqtt-pg__wire", points: route.map((p) => `${p.x},${p.y}`).join(" ") }),
      ),
    );
    const now = performance.now();
    nodes.replaceChildren(
      ...state.publishers.map((p, i) => publisherNode(p, geometry.pubs[i].box)),
      brokerNode(geometry.broker),
      ...state.subscribers.map((s, i) => subscriberNode(s, geometry.subs[i].box, now)),
    );
  }

  function publisherNode(publisher, r) {
    const wide = r.w > 200;
    return svg(
      "g",
      { class: `mqtt-pg__node${publisher.connected ? "" : " is-off"}` },
      svg("rect", { x: r.x, y: r.y, width: r.w, height: r.h, rx: "10" }),
      svg("text", { x: r.x + 10, y: r.y + (wide ? 25 : 19), class: "t-name" }, fit(publisher.name, r.w - 20, 13)),
      svg(
        "text",
        {
          x: wide ? r.x + r.w - 10 : r.x + 10,
          y: r.y + (wide ? 25 : 37),
          "text-anchor": wide ? "end" : "start",
          class: publisher.connected ? "t-ok" : "t-ng",
        },
        publisher.connected ? "つながっている" : "切れている",
      ),
    );
  }

  function brokerNode(r) {
    const entries = [...state.retained.entries()];
    const lines = entries
      .slice(0, SHELF_LINES)
      .map(([topic, kept], i) =>
        svg("text", { x: r.x + 12, y: r.y + 54 + i * 17, class: "t-mono" }, fit(`${topic} = ${kept.payload}`, r.w - 24, 11)),
      );
    if (entries.length > SHELF_LINES) {
      lines.push(
        svg("text", { x: r.x + 12, y: r.y + 54 + SHELF_LINES * 17, class: "t-muted" }, `ほか ${entries.length - SHELF_LINES} 個`),
      );
    }
    if (entries.length === 0) {
      lines.push(svg("text", { x: r.x + 12, y: r.y + 54, class: "t-muted" }, "（からっぽ）"));
    }
    return svg(
      "g",
      { class: "mqtt-pg__node is-broker" },
      svg("rect", { x: r.x, y: r.y, width: r.w, height: r.h, rx: "12" }),
      svg("text", { x: r.x + 12, y: r.y + 20, class: "t-name" }, "ブローカー"),
      svg("text", { x: r.x + 12, y: r.y + 37, class: "t-muted" }, "保持の棚"),
      lines,
    );
  }

  function subscriberNode(subscriber, r, now) {
    const marked = subscriber.markUntil > now ? subscriber.mark : "";
    const last = subscriber.last
      ? `${subscriber.last.topic.split("/").slice(-2).join("/")} = ${subscriber.last.payload}`
      : "まだ届いていません";
    const corner =
      marked === "miss"
        ? svg("text", { x: r.x + r.w - 10, y: r.y + 18, "text-anchor": "end", class: "t-ng" }, "合わない")
        : svg(
            "text",
            { x: r.x + r.w - 10, y: r.y + 18, "text-anchor": "end", class: "t-muted" },
            subscriber.count > 0 ? `${subscriber.count} 通` : "",
          );
    return svg(
      "g",
      { class: `mqtt-pg__node${marked ? ` is-${marked}` : ""}` },
      svg("rect", { x: r.x, y: r.y, width: r.w, height: r.h, rx: "10" }),
      svg("text", { x: r.x + 10, y: r.y + 18, class: "t-name" }, fit(subscriber.name, r.w - 76, 13)),
      corner,
      svg("text", { x: r.x + 10, y: r.y + 36, class: "t-filter" }, fit(subscriber.filter, r.w - 20, 11)),
      svg(
        "text",
        { x: r.x + 10, y: r.y + 54, class: subscriber.last ? "t-mono" : "t-muted" },
        fit(last, r.w - 20, subscriber.last ? 11 : 12),
      ),
    );
  }
}
