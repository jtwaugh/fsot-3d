"use strict";
// Everything shown here comes from tools/dashboard.py. Text is only ever added as text nodes.
// The data is inline in build/dashboard.html, and comes from data.js in site/.
const DATA = window.FSOT || JSON.parse(document.getElementById("data").textContent);
const main = document.querySelector("main");
const NS = "http://www.w3.org/2000/svg";

function fill(node, attrs, kids) {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  node.append(...kids.flat(Infinity).filter((k) => k !== null && k !== undefined && k !== false));
  return node;
}
const h = (tag, attrs, ...kids) => fill(document.createElement(tag), attrs, kids);
const s = (tag, attrs, ...kids) => fill(document.createElementNS(NS, tag), attrs, kids);
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const title = (word) => word[0].toUpperCase() + word.slice(1);

function external(url, text) {
  return /^https?:\/\//.test(url) ? h("a", { href: url, target: "_blank", rel: "noreferrer" }, text) : text;
}
// The part of markdown used in lit/ and in the notes: links, code, bold and italics.
function markdown(text) {
  return text.split(/(\[[^\]]+\]\([^)\s]+\)|`[^`]+`|\*\*[^*]+\*\*|\*[^\s*](?:[^*]*[^\s*])?\*(?!\w))/).map((part) => {
    const a = part.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (a) return a[2][0] === "#" ? h("a", { href: a[2] }, a[1]) : external(a[2], a[1]);
    if (/^\*[^*]+\*$/.test(part)) return h("i", {}, part.slice(1, -1));
    if (/^`.+`$/.test(part)) return h("code", {}, part.slice(1, -1));
    if (/^\*\*.+\*\*$/.test(part)) return h("strong", {}, part.slice(2, -2));
    return part;
  });
}
const linkify = (text) => text.split(/(https:\/\/[^\s,]+)/).map((p) => external(p, p));

// ---- flat drawings

function arrowhead(x, y, angle, kind) {
  return s("path", { d: "M0 0L-9 -4.5L-9 4.5Z", class: `tip ${kind || ""}`, transform: `translate(${x} ${y}) rotate(${angle})` });
}
function arrow(x1, x2, y) {
  return s("g", {}, s("path", { class: "order", d: `M${x1} ${y}H${x2 - 6}` }), arrowhead(x2, y, 0, "soft"));
}

// One form: the timeline in the middle, the surface tier above it, the other tiers below.
function formGraph(lang, graph, caption, changed, order) {
  const LEFT = 100, STEP = 76, ROW = 72, R = 14;
  const x = (i) => LEFT + i * STEP;
  const names = Object.keys(lang.tiers).filter((t) => t !== lang.surface && (graph.tiers[t] || []).length);
  const line = 24 + ROW;
  const rows = [[lang.surface, 24], ...names.map((t, k) => [t, line + (k + 1) * ROW])];
  const height = line + names.length * ROW + 26;
  const width = x(graph.slots - 1) + 34;
  const edges = [], nodes = [], says = [];
  for (const [tier, y] of rows) {
    nodes.push(s("text", { class: "side", x: 0, y }, tier));
    const elements = graph.tiers[tier] || [];
    const middle = ([, first, last]) => (x(first) + x(last)) / 2;
    elements.forEach((e, k) => {
      const [label, first, last, , owner] = e, cx = middle(e);
      for (let i = first; i <= last; i++) {
        // Links to a lower row go round the nodes of the rows between.
        const far = y > line + ROW;
        edges.push(s("path", {
          class: "link",
          d: far ? `M${x(i)} ${line}L${x(i) + 21} ${line + 28}V${y - 36}L${cx} ${y}` : `M${x(i)} ${line}L${cx} ${y}`,
        }));
      }
      if (order && k) edges.push(arrow(middle(elements[k - 1]) + R, cx - R, y));
      nodes.push(s("circle", { class: "node", cx, cy: y, r: R }), s("text", { x: cx, y }, label));
      if (owner) nodes.push(s("text", { class: "owner", x: cx + R + 2, y: y - 10 }, owner));
      says.push(`${tier} ${label}${owner ? ` of ${owner}` : ""} on ${lang.slot} ${first + 1}${last > first ? " to " + (last + 1) : ""}`);
    });
  }
  nodes.push(s("text", { class: "side", x: 0, y: line }, lang.slot));
  for (let i = 0; i < graph.slots; i++) {
    if (order && i) edges.push(arrow(x(i - 1) + 11, x(i) - 11, line));
    nodes.push(s("g", { class: changed.has(i) ? "changed" : "" },
      s("circle", { class: "slot", cx: x(i), cy: line, r: 11 }), s("text", { x: x(i), y: line }, i + 1)));
  }
  return h("figure", {}, h("figcaption", {}, caption), h("div", { class: "scroll" },
    s("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": `${caption}: ${says.join("; ")}` }, edges, nodes)));
}

function arcText(arc, machine) {
  const other = arc.labels.length > 4;
  return (other ? "any other" : arc.labels.map((l) => (l === "." ? "“.”" : l)).join(", ")) + (arc.cost ? ` ✱${arc.cost > 1 ? arc.cost : ""}` : "");
}
// A constraint's automaton: states on a line, forward arcs above, backward arcs below.
function machineGraph(machine) {
  const STEP = 130, R = 20, LEFT = 74;
  const x = (i) => LEFT + i * STEP;
  const seen = {}, arcs = [], words = [];
  let up = 40, down = 34;
  const place = (arc) => {
    const key = arc.from + ">" + arc.to;
    const nth = (seen[key] = (seen[key] || 0) + 1) - 1;
    const span = Math.abs(arc.to - arc.from);
    const rise = span === 0 ? 52 + nth * 26 : (span === 1 ? 32 : 20 + span * 56) + nth * 26;
    const below = arc.to < arc.from;
    if (below) down = Math.max(down, rise + 16); else up = Math.max(up, rise + 16);
    return { arc, rise, below, span };
  };
  // Free arcs first, so violations sit outside them.
  const placed = [...machine.arcs].sort((a, b) => a.cost - b.cost).map(place);
  const y = up + 4;
  for (const { arc, rise, below, span } of placed) {
    const bad = arc.cost ? "bad" : "", sign = below ? 1 : -1;
    const x1 = x(arc.from), x2 = x(arc.to), top = y + sign * rise;
    let d, tip, tx;
    if (!span) {
      d = `M${x1 - 9} ${y - 18}C${x1 - 30} ${top - 8} ${x1 + 30} ${top - 8} ${x1 + 10} ${y - 24}`;
      tip = [x1 + 8, y - 18, 108]; tx = x1;
    } else {
      const dir = Math.sign(x2 - x1), sx = x1 + dir * 13, ex = x2 - dir * 13, ey = y + sign * 15;
      // Cubic with level handles; its peak is three quarters of the handle height.
      const handle = ey + sign * (rise - 15) * 4 / 3, bx = ex - dir * 22;
      d = `M${sx} ${ey}C${sx + dir * 22} ${handle} ${bx} ${handle} ${ex} ${ey}`;
      tip = [ex, ey, Math.atan2(ey - handle, ex - bx) * 180 / Math.PI]; tx = (x1 + x2) / 2;
    }
    arcs.push(s("path", { class: `arc ${bad}`, d }), arrowhead(...tip, bad));
    const text = arcText(arc), room = text.length * 7.5 + 8;
    words.push(s("rect", { class: "plate", x: tx - room / 2, y: top - 9, width: room, height: 18 }), s("text", { x: tx, y: top }, text));
  }
  const width = x(machine.states.length - 1) + 60, height = y + down + 8;
  const nodes = machine.states.map((name, i) => [
    s("circle", { class: "node", cx: x(i), cy: y, r: R }), s("text", { x: x(i), y }, name)]);
  const start = x(machine.start);
  const says = machine.arcs.map((a) => `${machine.states[a.from] || "start"} to ${machine.states[a.to] || "start"} on ${a.labels.join(" ")}${a.cost ? ", violation" : ""}`);
  return h("div", { class: "scroll" }, s("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": says.join("; ") },
    arcs, s("path", { class: "arc", d: `M${start - 46} ${y}H${start - R - 6}` }), arrowhead(start - R, y, 0),
    s("text", { class: "side", x: start - 68, y: y - 14 }, "start"), nodes, words));
}

// ---- addresses

// Every record has a plain address, such as #word-tsonga-16a, and may add a tab: #word-tsonga-16a--structure.
// Only letters, digits and hyphens, because a published page passes nothing else on.
const slug = (...parts) => parts.join("-").replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "");
const ruleName = (name) => title(name.replace(/_/g, " ")).replace(/\bocp\b/gi, "OCP");
const go = (address, ...kids) => h("a", { href: "#" + address }, ...kids);
const badge = (word) => h("span", { class: `badge ${slug(word).toLowerCase()}` }, MARKS[word.toLowerCase()] || "", word);
// Records are typed with ->, which reads better as an arrow.
const arrows = (text) => text.replace(/->/g, "→");
const MARKS = { right: "✓ ", wrong: "✕ ", killed: "✕ ", reviewed: "✓ " };
const cap = (list, word = "and") => (list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + ` ${word} ` + list.at(-1));

// ---- the records, joined up once

const KINDS = { applies: "The change happens", control: "No change expected", blocked: "Something blocks the change" };
const languages = Object.fromEntries(DATA.languages.map((l) => [l.id, l]));
const words = [], grammars = [], rules = [];
for (const lang of DATA.languages) {
  // The grammar with the fewest misses speaks for the language in lists.
  lang.best = [...lang.analyses].sort((a, b) => a.misses.length - b.misses.length)[0];
  for (const f of lang.forms) {
    f.lang = lang;
    f.layers = f.need && f.need.length ? 1 + f.need[0].length : null;
    f.fit = !f.input || !lang.best ? "Not judged" : lang.best.misses.includes(f.id) ? "Wrong" : "Right";
    words.push(f);
  }
}
const wordOf = (lang, id) => languages[lang].forms.find((f) => f.id === id);
const firstDifference = (a, b) => a.findIndex((n, i) => n !== b[i]);
// Rows other than the winner, best first.
function runnerUp(rows) {
  return rows.slice(1).sort((a, b) => { const i = firstDifference(a.profile, b.profile); return i < 0 ? 0 : a.profile[i] - b.profile[i]; })[0];
}
for (const g of DATA.grammars) {
  g.slug = slug("grammar", g.id);
  g.lang = g.language && languages[g.language];
  g.run = g.lang && g.lang.analyses.find((a) => a.id === g.analysis);
  g.judged = g.run ? g.lang.forms.filter((f) => f.tableaux && f.tableaux[g.analysis]) : [];
  const order = g.run ? g.run.ranking : g.constraints.map((c) => c.name);
  g.rules = order.map((name, k) => {
    const c = g.constraints.find((x) => x.name === name);
    return Object.assign(c, { grammar: g, rank: k + 1, slug: slug("rule", g.id, name), decides: [] });
  });
  for (const f of g.judged) {
    const rows = f.tableaux[g.analysis], other = runnerUp(rows);
    if (other) g.rules[firstDifference(rows[0].profile, other.profile)].decides.push(f);
  }
  grammars.push(g);
  rules.push(...g.rules);
}
const claims = Object.entries(DATA.claims).map(([id, c]) => ({ id, slug: slug("claim", id.toLowerCase()), ...c }));
const choices = DATA.choices.map((c) => ({ ...c, slug: slug("choice", c.id) }));
const notes = DATA.notes.map((n) => ({ ...n, slug: slug("note", n.id) }));
const sources = [
  ...DATA.languages.map((l) => ({ slug: slug("source", l.id), name: l.name, sub: l.source.split(/,? https:/)[0], lang: l })),
  { slug: "source-novelty", name: "What is new, and what is known", sub: "Each claim beside the closest published result", table: DATA.novelty },
  { slug: "source-background", name: "Background results", sub: "Published work the claims rest on", table: DATA.background },
  { slug: "source-candidates", name: "Languages considered", sub: "Candidates for the word lists", table: DATA.candidates },
];

// ---- drawing in three dimensions

// The timeline is a rod and each layer is a page hinged on it. Drawn only when something changes.
const TURN = { yaw: -0.42, pitch: 0.2, roll: 0.12, zoom: 1, output: true, hide: false };
function scene(f, need) {
  const lang = f.lang, tiers = [lang.surface, ...Object.keys(lang.tiers).filter((t) => t !== lang.surface)];
  const n = f.input.slots;
  const canvas = h("canvas", { tabindex: "0", role: "img", "aria-label": `Three-dimensional drawing of the layers of ${f.gloss}. Arrow keys turn it, plus and minus zoom. The table below holds the same information.` });
  const ctx = canvas.getContext("2d");
  const needs = (t) => t === lang.surface || !f.need.length || need.includes(t);
  const shown = () => tiers.filter((t) => !TURN.hide || needs(t));
  const cells = (els) => Array.from({ length: n }, (_, k) => els.filter((e) => e[1] <= k && k <= e[2]).map((e) => e[0]));
  // A canvas cannot use light-dark(), so the browser works the colour out first.
  const css = (v) => { canvas.style.color = `var(${v})`; return getComputedStyle(canvas).color; };
  const draw = () => {
    const w = canvas.clientWidth, hi = canvas.clientHeight, dpr = devicePixelRatio || 1;
    if (!w || !hi) return;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(hi * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const col = Object.fromEntries(["ink", "soft", "line", "paper", "core", "core-ink"].map((k) => [k, css("--" + k)]));
    const font = getComputedStyle(document.body).fontFamily;
    const R = Math.min(2.9, Math.max(1.3, n * 0.26)), L = n - 1, D = 3.2 * Math.max(L + 2, 2 * R);
    const side = Math.min(150, w * 0.3);
    const S = TURN.zoom * Math.min((w - side) * 0.86 / (L + 1.4), hi * 0.8 / (2 * R + 0.3));
    const [cy, sy, cp, sp] = [Math.cos(TURN.yaw), Math.sin(TURN.yaw), Math.cos(TURN.pitch), Math.sin(TURN.pitch)];
    const pt = (x, r, a) => {
      x -= L / 2; const y = r * Math.cos(a + TURN.roll), z = r * Math.sin(a + TURN.roll);
      const X = x * cy + z * sy, Z = z * cy - x * sy, Y = y * cp - Z * sp, d = y * sp + Z * cp, k = D / (D - d);
      return { x: (w + side) / 2 + X * k * S, y: hi / 2 - Y * k * S, d, k };
    };
    const items = [], add = (d, paint) => items.push([d, paint]);
    const fade = (d) => Math.max(0.55, Math.min(1, 0.85 + d / (R * 3.2)));
    const stroke = (p, q, color, width, alpha = 1, dash = []) => add((p.d + q.d) / 2 - 0.05, () => {
      ctx.globalAlpha = alpha * fade((p.d + q.d) / 2); ctx.strokeStyle = color; ctx.lineWidth = width * (p.k + q.k) / 2; ctx.setLineDash(dash);
      ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke(); ctx.setLineDash([]);
    });
    const words = (text, p, color, size, align = "center", halo = false) => {
      ctx.globalAlpha = 1; ctx.font = `600 ${size}px ${font}`; ctx.textAlign = align; ctx.textBaseline = "middle";
      if (halo) { ctx.strokeStyle = col.paper; ctx.lineWidth = 5; ctx.lineJoin = "round"; ctx.strokeText(text, p.x, p.y); }
      ctx.fillStyle = color; ctx.fillText(text, p.x, p.y);
    };
    const ring = (x) => { for (let i = 0; i < 48; i++) stroke(pt(x, R, i / 24 * Math.PI), pt(x, R, (i + 1) / 24 * Math.PI), col.line, 1, 0.8); };
    ring(-0.6); ring(L + 0.6);
    for (let k = -1; k < n; k++) stroke(pt(k < 0 ? -0.6 : k, 0, 0), pt(k === n - 1 ? L + 0.6 : k + 1, 0, 0), col.core, 3);
    const bead = Math.min(17 * TURN.zoom, Math.max(11, S * 0.17), S * 0.42);
    for (let k = 0; k < n; k++) {
      const p = pt(k, 0, 0);
      add(p.d + 1, () => { ctx.globalAlpha = 1; ctx.fillStyle = col.core; ctx.beginPath(); ctx.arc(p.x, p.y, bead * p.k, 0, 7); ctx.fill(); words(k + 1, p, col["core-ink"], Math.max(9, bead * 0.95)); });
    }
    const foot = (x, a, k) => { const u = bead / S / Math.hypot(x - k, R); return pt(k + (x - k) * u, R * u, a); };
    // Names down the left edge, pushed apart so that none covers another.
    const names = [{ text: lang.slot + "s", at: pt(-0.6, 0, 0), color: col.core }];
    const visible = shown();
    visible.forEach((t, nth) => {
      const a = nth / visible.length * 2 * Math.PI, on = needs(t), color = css("--t" + tiers.indexOf(t));
      const corners = [pt(-0.6, 0, 0), pt(-0.6, R, a), pt(L + 0.6, R, a), pt(L + 0.6, 0, 0)];
      if (on) add(corners.reduce((sum, p) => sum + p.d, 0) / 4 - 0.4, () => { ctx.globalAlpha = 0.09; ctx.fillStyle = color; ctx.beginPath(); corners.forEach((p) => ctx.lineTo(p.x, p.y)); ctx.fill(); });
      // In pieces, so that each piece sorts behind the labels near it.
      for (let i = 0; i < 2 * n; i++) { const x = (j) => -0.6 + j * (L + 1.2) / (2 * n); stroke(pt(x(i), R, a), pt(x(i + 1), R, a), color, on ? 2 : 1, 0.8, on ? [] : [5, 4]); }
      const input = f.input.tiers[t] || [], out = t === lang.surface && TURN.output, els = out ? f.out : input;
      names.push({ text: t + (els.length ? "" : " (empty)"), at: pt(-0.6, R, a), color });
      const was = cells(input), is = cells(els);
      const place = (es) => {
        const xs = es.map((e) => (e[1] + e[2]) / 2);
        for (let i = 1; i < xs.length; i++) if (xs[i] - xs[i - 1] < 0.42) { const m = (xs[i] + xs[i - 1]) / 2; xs[i - 1] = m - 0.21; xs[i] = m + 0.21; }
        return xs;
      };
      const size = Math.min(17 * TURN.zoom, Math.max(12, S * 0.16)), xs = place(els);
      els.forEach(([label, from, to], i) => {
        const p = pt(xs[i], R, a);
        add(p.d + 1, () => {
          ctx.font = `600 ${size}px ${font}`;
          const half = Math.max(size, ctx.measureText(label).width / 2 + 6) * p.k, r = size * p.k;
          ctx.globalAlpha = 1; ctx.fillStyle = on ? color : col.paper; ctx.strokeStyle = color; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.roundRect(p.x - half, p.y - r, 2 * half, 2 * r, r); ctx.fill(); ctx.stroke();
          words(label, p, on ? col.paper : col.ink, size * 0.95);
        });
        for (let k = from; k <= to; k++) stroke(p, foot(xs[i], a, k), color, out && !was[k].includes(label) ? 5 : 1.8, on ? 1 : 0.6);
      });
      if (out) input.forEach(([label, from, to], i) => {
        const gone = []; for (let k = from; k <= to; k++) if (!is[k].includes(label)) gone.push(k);
        if (!gone.length) return;
        const alive = els.findIndex((e) => e[0] === label && e[1] <= to && e[2] >= from);
        const x = alive >= 0 ? xs[alive] : place(input)[i] - Math.min(0.5, 2.4 * size / S), p = pt(x, R, a);
        if (alive < 0) add(p.d + 0.12, () => { ctx.globalAlpha = 1; ctx.fillStyle = col.paper; ctx.strokeStyle = col.soft; ctx.lineWidth = 1.5; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.arc(p.x, p.y, size * 0.85, 0, 7); ctx.fill(); ctx.stroke(); ctx.setLineDash([]); words(label, p, col.soft, size * 0.85); });
        for (const k of gone) stroke(p, foot(x, a, k), col.soft, 1.5, 0.9, [4, 4]);
      });
    });
    items.sort((a, b) => a[0] - b[0]).forEach((i) => i[1]());
    names.sort((a, b) => a.at.y - b.at.y);
    names.forEach((m, i) => { m.y = Math.max(12, m.at.y, i ? names[i - 1].y + 20 : 0); });
    for (const m of names) {
      ctx.globalAlpha = 0.6; ctx.strokeStyle = m.color; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(side - 6, m.y); ctx.lineTo(m.at.x, m.at.y); ctx.stroke();
      words(m.text, { x: side - 10, y: m.y }, col.ink, 13, "right", true);
    }
    ctx.globalAlpha = 1;
  };
  const move = (change) => { change(); TURN.zoom = Math.max(0.5, Math.min(3, TURN.zoom)); TURN.pitch = Math.max(-1.5, Math.min(1.5, TURN.pitch)); draw(); };
  const KEYS = {
    ArrowLeft: () => { TURN.yaw -= 0.12; }, ArrowRight: () => { TURN.yaw += 0.12; }, ArrowUp: () => { TURN.roll -= 0.15; }, ArrowDown: () => { TURN.roll += 0.15; },
    "+": () => { TURN.zoom *= 1.15; }, "=": () => { TURN.zoom *= 1.15; }, "-": () => { TURN.zoom /= 1.15; },
  };
  canvas.addEventListener("keydown", (e) => { if (KEYS[e.key] && !e.metaKey && !e.ctrlKey) { e.preventDefault(); move(KEYS[e.key]); } });
  let from = null;
  canvas.addEventListener("pointerdown", (e) => { from = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => {
    if (!from) return;
    const dx = e.clientX - from[0], dy = e.clientY - from[1]; from = [e.clientX, e.clientY];
    move(() => { TURN.yaw += dx * 0.008; TURN.roll += dy * 0.01; });
  });
  for (const end of ["pointerup", "pointercancel"]) canvas.addEventListener(end, () => { from = null; });
  new ResizeObserver(draw).observe(canvas);
  if (document.fonts) document.fonts.ready.then(draw);
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
  new MutationObserver(draw).observe(document.documentElement, { attributeFilter: ["data-theme"] });
  const button = (text, change, name) => h("button", { class: "tool", "aria-label": name, onclick: () => move(change) }, text);
  const toggle = (text, key) => h("label", { class: "inline" }, h("input", { type: "checkbox", checked: TURN[key], onchange: (e) => move(() => { TURN[key] = e.target.checked; }) }), text);
  return h("div", { class: "scene" },
    h("div", { class: "row" }, button("Turn", KEYS.ArrowRight, "Turn the drawing"), button("Roll", KEYS.ArrowDown, "Roll the drawing"),
      button("+", KEYS["+"], "Zoom in"), button("−", KEYS["-"], "Zoom out"),
      toggle("Show the output", "output"), tiers.length > 1 ? toggle("Hide layers this word can do without", "hide") : null),
    canvas,
    h("p", { class: "key" }, "Drag to turn it, or use the arrow keys. Thick lines are links the change added, and dashed grey ones are links it removed. Outlined labels sit on layers this word can do without."));
}

// ---- one rule's machine and table

function walker(machine) {
  const alphabet = [...new Set(machine.arcs.flatMap((a) => a.labels))];
  if (alphabet.some((a) => [...a].length !== 1)) return null;
  const out = h("div", { "aria-live": "polite" });
  const run = (text) => {
    let state = machine.start, total = 0;
    const cells = [];
    for (const symbol of text) {
      const arc = machine.arcs.find((a) => a.from === state && a.labels.includes(symbol));
      if (!arc) {
        out.replaceChildren(h("p", {}, alphabet.includes(symbol) ? `No arc for ${symbol} here.` : `${symbol} is not in the alphabet.`));
        return;
      }
      total += arc.cost; state = arc.to;
      cells.push(h("span", { class: arc.cost ? "hit" : "" }, symbol, arc.cost ? " ✱" : ""));
    }
    out.replaceChildren(h("div", { class: "walk" }, cells), h("p", {}, plural(total, "violation")));
  };
  return [h("h3", {}, "Try a string"), h("label", { class: "row" }, h("input", {
    "aria-label": "String to test", autocomplete: "off", spellcheck: "false", placeholder: alphabet.slice(0, 2).join("").repeat(2),
    oninput: (e) => run(e.target.value),
  }), h("span", { class: "muted" }, `Symbols: ${alphabet.join(" ")}`)), out];
}

function slotTable(c) {
  return h("div", { class: "scroll" }, h("table", {},
    h("thead", {}, h("tr", {}, c.columns.map((name) => h("th", {}, title(name))), h("th", {}, "Violations"))),
    h("tbody", {}, c.rows.map((row) => h("tr", {},
      row.map((v) => h("td", {}, Array.isArray(v) ? v.join(" or ") : v)))))));
}

// ---- one word

// What the labels stand for. A layer not named here is explained by its own name.
const TONES = { H: "high pitch", L: "low pitch", M: "mid pitch", HM: "pitch falling from high to mid", ML: "pitch falling from mid to low", MLM: "pitch dipping to low", MHM: "pitch peaking at high" };
const SUFFIXES = { o: "suffix ending in a vowel", c: "suffix ending in a consonant" };
const LABELS = {
  tone: TONES, stress: { S: "stressed" }, nasal: { N: "nasal" }, onset: { M: "starts with a nasal consonant" },
  syllable: { s: "start of a syllable" }, word: { w: "start of a word" }, phrase: { p: "start of a phrase" }, domain: { d: "start of a domain" },
  "kinyarwanda morph": { neg: "negative", inf: "infinitive", sm: "subject marker", tm: "tense marker", om: "object marker", root: "verb root", suf: "suffix" },
  "tlingit morph": { b: "relational noun or the pronoun á", n: "any other stem", ...SUFFIXES },
  "tlingit-dictionary morph": { b: "relational base or the pronoun á", n: "determiner", ...SUFFIXES },
  "tsonga laryngeal": { V: "voiced stop", B: "breathy consonant", A: "aspirated consonant" },
  "western-bade laryngeal": { D: "voiced consonant", T: "voiceless consonant", G: "glottalized consonant" },
  "itunyoso-triqui syllable": { s: "stressed, final", w: "just before the stress", x: "earlier" },
};
// A key to the labels one word uses.
function labelKey(f, tiers) {
  const said = [], used = (t) => new Set([...f.input.tiers[t] || [], ...(t === f.lang.surface ? f.out : [])].map((e) => e[0]));
  for (const t of tiers) for (const v of used(t)) {
    const what = (LABELS[`${f.lang.id} ${t}`] || LABELS[t] || {})[v];
    if (what) said.push([v, what]); else if (t === "tone" && /^\d+$/.test(v)) { if (!said.some((x) => x[0] === "1 to 5")) said.push(["1 to 5", "pitch, low to high"]); }
  }
  return h("p", { class: "key" }, said.map(([v, what], i) => [i ? "; " : "", h("b", {}, v), ` ${what}`]), said.length ? "; " : "", h("b", {}, "·"), " no label.");
}

const view = { candidate: 0, form: null, solid: false, order: false };

function surfaceLabels(lang, graph) {
  const labels = Array(graph.slots).fill(null);
  for (const [label, first, last] of graph.tiers[lang.surface] || []) {
    for (let i = first; i <= last; i++) labels[i] = labels[i] ? labels[i] + "/" + label : label;
  }
  return labels;
}
const differing = (a, b) => new Set(b.flatMap((v, i) => (v === a[i] ? [] : [i])));

// A candidate's name. detail 0: labels only. 1: a tie joins slots that share one element. 2: also whose element it is.
function spell(lang, graph, detail) {
  const els = graph.tiers[lang.surface] || [];
  let out = "";
  for (let i = 0; i < graph.slots; i++) {
    const here = els.filter((e) => e[1] <= i && i <= e[2]);
    out += here.map((e) => e[0] + (detail > 1 && e[4] && e[1] === i ? "@" + e[4] : "")).join("/") || "·";
    if (i < graph.slots - 1) out += detail && here.some((e) => e[2] > i) ? "‿" : " ";
  }
  return out;
}
// Names that tell every row of a tableau apart, in as little detail as that takes.
function candidateNames(lang, rows) {
  for (const detail of [0, 1, 2]) {
    const names = rows.map((r) => [...new Set(r.outputs.map((o) => spell(lang, o, detail)))]);
    if (detail === 2 || new Set(names.map((n) => n.join("|"))).size === rows.length) return names;
  }
}

function tableau(g, f, rows, pick) {
  const best = rows[0].profile, names = candidateNames(f.lang, rows);
  return h("div", { class: "scroll" }, h("table", { class: "tableau" },
    h("thead", {}, h("tr", {}, h("th", { scope: "col" }, `Possible ${f.lang.surface} pattern`), g.rules.map((r) => h("th", { scope: "col", title: r.about }, go(r.slug, ruleName(r.name)))))),
    h("tbody", {}, rows.map((row, k) => {
      const fatal = firstDifference(row.profile, best), ties = row.outputs.length;
      return h("tr", { class: `${k ? "" : "winner"} ${k === view.candidate ? "chosen" : ""}` },
        h("th", { scope: "row" }, h("button", { "aria-pressed": String(k === view.candidate), onclick: () => pick(k) },
          h("span", { class: "cand" }, names[k].slice(0, 2).join(" or "))),
        h("small", {}, [k ? "" : "Winner", names[k].length > 2 ? `and ${names[k].length - 2} more, tied` : ties > names[k].length ? `${ties} ways to link it, tied` : "", row.attested ? "Matches the source" : ""].filter(Boolean).join(". "))),
        row.profile.map((n, i) => h("td", { class: fatal >= 0 && i > fatal ? "past" : i === fatal ? "fatal" : n ? "" : "zero" }, n, i === fatal ? h("b", {}, "!") : "")));
    }))));
}

function verdictTab(f, wanted) {
  if (!f.input) return h("p", {}, `This word is recorded but not judged. The format does not cover ${cap(f.needs, "or")} yet.`);
  const options = grammars.filter((g) => g.lang === f.lang && f.tableaux[g.analysis]);
  if (!options.length) return [h("p", {}, `No grammar has been written for ${f.lang.name}, so nothing has judged this word.`), publishedTable(f)];
  const g = options.find((o) => slug(o.analysis) === wanted) || options.find((o) => o.run === f.lang.best) || options[0];
  const rows = f.tableaux[g.analysis], box = h("div");
  const other = runnerUp(rows), rule = other && g.rules[firstDifference(rows[0].profile, other.profile)];
  const names = candidateNames(f.lang, rows), right = !g.run.misses.includes(f.id);
  if (view.form !== f.slug + g.id) { view.form = f.slug + g.id; view.candidate = 0; }
  const paint = (focus) => {
    const row = rows[view.candidate];
    box.replaceChildren(
      tableau(g, f, rows, (k) => { view.candidate = k; paint(true); }),
      formGraph(f.lang, row.outputs[0], `Drawing of ${names[view.candidate][0]}${view.candidate ? ", which loses" : ", the winner"}. Ringed slots differ from the input.`,
        differing(surfaceLabels(f.lang, f.input), surfaceLabels(f.lang, row.outputs[0])), view.order));
    if (focus) box.querySelectorAll("tbody button")[view.candidate].focus();
  };
  paint();
  return [
    options.length > 1 ? h("p", { class: "row" }, "Judged by", options.map((o) => h("a", { class: "pill", href: `#${f.slug}--verdict--${slug(o.analysis)}`, "aria-current": o === g && "true" }, ruleName(o.analysis)))) : null,
    h("p", { class: "finding" }, right ? h("b", {}, "The grammar gets this word right. ") : h("b", {}, `The grammar gets this word wrong. The source has ${f.target.map((v) => v || "·").join(" ")}. `),
      rule ? ["The rule that settles it is ", go(rule.slug, ruleName(rule.name)), `. The runner-up breaks it ${other.profile[rule.rank - 1] === 1 ? "once" : other.profile[rule.rank - 1] + " times"}, and the winner ${rows[0].profile[rule.rank - 1] ? "fewer" : "never"}${rows[0].profile[rule.rank - 1] ? "" : " does"}.`] : "Only one candidate can win under any ranking, so no rule has to choose."),
    h("p", { class: "key" }, "How to read this: rules run from left to right, most important first. A number is how often a candidate breaks a rule. ", h("b", {}, "!"), " marks the break that knocks a candidate out, and nothing in the shaded cells after it matters. Pick a candidate to draw it."),
    labelKey(f, Object.keys(f.lang.tiers)),
    box,
    h("p", { class: "muted" }, "Only candidates that would win under some order of the rules are listed. Grammar: ", go(g.slug, g.title), "."),
  ];
}

