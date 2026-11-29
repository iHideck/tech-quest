// パケットの旅: PC が Web サーバーからページを取ってくるまでを、1 区間ずつ進めて見せる
const SVG_NS = "http://www.w3.org/2000/svg";
const BROADCAST = "ff:ff:ff:ff:ff:ff";

export const HOSTS = {
  pc: { name: "PC", ip: "192.168.1.10", mac: "02:00:00:00:01:0a" },
  router: {
    name: "ルーター",
    lan: { ip: "192.168.1.1", mac: "02:00:00:00:01:01" },
    srv: { ip: "192.168.2.1", mac: "02:00:00:00:02:01" },
  },
  dns: { name: "DNS サーバー", ip: "192.168.2.53", mac: "02:00:00:00:02:35" },
  web: { name: "Web サーバー", ip: "192.168.2.80", mac: "02:00:00:00:02:50" },
};

// ルーターの、どちら側の線につながっているか
const SIDE = { pc: "lan", dns: "srv", web: "srv" };

export const PHASES = [
  { id: "arp", label: "ARP" },
  { id: "dns", label: "DNS" },
  { id: "tcp", label: "TCP の握手" },
  { id: "http", label: "HTTP" },
];

function macOf(host, toward) {
  return host === "router" ? HOSTS.router[SIDE[toward]].mac : HOSTS[host].mac;
}

// ルーターを通るパケットは、送り主 → ルーター と ルーター → 宛先 の 2 区間に分かれる。
// ルーターは IP の宛先を変えず、TTL を 1 減らし、イーサネットのヘッダーだけを付けかえる
function routed({ id, phase, from, to, l4, app, titles, captions, memo }) {
  const ip = { src: HOSTS[from].ip, dst: HOSTS[to].ip };
  const hops = [
    { from, to: "router", eth: { src: macOf(from), dst: macOf("router", from) }, ttl: 64 },
    { from: "router", to, eth: { src: macOf("router", to), dst: macOf(to) }, ttl: 63 },
  ];
  return hops.map((hop, i) => ({
    id: `${id}-${i + 1}`,
    packet: id,
    phase,
    kind: i === 0 ? "send" : "forward",
    from: hop.from,
    to: hop.to,
    title: titles[i],
    caption: captions[i],
    memo: memo && memo.hop === i + 1 ? memo.text : undefined,
    frame: { eth: { ...hop.eth, type: "IPv4" }, ip: { ...ip, ttl: hop.ttl }, l4, app },
  }));
}

