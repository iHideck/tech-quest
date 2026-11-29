// ロボットの遊び場。地図をクリックすると、ロボットが A* で道を探し、PID で道をたどる。
// 計算の関数（地図・A*・光線・道からのずれ・1 歩の動き）と、画面を作る mount を分けている。

export const COLS = 20;
export const ROWS = 12;
export const START = [1, 1];
const SPEED = 2; // マス/秒
const DT = 0.02;
const INERTIA = 1; // 回る勢い。向きはすぐには変わらない
const SPIN_DRAG = 0.5;
const MAX_TORQUE = 20;
const DRIFT = 0.8; // 右の車輪がすべって、右へ回ろうとする力
const NOISE = 0.06; // 位置のセンサーのばらつき [マス]
const RADIUS = 0.15;
const TIME_LIMIT = 40;
const RAYS = 32;
const RAY_RANGE = 6;
const LOOKAHEAD = 0.8; // 道の上で、ねらう点までの長さ [マス]

// 種から決まる乱数。同じ種なら、同じ地図と同じノイズになる
export function random(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function gauss(rand) {
  const u = Math.max(rand(), 1e-12);
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rand());
}

// まわりを壁で囲み、棚（# の長方形）を置いた地図。スタートからどこへ行けるかも確かめる
export function makeMap(seed) {
  const rand = random(seed);
  for (;;) {
    const grid = Array.from({ length: ROWS }, (_, r) =>
      Array.from({ length: COLS }, (_, c) => (r === 0 || c === 0 || r === ROWS - 1 || c === COLS - 1 ? "#" : ".")),
    );
    for (let i = 0; i < 7; i++) {
      const h = 1 + Math.floor(rand() * 3);
      const w = 1 + Math.floor(rand() * 5);
      const r = 2 + Math.floor(rand() * (ROWS - 3 - h));
      const c = 3 + Math.floor(rand() * (COLS - 4 - w));
      for (let y = r; y < r + h; y++) for (let x = c; x < c + w; x++) grid[y][x] = "#";
    }
    const rows = grid.map((row) => row.join(""));
    const reach = reachable(rows, START);
    if (reach.size > (ROWS - 2) * (COLS - 2) * 0.6) return rows;
  }
}

function reachable(grid, from) {
  const seen = new Set([key(from)]);
  const stack = [from];
  while (stack.length) {
    const [r, c] = stack.pop();
    for (const [dr, dc] of STEPS) {
      const next = [r + dr, c + dc];
      if (grid[next[0]][next[1]] !== "#" && !seen.has(key(next))) {
        seen.add(key(next));
        stack.push(next);
      }
    }
  }
  return seen;
}

const STEPS = [
  [-1, 0],
  [1, 0],
  [0, -1],
  [0, 1],
];
const key = ([r, c]) => r * COLS + c;

// A*。優先度は、ここまでの道のり g ＋ マンハッタン距離 h。道と、調べたマスを返す
export function astar(grid, start, goal) {
  const h = ([r, c]) => Math.abs(r - goal[0]) + Math.abs(c - goal[1]);
  const open = [[h(start), 0, start]];
  const cost = new Map([[key(start), 0]]);
  const from = new Map([[key(start), null]]);
  const explored = [];
  const done = new Set();
  while (open.length) {
    open.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
    const [, g, cell] = open.shift();
    if (done.has(key(cell))) continue;
    done.add(key(cell));
    explored.push(cell);
    if (cell[0] === goal[0] && cell[1] === goal[1]) break;
    for (const [dr, dc] of STEPS) {
      const next = [cell[0] + dr, cell[1] + dc];
      if (grid[next[0]][next[1]] === "#") continue;
      const ng = g + 1;
      if (ng < (cost.get(key(next)) ?? Infinity)) {
        cost.set(key(next), ng);
        from.set(key(next), cell);
        open.push([ng + h(next), ng, next]);
      }
    }
  }
  if (!from.has(key(goal))) return { path: [], explored };
  const path = [goal];
  while (from.get(key(path[0]))) path.unshift(from.get(key(path[0])));
  return { path, explored };
}