function publishedTable(f) {
  const was = surfaceLabels(f.lang, f.input), changed = differing(was, f.target);
  return layerTable(f, [["input", was], ["output", f.target, changed]]);
}
function layerTable(f, top) {
  const n = f.input.slots, others = Object.keys(f.lang.tiers).filter((t) => t !== f.lang.surface);
  const line = (name, row, changed) => h("tr", {}, h("th", { scope: "row" }, name), row.map((v, i) => h("td", { class: changed && changed.has(i) ? "new" : "" }, v || "·")));
  return h("div", { class: "scroll" }, h("table", { class: "layers" },
    h("thead", {}, h("tr", {}, h("th", { scope: "col" }, title(f.lang.slot)), Array.from({ length: n }, (_, i) => h("th", { scope: "col" }, i + 1)))),
    h("tbody", {}, top.map(([name, row, changed]) => line(`${title(f.lang.surface)}, ${name}`, row, changed)),
      others.map((t) => line(title(t), surfaceLabels({ surface: t }, f.input))))));
}

const HOW = { source: "The source draws these links.", model: "The links in the output come from our grammar, which gets this word right." };
function structureTab(f) {
  if (!f.input) return h("p", {}, `Not drawn. The format does not cover ${cap(f.needs, "or")} yet.`);
  const box = h("div"), output = { slots: f.input.slots, tiers: { [f.lang.surface]: f.out } };
  const paint = (focus) => {
    const flat = () => h("div", { class: "graphs" },
      formGraph(f.lang, f.input, "Input", new Set(), view.order),
      formGraph(f.lang, output, "Output in the source. Ringed slots have changed.", differing(surfaceLabels(f.lang, f.input), f.target), view.order));
    box.replaceChildren(
      h("div", { class: "row", role: "group", "aria-label": "Drawing" }, [["Flat", false], ["In 3D", true]].map(([text, solid]) =>
        h("button", { class: "pill", "aria-pressed": String(view.solid === solid), onclick: () => { view.solid = solid; paint(text); } }, text))),
      view.solid ? scene(f, (f.need[0] || [])) : flat(),
      h("h3", {}, "The same thing as a table"), publishedTable(f));
    if (focus) [...box.querySelectorAll("button")].find((b) => b.textContent === focus).focus();
  };
  paint();
  return [
    h("p", {}, `A word here is a row of ${f.lang.slot}s with layers attached: ${cap(Object.keys(f.lang.tiers))}. Linguists call the layers tiers. One label can be linked to several ${f.lang.slot}s, and it then changes all of them at once.`),
    labelKey(f, Object.keys(f.lang.tiers)),
    box, h("p", { class: "muted" }, HOW[f.how] || `Only the label on each ${f.lang.slot} is known here, so links in the output are not grouped.`),
  ];
}