export function buildJourney() {
  const { pc, router, dns, web } = HOSTS;
  return [
    {
      id: "start",
      phase: "start",
      kind: "start",
      title: "旅のはじまり",
      caption: `PC のブラウザで http://shop.lab/ を開きます。でも PC は、shop.lab の IP アドレスをまだ知りません。まず DNS サーバー（${dns.ip}）に聞きに行きます。`,
    },
    {
      id: "arp-req",
      packet: "arp-req",
      phase: "arp",
      kind: "send",
      from: "pc",
      to: "router",
      label: "ARP",
      title: "ARP: ゲートウェイはだれ？",
      caption: `DNS サーバーは別のサブネットにいるので、パケットはゲートウェイのルーター（${router.lan.ip}）に渡します。ルーターの MAC アドレスを知らないので、LAN の全員あて（${BROADCAST}）に聞きます。`,
      frame: {
        eth: { src: pc.mac, dst: BROADCAST, type: "ARP" },
        arp: { text: `${router.lan.ip} はだれ？ ${pc.ip} に教えて` },
      },
    },
    {
      id: "arp-rep",
      packet: "arp-rep",
      phase: "arp",
      kind: "send",
      from: "router",
      to: "pc",
      label: "ARP",
      title: "ARP: わたしです",
      caption: `ルーターが「${router.lan.ip} はわたし」と、自分の MAC アドレスを答えます。PC はこれを ARP テーブルに覚えておきます。`,
      memo: `ARP: ${router.lan.ip} の MAC は ${router.lan.mac}`,
      frame: {
        eth: { src: router.lan.mac, dst: pc.mac, type: "ARP" },
        arp: { text: `${router.lan.ip} は ${router.lan.mac}` },
      },
    },
    ...routed({
      id: "dns-q",
      phase: "dns",
      from: "pc",
      to: "dns",
      l4: { proto: "UDP", src: 50000, dst: 53 },
      app: { proto: "DNS", text: "shop.lab の A レコードは？" },
      titles: ["DNS: shop.lab はどこ？", "ルーターが中継する"],
      captions: [
        "PC は DNS の問いを封筒に包みます。UDP ヘッダー（宛先ポート 53）、IP ヘッダー（宛先は DNS サーバー）、イーサネットのヘッダー（宛先はルーターの MAC）の順に重ねて送ります。",
        "ルーターは IP の宛先を見て、サーバー側の線へ送り出します。TTL を 1 減らし（64 → 63）、イーサネットのヘッダーを付けかえます。IP の宛先と送り主は変わりません。",
      ],
    }),
    ...routed({
      id: "dns-a",
      phase: "dns",
      from: "dns",
      to: "pc",
      l4: { proto: "UDP", src: 53, dst: 50000 },
      app: { proto: "DNS", text: `shop.lab は ${web.ip}` },
      titles: ["DNS: 答えが返る", "答えが PC に届く"],
      captions: [
        `DNS サーバーが「shop.lab は ${web.ip}」と答えます。宛先と送り主を入れかえて、ルーターへ送ります。`,
        "ルーターが TTL を減らし、MAC アドレスを付けかえて PC へ届けます。PC は封筒を外から順に開けて、答えを受け取ります。",
      ],
      memo: { hop: 2, text: `DNS: shop.lab は ${web.ip}` },
    }),
    ...routed({
      id: "syn",
      phase: "tcp",
      from: "pc",
      to: "web",
      l4: { proto: "TCP", src: 50001, dst: 80, flags: "SYN", seq: 100 },
      titles: ["TCP の握手 1: SYN", "SYN を中継する"],
      captions: [
        "Web サーバーの 80 番ポートにつなぎます。TCP は、データを送る前に 3 回のやりとりで通話を始めます。1 回目は SYN（つなぎたい）です。ルーターの MAC は ARP テーブルにあるので、もう ARP は要りません。",
        "ルーターが中継します。ここでも TTL が 1 減り、MAC アドレスが付けかわります。",
      ],
    }),
    ...routed({
      id: "synack",
      phase: "tcp",
      from: "web",
      to: "pc",
      l4: { proto: "TCP", src: 80, dst: 50001, flags: "SYN + ACK", seq: 300, ack: 101 },
      titles: ["TCP の握手 2: SYN + ACK", "SYN + ACK が PC に届く"],
      captions: [
        "Web サーバーが「いいよ（ACK）。こちらもつなぎたい（SYN）」と返します。ack 101 は「次は 101 番から欲しい」という意味です。",
        "ルーターが中継して、PC に届きます。",
      ],
    }),
    ...routed({
      id: "ack",
      phase: "tcp",
      from: "pc",
      to: "web",
      l4: { proto: "TCP", src: 50001, dst: 80, flags: "ACK", seq: 101, ack: 301 },
      titles: ["TCP の握手 3: ACK", "つながった"],
      captions: [
        "PC が「了解（ACK）」と返します。",
        "これで TCP の通話がつながりました。ここまでで、ページの中身はまだ 1 バイトも届いていません。",
      ],
      memo: { hop: 1, text: `TCP: ${web.ip} の 80 番とつながった` },
    }),
    ...routed({
      id: "get",
      phase: "http",
      from: "pc",
      to: "web",
      l4: { proto: "TCP", src: 50001, dst: 80, flags: "PSH + ACK", seq: 101, ack: 301 },
      app: { proto: "HTTP", text: "GET / HTTP/1.1\nHost: shop.lab" },
      titles: ["HTTP: ページをください", "要求が Web サーバーに届く"],
      captions: [
        "PC が HTTP の要求（GET / HTTP/1.1）を、つながった TCP で送ります。改行まで数えると 34 バイトの文字です。",
        "Web サーバーは封筒を外から順に開けて、要求を読みます。",
      ],
    }),
    ...routed({
      id: "ok",
      phase: "http",
      from: "web",
      to: "pc",
      l4: { proto: "TCP", src: 80, dst: 50001, flags: "PSH + ACK", seq: 301, ack: 135 },
      app: { proto: "HTTP", text: "HTTP/1.1 200 OK\nContent-Type: text/html\n\n<h1>ラボ商店</h1>" },
      titles: ["HTTP: ページをどうぞ", "ページが届いた"],
      captions: [
        "Web サーバーが 200 OK と、ページの中身（HTML）を返します。ack 135 は「101 番から 34 バイト受け取ったので、次は 135 番から」という印です。",
        "PC は封筒を外し、HTML を受け取って画面に描きます。",
      ],
      memo: { hop: 2, text: "HTTP: ページが届いた" },
    }),
    {
      id: "end",
      phase: "end",
      kind: "end",
      title: "旅のおわり",
      caption:
        "1 つのページを開くだけで、ARP・DNS・TCP の握手・HTTP と、これだけのパケットが行き来しました。ルーターを通るたびに TTL は 1 減り、MAC アドレスは付けかわりましたが、IP の宛先は最後まで同じでした。このあと、TCP を閉じる FIN のやりとりも続きます。",
    },
  ];
}

