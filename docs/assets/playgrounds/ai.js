// ニューラルネットの遊び場。2 色の点の分かれ目を、ブラウザの中の小さなニューラルネットワークが学ぶ。
// ネットワークは 04 の回と同じ形（入力 2 → 隠れ層 tanh → 出力 シグモイド、ずれは「出力 − 正解」）。

const GRID = 64;
const STEPS_PER_FRAME = 8;
const BATCH_STEPS = 10;
const REDUCED_STEPS = 500;
const HISTORY = 200;
const HIDDEN_CHOICES = [1, 2, 3, 4, 6, 8, 12, 16];
const RATE_CHOICES = [0.03, 0.1, 0.3, 1, 3, 10];
const DATASETS = [
  { id: "circle", name: "円" },
  { id: "xor", name: "XOR" },
  { id: "spiral", name: "うずまき" },
];
const LABELS = [
  { name: "青い丸", shape: "circle" },
  { name: "オレンジの四角", shape: "square" },
];

// ---- 計算（画面とは分けてある） ----

export function randomSource(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function gauss(random) {
  return Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
}

function clamp(value) {
  return Math.max(-0.97, Math.min(0.97, value));
}

/** 点の並び。x と y は −1〜1、label は 0 か 1 */
export function makeDataset(kind, seed = 1, count = 120) {
  const random = randomSource(seed);
  const points = [];
  for (let i = 0; i < count; i++) {
    const label = i % 2;
    if (kind === "circle") {
      const radius = label ? random() * 0.42 : 0.62 + random() * 0.3;
      const angle = random() * 2 * Math.PI;
      points.push({ x: radius * Math.cos(angle), y: radius * Math.sin(angle), label });
    } else if (kind === "xor") {
      const sx = i % 4 < 2 ? 1 : -1;
      const sy = i % 2 === 0 ? 1 : -1;
      const x = sx * (random() * 0.85 + 0.1);
      const y = sy * (random() * 0.85 + 0.1);
      points.push({ x, y, label: sx * sy > 0 ? 0 : 1 });
    } else {
      const turn = (Math.floor(i / 2) / (count / 2)) * 1.75 * Math.PI + 0.3;
      const radius = (turn / (1.75 * Math.PI + 0.3)) * 0.9;
      const angle = turn + label * Math.PI;
      points.push({
        x: clamp(radius * Math.cos(angle) + gauss(random) * 0.02),
        y: clamp(radius * Math.sin(angle) + gauss(random) * 0.02),
        label,
      });
    }
  }
  return points;
}

/** 重みを乱数で作る。W1 は隠れ層の数 × 2、W2 は隠れ層の数 */
export function createNet(hidden, seed) {
  const random = randomSource(seed);
  return {
    W1: Array.from({ length: hidden }, () => [gauss(random), gauss(random)]),
    b1: new Array(hidden).fill(0),
    W2: Array.from({ length: hidden }, () => gauss(random) / Math.sqrt(hidden)),
    b2: 0,
  };
}

/** 点 (x, y) の答えが 1 である確率 */
export function predict(net, x, y) {
  let z = net.b2;
  for (let j = 0; j < net.b1.length; j++) {
    z += net.W2[j] * Math.tanh(net.W1[j][0] * x + net.W1[j][1] * y + net.b1[j]);
  }
  return 1 / (1 + Math.exp(-z));
}

/** 全部の点で 1 回だけ勾配降下をして、その前の誤差（交差エントロピー）と正解率を返す */
export function trainStep(net, points, rate) {
  const hidden = net.b1.length;
  const n = points.length;
  if (n === 0) return { loss: 0, accuracy: 1 };
  const gW1 = Array.from({ length: hidden }, () => [0, 0]);
  const gb1 = new Array(hidden).fill(0);
  const gW2 = new Array(hidden).fill(0);
  const h = new Array(hidden);
  let gb2 = 0;
  let loss = 0;
  let correct = 0;
  for (const point of points) {
    let z = net.b2;
    for (let j = 0; j < hidden; j++) {
      h[j] = Math.tanh(net.W1[j][0] * point.x + net.W1[j][1] * point.y + net.b1[j]);
      z += net.W2[j] * h[j];
    }
    const out = 1 / (1 + Math.exp(-z));
    const p = Math.min(Math.max(out, 1e-12), 1 - 1e-12);
    loss -= point.label ? Math.log(p) : Math.log(1 - p);
    if (out > 0.5 === (point.label === 1)) correct++;
    const dOut = out - point.label;
    gb2 += dOut;
    for (let j = 0; j < hidden; j++) {
      gW2[j] += dOut * h[j];
      const dH = dOut * net.W2[j] * (1 - h[j] * h[j]);
      gW1[j][0] += dH * point.x;
      gW1[j][1] += dH * point.y;
      gb1[j] += dH;
    }
  }
  for (let j = 0; j < hidden; j++) {
    net.W2[j] -= (rate * gW2[j]) / n;
    net.W1[j][0] -= (rate * gW1[j][0]) / n;
    net.W1[j][1] -= (rate * gW1[j][1]) / n;
    net.b1[j] -= (rate * gb1[j]) / n;
  }
  net.b2 -= (rate * gb2) / n;
  return { loss: loss / n, accuracy: correct / n };
}

// ---- 画面 ----

const STYLE = `
.ai-pg { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.8rem; color: var(--md-default-fg-color); font-size: 0.8rem; }
.ai-pg__lead { margin: 0; font-size: 0.85rem; line-height: 1.7; }
.ai-pg__controls { display: flex; flex-wrap: wrap; gap: 0.6rem 1rem; align-items: flex-end; }
.ai-pg fieldset { min-width: 0; margin: 0; padding: 0.2rem 0.6rem 0.4rem; border: 1px solid var(--md-default-fg-color--lightest); border-radius: 0.5rem; }
.ai-pg legend { padding: 0 0.3rem; color: var(--md-default-fg-color--light); }
.ai-pg fieldset label { margin-right: 0.6rem; white-space: nowrap; cursor: pointer; }
.ai-pg__select { display: grid; gap: 0.2rem; color: var(--md-default-fg-color--light); }
.ai-pg select, .ai-pg button { font: inherit; color: var(--md-default-fg-color); background: var(--md-default-bg-color); border: 1px solid var(--md-default-fg-color--lighter); border-radius: 0.4rem; padding: 0.35rem 0.6rem; }
.ai-pg button { cursor: pointer; }
.ai-pg button:hover { border-color: var(--md-accent-fg-color); }
.ai-pg__buttons { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.ai-pg__play { font-weight: 700; background: var(--md-primary-fg-color) !important; color: var(--md-primary-bg-color) !important; border-color: var(--md-primary-fg-color) !important; }
.ai-pg :focus-visible { outline: 3px solid var(--md-accent-fg-color); outline-offset: 2px; }
.ai-pg__main { display: flex; flex-wrap: wrap; gap: 1rem; align-items: flex-start; }
.ai-pg .ai-pg__canvas { width: min(100%, 20rem); aspect-ratio: 1; border-radius: 0.5rem; border: 1px solid var(--md-default-fg-color--lightest); cursor: crosshair; touch-action: manipulation; }
.ai-pg__side { flex: 1 1 11rem; min-width: 0; display: grid; gap: 0.6rem; }
.ai-pg__stats { margin: 0; font-variant-numeric: tabular-nums; font-size: 0.85rem; }
.ai-pg__legend { margin: 0; color: var(--md-default-fg-color--light); }
.ai-pg .ai-pg__chart { width: 100%; max-width: 16rem; height: auto; border: 1px solid var(--md-default-fg-color--lightest); border-radius: 0.5rem; }
.ai-pg__tips { margin: 0; padding-left: 1.2rem; color: var(--md-default-fg-color--light); line-height: 1.7; }
.ai-pg__sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
`;

function element(tag, attributes = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key === "text") node.textContent = value;
    else node.setAttribute(key, value);
  }
  for (const child of children) node.append(child);
  return node;
}