function whyTab(f) {
  if (!f.input) return h("p", {}, "This word was not compared with the others.");
  const lang = f.lang, extra = Object.keys(lang.tiers).filter((t) => t !== lang.surface);
  const sets = f.need.map((s) => cap(s)), rivals = f.rivals.map((id) => wordOf(lang.id, id));
  const rows = (g) => Object.fromEntries(extra.map((t) => [t, surfaceLabels({ surface: t }, g.input).join(" ")]));
  const mine = rows(f);
  let say;
  if (f.stuck.length) say = `At least one word matches this one on every layer we recorded and still comes out differently. No rule that sees only these layers can get both right.`;
  else if (rivals.length) say = `${plural(rivals.length, "word")} with the same ${lang.surface} input ${rivals.length === 1 ? "comes" : "come"} out differently. The ${lang.surface} layer alone cannot tell them apart, so a rule has to see something else. The least that will do is ${cap(sets, "or")}.`;
  else if (f.alike) say = `${plural(f.alike, "other word")} ${f.alike === 1 ? "has" : "have"} the same ${lang.surface} input, and the outcome is the same. For this word, the ${lang.surface} layer is enough.`;
  else say = `No other word here has the same ${lang.surface} input, so there is nothing to compare. This does not show that the other layers are idle.`;
  return [
    h("p", { class: "finding" }, say),
    rivals.length ? h("div", { class: "scroll" }, h("table", {},
      h("thead", {}, h("tr", {}, ["Word", "Comes out as", "Differs on"].map((t) => h("th", { scope: "col" }, t)))),
      h("tbody", {}, h("tr", { class: "chosen" }, h("th", { scope: "row" }, f.gloss, h("small", {}, "This word")), h("td", {}, f.target.map((v) => v || "·").join(" ")), h("td", {}, "")),
        rivals.map((r) => { const its = rows(r); return h("tr", {}, h("th", { scope: "row" }, go(r.slug + "--why", r.gloss), h("small", {}, r.id)), h("td", {}, r.target.map((v) => v || "·").join(" ")),
          h("td", {}, cap(extra.filter((t) => its[t] !== mine[t])) || "nothing")); })))) : null,
    h("p", { class: "muted" }, "The count is a lower limit. It holds for the words entered, as we coded them. ", go("choice-tiers", "The same test for whole languages"), "."),
  ];
}