export function layersOf(frame) {
  if (!frame) return [];
  const layers = [
    {
      key: "eth",
      name: "イーサネット",
      fields: [
        ["送り主 MAC", frame.eth.src],
        ["宛先 MAC", frame.eth.dst],
        ["中身", frame.eth.type],
      ],
    },
  ];
  if (frame.arp) {
    layers.push({ key: "arp", name: "ARP", data: true, fields: [["", frame.arp.text]] });
  }
  if (frame.ip) {
    layers.push({
      key: "ip",
      name: "IP",
      fields: [
        ["送り主", frame.ip.src],
        ["宛先", frame.ip.dst],
        ["TTL", String(frame.ip.ttl)],
      ],
    });
  }
  if (frame.l4) {
    const fields = [
      ["送り主ポート", String(frame.l4.src)],
      ["宛先ポート", String(frame.l4.dst)],
    ];
    if (frame.l4.flags) fields.push(["印", frame.l4.flags]);
    if (frame.l4.seq !== undefined) fields.push(["seq", String(frame.l4.seq)]);
    if (frame.l4.ack !== undefined) fields.push(["ack", String(frame.l4.ack)]);
    layers.push({ key: "l4", name: frame.l4.proto, fields });
  }
  if (frame.app) {
    layers.push({ key: "app", name: frame.app.proto, data: true, fields: [["", frame.app.text]] });
  }
  return layers;
}

export function changedFields(prev, step) {
  const changed = new Set();
  if (!prev || !prev.packet || prev.packet !== step.packet) return changed;
  const before = new Map(layersOf(prev.frame).map((layer) => [layer.key, layer]));
  for (const layer of layersOf(step.frame)) {
    const old = before.get(layer.key);
    layer.fields.forEach(([label, value], i) => {
      if (old && old.fields[i] && old.fields[i][1] !== value) changed.add(`${layer.key}.${label}`);
    });
  }
  return changed;
}

export function memosUpTo(steps, index) {
  return steps.slice(0, index + 1).flatMap((step) => (step.memo ? [step.memo] : []));
}