function svgElement(tag, attributes = {}) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  return node;
}

function radioGroup(title, name, options, checked, onChange) {
  const fieldset = element("fieldset", {}, [element("legend", { text: title })]);
  options.forEach((option, index) => {
    const input = element("input", { type: "radio", name, value: String(index) });
    input.checked = index === checked;
    input.addEventListener("change", () => onChange(index));
    fieldset.append(element("label", {}, [input, ` ${option}`]));
  });
  return fieldset;
}

function selectBox(title, values, selected, format, onChange) {
  const select = element("select");
  for (const value of values) {
    const option = element("option", { value: String(value), text: format(value) });
    option.selected = value === selected;
    select.append(option);
  }
  select.addEventListener("change", () => onChange(Number(select.value)));
  return element("label", { class: "ai-pg__select" }, [title, select]);
}

function readColors(root) {
  const style = getComputedStyle(root);
  const read = (name, fallback) => style.getPropertyValue(name).trim() || fallback;
  return {
    background: read("--md-default-bg-color", "#ffffff"),
    foreground: read("--md-default-fg-color", "#1f2937"),
    muted: read("--md-default-fg-color--lighter", "#9ca3af"),
    labels: [read("--md-primary-fg-color", "#4051b5"), read("--md-accent-fg-color", "#ffaa00")],
  };
}