function cite(lang, f) {
  return `${lang.source.split(/,? https:/)[0]}, ${lang.pageUnit === "slide" ? "slide" : "p."} ${f.page}`;
}

// ---- records

// A record: heading, status, a grid of fields, and tabs that each have an address.
function record({ name, ipa, lead, badges = [], fields = [], tabs, address, tab, body }) {
  const open = tabs && (tabs.find((t) => t.id === tab) || tabs[0]);
  return [
    h("header", {}, badges.length ? h("p", { class: "badges" }, badges.map(badge)) : null,
      h("h1", { tabindex: "-1" }, name), ipa ? h("p", { class: "ipa" }, ipa) : null, lead ? h("p", { class: "lead" }, lead) : null),
    fields.length ? h("dl", { class: "fields" }, fields.filter(Boolean).map(([k, v]) => h("div", {}, h("dt", {}, k), h("dd", {}, v)))) : null,
    tabs ? h("nav", { class: "tabs", "aria-label": "Parts of this record" }, tabs.map((t) => h("a", { href: `#${address}--${t.id}`, "aria-current": t === open && "page" }, t.name))) : null,
    h("div", { class: "body" }, open ? open.body() : body),
  ];
}
const prose = (text) => text.trim().split(/\n\n+/).map((p) => h("p", {}, markdown(p)));
const further = (links) => (links && links.length ? [h("h2", {}, "Read further"), h("ul", {}, links.map((l) => h("li", {}, external(l.url, l.title))))] : null);
const wordTable = (list, last) => h("div", { class: "scroll" }, h("table", {}, h("tbody", {}, list.map((f) => h("tr", {},
  h("th", { scope: "row" }, go(f.slug, f.gloss)), h("td", { class: "ipa" }, arrows(f.printed)), last ? h("td", {}, last(f)) : null)))));

function wordRecord(f, tab, extra) {
  const judged = grammars.filter((g) => g.lang === f.lang && f.tableaux && f.tableaux[g.analysis]);
  return record({
    name: title(f.gloss), ipa: arrows(f.printed), address: f.slug, tab,
    fields: [
      ["Language", go(slug("source", f.lang.id), f.lang.name)],
      ["What it shows", KINDS[f.kind] || title(f.kind)],
      ["Verdict", judged.length ? judged.map((g) => h("div", {}, badge(g.run.misses.includes(f.id) ? "Wrong" : "Right"), judged.length > 1 ? " " + ruleName(g.analysis) : "")) : "Not judged"],
      ["Layers needed", f.stuck && f.stuck.length ? "More than we have" : f.layers ? `At least ${f.layers} of ${Object.keys(f.lang.tiers).length}` : "Not compared"],
    ],
    tabs: [
      { id: "verdict", name: "Verdict", body: () => verdictTab(f, extra) },
      { id: "structure", name: "Structure", body: () => structureTab(f) },
      { id: "why", name: "Why these layers", body: () => whyTab(f) },
      { id: "source", name: "Source", body: () => [h("p", {}, cite(f.lang, f), `. Number ${f.id}.`), f.note ? h("p", {}, f.note) : null, h("p", {}, linkify(f.lang.source)), h("p", {}, go(slug("source", f.lang.id), `All words from ${f.lang.name}`))] },
    ],
  });
}

function fitText(g) { return `${g.judged.length - g.run.misses.length} of ${g.judged.length} right`; }
function grammarRecord(g, tab) {
  const claim = claims.filter((c) => c.id === g.claim || (g.language === "tsonga" && c.id === "C-006") || (g.language === "copperbelt-bemba" && c.id === "C-007"));
  const list = [h("p", {}, "Most important first. A lower rule matters only when every rule above it is tied."),
    h("div", { class: "scroll" }, h("table", { class: "ranking" }, h("thead", {}, h("tr", {}, ["", "Rule", g.run ? "Words it settles" : null].filter((x) => x !== null).map((t) => h("th", { scope: "col" }, t)))),
      h("tbody", {}, g.rules.map((r) => h("tr", {}, h("td", { class: "n" }, r.rank), h("th", { scope: "row" }, go(r.slug, ruleName(r.name)), h("small", {}, r.about)), g.run ? h("td", { class: "n" }, r.decides.length) : null))))),
    g.forbidden && g.forbidden.length ? h("p", {}, "Outputs may not contain: ", h("code", {}, g.forbidden.join("  "))) : null];
  const wordsTab = () => {
    const wrong = new Set(g.run.misses);
    return [h("p", {}, "How often each winner breaks each rule. ", g.run.conflict.length ? `No order of these rules gets ${cap(g.run.conflict)} right${g.run.conflict.length > 1 ? " together" : ""}.` : "Some order of these rules gets every word right."),
      h("div", { class: "scroll" }, h("table", { class: "tableau" }, h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Word"), g.rules.map((r) => h("th", { scope: "col" }, go(r.slug, ruleName(r.name)))))),
        h("tbody", {}, [...g.judged].sort((a, b) => wrong.has(b.id) - wrong.has(a.id)).map((f) => h("tr", {}, h("th", { scope: "row" }, go(`${f.slug}--verdict--${slug(g.analysis)}`, f.gloss), wrong.has(f.id) ? h("small", {}, "✕ Wrong winner") : null),
          f.tableaux[g.analysis][0].profile.map((n) => h("td", { class: n ? "" : "zero" }, n)))))))];
  };
  return record({
    name: g.title, lead: g.about, address: g.slug, tab,
    fields: [
      g.lang ? ["Language", go(slug("source", g.lang.id), g.lang.name)] : ["Language", "Made up, to test a claim"],
      g.run ? ["Fit", fitText(g)] : null,
      ["Runs on a fixed memory?", claim.length ? claim.map((c) => h("div", {}, go(c.slug, c.plain))) : "Not shown for this grammar"],
      ["Where it came from", g.lang ? "Written by hand, mostly with these words in view. The fit is a check that the rules are consistent, not a prediction." : "Written by hand"],
    ],
    tabs: g.run ? [{ id: "rules", name: "Rules in order", body: () => list }, { id: "words", name: "Words", body: wordsTab }] : null, body: list,
  });
}

function ruleRecord(c) {
  const g = c.grammar;
  return record({
    name: ruleName(c.name), lead: c.about,
    fields: [["Grammar", go(g.slug, g.title)], ["Rank", `${c.rank} of ${g.rules.length}`], g.run ? ["Words it settles", c.decides.length] : null, ["Name in the code", h("code", {}, c.name)]],
    body: [
      c.machine ? [h("h2", {}, "The machine that checks it"),
        h("p", {}, c.reads ? `It reads the ${cap(c.reads)} layer${c.reads.length > 1 ? "s" : ""} one slot at a time and remembers only which circle it is on. -H means the H started on an earlier slot. ` : "It reads the word one symbol at a time and remembers only which circle it is on. ",
          c.seesInput ? "(input H) means that an H in the input starts there. " : "", "A dashed arc marked ✱ counts one break."),
        machineGraph(c.machine), walker(c.machine)]
        : c.unbuilt ? h("p", { class: "muted" }, "The machine that checks this rule is too large to draw. It is worked out only where a word reaches it.")
        : [h("h2", {}, c.kind === "per slot" ? "Slots that break it" : "Changes it counts"), c.rows.flat(2).some((v) => /^-/.test(v)) ? h("p", { class: "muted" }, "-H means the H started on an earlier slot.") : null, slotTable(c)],
      c.decides.length ? [h("h2", {}, "Words it settles"), h("p", { class: "muted" }, "The highest rule on which the winner and the runner-up differ."), wordTable(c.decides.slice(0, 40)), c.decides.length > 40 ? h("p", { class: "muted" }, `And ${c.decides.length - 40} more, listed under the grammar.`) : null] : null,
    ],
  });
}