export const LAYOUTS = {
  wide: {
    width: 480,
    height: 200,
    node: { w: 96, h: 62 },
    pos: { pc: [54, 100], router: [244, 100], dns: [426, 44], web: [426, 156] },
    bus: 342,
    across: "x",
  },
  tall: {
    width: 270,
    height: 300,
    node: { w: 112, h: 58 },
    pos: { pc: [135, 38], router: [135, 140], dns: [70, 262], web: [200, 262] },
    bus: 206,
    across: "y",
  },
};

function busPoint(layout, near) {
  const [x, y] = layout.pos[near];
  return layout.across === "x" ? [layout.bus, y] : [x, layout.bus];
}

// パケットが通る点の並び。サーバー側は、1 本の線（bus）に 2 台がつながっている
export function routePoints(layout, from, to) {
  const servers = ["dns", "web"];
  if (from === "router" && servers.includes(to)) {
    return [layout.pos.router, busPoint(layout, "router"), busPoint(layout, to), layout.pos[to]];
  }
  if (to === "router" && servers.includes(from)) {
    return [layout.pos[from], busPoint(layout, from), busPoint(layout, "router"), layout.pos.router];
  }
  return [layout.pos[from], layout.pos[to]];
}

// 道の両端を、ノードの箱のふちまで詰める（パケットの札が、ノードの名前に重ならないように）
export function clipToNodes(layout, points) {
  const shrink = (from, toward) => {
    const horizontal = from[1] === toward[1];
    const d = horizontal ? layout.node.w / 2 + 16 : layout.node.h / 2 + 12;
    const sign = horizontal ? Math.sign(toward[0] - from[0]) : Math.sign(toward[1] - from[1]);
    return horizontal ? [from[0] + sign * d, from[1]] : [from[0], from[1] + sign * d];
  };
  const out = points.map((point) => [...point]);
  out[0] = shrink(points[0], points[1]);
  out[out.length - 1] = shrink(points[points.length - 1], points[points.length - 2]);
  return out;
}

export function pointAt(points, t) {
  const lengths = points.slice(1).map((p, i) => Math.hypot(p[0] - points[i][0], p[1] - points[i][1]));
  const total = lengths.reduce((a, b) => a + b, 0);
  let rest = Math.min(Math.max(t, 0), 1) * total;
  for (let i = 0; i < lengths.length; i++) {
    if (rest <= lengths[i] || i === lengths.length - 1) {
      const k = lengths[i] === 0 ? 1 : Math.min(rest / lengths[i], 1);
      const [a, b] = [points[i], points[i + 1]];
      return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
    }
    rest -= lengths[i];
  }
  return points[points.length - 1];
}

function packetLabel(step) {
  if (step.label) return step.label;
  if (step.frame.app?.proto === "DNS") return "DNS";
  if (step.frame.app) {
    const first = step.frame.app.text.split("\n")[0];
    return first.startsWith("HTTP/") ? first.split(" ").slice(1).join(" ") : first.split(" ")[0];
  }
  return step.frame.l4.flags.replace(" + ", "+");
}

function packetTone(step) {
  if (step.frame.arp) return "arp";
  if (step.frame.app) return step.frame.app.proto === "DNS" ? "dns" : "http";
  return "tcp";
}