// 初めのゴール。曲がり角がいちばん多い道になるマスを選ぶ（同じなら、道が長いほう）
export function pickGoal(grid) {
  let best = null;
  for (const k of reachable(grid, START)) {
    const cell = [Math.floor(k / COLS), k % COLS];
    const { path } = astar(grid, START, cell);
    const score = [corners(path).length, path.length];
    if (path.length <= 32 && (!best || score[0] > best.score[0] || (score[0] === best.score[0] && score[1] > best.score[1]))) {
      best = { cell, score };
    }
  }
  return best.cell;
}

// 道のマスを、曲がり角だけの点の並びにする。点はマスの真ん中（マス単位の x, y）
export function corners(path) {
  const points = path.map(([r, c]) => ({ x: c + 0.5, y: r + 0.5 }));
  return points.filter((p, i) => {
    if (i === 0 || i === points.length - 1) return true;
    const a = points[i - 1];
    const b = points[i + 1];
    return (p.x - a.x) * (b.y - p.y) - (p.y - a.y) * (b.x - p.x) !== 0;
  });
}

// 道の上の、いちばん近い点と区間。区間の終わりを過ぎたら、次の区間へ移る
function project(points, segment, x, y) {
  let i = segment;
  for (;;) {
    const a = points[i];
    const b = points[i + 1];
    const length2 = (b.x - a.x) ** 2 + (b.y - a.y) ** 2;
    const t = Math.max(0, Math.min(1, ((x - a.x) * (b.x - a.x) + (y - a.y) * (b.y - a.y)) / length2));
    if (t < 1 || i >= points.length - 2) return { i, t, x: a.x + t * (b.x - a.x), y: a.y + t * (b.y - a.y) };
    i += 1;
  }
}

// ねらう点。いちばん近い点から、道にそって LOOKAHEAD だけ先
export function target(points, segment, x, y) {
  const near = project(points, segment, x, y);
  let left = LOOKAHEAD;
  let from = { x: near.x, y: near.y };
  for (let j = near.i; ; j++) {
    const to = points[j + 1];
    const d = Math.hypot(to.x - from.x, to.y - from.y);
    if (d >= left || j >= points.length - 2) {
      const f = d > 0 ? Math.min(1, left / d) : 0;
      return { x: from.x + (to.x - from.x) * f, y: from.y + (to.y - from.y) * f, segment: near.i };
    }
    left -= d;
    from = to;
  }
}

// 道からのずれ。道の右にいればプラス（グラフに使う）
export function crossTrack(points, segment, x, y) {
  const near = project(points, segment, x, y);
  const a = points[near.i];
  const b = points[near.i + 1];
  const length = Math.hypot(b.x - a.x, b.y - a.y);
  return ((b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x)) / length;
}

export function blocked(grid, x, y) {
  for (const [ox, oy] of [
    [0, 0],
    [RADIUS, 0],
    [-RADIUS, 0],
    [0, RADIUS],
    [0, -RADIUS],
  ]) {
    const c = Math.floor(x + ox);
    const r = Math.floor(y + oy);
    if (grid[r]?.[c] !== ".") return true;
  }
  return false;
}

// 光線が壁に当たるまでの距離（マス）。届かなければ RAY_RANGE
export function castRay(grid, x, y, angle) {
  const step = 0.05;
  for (let d = step; d < RAY_RANGE; d += step) {
    const px = x + Math.cos(angle) * d;
    const py = y + Math.sin(angle) * d;
    if (grid[Math.floor(py)]?.[Math.floor(px)] !== ".") return d;
  }
  return RAY_RANGE;
}

// 走りを始める。道が無ければ status が nopath になる
export function startRun(grid, goal, seed) {
  const { path, explored } = astar(grid, START, goal);
  const points = corners(path);
  const first = points[1] ?? points[0] ?? { x: START[1] + 0.5, y: START[0] + 0.5 };
  const x = START[1] + 0.5;
  const y = START[0] + 0.5;
  return {
    grid,
    goal,
    path,
    explored,
    points,
    rand: random(seed),
    robot: { x, y, theta: Math.atan2(first.y - y, first.x - x), spin: 0 },
    segment: 0,
    integral: 0,
    previous: null,
    time: 0,
    trail: [{ x, y }],
    errors: [],
    status: path.length ? "running" : "nopath",
  };
}