// Bars drawn inside a table, so that every number is also text. Every bar leaves the same room for its
// label, so a longer label never shortens a bar.
function bars(rows, unit, head) {
  const max = Math.max(...rows.flatMap((r) => [r.hi, r.b || 0]));
  const num = (v) => v.toLocaleString("en-US"), width = (v) => `width:calc((100% - 124px) * ${v / max})`;
  return h("div", { class: "scroll" }, h("table", { class: "bars" },
    h("thead", {}, h("tr", {}, h("th", { scope: "col" }, head), h("th", { scope: "col" }, title(unit)))),
    h("tbody", {}, rows.map((r) => h("tr", { class: r.picked || "" }, h("th", { scope: "row" }, r.name, r.detail ? h("small", {}, r.detail) : null),
      h("td", {}, h("div", { class: "track" }, h("i", { style: width(r.lo) }), r.hi > r.lo ? h("i", { class: "range", style: width(r.hi - r.lo) }) : null,
        h("span", {}, r.hi > r.lo ? `${num(r.lo)} to ${num(r.hi)}` : num(r.lo), r.picked ? h("em", {}, { tie: "tied", wins: "best", loses: "loses" }[r.picked]) : null))))))));
}
function choiceFigure(c) {
  if (c.generated === "tiers") {
    return h("div", { class: "scroll" }, h("table", { class: "bars" },
      h("thead", {}, h("tr", {}, ["Language", "Words", "Must be missed with one layer", "With every layer", "Smallest extra set"].map((t) => h("th", { scope: "col" }, t)))),
      h("tbody", {}, DATA.deletions.map((r) => h("tr", {}, h("th", { scope: "row" }, go(slug("source", r.lang), r.name)), h("td", { class: "n" }, r.forms),
        h("td", {}, h("div", { class: "track" }, h("i", { style: `width:${r.alone / 21 * 70}%` }), h("span", {}, r.alone))), h("td", { class: "n" }, r.all),
        h("td", {}, r.alone > r.all ? cap(r.least.map((s) => cap(s)), "or") : "None shown"))))));
  }
  if (c.table) {
    return h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, ["Grammar", "Ranking, bits", "Weights, bits", "Cheaper"].map((t) => h("th", { scope: "col" }, t)))),
      h("tbody", {}, c.table.map(({ name, values: [a, b] }) => h("tr", {}, h("th", { scope: "row" }, name), h("td", { class: "n" }, a.toFixed(2)), h("td", { class: "n" }, b.toFixed(2)), h("td", {}, a < b ? "Ranking" : b < a ? "Weights" : "Tie"))))));
  }
  return bars(c.options, c.unit, "Option");
}
function choiceRecord(c) {
  return record({
    name: c.title, badges: [title(c.status)], lead: c.question,
    fields: [["Verdict", c.verdict], ["Counted in", c.unit], ["Worked out in", h("code", {}, c.source)]],
    body: [choiceFigure(c), prose(c.body), c.words.length ? [h("h2", {}, "The words in question"), wordTable(c.words.map((w) => wordOf(...w.split("/"))))] : null, further(c.links)],
  });
}

const REVIEW = { reviewed: "The proof has been checked once, by a fresh AI reader. No person has refereed it.", draft: "The proof has not been checked by a second reader yet." };
function claimRecord(c) {
  const used = grammars.filter((g) => g.claim === c.id);
  return record({
    name: c.plain, badges: [title(c.kind), title(c.status)],
    fields: [["Number", c.id], ["Technical title", c.title], ["How far to trust it", REVIEW[c.status] || c.status]],
    body: [h("h2", {}, "Exact statement"), h("p", {}, markdown(c.statement)), h("h2", {}, "How new it is"), h("p", {}, markdown(title(c.novelty))), h("p", {}, go("source-novelty", "Closest published results")),
      c.tests.length ? [h("h2", {}, "Attempts to break it"), h("ul", {}, c.tests.map((t) => h("li", {}, markdown(title(t.tested)), t.result === "null" ? ". No counterexample." : `. ${title(String(t.result))}.`)))] : null,
      used.length ? [h("h2", {}, "Grammars that show it"), h("ul", {}, used.map((g) => h("li", {}, go(g.slug, g.title))))] : null],
  });
}

const plainTable = (t) => h("div", { class: "scroll" }, h("table", { class: "prose" }, h("thead", {}, h("tr", {}, t.header.map((x) => h("th", { scope: "col" }, markdown(x))))), h("tbody", {}, t.rows.map((r) => h("tr", {}, r.map((x) => h("td", {}, markdown(x))))))));
function sourceRecord(x) {
  if (x.table) return record({ name: x.name, lead: x.sub, body: plainTable(x.table) });
  const l = x.lang, mine = grammars.filter((g) => g.lang === l);
  return record({
    name: l.name, lead: linkify(l.source),
    fields: [["Family", l.family], ["Words", l.forms.length], ["Grammars", mine.length ? mine.map((g) => h("div", {}, go(g.slug, ruleName(g.analysis)), `, ${fitText(g)}`)) : "None written"],
      ["Layers", Object.entries(l.tiers).map(([t, v]) => h("div", {}, `${t} (${v.join(", ")})`))], ["What was read", l.read]],
    body: [h("h2", {}, "Words"), wordTable(l.forms, (f) => f.fit)],
  });
}

const noteRecord = (n) => record({ name: n.title, badges: [title(n.kind)], body: [prose(n.body), further(n.links)] });

// ---- the first page: each heading is a question the last answer raises

const table = (head, rows, cls = "prose") => h("div", { class: "scroll" }, h("table", { class: cls },
  h("thead", {}, h("tr", {}, head.map((t) => h("th", { scope: "col" }, t)))),
  h("tbody", {}, rows.map(([k, ...v]) => h("tr", {}, h("th", { scope: "row" }, k), v.map((x) => h("td", {}, x)))))));
const stars = (n, fatal) => ["✱".repeat(n), h("span", { class: "sr" }, n ? "" : "none"), fatal ? h("b", {}, "!") : null];
const say = (text) => h("i", {}, text);

// English plurals under any order of four rules. The marks are in notes.toml, where a test reads them too.
const PLURAL = DATA.plural;
const orders = (list) => (list.length ? list.flatMap((x) => orders(list.filter((y) => y !== x)).map((rest) => [x, ...rest])) : [[]]);
const inOrder = (order, marks) => order.map((r) => marks[r]);
const beats = (a, b) => { const i = firstDifference(a, b); return i >= 0 && a[i] < b[i]; };
const spoken = (word, order) => word.candidates.reduce((best, c) => (beats(inOrder(order, c.marks), inOrder(order, best.marks)) ? c : best));
const plurals = (order) => PLURAL.words.map((w) => spoken(w, order).say);

function plural3() {
  const english = PLURAL.rules.map((_, i) => i), target = plurals(english).join(), box = h("div", { class: "demo" });
  let order = english, word = PLURAL.words[0];
  const button = (key, attrs, ...kids) => h("button", { class: "pill", "data-key": key, ...attrs }, ...kids);
  const paint = (focus) => {
    const win = spoken(word, order), best = inOrder(order, win.marks), all = plurals(order), isEnglish = all.join() === target;
    box.replaceChildren(
      h("p", { class: "step" }, "The rules, most important first"),
      h("ol", { class: "ranking" }, order.map((r, i) => h("li", {}, h("span", {}, h("b", {}, PLURAL.rules[r].name), h("small", {}, PLURAL.rules[r].about)),
        i ? button("up" + r, { "aria-label": `Move “${PLURAL.rules[r].name}” up`, onclick: () => { order = [...order]; [order[i - 1], order[i]] = [order[i], order[i - 1]]; paint("up" + r); } }, "Move up") : null))),
      h("p", { class: "step" }, "The plural of"), h("div", { class: "row", role: "group", "aria-label": "The plural of" }, PLURAL.words.map((w) =>
        button(w.word, { "aria-pressed": String(w === word), onclick: () => { word = w; paint(w.word); } }, w.word))),
      h("div", { class: "scroll" }, h("table", { class: "tableau trial" },
        h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Candidates"), order.map((r) => h("th", { scope: "col" }, PLURAL.rules[r].name)))),
        h("tbody", {}, word.candidates.map((c) => {
          const marks = inOrder(order, c.marks), fatal = firstDifference(marks, best);
          return h("tr", { class: c === win ? "winner" : "" }, h("th", { scope: "row" }, h("span", { class: "cand" }, c.say), c === win ? h("small", {}, h("b", {}, "Winner")) : null),
            marks.map((n, i) => h("td", { class: fatal >= 0 && i > fatal ? "past" : i === fatal ? "fatal" : "" }, stars(n, i === fatal))));
        })))),
      h("p", { class: "finding", "aria-live": "polite" }, "In this order the three plurals are ", h("b", {}, cap(all)), isEnglish ? ". That is English." : ". That is not English."),
      h("p", { class: "row", hidden: order.join() === english.join() ? "" : null }, button("reset", { onclick: () => { order = english; paint(PLURAL.words[0].word); } }, "Put the first order back")));
    if (focus) (box.querySelector(`[data-key="${focus}"]`) || box.querySelector(`[data-key="${word.word}"]`)).focus();
  };
  paint();
  return [box, h("p", { class: "key" }, "Each ✱ is one break of the rule above it. ", h("b", {}, "!"), " marks the break that knocks a candidate out. Shaded cells come too late to matter.")];
}

// One real word, judged two ways. The rows and counts are read from the data, so this cannot drift from the record.
function worked() {
  const f = wordOf("paraguayan-guarani", "CS23-14b"), g = grammars.find((x) => x.id === "paraguayan-guarani/unstressed-target");
  const rows = f.tableaux[g.analysis], use = g.rules.filter((_, i) => rows.some((r) => r.profile[i]));
  const SYLLABLES = ["ai", "py", "ty", "võ"], RULES = { keep_stressed: "Leave the stressed syllable alone", spread_from_vowel: "No oral syllable right before a nasal vowel", ident: "Change nothing" };
  const SAY = { "1111": "Nasal all the way", "0001": "Nasal at the end only, as it started", "0000": "No nasal at all" };
  const box = h("div", { class: "demo" }), sum = (r) => r.profile.reduce((a, b) => a + b);
  let ranked = true;
  const paint = (focus) => {
    const win = ranked ? rows[0] : [...rows].sort((a, b) => sum(a) - sum(b))[0];
    box.replaceChildren(
      h("div", { class: "row", role: "group", "aria-label": "How to judge" }, [["Judge by rank", true], ["One point per mark", false]].map(([text, on]) =>
        h("button", { class: "pill", "aria-pressed": String(ranked === on), onclick: () => { ranked = on; paint(text); } }, text))),
      h("div", { class: "scroll" }, h("table", { class: "tableau trial" },
        h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Candidates"), use.map((r) => h("th", { scope: "col" }, RULES[r.name] || ruleName(r.name))), ranked ? null : h("th", { scope: "col" }, "Points against"))),
        h("tbody", {}, rows.map((r) => {
          const nasal = surfaceLabels(f.lang, r.outputs[0]).map((v) => (v ? 1 : 0)), fatal = ranked ? firstDifference(r.profile, rows[0].profile) : -1;
          return h("tr", { class: r === win ? "winner" : "" },
            h("th", { scope: "row" }, h("span", { class: "syllables" }, nasal.map((on, i) => h("span", { class: on ? "nasal" : "" }, i === 3 && !on ? "vo" : SYLLABLES[i]))), h("small", {}, SAY[nasal.join("")], r === win ? h("b", {}, ". Winner") : null)),
            use.map((c) => { const i = c.rank - 1; return h("td", { class: fatal >= 0 && i > fatal ? "past" : i === fatal ? "fatal" : "" }, stars(r.profile[i], i === fatal)); }),
            ranked ? null : h("td", { class: "n" }, sum(r)));
        })))),
      h("p", { class: "finding", "aria-live": "polite" }, ranked
        ? "The winner has three marks and beats a rival with one, because its marks are all on the least important rule. That is also what speakers say, according to the grammar we copied it from."
        : "Now the candidate with one mark wins, and that is not what speakers say."));
    if (focus) [...box.querySelectorAll("button")].find((b) => b.textContent === focus).focus();
  };
  paint();
  return [box, h("p", { class: "key" }, "Highlighted syllables are nasal. ", g.rules.length > use.length ? "The full grammar has one more rule, which none of these candidates breaks. " : "", go(f.slug, "Open this word’s record"), ".")];
}

// Neighbours should match, then change as little as possible: all 2^n candidates are tried.
function levelled(input, points) {
  let best = null;
  for (let k = 0; k < 2 ** input.length; k++) {
    const out = [...input].map((_, i) => (k >> i & 1 ? "i" : "a"));
    const clash = out.filter((v, i) => i && v !== out[i - 1]).length, change = out.filter((v, i) => v !== input[i]).length;
    const cost = points ? [points * clash + change] : [clash, change];
    if (!best || beats(cost, best.cost)) best = { cost, out: out.join(" ") };
  }
  return best.out;
}

const deeper = (label, ...kids) => h("details", { class: "deeper" }, h("summary", {}, label), ...kids);
const stage = (id, num, kicker, heading, ...kids) => h("section", { class: "stage", id, tabindex: "-1" },
  h("p", { class: "step-tag" }, `${num} / 06 · ${kicker}`), h("h2", {}, heading), ...kids);