const STYLE = `
.netpg { display: grid; gap: .8rem; }
.netpg-lead { margin: 0 !important; font-weight: 700; }
.netpg-controls { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
.netpg-btn { font: inherit; font-size: .8em; line-height: 1.2; padding: .55em 1em; min-height: 2.6em; border-radius: .5em;
  border: 1px solid var(--md-default-fg-color--lighter); background: var(--md-default-bg-color);
  color: var(--md-default-fg-color); cursor: pointer; }
.netpg-btn:hover:not(:disabled) { border-color: var(--md-accent-fg-color); }
.netpg-btn:focus-visible, .netpg-chip:focus-visible { outline: 2px solid var(--md-accent-fg-color); outline-offset: 2px; }
.netpg-btn--main { background: var(--md-primary-fg-color); border-color: var(--md-primary-fg-color); color: var(--md-primary-bg-color); font-weight: 700; }
.netpg-btn:disabled { opacity: .4; cursor: default; }
.netpg-count { margin-left: auto; font-size: .8em; color: var(--md-default-fg-color--light); }
.netpg-phases { display: flex; flex-wrap: wrap; gap: .4rem; }
.netpg-chip { font: inherit; font-size: .75em; padding: .3em .8em; border-radius: 1em; cursor: pointer;
  border: 1px solid var(--md-default-fg-color--lightest); background: transparent; color: var(--md-default-fg-color--light); }
.netpg-chip[aria-current="step"] { border-color: var(--md-accent-fg-color); color: var(--md-default-fg-color); font-weight: 700; }
.netpg-stage { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: .8rem; align-items: start; }
.netpg-stage.is-narrow { grid-template-columns: minmax(0, 1fr); }
.netpg-map { display: block; width: 100%; height: auto; max-height: 24rem; }
.netpg-link { fill: none; stroke: var(--md-default-fg-color--lighter); stroke-width: 3; stroke-linecap: round; }
.netpg-node rect { fill: var(--md-default-bg-color); stroke: var(--md-default-fg-color--light); stroke-width: 1.5; }
.netpg-node.is-active rect { stroke: var(--md-accent-fg-color); stroke-width: 3.5; }
.netpg-node text { fill: var(--md-default-fg-color); text-anchor: middle; font-size: 13px; font-weight: 700; }
.netpg-node text.netpg-ip { font-family: var(--md-code-font-family, monospace); font-size: 11px; font-weight: 400; fill: var(--md-default-fg-color--light); }
.netpg-pkt rect { stroke: var(--md-default-bg-color); stroke-width: 2; }
.netpg-pkt text { font-size: 11px; font-weight: 700; fill: var(--md-default-fg-color); paint-order: stroke; stroke: var(--md-default-bg-color); stroke-width: 3px; }
.netpg-memo { border: 1px dashed var(--md-default-fg-color--lighter); border-radius: .5em; padding: .5em .8em; font-size: .8em; }
.netpg-memo strong { display: block; margin-bottom: .3em; }
.netpg-memo ul { margin: 0 !important; padding-left: 1.1em; }
.netpg-memo li { margin: .2em 0 !important; overflow-wrap: anywhere; }
.netpg-memo .netpg-empty { color: var(--md-default-fg-color--light); }
.netpg-step { border-left: .25em solid var(--md-accent-fg-color); padding: .2em 0 .2em .8em; }
.netpg-step-head { display: flex; flex-wrap: wrap; gap: .3em .8em; align-items: baseline; }
.netpg-title { font-size: 1.05em; }
.netpg-hop { font-size: .8em; color: var(--md-default-fg-color--light); }
.netpg-caption { margin: .3em 0 0 !important; }
.netpg-packet { display: grid; gap: .4rem; }
.netpg-packet-head { font-size: .8em; color: var(--md-default-fg-color--light); }
.netpg-layer { --np-c: #7c3aed; display: grid; grid-template-columns: 7.5em minmax(0, 1fr); gap: .2em .8em; align-items: baseline;
  padding: .45em .7em; border-left: .3em solid var(--np-c); border-radius: .3em;
  background: color-mix(in srgb, var(--np-c) 12%, transparent); transition: opacity .3s, transform .3s; }
.netpg-layer[data-tone="arp"] { --np-c: #0d9488; }
.netpg-layer[data-tone="ip"] { --np-c: #ea580c; }
.netpg-layer[data-tone="l4"] { --np-c: #16a34a; }
.netpg-layer[data-tone="app"] { --np-c: #2563eb; }
.netpg-layer.is-hidden { opacity: 0; transform: translateY(.5em); }
.netpg-layer.is-opened { border-left-style: dashed; background: transparent; }
.netpg-layer-name { font-weight: 700; font-size: .85em; }
.netpg-layer.is-opened .netpg-layer-name::after { content: "開けた"; display: block; font-size: .85em; font-weight: 400; color: var(--md-default-fg-color--light); }
.netpg-fields { display: flex; flex-wrap: wrap; gap: .2em 1em; font-size: .85em; min-width: 0; }
.netpg-field { overflow-wrap: anywhere; border-radius: .25em; }
.netpg-field small { color: var(--md-default-fg-color--light); margin-right: .35em; font-size: 1em; }
.netpg-field code { font-size: .95em; }
.netpg-layer[data-tone="arp"] .netpg-field, .netpg-layer[data-tone="app"] .netpg-field { flex-basis: 100%; }
.netpg-layer[data-tone="arp"] code, .netpg-layer[data-tone="app"] code { display: block; white-space: pre-wrap; padding: .3em .5em; }
.netpg-field.is-changed { background: color-mix(in srgb, var(--md-accent-fg-color) 40%, transparent); padding: 0 .3em; }
@media (max-width: 30em) {
  .netpg-layer { grid-template-columns: minmax(0, 1fr); }
}
`;

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag, attrs = {}, text) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, String(value));
  if (text !== undefined) node.textContent = text;
  return node;
}