// 0.02 秒だけ進める。PID は、ねらう点への向きのずれ（センサーで測った位置から出す）を 0 にするように、回す力を決める
export function step(run, gains, noisy) {
  if (run.status !== "running" || run.points.length < 2) return run;
  const { robot } = run;
  const mx = robot.x + (noisy ? gauss(run.rand) * NOISE : 0);
  const my = robot.y + (noisy ? gauss(run.rand) * NOISE : 0);
  const aim = target(run.points, run.segment, mx, my);
  run.segment = aim.segment;
  const desired = Math.atan2(aim.y - my, aim.x - mx);
  const error = Math.atan2(Math.sin(desired - robot.theta), Math.cos(desired - robot.theta));
  run.integral += error * DT;
  const change = run.previous === null ? 0 : (error - run.previous) / DT;
  run.previous = error;
  const torque = gains.kp * error + gains.ki * run.integral + gains.kd * change;
  const push = Math.max(-MAX_TORQUE, Math.min(MAX_TORQUE, torque)) + DRIFT;
  robot.spin += ((push - SPIN_DRAG * robot.spin) / INERTIA) * DT;
  robot.theta += robot.spin * DT;
  robot.x += SPEED * Math.cos(robot.theta) * DT;
  robot.y += SPEED * Math.sin(robot.theta) * DT;
  run.time += DT;
  run.trail.push({ x: robot.x, y: robot.y });
  run.errors.push({ t: run.time, e: crossTrack(run.points, run.segment, robot.x, robot.y) });
  const goal = { x: run.goal[1] + 0.5, y: run.goal[0] + 0.5 };
  if (blocked(run.grid, robot.x, robot.y)) run.status = "crashed";
  else if (Math.hypot(robot.x - goal.x, robot.y - goal.y) < 0.35) run.status = "arrived";
  else if (run.time >= TIME_LIMIT) run.status = "timeout";
  return run;
}

export function finish(run, gains, noisy) {
  while (run.status === "running") step(run, gains, noisy);
  return run;
}

// ここから下は画面。上の計算の関数を使って描く
const SVG = "http://www.w3.org/2000/svg";
const UNIT = 30;
const STYLE = `
.pai { display: grid; gap: 0.8rem; color: var(--md-default-fg-color); font-size: 0.75rem; }
.pai-lead { margin: 0; font-size: 0.8rem; }
.pai-map { width: 100%; height: auto; display: block; border-radius: 0.4rem; background: var(--md-default-bg-color); touch-action: manipulation; cursor: crosshair; }
.pai-map:focus-visible { outline: 3px solid var(--md-accent-fg-color); outline-offset: 2px; }
.pai-wall { fill: var(--md-default-fg-color--light); }
.pai-explored { fill: var(--md-accent-fg-color); opacity: 0.12; }
.pai-grid { stroke: var(--md-default-fg-color--lightest); stroke-width: 0.5; }
.pai-path { fill: none; stroke: var(--md-accent-fg-color); stroke-width: 3; stroke-dasharray: 6 5; stroke-linejoin: round; }
.pai-trail { fill: none; stroke: var(--md-default-fg-color); stroke-width: 2; stroke-linejoin: round; opacity: 0.75; }
.pai-ray { stroke: var(--md-accent-fg-color); stroke-width: 1; opacity: 0.45; }
.pai-hit { fill: var(--md-accent-fg-color); }
.pai-robot { fill: var(--md-default-bg-color); stroke: var(--md-default-fg-color); stroke-width: 3; }
.pai-nose { stroke: var(--md-default-fg-color); stroke-width: 3; stroke-linecap: round; }
.pai-start, .pai-goal { font-weight: 700; font-size: 16px; text-anchor: middle; dominant-baseline: central; fill: var(--md-default-fg-color); }
.pai-goal-cell { fill: none; stroke: var(--md-accent-fg-color); stroke-width: 3; }
.pai-cursor { fill: none; stroke: var(--md-default-fg-color); stroke-width: 2; stroke-dasharray: 4 3; }
.pai-status { margin: 0; min-height: 2.6em; font-size: 0.8rem; }
.pai-chart { width: 100%; height: auto; display: block; }
.pai-axis { stroke: var(--md-default-fg-color--lighter); stroke-width: 1; }
.pai-error { fill: none; stroke: var(--md-default-fg-color); stroke-width: 1.5; }
.pai-caption { margin: 0; color: var(--md-default-fg-color--light); font-size: 0.7rem; }
.pai-controls { display: grid; gap: 0.6rem 1rem; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); align-items: end; }
.pai-slider { display: grid; gap: 0.2rem; }
.pai-slider span { display: flex; justify-content: space-between; gap: 0.5rem; }
.pai-slider output { font-variant-numeric: tabular-nums; font-weight: 700; }
.pai-slider input { width: 100%; accent-color: var(--md-accent-fg-color); }
.pai-buttons { display: flex; flex-wrap: wrap; gap: 0.5rem; grid-column: 1 / -1; }
.pai-buttons button { font: inherit; padding: 0.4rem 0.8rem; border-radius: 0.4rem; border: 1px solid var(--md-default-fg-color--lighter); background: var(--md-default-bg-color); color: var(--md-default-fg-color); cursor: pointer; }
.pai-buttons button[aria-pressed="true"] { border-color: var(--md-accent-fg-color); box-shadow: inset 0 0 0 1px var(--md-accent-fg-color); }
.pai-buttons button:focus-visible { outline: 3px solid var(--md-accent-fg-color); outline-offset: 2px; }
`;