const jumpTo = (id) => { const el = document.getElementById(id); if (el) { el.scrollIntoView({ behavior: "smooth", block: "start" }); el.focus({ preventScroll: true }); } };

function start() {
  const built = grammars.filter((g) => g.run), tongues = (langs) => new Set(langs.map((l) => l.name.split(",")[0].replace(/ \(.*/, ""))).size;
  const all = orders(PLURAL.rules.map((_, i) => i)), patterns = new Set(all.map((o) => plurals(o).join())), conceivable = PLURAL.words.reduce((n, w) => n * w.candidates.length, 1);
  const english = all.filter((o) => plurals(o).join() === plurals(all[0]).join()).length;
  const next = (id) => notes.find((n) => n.id === id), why = (list) => h("dl", { class: "why" }, list.map(([link, text]) => [h("dt", {}, link), h("dd", {}, text)]));
  const pillar = (target, steps, title_, summary) => h("button", { type: "button", class: "pillar", onclick: () => jumpTo(target) },
    h("span", { class: "pillar-n" }, steps), h("strong", {}, title_), h("span", {}, summary));
  const stat = (slug_, k, v, d) => h("a", { class: "stat", href: "#" + slug_ },
    h("span", { class: "stat-k" }, k), h("span", { class: "stat-v" }, v), h("span", { class: "stat-d" }, d));
  return [
    h("header", { class: "hero" },
      h("p", { class: "eyebrow" }, `Finite-state phonology · ${words.length} words · ${tongues(DATA.languages)} languages`),
      h("h1", { tabindex: "-1" }, "How sound settles into grammar"),
      h("p", { class: "thesis" }, "Most formal linguistics assumes a language’s sound categories are pre-installed—selected from a universal menu. This site tests another picture: competing sound rules run on finite memory, history and speech physics create contrasts, and compression decides which layers survive."),
      h("div", { class: "pillars", role: "navigation", "aria-label": "Sequence of the argument" },
        pillar("step-1", "01–02 · MEMORY", "Competing rules, finite states", "Strict rankings can demand endless counting; rational weights keep local grammars finite-state."),
        pillar("step-3", "03–04 · LAYERS & BITS", "Tiers that pay their rent", "Parallel sound layers make long-range patterns local—and Minimum Description Length replaces a preset feature menu."),
        pillar("step-5", "05–06 · SEDIMENT", "History, not root hardcodes", "Active phonetic difference leaves settled strata behind, echoing Deleuze and Guattari—checked by finite memory.")),
      h("p", { class: "cue" }, "Read in order from 01 below—no linguistics required—or click any card to jump ahead.")),
    h("div", { class: "body guide" },
      stage("step-1", "01", "Unwritten computation", "You resolve competing sound rules without knowing it",
        h("p", {}, "Start with something you already do. Here is one ", say("wug"), ". Now there are two of them. There are two… Say it aloud. Then do the same with one ", say("blick"), ", and with one ", say("niss"), "."),
        h("p", {}, "If you speak English you probably said ", say("wug-z"), ", ", say("blick-s"), ", and ", say("niss-iz"), " (with the short vowel of ", say("bit"), "). Three different endings, on words you had never met. In 1958 Jean Berko tried made-up words on children of four to seven; they mostly managed the first two kinds, while ", say("-iz"), " was still hard for them. Because you had never heard those plurals, you were not repeating them—you were working them out with an unwritten ", h("b", {}, "grammar"), " of sound (", h("b", {}, "phonology"), ")."),
        h("p", {}, "Suppose the plural ending starts out as ", say("z"), ", as in ", say("bees"), ". Put a finger on your throat and say ", say("zzz"), ", then ", say("sss"), ". The first buzzes (", h("b", {}, "voiced"), "); the second does not (", h("b", {}, "voiceless"), "). Likewise ", say("b, d, g"), " buzz and ", say("p, t, k"), " do not. Now suppose four ", h("b", {}, "constraints"), "—not step-by-step instructions, just goals the output tries to meet (elsewhere on this site we often just call them rules)—govern the result:"),
        h("ul", {}, PLURAL.rules.map((r, i) => h("li", {}, h("b", {}, r.name + "."), " ", i === 0 ? "Two hissing sounds (s or z, and in full English sh, ch, j, zh too) may not stand side by side." : r.about))),
        h("p", {}, "The first two care about how the result sounds; the last two protect what you started with. In ", say("cat-z"), ", ", say("t"), " does not buzz and ", say("z"), " does, so you cannot satisfy all four. In 1993 Alan Prince and Paul Smolensky proposed ", h("b", {}, "Optimality Theory (OT)"), ": rank the constraints strictly, compare competing pronunciations (", h("b", {}, "candidates"), ") from the top constraint down, and let the last survivor win—whatever it breaks further down."),
        h("p", {}, "Try it. Look at all three words, then move a rule up and see how the language changes."),
        plural3(),
        h("h3", {}, "Who decided the order—and can’t you explain anything?"),
        h("p", {}, `The words did. Of the ${all.length} ways to order these four rules, ${english} give English (among the three candidates listed per word). Yet picking the order cannot produce any pattern you please: three words with three candidates each allow ${conceivable} conceivable outcomes, and all ${all.length} orders yield only ${patterns.size} of them. No order gives `, say("cat-iz"), " together with ", say("bus-s"), "—the first needs “Change nothing” above “Add nothing”, and the second needs the reverse."),
        h("p", { class: "muted" }, "Small slice of English: the ", say("n"), " of ", say("dance"), " buzzes beside ", say("s"), " without trouble, and we leave out dropping sounds or changing the noun stem."),
        deeper("Go deeper: How OT compares languages, and what came before 1993",
          h("p", {}, "Optimality Theory’s boldest idea about why languages differ is that they can want the same things and rank them differently. Take two constraints: no buzzing consonant at the end of a word, and change nothing."),
          table(["More important", "Word", "Starts as", "Comes out as"], [
            ["No buzz at the end", ["German ", say("Rad"), ", “wheel”"], ["d, which returns in the plural ", say("Räder"), ", “wheels”"], ["t. It sounds just like ", say("Rat"), ", “advice”"]],
            ["Change nothing", ["English ", say("rod")], "d", ["d. It may fade a little, but it does not turn into ", say("rot")]],
          ]),
          h("p", {}, "The strongest version says every language shares the very same universal list of constraints and learns only their order. Each grammar on this site has its own constraint list, and Steps 03–06 ask whether a preset universal list is needed at all."),
          h("p", {}, "Before 1993, phonologists mostly wrote step-by-step rewrite rules: first insert ", say("i"), " between hisses; second turn ", say("z"), " into ", say("s"), " after a voiceless sound. Swap the steps and ", say("bus"), " becomes ", say("bus-is"), ". In 1970 Charles Kisseberth showed that in Yawelmani (a Yokuts language of California), several separate rewrite rules all conspired to avoid the same consonant clusters, with nothing in the rules stating that shared goal. OT turns the goals themselves into constraints."),
          h("p", {}, "Plain OT did not win on every point. Sometimes a later change hides the reason for an earlier one (opacity): many Americans keep the vowel of ", say("writer"), " shorter than in ", say("rider"), ", as before the ", say("t"), " of ", say("write"), ", even though that ", say("t"), " has become a quick ", say("d"), "-like tap sounding like the ", say("d"), " in ", say("rider"), ". Step-by-step rules describe that easily; plain OT has a hard time with it."))),

      stage("step-2", "02", "The finite-memory cliff", "Strict rankings can count forever; rational weights stay bounded",
        h("p", {}, "A real grammar evaluates candidates for words of any length—and strict ranking is not the only way to score them. You can assign numerical ", h("b", {}, "weights"), " (more points for important rules, lowest total score wins). That older rival is ", h("b", {}, "Harmonic Grammar (HG)"), ". The difference is whether small costs can add up to outvote a bigger one."),
        h("p", {}, "In Paraguayan Guarani, ", say("aipytyvõ"), " (“I help”) is stressed on the last syllable. Only that final vowel starts out ", h("b", {}, "nasal"), " (air through the nose); the earlier syllables start out ", h("b", {}, "oral"), ". Yet nasality spreads leftward across the word, nasalizing the vowels and voiced sounds while voiceless ", say("p"), " and ", say("t"), " let it pass through."),
        worked(),
        h("p", {}, "Charge more for spreading and weights get this word right too. Yet fix any finite weights, and a long enough word will pile up enough cheap marks to outvote a dear constraint—something a strict ranking never allows."),
        h("p", { class: "muted" }, "This word does not settle the contest. A grammar of Guarani reports that nasality is not heard further than three syllables back, which counts against our unbounded ranking; plain local weights collapse all-or-nothing on long words rather than stopping at three."),
        h("p", {}, "Strict ranking avoids being outvoted, at a computational price: it can demand endless counting. Imagine two ", h("b", {}, "strictly local"), " constraints—inspecting only a fixed window of adjacent sounds: neighbouring vowels should match, ranked strictly above changing as few vowels as possible. Compare strict ranking against weights of 3 for a mismatch and 1 for a change:"),
        table(["Starts as", "By rank", "By points"], ["aaaaaiiii", "aaaaiiiii"].map((w) => [[...w].join(" "), levelled(w), levelled(w, 3)]), "vowels"),
        h("p", {}, "By rank, all vowels must match, so the winner changes whichever kind is in the minority. For any fixed memory budget, some word is too long to count. Most linguists doubt natural languages work like this, though Margit Bowler has argued that Warlpiri, in Australia, sometimes does."),
        h("p", {}, "A machine that reads a word left to right and writes an output using a fixed number of memory states, independent of word length, is a ", h("b", {}, "finite-state"), " transducer—which is where ", h("b", {}, "fsot"), " (finite-state optimality theory) gets its name. Ranking and weighting face a real trade-off:"),
        h("ul", {},
          h("li", {}, h("b", {}, "Weights (Harmonic Grammar)."), " Because a mismatch has a fixed price, a left-to-right machine tracking rival endings only ever needs to remember the cost gap between them up to a fixed cap. When the weights are whole numbers or fractions (rational weights), the gaps inside that cap form a finite grid—so every strictly local weighted grammar compiles to a finite-state transducer (", go("claim-c-002", "claim C-002"), ")."),
          h("li", {}, h("b", {}, "Strict rankings (Optimality Theory)."), " Local constraints can break finite memory (majority rule, ", go("claim-c-001", "C-001"), "), yet particular real ranked grammars still run on fixed memory—and handle unbounded directional spreading where local fixed weights give up. Our ranked tone-spreading grammars for Tsonga (915 states, ", go("claim-c-006", "C-006"), ") and Copperbelt Bemba (150 states, ", go("claim-c-007", "C-007"), ") are both finite-state.")),
        deeper("Go deeper: The mathematics of the finite-state boundary",
          h("ul", {},
            h("li", {}, h("b", {}, "Lexicographic and scale-free (C-008)."), " In mathematical terms, strict OT is lexicographic minimization over a vector of violation counts. Among monotone, non-negative additive orders on violation vectors, strict rankings are uniquely the orders that never change if you rescale any single constraint’s counts by a positive integer (", go("claim-c-008", "C-008"), ", following Fishburn 1975 and related to Magri 2026). That is why lower marks can never gang up—and why relative cost gaps can grow without bound."),
            h("li", {}, h("b", {}, "Rational weights are the exact cut-off (C-010)."), " Over a finite-state space of edits with non-negative costs and no cost-free insertion cycles, an additive scoring order with at least one positive-cost constraint guarantees every strictly local grammar is finite-state if and only if its finitely generated ordered cost group is isomorphic to (ℤ, +, <)—discrete, with a smallest positive step, and with no infinite hierarchy of levels (", go("claim-c-010", "C-010"), "). Strict rankings fail by building an infinite hierarchy; ", h("i", {}, "irrational"), " weight ratios like 1 : √2 keep cost gaps bounded yet can pack infinitely many distinct gaps densely inside that interval, breaking finite memory."),
            h("li", {}, h("b", {}, "Size and locality limits (C-003, C-004)."), " Finite-state does not mean small: a family of strictly local weighted grammars (weights 3 and 1, banning patterns of length ", h("i", {}, "p"), ") has a constraint machine of 2", h("i", {}, "p"), " − 1 states, yet every transducer for its optimal map needs at least 2", h("sup", {}, h("i", {}, "p"), "−1"), " states (", go("claim-c-004", "C-004"), "). Dropping locality breaks weights too: a single three-state non-local constraint lets Harmonic Grammar count (", go("claim-c-003", "C-003"), ").")))),

      stage("step-3", "03", "Parallel layers", "Words act like layered graphs, not flat strings—and that opens a trap",
        h("p", {}, "Open the ", go("words", "Words"), " tab and you will not see flat strings of letters. Each word is drawn as parallel layers—linguists call them ", h("b", {}, "tiers"), "—pinned to a shared timeline of syllables or beats (moras), with a 3D view of pages hinged on a spine."),
        h("p", {}, "Real sound patterns routinely skip over intervening material. In Finnish, front vowels (", say("ä, ö, y"), ") and back vowels (", say("a, o, u"), ") avoid mixing across a word regardless of how many consonants—or neutral vowels ", say("i, e"), "—sit between them. In Tsonga, a high tone spreads across syllables until a buzzing stop or fricative like ", say("b, d, g, z"), " (a voiced obstruent) or a breathy consonant stops it. In Kinyarwanda, a tone shifts leftward while tracking which word-piece (", h("b", {}, "morpheme"), ", like a root or suffix) it belongs to."),
        h("p", {}, `Our database holds ${words.length} words from ${tongues(DATA.languages)} languages (${DATA.languages.length} word lists, since Tlingit has two disagreeing sources). Strip away every layer except the single target layer being altered (called the `, h("b", {}, "surface tier"), " on this site—for example, tone alone without consonants or morphemes), and check whether words with different outcomes collapse into identical inputs. In 7 of the 12 lists, any single-output grammar that sees only that target layer must get words wrong (", go("choice-tiers", "tier deletion test"), "). Extra conditioning information—voicing, stress, morpheme class—is forced by the data."),
        h("p", {}, "Organising that information into parallel tiers turns long-distance dependencies into local ones on their own layer. A finite-state machine reads one vertical slice of all tiers per time-slot, and even when a tier skips empty slots, cutting a word severs at most one link per tier. So our finite-state theorem carries over to multi-tier graphs for finite-state (including tier-local) constraints with ", h("b", {}, "bounded carry-over"), ": splicing a suffix from one candidate onto another for the same input adds at most a fixed number of violations relative to the two halves (", go("claim-c-005", "C-005"), ")."),
        h("p", {}, "Now the trap. Any finite-state pattern can be made strictly local on a graph by cheating: pre-run the machine on the input and write its memory state onto a new input tier (or enforce a state trace as a hard rule). Checking whether (previous state, symbol, next state) is legal then looks only at two neighbours. So “it is local on some tier” says nothing at all unless something limits which tiers you may posit.")),

      stage("step-4", "04", "Paying rent in bits", "Minimum Description Length replaces a hardcoded universal menu",
        h("p", {}, "There are two ways to stop theories from inventing arbitrary categories."),
        h("p", {}, "The first fixes a universal menu at the start. Distinctive-feature phonology (Jakobson, Fant, and Halle 1952; Chomsky and Halle 1968) posited a universal table of phonetically grounded binary features (", h("code", {}, "[±voice]"), ", ", h("code", {}, "[±nasal]"), ", ", h("code", {}, "[±back]"), "); classic OT posited a universal inventory of constraints. In that picture, a language’s sound categories come pre-installed—selected like switches from a universal inventory rather than grown over time. (Within phonology, Larry Hyman, Juliette Blevins, and Jeff Mielke have long argued that sound categories emerge from phonetics and history instead.)"),
        h("p", {}, "The second—the one this site tests—is ", h("b", {}, "Minimum Description Length (MDL)"), ", called ", h("b", {}, "economy"), " on the other tabs (", go("note-economy", "who judges the grammars?"), "). Instead of hardcoding a preset inventory of tiers and features, fix one explicit yardstick: count everything you have to write down, in ", h("b", {}, "bits"), " (yes-or-no answers)—the grammar’s tiers, labels, states, and constraints, plus the cost of encoding the words (and any exceptions) given that grammar—and prefer the shortest total. (This descends from Chomsky’s 1950s simplicity metric, formalized for vowel tiers by Goldsmith and Riggle 2012 and for OT by Rasin and Katzir 2016.)"),
        h("div", { class: "stats" },
          stat("choice-finnish", "Finnish harmony · 91,636 words", "67 → 33,529 bits", "Front/back vowel tier cost vs. saved over an adjacent-letter bigram baseline."),
          stat("choice-aga", "Kinyarwanda -aga · 94 verbs", "12–19 vs. 41–56", "Tagging the ending -aga beats listing the 4 missed verbs as exceptions."),
          stat("choice-ranking", "Ranking vs. weights · 7 grammars", "Killed", "Weights take fewer bits to pick out than rankings in Tsonga and Tlingit.")),
        h("p", {}, "In Finnish (separate from the benchmark), the vowel layer overwhelms any encoding choice—even with borrowed words and glued-together compounds creating 14,900 surface clashes. In Kinyarwanda, tagging ", say("-aga"), " pays the bits to spell the morpheme and still beats listing exceptions (though on small lists, ranges of tens of bits are suggestive rather than code-invariant)."),
        h("p", {}, "The same measurements also show what MDL does ", h("i", {}, "not"), " settle:"),
        h("ul", {},
          h("li", {}, h("b", {}, "Distinctions win; representations often tie."), " In Finnish, a flat three-state machine remembering the last vowel makes the exact same predictions and costs only 101 bits more in model length (0.3% of the gain, inside encoding choices). In Kinyarwanda, tagging ", say("-aga"), " (12–19 bits) overlaps with counting suffix moras in states (15–52 bits). Economy cleanly separates real distinctions from noise, but often cannot tell a tier from states or a lexical mark."),
          h("li", {}, h("b", {}, "Ranking vs. weights was killed."), " We guessed MDL might explain strict ranking if a fitting ranking took fewer bits to pick out (−log₂ of the share that fits) than fitting weights. Testing seven benchmark grammars killed that guess (", go("choice-ranking", "see the numbers"), "): when ganging up helps, a larger share of weightings fit than rankings do."),
          h("li", {}, h("b", {}, "Not assumption-free."), " The coding language still sets the exchange rate between a label and a state. MDL removes a hardcoded menu of features, not all inductive bias."))),

      stage("step-5", "05", "Historical sediment", "Compression only filters; history supplies the differences",
        h("p", {}, "Economy filters; it does not create. Counting bits only sees today’s words and asks what compresses them. If tiers and sound features are not switched on from a universal language inventory, something else has to supply the raw distinctions: history and the physics of speech."),
        h("p", {}, "Look at ", h("b", {}, "Tsua"), ", a click language of Botswana (", go("choice-tsua", "why ‘moon’ keeps its high tone"), "). Normally, voiced clicks in Tsua lower a following high tone. Yet “moon” starts with the exact same voiced click as “chest” today and keeps its high tone. On Timothy Mathes’s (2014) reconstruction, “moon” once began with a ", h("i", {}, "nasal"), " click—still heard in sister languages Gǀui and Kua—which did not lower tone:"),
        table(["Related (Gǀui, Kua)", "Modern Tsua", "Meaning", "What happened"], [
          [h("span", { class: "ipa" }, "ŋǁóē"), h("span", { class: "ipa" }, "ɡǁóē"), "moon", "Nasal click merged into voiced click; high tone survived."],
          [h("span", { class: "ipa" }, "ɡǁuu"), h("span", { class: "ipa" }, "ɡǁuu"), "chest", "Voiced click lowered the following tone as usual."],
        ]),
        h("p", {}, "The consonant contrast vanished, yet the tonal split outlived it (", h("b", {}, "phonologization"), "). Now price what a modern learner should store across 212 Tsua stems (41 unlowered). Every analysis pays the same bits to mark which stems resist lowering, so they differ only in rule overhead. Keeping a vanished starting nasal plus a rule to erase it loses by 12–30 bits across two encoding schemes—an information-theoretic cousin of Paul Kiparsky’s (1968) case against phantom underlying segments. Storing a tone or a plain lexical mark wins (they tie). History lays down the difference; economy keeps only the residue that pays for itself.")),

      stage("step-6", "06", "The philosophical stake", "Active difference, strata, and the pursuit of a chromatic linguistics",
        h("p", {}, "This is why the work of ", h("b", {}, "Gilles Deleuze and Félix Guattari"), " (", h("i", {}, "Difference and Repetition"), "; ", h("i", {}, "A Thousand Plateaus"), ") gives sharp edges to what is happening here. Formal phonology often begins from a preset table of static binary switches (", h("code", {}, "[±voice]"), ", ", h("code", {}, "[±nasal]"), ") checked off from a universal inventory. Deleuze flips that order: static oppositions are the cooled-down residue of active difference—live phonetic and historical forces pulling sounds apart, like voicing dragging pitch down, neighbouring sounds bleeding into each other, or consonants merging. In ", h("i", {}, "A Thousand Plateaus"), ", Deleuze and Guattari call settled layers ", h("b", {}, "strata"), ". Put tiers and MDL beside that image and the division of labour is plain: the measure (compression) is general, but the categories are not. Features, marks, and tiers emerge as historical sediment, kept only while they pay their rent in bits."),
        h("p", {}, "In ", h("i", {}, "Postulates of Linguistics"), ", they go further—rejecting tree-like models built on hardcoded universal constants at the root and calling for a ", h("b", {}, "chromatic linguistics"), " of continuous variation, more pitch glide than pre-fretted keyboard. ", h("code", {}, "fsot"), " walks partway toward that pursuit and runs into an instructive mathematical wall. Dropping preset feature inventories lets historical variation supply a language’s categories, and moving from strict rankings to Harmonic Grammar lets pressures trade off instead of dominating absolutely. Yet our models are already discrete and symbolic, and ", go("claim-c-010", "claim C-010"), " adds a second, structural echo: even inside a discrete grammar, letting trade-off weights vary continuously (irrational ratios) can break finite memory over arbitrarily long words. Fixed memory forces any single finite-state grammar’s weights onto discrete rational ratios."),
        h("p", {}, "Deleuze and Guattari would still object. ", h("i", {}, "A Thousand Plateaus"), " attacks Chomsky’s formal linguistics and formal rule-systems alike, while MDL here descends from Chomsky’s own 1950s simplicity metric (", go("note-chomsky", "Chomsky is still right"), "): we keep his scoreboard while questioning the preset inventory. And this reading is a philosophical lens and research programme, not a theorem—as Step 04 showed, MDL often ties between tiers, states, and plain marks. For the closer reading of Deleuze, Guattari, and Saussure, see ", go("note-deleuze", "What Deleuze and Guattari have to do with it"), ".")),

      h("h2", {}, "What is proved, what is measured, and what is open?"),
      table(["", ""], [
        ["Long known", "Optimality Theory and Harmonic Grammar; that strict ranking can demand unbounded counting (Frank & Satta 1998); autosegmental tiers; arguments against phantom underlying segments (Kiparsky 1968); phonologization and emergent-feature arguments (Hyman, Blevins, Mielke); scoring grammars by description length (Goldsmith & Riggle 2012; Rasin & Katzir 2016)."],
        ["Proved here", ["Rational-weight HG is the exact finite-state zone for strictly local grammars (", go("claim-c-002", "C-002"), ", ", go("claim-c-010", "C-010"), "); tier-local HG with bounded carry-over stays finite-state (", go("claim-c-005", "C-005"), "); finite-state transducers can still grow exponentially in pattern length (", go("claim-c-004", "C-004"), "); our ranked Tsonga and Bemba grammars are finite-state (", go("claim-c-006", "C-006"), ", ", go("claim-c-007", "C-007"), "). Each proof has been reviewed once by a fresh AI reader; none has been refereed by a person."]],
        ["Measured here", [`${words.length} words from ${tongues(DATA.languages)} languages (${DATA.languages.length} word lists), copied from published sources and coded by us; ${built.length} grammars for ${tongues(built.map((g) => g.lang))} of those languages and ${grammars.length - built.length} made-up ones to test claims; tier-deletion lower bounds (`, go("choice-tiers", "deletion test"), "); and separate MDL counts for ", go("choice-finnish", "Finnish"), ", ", go("choice-aga", "Kinyarwanda"), ", ", go("choice-tsua", "Tsua"), ", and ", go("choice-ranking", "ranking vs. weights"), "."]],
        ["Not shown", "That our grammars predict anything. They were written by hand with the words in view, so a good fit only shows that the rules hang together. Nor do we know whether real speakers rank or add up, whether MDL uniquely chooses tiers over states, or whether innate phonological universals exist—the emergent-strata picture is a working programme, not a theorem."],
      ]),

      h("h2", {}, "Where next?"),
      why([[go("note-reading", next("reading").title), next("reading").hook], [go("words", "Browse the words"), "Real words, with their layers in 3D and the candidates each one beat."], [go("choices", "Browse the MDL choices"), "Bit-length comparisons on Finnish, Kinyarwanda, Tsua, tiers, and ranking vs. weights."], [go("note-economy", next("economy").title), next("economy").hook], [go("note-machines", next("machines").title), next("machines").hook]]),
      h("h3", {}, "Arguments, once you know your way around"),
      why(["models", "chomsky", "deleuze"].map((id) => [go("note-" + id, next(id).title), next(id).hook])),
      further([
        { title: "Jean Berko 1958, the study with wugs", url: "https://doi.org/10.1080/00437956.1958.11659661" },
        { title: "Optimality Theory, an overview", url: "https://en.wikipedia.org/wiki/Optimality_theory" },
        { title: "German Rad and Rat, and other final consonants that stop buzzing", url: "https://en.wikipedia.org/wiki/Final-obstruent_devoicing" },
        { title: "Eric Baković 2011, on changes whose reasons are hidden", url: "https://linguistics.ucla.edu/people/hayes/201A/BakovicOnOpacity2011.pdf" },
        { title: "Andrew Lamont 2021, on rankings that have to count", url: "https://www.cambridge.org/core/product/FED28F38483DEEA3ADA5160048297D2F/core-reader" },
        { title: "Goldsmith and Riggle 2012, pricing a vowel harmony tier in bits", url: "https://sites.socsci.uci.edu/~rfutrell/teaching/itl-davis/readings/goldsmith2012information.pdf" },
        { title: "Rasin and Katzir 2016, scoring Optimality Theory grammars by description length", url: "https://dspace.mit.edu/handle/1721.1/106917" },
        { title: "Timothy Mathes 2014, on Tsua tone and lost nasals", url: "https://www.isca-archive.org/tal_2014/mathes14_tal.pdf" },
      ]),
    )];
}

// ---- lists

const fold = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const by = (items, group) => { const out = new Map(); for (const i of items) { const k = group(i); if (!out.has(k)) out.set(k, []); out.get(k).push(i); } return out; };
const select = (name, options, keep) => ({ name, options, keep });

const SECTIONS = [
  { id: "start", name: "Guide", items: [{ slug: "start", title: "Start here" }, ...notes], draw: (x) => (x.slug === "start" ? start() : noteRecord(x)), cols: ["Page"], row: (x) => [x.title], sub: (x) => x.hook },
  {
    id: "words", name: "Words", items: words, draw: wordRecord, group: (f) => f.lang.name,
    cols: ["Word", "Layers", "Verdict"], row: (f) => [f.gloss, f.stuck && f.stuck.length ? ">" + Object.keys(f.lang.tiers).length : f.layers || "", f.fit === "Not judged" ? h("span", { class: "muted" }, "None") : badge(f.fit)], sub: (f) => arrows(f.printed), ipa: true,
    text: (f) => `${f.id} ${f.gloss} ${f.printed} ${f.lang.name}`,
    filters: [
      select("Language", DATA.languages.map((l) => [l.name, l.name]), (f, v) => f.lang.name === v),
      select("Verdict", [["Right", "Right"], ["Wrong", "Wrong"], ["Not judged", "Not judged"]], (f, v) => f.fit === v),
      select("Layers", [["1", "1"], ["2", "2"], ["3", "3"], ["x", "Never enough"]], (f, v) => (v === "x" ? !!(f.stuck && f.stuck.length) : String(f.layers) === v)),
      select("Shows", Object.entries(KINDS), (f, v) => f.kind === v),
    ],
  },
  { id: "grammars", name: "Grammars", items: grammars, draw: grammarRecord, group: (g) => (g.run ? "Real languages" : "Made up, to test claims"), cols: ["Grammar", "Fit"], row: (g) => [g.title, g.run ? `${g.judged.length - g.run.misses.length}/${g.judged.length}` : ""], sub: (g) => plural(g.rules.length, "rule"), text: (g) => g.title + g.about },
  { id: "rules", name: "Rules", items: rules, draw: ruleRecord, group: (r) => r.grammar.title, cols: ["Rule", "Rank", "Settles"], row: (r) => [ruleName(r.name), r.rank, r.grammar.run ? r.decides.length : ""], text: (r) => `${r.name} ${ruleName(r.name)} ${r.about} ${r.grammar.title}` },
  { id: "choices", name: "Choices", items: choices, draw: choiceRecord, cols: ["Choice", "Status"], row: (c) => [c.title, badge(title(c.status))], sub: (c) => c.verdict },
  { id: "claims", name: "Claims", items: claims, draw: claimRecord, cols: ["Claim", "Proof"], row: (c) => [c.plain, badge(title(c.status))], sub: (c) => c.id, text: (c) => c.id + c.title + c.plain },
  { id: "sources", name: "Sources", items: sources, draw: sourceRecord, group: (x) => (x.lang ? "Word lists" : "Literature"), cols: ["Source"], row: (x) => [x.name], sub: (x) => x.sub },
];
const places = new Map(SECTIONS.flatMap((section) => section.items.map((item) => [item.slug, { section, item }])));

const index = document.querySelector(".index"), pane = document.querySelector(".record"), nav = document.querySelector(".bar nav");
nav.append(...SECTIONS.map((x) => h("a", { href: "#" + x.id, "data-id": x.id }, x.name, x.id === "start" ? null : h("span", {}, x.items.length))));

let current = { section: null, slug: null, tab: null };
function list(section) {
  const state = { text: "", picks: {} }, holder = h("div", { class: "rows" }), count = h("p", { class: "count", "aria-live": "polite" });
  const paint = () => {
    const q = fold(state.text), kept = section.items.filter((i) => (!q || fold(section.text ? section.text(i) : section.row(i)[0]).includes(q))
      && (section.filters || []).every((f) => !state.picks[f.name] || f.keep(i, state.picks[f.name])));
    count.textContent = kept.length === section.items.length ? plural(kept.length, "record") : `${kept.length} of ${section.items.length} records`;
    const groups = section.group ? by(kept, section.group) : new Map([["", kept]]);
    holder.replaceChildren(kept.length ? h("table", {}, h("thead", {}, h("tr", {}, section.cols.map((c) => h("th", { scope: "col" }, c)))),
      [...groups].map(([name, items]) => h("tbody", {}, name ? h("tr", { class: "group" }, h("th", { colspan: section.cols.length, scope: "rowgroup" }, name)) : null,
        items.map((i) => { const [first, ...rest] = section.row(i); return h("tr", { "data-slug": i.slug, "aria-current": i.slug === current.slug && "true" },
          h("td", {}, h("a", { href: "#" + i.slug }, first), section.sub && section.sub(i) ? h("small", { class: section.ipa ? "ipa" : "" }, section.sub(i)) : null), rest.map((v) => h("td", {}, v))); }))))
      : h("p", { class: "none" }, "No record matches. ", h("button", { class: "pill", onclick: () => { index.replaceChildren(...list(section)); index.querySelector("input").focus(); } }, "Clear the filters")));
  };
  paint();
  // Arrow keys move through the rows. Enter opens one, since each is a link.
  holder.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    const all = [...holder.querySelectorAll("a")], to = all[all.indexOf(document.activeElement) + (e.key === "ArrowDown" ? 1 : -1)];
    if (to) { e.preventDefault(); to.focus(); }
  });
  return [section.items.length > 8 || section.filters ? h("div", { class: "tools" },
    h("input", { type: "search", "aria-label": `Search ${section.name.toLowerCase()}`, placeholder: `Search ${section.name.toLowerCase()}`, oninput: (e) => { state.text = e.target.value; paint(); } }),
    (section.filters || []).map((f) => h("select", { "aria-label": f.name, onchange: (e) => { state.picks[f.name] = e.target.value; paint(); } }, h("option", { value: "" }, `${f.name}: all`), f.options.map(([v, t]) => h("option", { value: v }, t)))), count) : null, holder];
}