function hopText(step) {
  if (!step.frame) return "";
  const name = (id) => HOSTS[id].name;
  const to = step.frame.eth.dst === BROADCAST ? "LAN の全員" : name(step.to);
  return `${name(step.from)} → ${to}`;
}

export function mount(element) {
  if (!document.getElementById("netpg-style")) {
    document.head.append(el("style", { id: "netpg-style" }, STYLE));
  }
  const steps = buildJourney();
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const state = { index: 0, playing: false };
  let timers = [];
  let frameRequest = 0;

  const root = el("div", { class: "netpg", tabindex: "-1" });
  const lead = el(
    "p",
    { class: "netpg-lead" },
    "「すすむ ▶」を押すと、PC が shop.lab のページを取りに行く旅が 1 歩ずつ進みます。",
  );

  const phases = el("div", { class: "netpg-phases", role: "group", "aria-label": "旅の段階へ飛ぶ" });
  const chips = PHASES.map((phase, i) => {
    const chip = el("button", { type: "button", class: "netpg-chip" }, `${i + 1}. ${phase.label}`);
    chip.addEventListener("click", () => go(steps.findIndex((step) => step.phase === phase.id)));
    phases.append(chip);
    return chip;
  });

  const stage = el("div", { class: "netpg-stage" });
  const map = svg("svg", { class: "netpg-map", role: "img" });
  const memo = el("div", { class: "netpg-memo" });
  stage.append(map, memo);

  const controls = el("div", { class: "netpg-controls" });
  const restart = el("button", { type: "button", class: "netpg-btn" }, "はじめから");
  const back = el("button", { type: "button", class: "netpg-btn" }, "◀ もどる");
  const next = el("button", { type: "button", class: "netpg-btn netpg-btn--main" }, "すすむ ▶");
  const auto = el("button", { type: "button", class: "netpg-btn", "aria-pressed": "false" }, "自動で進む");
  const count = el("span", { class: "netpg-count" });
  controls.append(restart, back, next, auto, count);

  const stepBox = el("div", { class: "netpg-step" });
  const head = el("div", { class: "netpg-step-head" });
  const title = el("strong", { class: "netpg-title" });
  const hop = el("span", { class: "netpg-hop" });
  head.append(title, hop);
  const caption = el("p", { class: "netpg-caption", "aria-live": "polite" });
  stepBox.append(head, caption);

  const packet = el("div", { class: "netpg-packet", "aria-label": "パケットの中身" });

  root.append(lead, controls, phases, stage, stepBox, packet);
  element.append(root);

  let layout = LAYOUTS.wide;
  const nodes = {};
  let pkt;

  function drawMap() {
    map.replaceChildren();
    map.setAttribute("viewBox", `0 0 ${layout.width} ${layout.height}`);
    map.setAttribute("aria-label", "PC・ルーター・DNS サーバー・Web サーバーのつながり");
    const p = layout.pos;
    const line = (a, b) => map.append(svg("line", { class: "netpg-link", x1: a[0], y1: a[1], x2: b[0], y2: b[1] }));
    line(p.pc, p.router);
    line(p.router, busPoint(layout, "router"));
    line(busPoint(layout, "dns"), busPoint(layout, "web"));
    line(busPoint(layout, "dns"), p.dns);
    line(busPoint(layout, "web"), p.web);
    const { w, h } = layout.node;
    for (const id of ["pc", "router", "dns", "web"]) {
      const [x, y] = p[id];
      const group = svg("g", { class: "netpg-node" });
      group.append(svg("rect", { x: x - w / 2, y: y - h / 2, width: w, height: h, rx: 8 }));
      const ips = id === "router" ? [HOSTS.router.lan.ip, HOSTS.router.srv.ip] : [HOSTS[id].ip];
      const top = y - (ips.length === 2 ? 12 : 6);
      group.append(svg("text", { x, y: top }, HOSTS[id].name));
      ips.forEach((ip, i) => group.append(svg("text", { class: "netpg-ip", x, y: top + 17 + i * 15 }, ip)));
      map.append(group);
      nodes[id] = group;
    }
    pkt = svg("g", { class: "netpg-pkt", visibility: "hidden" });
    const label =
      layout.across === "x" ? { x: 0, y: -14, "text-anchor": "middle" } : { x: 20, y: 4, "text-anchor": "start" };
    pkt.append(svg("rect", { x: -14, y: -9, width: 28, height: 18, rx: 4 }), svg("text", label));
    map.append(pkt);
  }

  const TONES = { arp: "#0d9488", dns: "#7c3aed", tcp: "#16a34a", http: "#2563eb" };

  function placePacket(step, t) {
    const [x, y] = pointAt(clipToNodes(layout, routePoints(layout, step.from, step.to)), t);
    pkt.setAttribute("transform", `translate(${x} ${y})`);
  }

  function chooseLayout() {
    const narrow = root.clientWidth > 0 && root.clientWidth < 560;
    stage.classList.toggle("is-narrow", narrow);
    const wanted = narrow ? LAYOUTS.tall : LAYOUTS.wide;
    if (wanted !== layout || !pkt) {
      layout = wanted;
      drawMap();
      render(false);
    }
  }

  function clearTimers() {
    timers.forEach(clearTimeout);
    timers = [];
    cancelAnimationFrame(frameRequest);
  }

  function later(ms, fn) {
    timers.push(
      setTimeout(() => {
        if (root.isConnected) fn();
      }, ms),
    );
  }

  function renderLayers(step, prev) {
    packet.replaceChildren();
    const layers = layersOf(step.frame);
    if (!layers.length) return [];
    const changed = changedFields(prev, step);
    packet.append(el("div", { class: "netpg-packet-head" }, "パケットの中身（外側の封筒から順に）"));
    return layers.map((layer) => {
      const row = el("div", { class: "netpg-layer", "data-tone": layer.key });
      row.append(el("span", { class: "netpg-layer-name" }, layer.name));
      const fields = el("div", { class: "netpg-fields" });
      for (const [label, value] of layer.fields) {
        const field = el("span", { class: "netpg-field" });
        if (changed.has(`${layer.key}.${label}`)) field.classList.add("is-changed");
        if (label) field.append(el("small", {}, label));
        field.append(el("code", {}, value));
        fields.append(field);
      }
      row.append(fields);
      packet.append(row);
      return { row, layer };
    });
  }

  function render(animate = true) {
    clearTimers();
    const step = steps[state.index];
    const prev = steps[state.index - 1];
    count.textContent = `${state.index + 1} / ${steps.length}`;
    back.disabled = state.index === 0;
    next.disabled = state.index === steps.length - 1;
    chips.forEach((chip, i) => {
      if (PHASES[i].id === step.phase) chip.setAttribute("aria-current", "step");
      else chip.removeAttribute("aria-current");
    });
    title.textContent = step.title;
    hop.textContent = hopText(step);
    caption.textContent = step.caption;

    memo.replaceChildren(el("strong", {}, "PC が覚えたこと"));
    const notes = memosUpTo(steps, state.index);
    if (notes.length) {
      const list = el("ul");
      notes.forEach((note) => list.append(el("li", {}, note)));
      memo.append(list);
    } else {
      memo.append(el("span", { class: "netpg-empty" }, "まだ何も知りません"));
    }

    for (const id of Object.keys(nodes)) {
      nodes[id].classList.toggle("is-active", step.from === id || step.to === id);
    }
    const rows = renderLayers(step, prev);
    if (!step.frame) {
      pkt.setAttribute("visibility", "hidden");
      scheduleAuto(1600);
      return;
    }
    pkt.setAttribute("visibility", "visible");
    pkt.querySelector("rect").setAttribute("fill", TONES[packetTone(step)]);
    pkt.querySelector("text").textContent = packetLabel(step);

    const openOnArrival = rows.filter(({ layer }) => !layer.data && (step.to !== "router" || layer.key === "eth"));
    if (!animate || reduceMotion) {
      placePacket(step, 1);
      openOnArrival.forEach(({ row }) => row.classList.add("is-opened"));
      scheduleAuto(animate ? 2600 : 0);
      return;
    }

    let wait = 0;
    if (step.kind === "send") {
      rows.forEach(({ row }) => row.classList.add("is-hidden"));
      [...rows].reverse().forEach(({ row }, i) => later(150 + i * 320, () => row.classList.remove("is-hidden")));
      wait = 150 + rows.length * 320;
    } else {
      wait = 500;
    }
    placePacket(step, 0);
    const travel = 1000;
    later(wait, () => {
      const started = performance.now();
      const tick = (now) => {
        const t = Math.min((now - started) / travel, 1);
        placePacket(step, t);
        if (t < 1) frameRequest = requestAnimationFrame(tick);
      };
      frameRequest = requestAnimationFrame(tick);
    });
    openOnArrival.forEach(({ row }, i) => later(wait + travel + 200 + i * 300, () => row.classList.add("is-opened")));
    scheduleAuto(wait + travel + 400 + openOnArrival.length * 300 + 1400);
  }

  function scheduleAuto(ms) {
    if (!state.playing || ms === 0) return;
    if (state.index >= steps.length - 1) {
      setPlaying(false);
      return;
    }
    later(ms, () => go(state.index + 1));
  }

  function setPlaying(playing) {
    state.playing = playing;
    auto.setAttribute("aria-pressed", String(playing));
    auto.textContent = playing ? "止める" : "自動で進む";
  }

  function go(index) {
    state.index = Math.min(Math.max(index, 0), steps.length - 1);
    render();
  }

  restart.addEventListener("click", () => {
    setPlaying(false);
    go(0);
  });
  back.addEventListener("click", () => {
    setPlaying(false);
    go(state.index - 1);
  });
  next.addEventListener("click", () => go(state.index + 1));
  auto.addEventListener("click", () => {
    const playing = !state.playing;
    setPlaying(playing);
    if (playing && state.index === steps.length - 1) go(0);
    else if (playing) render();
    else clearTimers();
  });
  root.addEventListener("keydown", (event) => {
    if (event.key === "ArrowRight") {
      event.preventDefault();
      go(state.index + 1);
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      setPlaying(false);
      go(state.index - 1);
    }
  });

  if ("ResizeObserver" in window) {
    new ResizeObserver(() => chooseLayout()).observe(root);
  }
  drawMap();
  chooseLayout();
  render(false);
}