function drawPoint(ctx, x, y, label, colors, size) {
  ctx.fillStyle = colors.labels[label];
  ctx.strokeStyle = colors.foreground;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  if (LABELS[label].shape === "circle") ctx.arc(x, y, size, 0, 2 * Math.PI);
  else ctx.rect(x - size, y - size, size * 2, size * 2);
  ctx.fill();
  ctx.stroke();
}

export function mount(root) {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const state = {
    dataset: 0,
    label: 1,
    hidden: 8,
    rate: 1,
    seed: 1,
    points: makeDataset(DATASETS[0].id),
    net: null,
    steps: 0,
    history: [],
    every: 2,
    last: null,
    running: false,
    cursor: { x: 0, y: 0, shown: false },
  };

  const resetWeights = () => {
    state.seed += 1;
    state.net = createNet(state.hidden, state.seed);
    state.steps = 0;
    state.history = [];
    state.every = 2;
    state.last = null;
  };
  resetWeights();

  root.classList.add("ai-pg");
  const playLabel = reducedMotion ? `▶ ${REDUCED_STEPS} 回まとめて学習` : "▶ 学習を始める";
  const lead = element("p", {
    class: "ai-pg__lead",
    text: `「${playLabel}」を押すと、ニューラルネットワークが 2 色の点の分かれ目を学び、背景の色で予測を見せます。図をクリック（タップ）すると、点を足せます。`,
  });
  const playButton = element("button", { type: "button", class: "ai-pg__play" });
  const batchButton = element("button", { type: "button", text: `${BATCH_STEPS} 回だけ学習` });
  const resetButton = element("button", { type: "button", text: "重みをやり直す" });
  const clearButton = element("button", { type: "button", text: "点を全部消す" });
  const canvas = element("canvas", {
    class: "ai-pg__canvas",
    tabindex: "0",
    role: "application",
    "aria-label":
      "点と、モデルの予測の色分けの図。クリックで点を足せます。キーボードでは、矢印キーで印を動かし、Enter キーで点を足します",
  });
  const stats = element("p", { class: "ai-pg__stats" });
  const legend = element("p", {
    class: "ai-pg__legend",
    text: "背景の色が濃いほど、モデルが自信を持って、その色の点だと予測している所です。",
  });
  const chart = svgElement("svg", { class: "ai-pg__chart", viewBox: "0 0 240 120", role: "img" });
  const chartTitle = svgElement("title");
  chartTitle.textContent = "学習した回数と誤差のグラフ";
  const chartLine = svgElement("polyline", { fill: "none", "stroke-width": "2.5" });
  const chartAxis = svgElement("path", { d: "M30,16 V100 H232", fill: "none", "stroke-width": "1" });
  const chartLabelY = svgElement("text", { x: "4", y: "12", "font-size": "12" });
  chartLabelY.textContent = "誤差";
  const chartZero = svgElement("text", { x: "26", y: "104", "font-size": "11", "text-anchor": "end" });
  chartZero.textContent = "0";
  const chartLabelX = svgElement("text", { x: "232", y: "116", "font-size": "12", "text-anchor": "end" });
  chartLabelX.textContent = "学習した回数 →";
  const chartMax = svgElement("text", { x: "26", y: "28", "font-size": "11", "text-anchor": "end" });
  chart.append(chartTitle, chartAxis, chartLine, chartLabelY, chartLabelX, chartMax, chartZero);
  const tips = element("ul", { class: "ai-pg__tips" }, [
    element("li", { text: "隠れ層のニューロンを 1 にすると、分かれ目は 1 本の直線になります。" }),
    element("li", { text: "うずまきは、ニューロンを 2 や 4 に減らすと、分けにくくなります。" }),
    element("li", { text: "学習率を 10 にすると、誤差のグラフが暴れます（02 の回の発散）。" }),
  ]);
  const announcer = element("p", { class: "ai-pg__sr", "aria-live": "polite" });

  const controls = element("div", { class: "ai-pg__controls" }, [
    radioGroup(
      "データ",
      `ai-pg-data-${Math.random().toString(36).slice(2)}`,
      DATASETS.map((d) => d.name),
      state.dataset,
      (index) => {
        state.dataset = index;
        state.points = makeDataset(DATASETS[index].id);
        resetWeights();
        render(true);
      },
    ),
    radioGroup(
      "足す点",
      `ai-pg-label-${Math.random().toString(36).slice(2)}`,
      LABELS.map((l) => l.name),
      state.label,
      (index) => {
        state.label = index;
      },
    ),
    selectBox("隠れ層のニューロン", HIDDEN_CHOICES, state.hidden, (v) => `${v} 個`, (value) => {
      state.hidden = value;
      resetWeights();
      render(true);
    }),
    selectBox("学習率", RATE_CHOICES, state.rate, String, (value) => {
      state.rate = value;
    }),
  ]);
  const buttons = element("div", { class: "ai-pg__buttons" }, [
    playButton,
    batchButton,
    resetButton,
    clearButton,
  ]);
  const side = element("div", { class: "ai-pg__side" }, [stats, chart, legend, tips]);
  const style = element("style", { text: STYLE });
  root.append(
    style,
    lead,
    controls,
    buttons,
    element("div", { class: "ai-pg__main" }, [canvas, side]),
    announcer,
  );

  const ctx = canvas.getContext("2d");
  let size = 0;
  let colors = readColors(root);

  const train = (count) => {
    for (let i = 0; i < count; i++) {
      state.last = trainStep(state.net, state.points, state.rate);
      state.steps += 1;
      if (state.steps % state.every === 0) {
        state.history.push(state.last.loss);
        if (state.history.length > HISTORY) {
          // はじめからの形を残したまま、記録を半分に間引く
          state.history = state.history.filter((_, i) => i % 2 === 1);
          state.every *= 2;
        }
      }
    }
  };

  const describe = () => {
    if (state.points.length === 0) return "点がありません。図をクリックして、点を足しましょう。";
    if (!state.last) return "まだ学習していません。";
    if (!Number.isFinite(state.last.loss)) return `学習した回数 ${state.steps} 回・誤差が大きくなりすぎました（発散）`;
    const percent = Math.round(state.last.accuracy * 100);
    return `学習した回数 ${state.steps.toLocaleString()} 回・誤差 ${state.last.loss.toFixed(3)}・正解率 ${percent}%`;
  };

  const drawChart = () => {
    chartAxis.setAttribute("stroke", colors.muted);
    chartLine.setAttribute("stroke", colors.foreground);
    for (const label of [chartLabelX, chartLabelY, chartMax, chartZero]) {
      label.setAttribute("fill", colors.foreground);
    }
    const values = state.history.filter(Number.isFinite);
    const top = Math.max(0.1, ...values);
    chartMax.textContent = values.length ? top.toFixed(2) : "";
    const step = 202 / Math.max(1, values.length - 1);
    const points = values.map((v, i) => `${(30 + i * step).toFixed(1)},${(100 - (v / top) * 82).toFixed(1)}`);
    chartLine.setAttribute("points", points.join(" "));
  };

  const render = (announce = false) => {
    const cssSize = canvas.clientWidth;
    const ratio = window.devicePixelRatio || 1;
    if (cssSize > 0 && Math.round(cssSize * ratio) !== size) {
      size = Math.round(cssSize * ratio);
      canvas.width = size;
      canvas.height = size;
    }
    if (size > 0) {
      const edge = (index) => Math.round((index * size) / GRID);
      ctx.globalAlpha = 1;
      ctx.fillStyle = colors.background;
      ctx.fillRect(0, 0, size, size);
      for (let row = 0; row < GRID; row++) {
        for (let col = 0; col < GRID; col++) {
          const x = -1 + ((col + 0.5) * 2) / GRID;
          const y = 1 - ((row + 0.5) * 2) / GRID;
          const p = predict(state.net, x, y);
          ctx.globalAlpha = Math.min(1, Math.abs(p - 0.5) * 2) * 0.5 || 0;
          ctx.fillStyle = colors.labels[p > 0.5 ? 1 : 0];
          ctx.fillRect(edge(col), edge(row), edge(col + 1) - edge(col), edge(row + 1) - edge(row));
        }
      }
      ctx.globalAlpha = 1;
      const toPixel = (v) => ((v + 1) / 2) * size;
      const radius = Math.max(4, size / 70);
      for (const point of state.points) {
        drawPoint(ctx, toPixel(point.x), size - toPixel(point.y), point.label, colors, radius);
      }
      if (state.cursor.shown) {
        const cx = toPixel(state.cursor.x);
        const cy = size - toPixel(state.cursor.y);
        ctx.strokeStyle = colors.foreground;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(cx - radius * 2.5, cy);
        ctx.lineTo(cx + radius * 2.5, cy);
        ctx.moveTo(cx, cy - radius * 2.5);
        ctx.lineTo(cx, cy + radius * 2.5);
        ctx.stroke();
      }
    }
    stats.textContent = describe();
    drawChart();
    if (announce) announcer.textContent = describe();
  };

  const setRunning = (running) => {
    state.running = running;
    playButton.textContent = running ? "❚❚ 止める" : playLabel;
    playButton.setAttribute("aria-pressed", String(running));
  };

  const tick = () => {
    if (!state.running) return;
    if (!root.isConnected) {
      state.running = false;
      return;
    }
    train(STEPS_PER_FRAME);
    render();
    requestAnimationFrame(tick);
  };

  playButton.addEventListener("click", () => {
    if (reducedMotion) {
      train(REDUCED_STEPS);
      render(true);
      return;
    }
    setRunning(!state.running);
    if (state.running) requestAnimationFrame(tick);
    else render(true);
  });
  batchButton.addEventListener("click", () => {
    train(BATCH_STEPS);
    render(true);
  });
  resetButton.addEventListener("click", () => {
    resetWeights();
    render(true);
  });
  clearButton.addEventListener("click", () => {
    state.points = [];
    state.last = null;
    render(true);
  });

  const addPoint = (x, y) => {
    state.points.push({ x: clamp(x), y: clamp(y), label: state.label });
    render(true);
  };
  canvas.addEventListener("click", (event) => {
    const box = canvas.getBoundingClientRect();
    addPoint(((event.clientX - box.left) / box.width) * 2 - 1, 1 - ((event.clientY - box.top) / box.height) * 2);
  });
  canvas.addEventListener("focus", () => {
    state.cursor.shown = true;
    render();
  });
  canvas.addEventListener("blur", () => {
    state.cursor.shown = false;
    render();
  });
  canvas.addEventListener("keydown", (event) => {
    const moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
    if (moves[event.key]) {
      state.cursor.x = clamp(state.cursor.x + moves[event.key][0] * 0.05);
      state.cursor.y = clamp(state.cursor.y + moves[event.key][1] * 0.05);
      render();
      event.preventDefault();
    } else if (event.key === "Enter" || event.key === " ") {
      addPoint(state.cursor.x, state.cursor.y);
      event.preventDefault();
    }
  });

  const resize = new ResizeObserver(() => render());
  resize.observe(canvas);
  const theme = new MutationObserver(() => {
    if (!root.isConnected) {
      theme.disconnect();
      resize.disconnect();
      return;
    }
    colors = readColors(root);
    render();
  });
  theme.observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });

  setRunning(false);
  render();
}