const mark = (el, on) => on ? el.setAttribute("aria-current", "true") : el.removeAttribute("aria-current");

// Opening a record from the list keeps the focus in the list, so the arrow keys go on from there, and keeps the open tab.
function route() {
  let [address, tab, extra] = location.hash.slice(1).split("--");
  const section = SECTIONS.find((x) => x.id === address && address !== "start"), found = places.get(address || "start");
  const at = section ? { section, item: section.items[0] } : found || { section: SECTIONS[0], item: null };
  const moved = current.slug !== null, same = at.item && current.slug === at.item.slug, sameSection = current.section === at.section;
  const browsing = index.contains(document.activeElement);
  if (browsing && sameSection && !section && !tab && current.tab) { tab = current.tab; history.replaceState(null, "", `#${address}--${tab}`); }
  current = { section: at.section, slug: at.item && at.item.slug, tab };
  document.body.dataset.screen = section ? "list" : "record";
  for (const a of nav.children) mark(a, a.dataset.id === at.section.id);
  if (!sameSection) { index.replaceChildren(...list(at.section).filter(Boolean)); index.scrollTop = 0; }
  for (const row of index.querySelectorAll("[data-slug]")) {
    const on = row.dataset.slug === current.slug;
    mark(row, on);
    if (on && !same) row.scrollIntoView({ block: "nearest" });
  }
  const back = h("a", { class: "back", href: "#" + (at.section.id === "start" ? "start" : at.section.id) }, at.section.id === "start" ? "Start here" : `All ${at.section.name.toLowerCase()}`);
  pane.replaceChildren(...[current.slug === "start" ? null : back, ...(at.item ? at.section.draw(at.item, tab, extra) : [
    h("h1", { tabindex: "-1" }, "No such record"), h("p", {}, `Nothing here has the address “${address}”. It may have been renamed since the link was made. Look for it under `, go("words", "Words"), " or go to the ", go("start", "guide"), "."),
  ])].filter(Boolean).flat());
  const name = pane.querySelector("h1");
  document.title = name.textContent;
  if (!same) { pane.scrollTop = 0; scrollTo(0, 0); if (moved && !section && !(browsing && sameSection && index.offsetParent)) name.focus({ preventScroll: true }); }
  else if (tab) { const t = pane.querySelector(".tabs [aria-current]"); if (t) t.focus({ preventScroll: true }); }
}
addEventListener("hashchange", route);
route();