function svgElement(name, attributes = {}) {
  const element = document.createElementNS(SVG, name);
  for (const [k, v] of Object.entries(attributes)) element.setAttribute(k, v);
  return element;
}

function htmlElement(name, attributes = {}, text = "") {
  const element = document.createElement(name);
  for (const [k, v] of Object.entries(attributes)) element.setAttribute(k, v);
  if (text) element.textContent = text;
  return element;
}

const MESSAGES = {
  running: (run) => `走っています（${run.time.toFixed(1)} 秒）`,
  arrived: (run) => `🎉 ゴールに着きました（${run.time.toFixed(1)} 秒）。ゲインを変えて、走り方のちがいを比べましょう`,
  crashed: (run) => `💥 ${run.time.toFixed(1)} 秒で壁にぶつかりました。くねくね揺れていたら D を上げ、がたがた揺れていたら D を下げてみましょう`,
  timeout: () => `⌛ ${TIME_LIMIT} 秒たっても着きませんでした。P が弱すぎて、道に戻れていないかもしれません`,
  nopath: () => "そのマスへは、壁にふさがれて行けません。ほかのマスを選びましょう",
};

export function mount(element) {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const state = { seed: 7, gains: { kp: 8, ki: 2, kd: 4 }, noisy: false, rays: true };
  state.grid = makeMap(state.seed);
  state.goal = pickGoal(state.grid);
  state.cursor = [...state.goal];

  const root = htmlElement("div", { class: "pai" });
  root.append(htmlElement("style", {}, STYLE));
  root.append(
    htmlElement(
      "p",
      { class: "pai-lead" },
      "地図のマスをクリック（タップ）すると、ロボット（○）がそこまでの道を A* で探し（点線）、PID でたどります。下のつまみを動かすと、走り方が変わります。",
    ),
  );
  const map = svgElement("svg", {
    class: "pai-map",
    viewBox: `0 0 ${COLS * UNIT} ${ROWS * UNIT}`,
    role: "img",
    tabindex: "0",
    "aria-label": "倉庫の地図。矢印キーでマスを選び、Enter でゴールにする",
  });
  const layers = {};
  for (const name of ["explored", "walls", "grid", "path", "rays", "trail", "marks", "robot"]) {
    layers[name] = svgElement("g");
    map.append(layers[name]);
  }
  root.append(map);
  const status = htmlElement("p", { class: "pai-status", role: "status", "aria-live": "polite" });
  root.append(status);
  const caption = htmlElement("p", { class: "pai-caption" });
  const chart = svgElement("svg", { class: "pai-chart", viewBox: "0 0 600 90", role: "img", "aria-label": "道からのずれの変わり方" });
  root.append(caption, chart);

  const controls = htmlElement("div", { class: "pai-controls" });
  const sliders = [
    ["kp", "P（今のずれ）", 0, 20, 0.5],
    ["ki", "I（ずれの積み重ね）", 0, 6, 0.1],
    ["kd", "D（ずれの変わる速さ）", 0, 10, 0.1],
  ];
  for (const [name, label, min, max, stepSize] of sliders) {
    const wrap = htmlElement("label", { class: "pai-slider" });
    const head = htmlElement("span");
    const output = htmlElement("output", {}, state.gains[name].toFixed(2));
    head.append(htmlElement("span", {}, label), output);
    const input = htmlElement("input", { type: "range", min, max, step: stepSize, value: state.gains[name] });
    input.addEventListener("input", () => {
      state.gains[name] = Number(input.value);
      output.textContent = state.gains[name].toFixed(2);
      if (state.run.status !== "running" || reduce) restart();
    });
    wrap.append(head, input);
    controls.append(wrap);
  }
  const buttons = htmlElement("div", { class: "pai-buttons" });
  const noiseButton = htmlElement("button", { type: "button", "aria-pressed": "false" });
  const rayButton = htmlElement("button", { type: "button", "aria-pressed": "true" });
  const againButton = htmlElement("button", { type: "button" }, "もう一度走る");
  const mapButton = htmlElement("button", { type: "button" }, "地図を変える");
  const label = () => {
    noiseButton.textContent = `センサーのノイズ: ${state.noisy ? "あり" : "なし"}`;
    noiseButton.setAttribute("aria-pressed", String(state.noisy));
    rayButton.textContent = `LiDAR の光線: ${state.rays ? "見せる" : "隠す"}`;
    rayButton.setAttribute("aria-pressed", String(state.rays));
  };
  noiseButton.addEventListener("click", () => {
    state.noisy = !state.noisy;
    label();
    restart();
  });
  rayButton.addEventListener("click", () => {
    state.rays = !state.rays;
    label();
    draw();
  });
  againButton.addEventListener("click", restart);
  mapButton.addEventListener("click", () => {
    state.seed += 1;
    state.grid = makeMap(state.seed);
    state.goal = pickGoal(state.grid);
    state.cursor = [...state.goal];
    restart();
  });
  label();
  buttons.append(noiseButton, rayButton, againButton, mapButton);
  controls.append(buttons);
  root.append(controls);
  element.append(root);

  function chooseGoal(cell) {
    if (state.grid[cell[0]][cell[1]] === "#") return;
    state.goal = cell;
    state.cursor = [...cell];
    restart();
  }
  map.addEventListener("click", (event) => {
    const point = map.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    const local = point.matrixTransform(map.getScreenCTM().inverse());
    chooseGoal([Math.floor(local.y / UNIT), Math.floor(local.x / UNIT)]);
  });
  map.addEventListener("keydown", (event) => {
    const moves = { ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1] };
    if (moves[event.key]) {
      event.preventDefault();
      const [dr, dc] = moves[event.key];
      state.cursor = [
        Math.min(ROWS - 2, Math.max(1, state.cursor[0] + dr)),
        Math.min(COLS - 2, Math.max(1, state.cursor[1] + dc)),
      ];
      draw();
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      chooseGoal([...state.cursor]);
    }
  });

  let frame = null;
  function restart() {
    state.run = startRun(state.grid, state.goal, state.seed * 1000 + 1);
    if (reduce) finish(state.run, state.gains, state.noisy);
    draw();
    if (!reduce && state.run.status === "running" && frame === null) frame = requestAnimationFrame(tick);
  }
  // 画面のこま（およそ 1/60 秒）ごとに、たまった時間の分だけ 0.02 秒ずつ進める
  let last = null;
  let owed = 0;
  function tick(now) {
    frame = null;
    if (!root.isConnected) return;
    owed += last === null ? DT : Math.min((now - last) / 1000, 0.1);
    last = now;
    while (owed >= DT && state.run.status === "running") {
      step(state.run, state.gains, state.noisy);
      owed -= DT;
    }
    draw();
    if (state.run.status === "running") frame = requestAnimationFrame(tick);
    else {
      last = null;
      owed = 0;
    }
  }

  function draw() {
    const { run } = state;
    for (const layer of Object.values(layers)) layer.replaceChildren();
    for (const [r, c] of run.explored) {
      layers.explored.append(svgElement("rect", { class: "pai-explored", x: c * UNIT, y: r * UNIT, width: UNIT, height: UNIT }));
    }
    state.grid.forEach((row, r) =>
      [...row].forEach((ch, c) => {
        if (ch === "#") layers.walls.append(svgElement("rect", { class: "pai-wall", x: c * UNIT, y: r * UNIT, width: UNIT, height: UNIT }));
      }),
    );
    for (let c = 1; c < COLS; c++) layers.grid.append(svgElement("line", { class: "pai-grid", x1: c * UNIT, y1: 0, x2: c * UNIT, y2: ROWS * UNIT }));
    for (let r = 1; r < ROWS; r++) layers.grid.append(svgElement("line", { class: "pai-grid", x1: 0, y1: r * UNIT, x2: COLS * UNIT, y2: r * UNIT }));
    if (run.points.length > 1) {
      const points = run.points.map((p) => `${p.x * UNIT},${p.y * UNIT}`).join(" ");
      layers.path.append(svgElement("polyline", { class: "pai-path", points }));
    }
    const { robot } = run;
    if (state.rays) {
      for (let i = 0; i < RAYS; i++) {
        const angle = robot.theta + (i / RAYS) * 2 * Math.PI;
        let d = castRay(state.grid, robot.x, robot.y, angle);
        if (state.noisy && d < RAY_RANGE) d = Math.max(0.05, d + gauss(Math.random) * NOISE);
        const x2 = (robot.x + Math.cos(angle) * d) * UNIT;
        const y2 = (robot.y + Math.sin(angle) * d) * UNIT;
        layers.rays.append(svgElement("line", { class: "pai-ray", x1: robot.x * UNIT, y1: robot.y * UNIT, x2, y2 }));
        if (d < RAY_RANGE) layers.rays.append(svgElement("circle", { class: "pai-hit", cx: x2, cy: y2, r: 2 }));
      }
    }
    const trail = run.trail.filter((_, i) => i % 3 === 0 || i === run.trail.length - 1);
    layers.trail.append(svgElement("polyline", { class: "pai-trail", points: trail.map((p) => `${p.x * UNIT},${p.y * UNIT}`).join(" ") }));
    const [sr, sc] = START;
    const [gr, gc] = state.goal;
    const startMark = svgElement("text", { class: "pai-start", x: (sc + 0.5) * UNIT, y: (sr + 0.5) * UNIT });
    startMark.textContent = "S";
    layers.marks.append(startMark);
    layers.marks.append(svgElement("rect", { class: "pai-goal-cell", x: gc * UNIT + 2, y: gr * UNIT + 2, width: UNIT - 4, height: UNIT - 4, rx: 4 }));
    const goalMark = svgElement("text", { class: "pai-goal", x: (gc + 0.5) * UNIT, y: (gr + 0.5) * UNIT });
    goalMark.textContent = "G";
    layers.marks.append(goalMark);
    if (document.activeElement === map) {
      const [cr, cc] = state.cursor;
      layers.marks.append(svgElement("rect", { class: "pai-cursor", x: cc * UNIT + 4, y: cr * UNIT + 4, width: UNIT - 8, height: UNIT - 8, rx: 3 }));
    }
    layers.robot.append(svgElement("circle", { class: "pai-robot", cx: robot.x * UNIT, cy: robot.y * UNIT, r: RADIUS * UNIT * 1.4 }));
    layers.robot.append(
      svgElement("line", {
        class: "pai-nose",
        x1: robot.x * UNIT,
        y1: robot.y * UNIT,
        x2: (robot.x + Math.cos(robot.theta) * 0.45) * UNIT,
        y2: (robot.y + Math.sin(robot.theta) * 0.45) * UNIT,
      }),
    );
    const found = run.path.length ? `A* が調べたマス ${run.explored.length}・道のり ${run.path.length - 1} マス。` : "";
    status.textContent = found + MESSAGES[run.status](run);
    drawChart(run);
  }

  function drawChart(run) {
    chart.replaceChildren();
    const mid = 45;
    const scale = 40;
    const span = Math.max(10, run.time);
    chart.append(svgElement("line", { class: "pai-axis", x1: 0, y1: mid, x2: 600, y2: mid }));
    chart.append(svgElement("line", { class: "pai-axis", x1: 0, y1: mid - scale, x2: 0, y2: mid + scale }));
    const points = run.errors
      .filter((_, i) => i % 2 === 0)
      .map(({ t, e }) => `${(t / span) * 600},${mid - Math.max(-1.1, Math.min(1.1, e)) * scale}`)
      .join(" ");
    if (points) chart.append(svgElement("polyline", { class: "pai-error", points }));
    caption.textContent = `道からのずれ（横の線が 0。上が道の右・下が道の左。横は 0〜${span.toFixed(0)} 秒）`;
  }

  map.addEventListener("focus", draw);
  map.addEventListener("blur", draw);
  restart();
}
