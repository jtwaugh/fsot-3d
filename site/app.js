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
// A capital first letter, except on a file's name.
const title = (word) => /^\w+\.py\b/.test(word) ? word : word[0].toUpperCase() + word.slice(1);

function external(url, text) {
  return /^https?:\/\//.test(url) ? h("a", { href: url, target: "_blank", rel: "noreferrer" }, text) : text;
}
// The part of markdown used in lit/, the notes and the proofs: links, code, bold and italics. A star after a letter,
// as in q*, is a star.
function markdown(text) {
  return text.split(/(\[[^\]]+\]\([^)\s]+\)|`[^`]+`|\*\*[^*]+\*\*|\w\*(?!\*)|\*[^\s*](?:[^*]*[^\s*])?\*(?!\w))/).map((part) => {
    const a = part.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (a) return a[2][0] === "#" ? h("a", { href: a[2] }, a[1]) : external(a[2], a[1]);
    if (/^\*[^*]+\*$/.test(part)) return h("i", {}, markdown(part.slice(1, -1)));
    if (/^`.+`$/.test(part)) return h("code", {}, part.slice(1, -1));
    if (/^\*\*.+\*\*$/.test(part)) return h("strong", {}, markdown(part.slice(2, -2)));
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

// ---- architecture diagram & stratigraphic deposit column

function architectureDiagram() {
  const arrowTip = (x, y, deg = 0) => s("path", { d: "M0 0L-7 -3.5L-7 3.5Z", class: "tip", transform: `translate(${x} ${y}) rotate(${deg})` });
  const linkBox = (href, cls, x, y, w, hi, head, sub) => s("a", { href: "#" + href, class: "arch-node" },
    s("rect", { class: cls, x, y, width: w, height: hi, rx: 5 }),
    s("text", { class: "arch-th", x: x + w / 2, y: y + 19 }, head),
    s("text", { class: "arch-ts", x: x + w / 2, y: y + 39 }, sub));
  const sideBox = (x, y, w, hi, head, lines) => s("g", {},
    s("rect", { class: "arch-box", x, y, width: w, height: hi, rx: 5 }),
    s("text", { class: "arch-th", x: x + w / 2, y: y + 24 }, head),
    ...lines.map((t, i) => s("text", { class: "arch-ts", x: x + w / 2, y: y + 46 + i * 17 }, t)));
  const conn = (x1, x2, y) => s("g", {}, s("line", { class: "arch-arr", x1, y1: y, x2: x2 - 6, y2: y }), arrowTip(x2, y));
  const up = (x, y1, y2) => s("g", {}, s("line", { class: "arch-arr", x1: x, y1, x2: x, y2: y2 + 6 }), arrowTip(x, y2, -90));
  return h("figure", {},
    s("svg", { class: "arch-svg", viewBox: "0 0 680 468", role: "img", "aria-label": "Six stacked layers of fsot, from Evidence at the bottom up through Engine, Grammars and Checker, Measure, Account, to Site at the top. Solid green layers are deposited over time; dashed purple layers are fixed in form. A loop of agents and a person on the left writes to Evidence, Grammars and Account, and each writes to a Log on the right." },
      linkBox("start", "arch-box", 180, 18, 320, 56, "Site", "Built, never edited by hand"),
      linkBox("note-architecture", "arch-dep", 180, 94, 320, 56, "Account", "What a constraint may be"),
      linkBox("comparisons", "arch-fix", 180, 170, 320, 56, "Measure", "Every rule priced in bits"),
      linkBox("grammars", "arch-dep", 180, 246, 154, 56, "Grammars", "Rivals kept"),
      linkBox("claims", "arch-fix", 346, 246, 154, 56, "Checker", "Written twice"),
      linkBox("claims", "arch-fix", 180, 322, 320, 56, "Engine", "Ranking, weights, finite memory"),
      linkBox("languages", "arch-dep", 180, 398, 320, 56, "Evidence", "Published forms, by source"),
      sideBox(24, 94, 118, 360, "Loop", ["Agents and", "a person", "enter, fit,", "audit, price"]),
      sideBox(538, 18, 118, 436, "Log", ["Dated, killed,", "dropped —", "only grows"]),
      conn(142, 178, 122), conn(142, 178, 274), conn(142, 178, 426),
      conn(500, 536, 122), conn(500, 536, 274), conn(500, 536, 426),
      up(340, 398, 380), up(257, 322, 304), up(423, 322, 304),
      up(257, 246, 228), up(423, 246, 228), up(340, 170, 152), up(340, 94, 76)),
    h("figcaption", {}, "Click any layer to jump to its records. Solid green layers are deposited over time; dashed purple layers are fixed in form."));
}

function depositColumn() {
  const all = DATA.deposits || [];
  if (!all.length) return null;
  const box = h("div", {});
  let onlyRepairs = false;
  const paint = () => {
    const shown = onlyRepairs ? all.filter((d) => d.kind !== "initial") : all;
    box.replaceChildren(
      h("div", { class: "row", role: "group", "aria-label": "Filter deposits" },
        [["All deposits (" + all.length + ")", false], ["Repairs & rivals (" + all.filter((d) => d.kind !== "initial").length + ")", true]].map(([label, on]) =>
          h("button", { class: "pill", "aria-pressed": String(onlyRepairs === on), onclick: () => { onlyRepairs = on; paint(); } }, label))),
      table(["Date", "Source", "Deposit", "Kind", "What put it there"], shown.map((d) => [
        h("code", {}, d.date),
        languages[d.language] ? go(slug("source", d.language), languages[d.language].name) : d.language,
        [h("code", {}, d.name), h("small", {}, d.item_type)],
        h("span", { class: `dep-tag ${d.kind}` }, d.kind),
        d.why,
      ])));
  };
  paint();
  return [h("h2", {}, "Stratigraphic deposit column"), h("p", { class: "muted" }, "Every modelled tier and constraint with the date it entered the repository and the forms or source that forced it."), box];
}

// ---- addresses

// Every record has a plain address, such as #word-tsonga-16a, and may add a part of its page: #word-tsonga-16a--why.
// A section's address may add filters: #words--language-tsonga--verdict-wrong.
// Only letters, digits and hyphens, because a published page passes nothing else on.
const slug = (...parts) => parts.join("-").replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "");
const ruleName = (name) => title(name.replace(/_/g, " ")).replace(/\bocp\b/gi, "OCP");
const go = (address, ...kids) => h("a", { href: "#" + address }, ...kids);
const badge = (word) => h("span", { class: `badge ${slug(word).toLowerCase()}` }, MARKS[word.toLowerCase()] || "", word);
// Records are typed with ->, which reads better as an arrow.
const arrows = (text) => text.replace(/->/g, "→");
const UNDECIDED = "Right, reason undecided";
const MARKS = { right: "✓ ", [UNDECIDED.toLowerCase()]: "✓ ", wrong: "✕ ", killed: "✕ " };
const cap = (list, word = "and") => (list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + ` ${word} ` + list.at(-1));

// ---- the records, joined up once

const KINDS = { applies: "The change happens", blocked: "Something blocks the change", control: "No change expected" };
const LAYERS = { short: "More than we have", alone: "Nothing to compare" };
const languages = Object.fromEntries(DATA.languages.map((l) => [l.id, l]));
const words = [], grammars = [], rules = [];
// Words that several grammars get right for different reasons, and that the grammar without those reasons misses.
const isUndecided = (f) => !!f.lang.undecided && f.lang.undecided.words.includes(f.id);
for (const lang of DATA.languages) {
  // The grammar with the fewest misses speaks for the language in lists.
  lang.best = [...lang.analyses].sort((a, b) => a.misses.length - b.misses.length)[0];
  for (const f of lang.forms) {
    f.lang = lang;
    // What the other words show about the layers this one needs. A word with no other to compare shows nothing.
    f.layers = !f.need ? null : f.stuck.length ? "short" : !f.rivals.length && !f.alike ? "alone" : 1 + f.need[0].length;
    f.fit = !f.input || !lang.best ? "Not judged" : lang.best.misses.includes(f.id) ? "Wrong" : isUndecided(f) ? UNDECIDED : "Right";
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
    return Object.assign(c, { grammar: g, rank: k + 1, slug: slug("rule", g.id, name), decides: [], excludes: [] });
  });
  for (const f of g.judged) {
    const rows = f.tableaux[g.analysis], other = runnerUp(rows);
    if (other) g.rules[firstDifference(rows[0].profile, other.profile)].decides.push(f);
    // The rules that knock out at least one candidate, whether or not it is the runner-up.
    for (const k of new Set(rows.slice(1).map((r) => firstDifference(rows[0].profile, r.profile)))) if (k >= 0) g.rules[k].excludes.push(f);
  }
  grammars.push(g);
  rules.push(...g.rules);
}
// Real languages first, the worst fit first, with rivals side by side.
const missRate = (g) => (g.run ? g.run.misses.length / g.judged.length : -1), worst = (g) => Math.max(...grammars.filter((o) => (g.lang ? o.lang === g.lang : o === g)).map(missRate));
grammars.splice(0, grammars.length, ...grammars.map((g) => [worst(g), missRate(g), g]).sort((a, b) => b[0] - a[0] || (a[2].lang === b[2].lang ? b[1] - a[1] : 0)).map((x) => x[2]));
const claims = Object.entries(DATA.claims).map(([id, c]) => ({ id, slug: slug("claim", id.toLowerCase()), ...c }));
const choices = DATA.choices.map((c) => ({ ...c, slug: slug("choice", c.id) }));
const notes = DATA.notes.map((n) => ({ ...n, slug: slug("note", n.id) }));
const sources = [
  ...DATA.languages.map((l) => ({ slug: slug("source", l.id), name: l.name, sub: l.publications.map((p) => p.name).join("; "), lang: l })),
  { slug: "source-novelty", name: "What is new, and what is known", sub: "Each claim beside the closest published result", table: DATA.novelty },
  { slug: "source-background", name: "Background results", sub: "Published work the claims rest on", table: DATA.background },
  { slug: "source-candidates", name: "Languages considered", sub: "Candidates for the word lists", table: DATA.candidates },
];

// ---- drawing in three dimensions

// The timeline is a rod and each layer is a page hinged on it. Drawn only when something changes.
const TURN = { yaw: -0.48, pitch: 0.28, roll: 0.18, zoom: 1, output: true, hide: false };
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
const TONES = { H: "high pitch", L: "low pitch", M: "mid pitch", DH: "depressed (lowered) high pitch", HM: "pitch falling from high to mid", ML: "pitch falling from mid to low", MLM: "pitch dipping to low", MHM: "pitch peaking at high" };
const SUFFIXES = { o: "suffix ending in a vowel", c: "suffix ending in a consonant" };
const LABELS = {
  tone: TONES, stress: { S: "stressed" }, nasal: { N: "nasal" }, onset: { M: "starts with a nasal consonant" },
  syllable: { s: "start of a syllable" }, word: { w: "start of a word" }, phrase: { p: "start of a phrase" }, domain: { d: "start of a domain" },
  "copperbelt-bemba iphrase": { i: "start of an intonational phrase" },
  "copperbelt-bemba noun": { n: "noun not built from a verb" },
  "kinyarwanda morph": { neg: "negative", inf: "infinitive", sm: "subject marker", tm: "tense marker", om: "object marker", root: "verb root", suf: "suffix" },
  "kinyarwanda marker": { aga: "the ending -aga", focus: "tense marker of a focused past" },
  "tlingit morph": { b: "stem that gives up its high tone to a suffix", n: "any other stem", ...SUFFIXES },
  "tlingit-dictionary morph": { b: "stem that gives up its high tone to a suffix", n: "stem that keeps its high tone", ...SUFFIXES },
  "tsonga laryngeal": { V: "voiced stop", B: "breathy consonant", A: "aspirated consonant" },
  "tsua onset": { V: "voiced obstruent or click", N: "surviving nasal click" },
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
      return h("tr", { class: `${k ? "" : row.attested ? "winner" : "winner missed"} ${k === view.candidate ? "chosen" : ""}` },
        h("th", { scope: "row" }, h("button", { "aria-pressed": String(k === view.candidate), onclick: () => pick(k) },
          h("span", { class: "cand" }, names[k].slice(0, 2).join(" or "))),
        h("small", {}, [k ? "" : row.attested ? "Winner" : "Winner, but not the source’s form", names[k].length > 2 ? `and ${names[k].length - 2} more, tied` : ties > names[k].length ? `${ties} ways to link it, tied` : "", row.attested ? "Matches the source" : ""].filter(Boolean).join(". "))),
        row.profile.map((n, i) => h("td", { class: fatal >= 0 && i > fatal ? "past" : i === fatal ? "fatal" : n ? "" : "zero" }, n, i === fatal ? h("b", {}, "!") : "")));
    }))));
}

// Why a wrong word is wrong. The rows hold every candidate that wins under some order of the rules.
function failure(g, rows) {
  const source = rows.find((r) => r.attested);
  if (!source) return "No order of these rules gives that form, so the fault is in the rules and not in their order.";
  const k = firstDifference(rows[0].profile, source.profile), times = (n) => (n === 0 ? "never" : n === 1 ? "once" : `${n} times`);
  return ["Another order would give that form for this word, but here ", go(g.rules[k].slug, ruleName(g.rules[k].name)), ` prefers the wrong one. The source’s form breaks that rule ${times(source.profile[k])}, and the wrong winner ${times(rows[0].profile[k])}.`];
}

function verdictPart(f, wanted) {
  const options = grammars.filter((g) => g.lang === f.lang && f.tableaux[g.analysis]);
  if (!options.length) return h("p", {}, `No grammar has been written for ${f.lang.name}, so nothing has judged this word.`);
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
      !right ? failure(g, rows) : rule ? ["The rule that settles it is ", go(rule.slug, ruleName(rule.name)), `. The runner-up breaks it ${other.profile[rule.rank - 1] === 1 ? "once" : other.profile[rule.rank - 1] + " times"}, and the winner ${rows[0].profile[rule.rank - 1] ? "fewer" : "never"}${rows[0].profile[rule.rank - 1] ? "" : " does"}.`] : "Only one candidate can win under any ranking, so no rule has to choose."),
    right && isUndecided(f) ? [h("p", {}, h("b", {}, "Right, reason undecided. "), undecidedText(f.lang)[0]), h("p", {}, go(`${g.slug}--misses`, "What would decide it"))] : null,
    h("p", { class: "key" }, "How to read this: rules run from left to right, most important first. A number is how often a candidate breaks a rule. ", h("b", {}, "!"), " marks the break that knocks a candidate out, and nothing in the shaded cells after it matters. Pick a candidate to draw it."),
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
function structurePart(f, extra) {
  if (extra === "3d") { view.solid = true; keepState(f.slug + "--structure"); }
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
    box, f.note ? h("p", {}, h("b", {}, "Our note. "), f.note) : null, h("p", { class: "muted" }, HOW[f.how] || `Only the label on each ${f.lang.slot} is known here, so links in the output are not grouped.`),
  ];
}

function whyPart(f) {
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
        rivals.map((r) => { const its = rows(r); return h("tr", {}, h("th", { scope: "row" }, go(r.slug, r.gloss), h("small", {}, r.id)), h("td", {}, r.target.map((v) => v || "·").join(" ")),
          h("td", {}, cap(extra.filter((t) => its[t] !== mine[t])) || "nothing")); })))) : null,
    h("p", { class: "muted" }, "The count is a lower limit. It holds for the words entered, as we coded them. ", go("choice-tiers", "The same test for whole languages"), "."),
  ];
}

// The publication a word was copied from. A list with several has the key of each at the start of its ids.
const publication = (f) => f.lang.publications.find((p) => !p.key || f.id.startsWith(p.key + "-"));
const cite = (f) => `${publication(f).name}, ${publication(f).unit} ${f.page}`;

// A language can have more than one word list, as Tlingit does.
const tongues = (langs) => new Set(langs.map((l) => l.name.split(",")[0].replace(/ \(.*/, ""))).size;

// ---- records

// A record: heading, status, a grid of fields, and a body.
function record({ name, ipa, lead, badges = [], fields = [], body }) {
  return [
    h("header", {}, badges.length ? h("p", { class: "badges" }, badges.map(badge)) : null,
      h("h1", { tabindex: "-1" }, name), ipa ? h("p", { class: "ipa" }, ipa) : null, lead ? h("p", { class: "lead" }, lead) : null),
    fields.length ? h("dl", { class: "fields" }, fields.filter(Boolean).map(([k, v]) => h("div", {}, h("dt", {}, k), h("dd", {}, v)))) : null,
    h("div", { class: "body" }, body),
  ];
}
const prose = (text) => text.trim().split(/\n\n+/).map((p) => h("p", {}, markdown(p)));
const further = (links) => (links && links.length ? [h("h2", {}, "Read further"), h("ul", {}, links.map((l) => h("li", {}, external(l.url, l.title))))] : null);
const wordTable = (list, last) => h("div", { class: "scroll" }, h("table", {}, h("tbody", {}, list.map((f) => h("tr", {},
  h("th", { scope: "row" }, go(f.slug, f.gloss)), h("td", { class: "ipa" }, arrows(f.printed)), last ? h("td", {}, last(f)) : null)))));

// A word's page answers four questions in turn. Each part has an address, such as #word-tsonga-16a--why.
const part = (id, heading, ...kids) => h("section", { class: "stage", id: "at-" + id, tabindex: "-1" }, h("h2", {}, heading), ...kids);
function wordRecord(f, open, extra) {
  const judged = grammars.filter((g) => g.lang === f.lang && f.tableaux && f.tableaux[g.analysis]);
  const layers = f.layers && (LAYERS[f.layers] || `At least ${f.layers} of ${Object.keys(f.lang.tiers).length}`);
  return record({
    name: title(f.gloss), ipa: arrows(f.printed),
    fields: [
      ["Language", go(slug("source", f.lang.id), f.lang.name)],
      ["What it shows", KINDS[f.kind] || title(f.kind)],
      ["Verdict", judged.length ? judged.map((g) => h("div", {}, h("a", { href: `#${f.slug}--verdict--${slug(g.analysis)}` }, badge(g.run.misses.includes(f.id) ? "Wrong" : isUndecided(f) ? UNDECIDED : "Right"), judged.length > 1 ? " " + ruleName(g.analysis) : ""))) : "Not judged"],
      ["Layers needed", layers ? go(f.slug + "--why", layers) : "Not compared"],
    ],
    body: [
      f.input ? [
        part("structure", "What happens to the word", structurePart(f, open === "structure" && extra)),
        part("verdict", "What our grammar picks", verdictPart(f, open === "verdict" && extra)),
        part("why", "Which layers a rule must see", whyPart(f)),
      ] : [h("p", {}, `This word is recorded, but not drawn, judged or compared with the others. The format does not cover ${cap(f.needs, "or")} yet.`), f.note ? h("p", {}, h("b", {}, "Our note. "), f.note) : null],
      part("source", "Where it comes from", h("p", {}, cite(f), `. Number ${f.id}.`), h("p", {}, linkify(publication(f).text)), h("p", {}, go(slug("source", f.lang.id), `All words from ${f.lang.name}`))),
    ],
  });
}

function fitText(g) { return `${g.judged.length - g.run.misses.length} of ${g.judged.length} right`; }
const memoryClaims = (g) => claims.filter((c) => c.id === g.claim || (g.language === "tsonga" && c.id === "C-006"));
// Label patterns lined up slot by slot, the source's first. Slots where a later row departs from it are marked.
const lineup = (rows) => h("div", { class: "scroll" }, h("table", { class: "lineup" }, h("tbody", {}, rows.map(([name, labels]) =>
  h("tr", {}, h("th", { scope: "row" }, name), labels.map((v, i) => h("td", { class: v === rows[0][1][i] ? "" : "off" }, v || "·")))))));
const picked = (g, f) => surfaceLabels(g.lang, f.tableaux[g.analysis][0].outputs[0]);
const verdictLink = (g, f) => go(`${f.slug}--verdict--${slug(g.analysis)}`, title(f.gloss));
// The only language with rival reasons so far is Kinyarwanda, so the wording is about its rules.
const REASONS = { aga: "the ending -aga", "suffix-length": "the length of the suffixes", tense: "the tense" };
const undecidedText = (lang) => {
  const u = lang.undecided, link = (id) => go(grammars.find((g) => g.lang === lang && g.analysis === id).slug, REASONS[id]);
  return [[`${title(["", "one", "two", "three", "four"][u.rivals.length] || String(u.rivals.length))} rules give all ${lang.forms.length} forms. They disagree about why the high tone stays short in ${u.words.length} of them: `, link(u.rivals[0]), ", ", link(u.rivals[1]), " or ", link(u.rivals[2]), ". Our data can’t tell them apart."]];
};
const splitOf = (lang, a, b) => lang.undecided && lang.undecided.pairs.find((p) => p.rivals.includes(a) && p.rivals.includes(b));
// The verb that would decide between two rivals, or why none would.
function splitPart(lang, a, b) {
  const u = lang.undecided, { verb } = splitOf(lang, a, b);
  if (!verb) return h("p", {}, `No verb in the tenses we have separates ${REASONS[a]} from ${REASONS[b]}. `,
    u.never.some((n) => n.includes(a) && n.includes(b)) ? "Where the root has a high tone, the tenses that end in -aga are exactly the two focused pasts, so by our reasoning, which nobody else has checked yet, a longer verb would not help either. Two speakers could follow different rules and never notice. Only indirect evidence could decide, such as made-up words, children’s mistakes or related dialects." : `We tried ${u.tried}, up to ${u.largest} beats long.`);
  const groups = new Map();
  for (const n of u.rivals) { const k = verb.tones[n].join(" or "); groups.set(k, [...(groups.get(k) || []), n]); }
  return [
    h("p", {}, "A speaker could decide between ", REASONS[a], " and ", REASONS[b], " by saying this verb: ", h("span", { class: "ipa" }, verb.printed), "."),
    lineup([...groups].map(([k, names]) => [title(cap(names.map((n) => REASONS[n]), "or")), k.split(" ").map((t) => (t === "." ? null : t))])),
    h("p", { class: "muted" }, `It is the shortest of the ${u.tried} verbs we built from parts of the ones we have. No source gives it, and it may need sound changes we have not made.`),
  ];
}
function undecidedPart(g) {
  const u = g.lang.undecided, named = [...new Set([...u.pairs.filter((p) => p.verb).slice(0, 1), ...u.pairs.filter((p) => !p.verb)])];
  return [
    h("p", {}, undecidedText(g.lang)[0]),
    h("ul", {}, u.words.map((id) => h("li", {}, verdictLink(g, wordOf(g.lang.id, id))))),
    named.map((p) => splitPart(g.lang, ...p.rivals)),
  ];
}
function missesPart(g) {
  const open = g.lang.undecided, rival = open && open.rivals.includes(g.analysis);
  const wrong = g.judged.filter((f) => g.run.misses.includes(f.id)), clash = g.run.conflict.map((id) => wordOf(g.lang.id, id));
  if (!wrong.length) return [h("p", {}, `None. All ${g.judged.length} come out as the source prints them.`), rival ? [h("h3", {}, "Right, but the reason is undecided"), undecidedPart(g)] : null];
  const [reachable, never] = [true, false].map((want) => wrong.filter((f) => f.tableaux[g.analysis].some((r) => r.attested) === want));
  const show = (list, why) => h("ul", { class: "misses" }, list.map((f) => h("li", {}, h("h4", {}, verdictLink(g, f)),
    lineup([["Source", f.target], ["Ours", picked(g, f)]]), h("div", {}, why ? h("p", {}, why(f)) : null, f.note ? h("p", { class: "muted" }, "Our note. ", f.note) : null))));
  const weighed = choices.filter((c) => c.words.some((w) => wrong.some((f) => w === `${g.lang.id}/${f.id}`)));
  return [
    open && g.analysis === open.base ? h("p", {}, undecidedText(g.lang)[0]) : null,
    weighed.map((c) => h("p", {}, "Ways to fix these are weighed up in ", go(c.slug, c.title), ".")),
    never.length ? [h("h3", {}, "No order of these rules gives the source’s form"), h("p", {}, "The fault is in the rules themselves, not in their order."), show(never)] : null,
    reachable.length ? [h("h3", {}, "Another order would give the source’s form"),
      h("p", {}, clash.length > 1 ? ["Reordering cannot fix everything, though. No order gets ", clash.flatMap((f, i) => [i ? (i === clash.length - 1 ? " and " : ", ") : "", verdictLink(g, f)]), " right together."] : clash.length ? "Each of these could be fixed alone by reordering, though no order gets every word right." : "One order gets every word right."),
      show(reachable, (f) => failure(g, f.tableaux[g.analysis]).slice(1))] : null,
  ];
}
// Two grammars for the same words, a column each: only the rules and the words on which they part.
const rivalsOf = (g) => (g.run ? grammars.filter((o) => o.lang === g.lang && o.run && o !== g) : []);
function rivalPart(a, b) {
  const names = [...new Set([...a.rules, ...b.rules].map((r) => r.name))], find = (g, n) => g.rules.find((r) => r.name === n);
  // Its place among the rules both have, so that an extra rule on top moves nothing.
  const place = (g, o, n) => g.rules.filter((r) => find(o, r.name)).findIndex((r) => r.name === n);
  const moved = (n) => find(a, n) && find(b, n) && place(a, b, n) !== place(b, a, n);
  const apart = names.filter((n) => !find(a, n) || !find(b, n) || moved(n) || find(a, n).about !== find(b, n).about);
  const cell = (g, n) => { const r = find(g, n); return r ? [go(r.slug, r.about), moved(n) ? h("small", {}, `Rank ${r.rank}`) : null] : "Not in this grammar"; };
  const outputs = (g, f) => f.tableaux[g.analysis][0].outputs.map((o) => JSON.stringify((o.tiers[g.lang.surface] || []).map((e) => e.slice(0, 3)))).sort().join();
  const both = a.judged.filter((f) => b.judged.includes(f)), differ = both.filter((f) => outputs(a, f) !== outputs(b, f));
  const mark = (g, f) => [ruleName(g.analysis), g.run.misses.includes(f.id) ? " ✕" : " ✓", h("span", { class: "sr" }, g.run.misses.includes(f.id) ? " wrong" : " right")];
  return [
    h("p", {}, `They share ${names.length - apart.length} of ${names.length} rules${names.some(moved) ? "" : ", and rank them all in the same order"}. They differ on ${apart.length === 1 ? "this one" : `these ${apart.length}`}.`),
    table(["", ...[a, b].map((g) => (g === a ? ruleName(g.analysis) + " (this one)" : go(g.slug, ruleName(g.analysis))))],
      [["Fit", fitText(a), fitText(b)], ...apart.map((n) => [ruleName(n), cell(a, n), cell(b, n)])], "prose versus"),
    differ.length ? [h("h3", {}, `The ${differ.length === 1 ? "word" : `${differ.length} words`} on which they disagree`),
      h("ul", { class: "misses" }, differ.map((f) => h("li", {}, h("h4", {}, verdictLink(a, f)), lineup([["Source", f.target], [mark(a, f), picked(a, f)], [mark(b, f), picked(b, f)]]), f.note ? h("p", { class: "muted" }, "Our note. ", f.note) : null)))] : null,
    h("p", { class: "muted" }, `They pick the same form for the other ${both.length - differ.length} words, so ${differ.length ? `only ${differ.length === 1 ? "this word tells" : "these words tell"} them apart` : "no word here tells them apart"}.`),
    !differ.length && splitOf(a.lang, a.analysis, b.analysis) ? splitPart(a.lang, a.analysis, b.analysis) : null,
  ];
}
// A grammar's page starts where it fails. Each part has an address, such as #grammar-kinyarwanda-owned--misses.
function grammarRecord(g) {
  const claim = memoryClaims(g), rivals = rivalsOf(g), wrong = new Set(g.run ? g.run.misses : []);
  return record({
    name: g.title, lead: g.about,
    fields: [
      g.lang ? ["Language", go(slug("source", g.lang.id), g.lang.name)] : ["Language", g.origin === "thesis" ? "Not tied to a word list" : "Made up, to test a claim"],
      g.run ? ["Fit", [fitText(g), rivals.map((o) => h("div", {}, go(`${g.slug}--rival`, `Compare with ${ruleName(o.analysis).toLowerCase()}`)))]] : null,
      ["Runs on a fixed memory?", claim.length ? claim.map((c) => h("div", {}, go(c.slug, c.plain))) : "Not shown for this grammar"],
      ["Where it came from", g.lang ? "Written by hand, mostly with these words in view. The fit is a check that the rules are consistent, not a prediction." : g.origin === "thesis" ? "James Waugh’s 2018 thesis" : "Written by hand, to test a claim"],
    ],
    body: [
      g.run ? part("misses", "Words it gets wrong", missesPart(g)) : null,
      rivals.length ? part("rival", rivals.length > 1 ? "Beside its rivals" : "Beside its rival", rivals.map((o) => [rivals.length > 1 ? h("h3", {}, ruleName(o.analysis)) : null, rivalPart(g, o)])) : null,
      part("rules", "Rules in order", h("p", {}, "Most important first. A lower rule matters only when every rule above it is tied.", g.run ? " A rule rules a candidate out when it is the highest rule on which that candidate does worse than the winner. It settles a word when that candidate is the runner-up." : ""),
        h("div", { class: "scroll" }, h("table", { class: "ranking" }, h("thead", {}, h("tr", {}, ["", "Rule", ...(g.run ? ["Words where it rules a candidate out", "Words it settles", "Deposited"] : [])].map((t) => h("th", { scope: "col" }, t)))),
          h("tbody", {}, g.rules.map((r) => h("tr", {}, h("td", { class: "n" }, r.rank), h("th", { scope: "row" }, go(r.slug, ruleName(r.name)), h("small", {}, r.about)), g.run ? [h("td", { class: "n" }, r.excludes.length), h("td", { class: "n" }, r.decides.length), h("td", {}, r.deposit ? [h("span", { class: `dep-tag ${r.deposit.kind}` }, r.deposit.date), h("small", {}, r.deposit.why)] : "")] : null))))),
        g.forbidden && g.forbidden.length ? h("p", {}, "Outputs may not contain: ", h("code", {}, g.forbidden.join("  "))) : null),
      g.run ? part("words", "Every word it judges", h("p", {}, "How often each winner breaks each rule."),
        h("div", { class: "scroll" }, h("table", { class: "tableau" }, h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Word"), g.rules.map((r) => h("th", { scope: "col" }, go(r.slug, ruleName(r.name)))))),
          h("tbody", {}, [...g.judged].sort((x, y) => wrong.has(y.id) - wrong.has(x.id)).map((f) => h("tr", {}, h("th", { scope: "row" }, verdictLink(g, f), wrong.has(f.id) ? h("small", {}, "✕ Wrong winner") : null),
            f.tableaux[g.analysis][0].profile.map((n) => h("td", { class: n ? "" : "zero" }, n)))))))) : null,
    ],
  });
}
function ruleRecord(c) {
  const g = c.grammar;
  return record({
    name: ruleName(c.name), lead: c.about,
    fields: [["Grammar", go(g.slug, g.title)], ["Rank", [`${c.rank} of ${g.rules.length}. `, go("rules", "Compare rules")]], g.run ? ["Words where it rules a candidate out", c.excludes.length] : null, g.run ? ["Words it settles", c.decides.length] : null, ["Name in the code", h("code", {}, c.name)]],
    body: [
      c.machine ? [h("h2", {}, "The machine that checks it"),
        h("p", {}, c.reads ? `It reads the ${cap(c.reads)} layer${c.reads.length > 1 ? "s" : ""} one slot at a time and remembers only which circle it is on. -H means the H started on an earlier slot. ` : "It reads the word one symbol at a time and remembers only which circle it is on. ",
          c.seesInput ? "(input H) means that an H in the input starts there. " : "", "A dashed arc marked ✱ counts one break."),
        machineGraph(c.machine), walker(c.machine)]
        : c.unbuilt ? h("p", { class: "muted" }, "The machine that checks this rule is too large to draw. It is worked out only where a word reaches it.")
        : [h("h2", {}, c.kind === "per slot" ? "Slots that break it" : "Changes it counts"), c.rows.flat(2).some((v) => /^-/.test(v)) ? h("p", { class: "muted" }, "-H means the H started on an earlier slot.") : null, slotTable(c)],
      g.run && !c.excludes.length ? h("p", { class: "muted" }, "It never rules a candidate out in these words: a higher rule always gets there first, or the candidates tie on it.") : null,
      c.excludes.length && !c.decides.length ? [h("h2", {}, "Words where it rules a candidate out"), h("p", { class: "muted" }, "The candidate is never the runner-up, so this rule settles none of them."), wordTable(c.excludes)] : null,
      c.decides.length ? [h("h2", {}, "Words it settles"), h("p", { class: "muted" }, "The highest rule on which the winner and the runner-up differ."), wordTable(c.decides.slice(0, 40)), c.decides.length > 40 ? h("p", { class: "muted" }, `And ${c.decides.length - 40} more, listed under the grammar.`) : null] : null,
    ],
  });
}

// Bars drawn inside a table, so that every number is also text. Every bar leaves the same room for its
// label, so a longer label never shortens a bar.
function bars(rows, unit, head, max = Math.max(...rows.map((r) => r.hi))) {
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
  if (c.codes) return c.codes.map((name, i) => [h("h3", {}, name), bars(c.options.map((o) => ({ ...o, lo: o.costs[i], hi: o.costs[i] })), c.unit, "Option", Math.max(...c.options.flatMap((o) => o.costs)))]);
  return bars(c.options, c.unit, "Option");
}
function choiceRecord(c) {
  return record({
    name: c.title, badges: [title(c.status)], lead: c.question,
    fields: [["Verdict", c.verdict], ["Counted in", c.unit], ["Worked out in", h("code", {}, c.source)]],
    body: [choiceFigure(c), prose(c.body), c.words.length ? [h("h2", {}, "The words in question"), wordTable(c.words.map((w) => wordOf(...w.split("/"))))] : null, further(c.links)],
  });
}

// How far each claim has got. Not a tick: that means a grammar got a word right.
const checked = (c) => (c.status === "reviewed" ? "AI-checked once" : c.proof ? "Unchecked proof" : "Sketch only");
const trust = (c) => (c.status === "reviewed" ? "The proof has been checked once, by a fresh AI reader. No person has refereed it."
  : `${c.proof ? "Our proof is written out" : "We have only a short argument, not a written-out proof"}. No fresh AI reader has checked it, and no person has refereed it.`);
const pairs = (list) => h("dl", { class: "pairs" }, list.map(([k, v]) => h("div", {}, h("dt", {}, markdown(k)), h("dd", {}, markdown(v)))));
const proofBlock = ([kind, x]) => kind === "heading" ? h("h3", {}, markdown(x)) : kind === "table" ? plainTable(x)
  : kind === "formula" ? h("p", { class: "formula" }, markdown(x)) : kind === "p" ? h("p", {}, markdown(x)) : h(kind, {}, x.map((t) => h("li", {}, markdown(t))));
// A claim's page: what is said, what it needs, why it holds, where it stops. Each part has an address, such as #claim-c-002--proof.
function claimRecord(c) {
  const used = grammars.filter((g) => g.claim === c.id);
  return record({
    name: c.plain, badges: [c.status === "draft" ? `Draft ${c.kind}` : title(c.kind), checked(c)],
    fields: [["Number", c.id], ["Technical title", c.title], ["How far to trust it", trust(c)], ["Proof", go(c.slug + (c.proof ? "--proof" : "--argument"), c.proof ? "Read it in full" : "Read the sketch")]],
    body: [
      part("statement", "Exact statement", h("p", {}, markdown(c.statement))),
      part("assumes", "What it assumes", h("p", { class: "muted" }, "Under each assumption, the step of the proof that uses it."),
        pairs(c.hypotheses.map((x) => [title(x.text), title(x.used_in)]))),
      part("argument", "The proof in short", h("p", {}, markdown(c.argument)),
        h("p", { class: "muted" }, c.proof ? go(c.slug + "--proof", "Read the full proof") : "This is all we have written down.")),
      part("caveats", "Limits and caveats",
        c.notes ? h("p", {}, markdown(c.notes)) : null,
        c.outside_test ? [h("h3", {}, "Outside the assumptions"), h("p", {}, markdown(c.outside_test))] : null,
        c.unvaried ? [h("h3", {}, "What the tests never varied"), h("ul", {}, c.unvaried.map((x) => h("li", {}, markdown(title(x)))))] : null),
      part("tests", "Attempts to break it", c.tests.map((t) => [
        h("h3", {}, t.result === "null" ? "No counterexample" : title(String(t.result)), h("small", {}, ` ${t.date}`)), h("p", {}, markdown(title(t.tested))),
        pairs([["Largest size tried", title(t.tested_to)], ["Smallest size where a failure could show", title(t.violation_from)]])])),
      part("readers", "Who has checked it", c.reviews.length ? c.reviews.map((r) => [h("h3", {}, title(r.by), h("small", {}, ` ${r.date}`)), h("p", {}, markdown(r.result))])
        : h("p", {}, "Nobody yet, neither a person nor a fresh AI reader.")),
      part("novelty", "How new it is", h("p", {}, markdown(title(c.novelty))), h("p", {}, go("source-novelty", "Closest published results"))),
      used.length ? part("grammars", "Grammars that show it", h("ul", {}, used.map((g) => h("li", {}, go(g.slug, g.title))))) : null,
      c.proof ? part("proof", "Full proof", c.proof.map(proofBlock)) : null],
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

function exceptionPriceTable() {
  return [
    table(["Uyghur grammar (69 forms, 62 roots)", "Rules & labels", "Missed", "Miss bits (k = 1)", "Total (k = 1)", "Total (k = 2)", "Total (k = 10)", "At 20 bits/miss"], [
      ["No harmony at all (G0)", "57", "33", "130", h("b", {}, "187"), "317", "1,357", "717"],
      ["Harmony over heard vowels (G1)", "82", "20", "108", "190", h("b", {}, "298"), "1,162", "482"],
      [go("grammar-uyghur-input-trigger", "input-trigger, as listed (G2)"), "203", "10", "65", "267*", "333", "853", "403"],
      ["13-root label + 3 constraints (G3)", "337", "0", "6", "343", "349", h("b", {}, "397"), h("b", {}, "337")],
    ]),
    h("p", { class: "key" }, "Bold marks the shortest total in each column. G1 beats G0 above k = 1.14×; G3 beats G1 above k = 2.50× (token repetition) or 13.4 bits/miss. *203 + 65 rounds to 267 from unrounded floats. Full formula table and sources in ", h("code", {}, "lit/exception-price.md"), "."),
  ];
}

const noteRecord = (n) => record({
  name: n.title, badges: [title(n.kind)],
  body: [n.id === "architecture" ? architectureDiagram() : n.id === "exception-price" ? exceptionPriceTable() : null, prose(n.body), n.id === "architecture" ? depositColumn() : null, further(n.links)],
});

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
  return [box, h("p", { class: "key" }, "Highlighted syllables are nasal. ", g.rules.length > use.length ? "The full grammar also has a rule spreading nasality from nasal consonants, which this word does not contain. " : "", go(f.slug, "Open this word’s record"), ".")];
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
// The Guide's steps, each with its own address. The element's id differs from the address (at-step-1 for
// #step-1), so that the browser does not scroll by itself before route() has saved the old position.
const STEPS = [["step-1", "Unwritten computation"], ["step-2", "The finite-memory cliff"], ["step-3", "Multipartite tiers"],
  ["step-4", "Economy in bits"], ["step-5", "Historical sediment"], ["step-6", "The philosophical stake"], ["essays", "Essays"]];
const stage = (id, _num, heading, ...kids) => h("section", { class: "stage", id: "at-" + id, tabindex: "-1" },
  h("h2", {}, heading), ...kids);

function start() {
  const built = grammars.filter((g) => g.run);
  const all = orders(PLURAL.rules.map((_, i) => i)), patterns = new Set(all.map((o) => plurals(o).join())), conceivable = PLURAL.words.reduce((n, w) => n * w.candidates.length, 1);
  const english = all.filter((o) => plurals(o).join() === plurals(all[0]).join()).length;
  const tongueName = (l) => l.name.split(",")[0].replace(/ \(.*/, "");
  const modelledTongues = new Set(built.map((g) => tongueName(g.lang)));
  const unmodelledNames = [...new Set(DATA.languages.map(tongueName).filter((n) => !modelledTongues.has(n)))];
  const needExtra = DATA.deletions.filter((r) => r.alone > r.all).length;
  const next = (id) => notes.find((n) => n.id === id), why = (list) => h("dl", { class: "why" }, list.map(([link, text]) => [h("dt", {}, link), h("dd", {}, text)]));
  const ledgerItem = (slug_, k, v, d) => h("a", { href: "#" + slug_ },
    h("span", { class: "ledger-k" }, k), h("span", { class: "ledger-v" }, v), h("span", { class: "ledger-d" }, d));
  return [
    h("header", { class: "hero" },
      h("h1", { tabindex: "-1" }, "How sound settles into grammar"),
      h("p", { class: "thesis" }, "English speakers say ", say("cat-s"), ", ", say("dog-z"), " and ", say("bus-iz"), " without ever being taught the rule. Mainstream formal linguistics has long assumed that the categories behind such patterns come wired in, as a preset universal menu. ", h("b", {}, "This project tests an alternative:"), " history and the physics of speech generate sound differences, and a general compression principle keeps only the rules and layers that pay for themselves."),
      h("p", { class: "stakes" }, "Extending ", h("b", {}, "James Waugh’s 2018 thesis"), `, it brings together parallel sound layers that must earn their keep in bits, theorems on when weighted rules over those layers run on fixed memory, and a dated repository of ${words.length} real words across ${tongues(DATA.languages)} languages (`, go("word-paraguayan-guarani-CS23-14b--structure--3d", "inspect one in 3D"), ").")),
    h("div", { class: "body guide" },
      stage("step-1", "01", "You resolve competing sound rules without knowing it",
        h("p", {}, "Here is one ", say("wug"), ". Now there are two of them. There are two… Say it aloud. Then do the same with one ", say("blick"), ", and with one ", say("niss"), "."),
        h("p", {}, "If you speak English you probably said ", say("wug-z"), ", ", say("blick-s"), " and ", say("niss-iz"), " (with the short vowel of ", say("bit"), "): three different endings, on words you had never met. You were not repeating them from memory. You were working them out with an unwritten ", h("b", {}, "grammar"), " of sound (", h("b", {}, "phonology"), ")."),
        h("p", {}, "Suppose the ending is stored as ", say("z"), ", as in ", say("bees"), ". That stored form is the ", h("b", {}, "input"), " (or ", h("b", {}, "underlying form"), "), and what you say is the ", h("b", {}, "output"), ". Put a finger on your throat: ", say("zzz"), " buzzes (", h("b", {}, "voiced"), ") and ", say("sss"), " does not (", h("b", {}, "voiceless"), "). Likewise ", say("b, d, g"), " buzz and ", say("p, t, k"), " do not. Four goals, called ", h("b", {}, "constraints"), " or simply ", h("b", {}, "rules"), " on this site, pull on the result, and for ", say("cat"), " plus ", say("z"), " you cannot satisfy them all."),
        h("p", {}, "So rank them. Compare competing pronunciations (", h("b", {}, "candidates"), ") from the top rule down, and let the last survivor win, whatever it breaks further down. That is ", h("b", {}, "Optimality Theory (OT)"), ", proposed in 1993 by linguist Alan Prince and cognitive scientist Paul Smolensky. Look at all three words, then move a rule up and see how the language changes."),
        plural3(),
        h("h3", {}, "Who decided the order—and can’t you explain anything?"),
        h("p", {}, `The words did. Of the ${all.length} ways to order these four rules, ${english} give English (among the three candidates listed per word). Yet picking the order cannot produce any pattern you please: three words with three candidates each allow ${conceivable} conceivable outcomes, and all ${all.length} orders yield only ${patterns.size} of them. No order gives `, say("cat-iz"), " together with ", say("bus-s"), "—the first needs “Change nothing” above “Add nothing”, and the second needs the reverse."),
        h("p", { class: "muted" }, "This is a small slice of English. The hissing sounds in full also include sh, ch, j and the zh sound of ", say("measure"), "; the ", say("n"), " of ", say("dance"), " buzzes beside ", say("s"), " without trouble; and full OT compares every conceivable pronunciation, including ones that drop sounds or change the base noun (the stem)."),
        deeper("Go deeper: How OT compares languages, and what came before 1993",
          h("p", {}, "The made-up words come from psycholinguist Jean Berko, who in 1958 tested children of four to seven on words like these. They mostly managed the first two endings, while ", say("-iz"), " was still hard for them."),
          h("p", {}, "Optimality Theory’s boldest idea about why languages differ is that they can share the same goals and simply rank them differently. Take two constraints: no buzzing consonant at the end of a word, and change nothing."),
          table(["More important", "Word", "Starts as", "Comes out as"], [
            ["No buzz at the end", ["German ", say("Rad"), ", “wheel”"], ["d, which returns in the plural ", say("Räder"), " (“wheels”)"], ["t. It sounds just like ", say("Rat"), ", “advice”"]],
            ["Change nothing", ["English ", say("rod")], "d", ["d. That final d may fade a little, but the word does not turn into ", say("rot")]],
          ]),
          h("p", {}, "The strongest version of OT says every human language shares the exact same universal list of constraints and learns only their order. Each grammar on this site has its own hand-written list, and Steps 03–06 ask whether a preset universal list is needed at all."),
          h("p", {}, "Before 1993, phonologists mostly wrote step-by-step rewrite rules: first insert ", say("i"), " between hissing sounds; second turn ", say("z"), " into ", say("s"), " after a voiceless sound. Swap the steps and ", say("bus"), " becomes ", say("bus-is"), ". In 1970 phonologist Charles Kisseberth showed that in Yawelmani (a Yokuts language of California), several separate rewrite rules all conspired to avoid the same consonant clusters (groups of consonants standing side by side), with nothing in the rules stating that shared goal. OT turns the goals themselves into constraints."),
          h("p", {}, "This basic version of OT did not win on every point. Sometimes a later sound change hides the reason for an earlier one (opacity): many Americans keep the vowel of ", say("writer"), " shorter than in ", say("rider"), ", as before the ", say("t"), " of ", say("write"), ", even though that ", say("t"), " has become a quick ", say("d"), "-like tap sounding just like the ", say("d"), " in ", say("rider"), ". Step-by-step rules describe that easily; basic OT has a hard time with it."))),

      stage("step-2", "02", "Strict rankings can count forever; fractional weights stay bounded",
        h("p", {}, "Strict ranking is not the only way to score candidates. You can instead assign each constraint a numerical ", h("b", {}, "weight"), " (more points for important rules, lowest total score wins). That rival is ", h("b", {}, "Harmonic Grammar (HG)"), ". The crucial difference is whether several small rule breaks can add up to outvote a bigger one."),
        h("p", {}, "In Paraguayan Guarani, ", say("aipytyvõ"), " (", say("ai-py-ty-võ"), ", “I help”) has four syllables (here ", say("ai"), " is one syllable and ", say("y"), " is a vowel) and is stressed on the last one. Only that final vowel starts out ", h("b", {}, "nasal"), " (spoken with air flowing through the nose, marked by the ", h("code", {}, "~"), " on ", say("õ"), "); the earlier syllables start out ", h("b", {}, "oral"), " (air only through the mouth). Yet nasality spreads leftward across the word, nasalizing the vowels and buzzing consonants while voiceless ", say("p"), " and ", say("t"), " let it pass through."),
        worked(),
        h("p", {}, "Charge more points for failing to spread and weights get this word right too. Yet fix any finite weights, and a long enough word will pile up enough small changes to outweigh a higher-weighted spreading rule—something a strict ranking never allows."),
        h("p", { class: "muted" }, "This word alone does not settle the contest. A published reference description of Guarani reports that nasality is not heard further than three syllables back—which counts against our unbounded ranking—whereas fixed weights that check only neighbouring syllables eventually drop spreading altogether on long words rather than stopping at three, because stopping partway still pays the boundary penalty on top of the changes already made."),
        h("p", {}, "Strict ranking avoids being outvoted, at a computational price: it can demand endless counting. Imagine two ", h("b", {}, "strictly local"), " constraints—each inspecting only a tiny fixed window of adjacent sounds: neighbouring vowels should match, ranked strictly above changing as few vowels as possible. Compare strict ranking against weights of 3 points for a mismatch and 1 point for a change:"),
        table(["Starts as", "By rank", "By weights (3 vs. 1)"], ["aaaaaiiii", "aaaaiiiii"].map((w) => [[...w].join(" "), levelled(w), levelled(w, 3)]), "vowels"),
        h("p", {}, "Under strict ranking, all vowels must match, so the winner changes whichever vowel is in the minority. To know which vowel is in the minority, a reader must keep a running tally that can grow as large as the word itself—so for any fixed memory budget, some word is too long to count. Most linguists doubt natural languages work like this, though linguist Margit Bowler has argued that Warlpiri, an Indigenous language of Australia, sometimes picks the majority vowel across a word."),
        h("p", {}, "A machine that reads a word once from left to right and writes an output using a fixed number of memory ", h("b", {}, "states"), " (distinct situations it can tell apart—a light switch has two), regardless of word length, is a ", h("b", {}, "finite-state transducer"), "—which is where ", h("b", {}, "fsot"), " (finite-state optimality theory) gets its name. On this site, numbered ", h("b", {}, "Claims"), " record our mathematical results, each marked with how far its proof has been checked. They reveal a real trade-off between ranking and weighting:"),
        h("ul", {},
          h("li", {}, h("b", {}, "Weights (Harmonic Grammar)."), " Because a mismatch carries a fixed finite price, a left-to-right machine tracking rival partial outputs only ever needs to remember the score gap between them up to a fixed cap. When the weights are ", h("b", {}, "rational numbers"), "—whole numbers or exact fractions, not endless non-repeating decimals—the possible gaps inside that cap fall on a finite grid, so every strictly local weighted grammar compiles to a finite-state transducer (", go("claim-c-002", "Claim C-002"), ")."),
          h("li", {}, h("b", {}, "Strict rankings (Optimality Theory)."), " Local rules can break fixed memory (majority counting, ", go("claim-c-001", "Claim C-001"), "), yet particular real ranked grammars still run on it. In many languages a syllable’s ", h("b", {}, "tone"), " (its pitch height or melody) distinguishes words and spreads across neighbours. Two of our ranked tone grammars run on fixed memory: one for Tsonga, a Bantu language of southern Africa (915 states, ", go("claim-c-006", "Claim C-006"), "), and an earlier seven-rule version for Copperbelt Bemba, a Bantu language of Zambia (150 states on valid tone inputs, ", go("claim-c-007", "Claim C-007"), ").")),
        deeper("Go deeper: The mathematics of the finite-state boundary, and who worked on it",
          h("p", {}, "Mainstream phonology and OT largely set this computational question aside. Following Noam Chomsky’s 1965 split between a speaker’s idealized knowledge of language (competence) and the real-time mental processing that produces speech (performance), comparing infinitely many candidate pronunciations was treated as a clean abstraction rather than a machine that has to run. A smaller tradition grounded in formal-language theory (the mathematical study of string patterns and abstract machines) asked what those abstractions actually cost to compute: computational linguists Robert Frank and Giorgio Satta (1998) proved that simple ranked rules can outrun fixed memory; Jason Eisner and Jason Riggle built methods for compiling ranked grammars into finite-state machines when possible; and Jeffrey Heinz, Andrew Lamont, and Yiding Hao mapped which phonological patterns stay inside fixed memory and which break it."),
          h("ul", {},
            h("li", {}, h("b", {}, "Why strict rankings never let small costs gang up (C-008)."), " Both strict rankings and weighted sums are ", h("b", {}, "additive"), " across pieces of a word: when you join two word-halves together, each constraint’s violation counts simply add up. Under strict ranking, you compare those violation lists like words in a dictionary—first column first, second column only on ties (mathematicians call this ", h("i", {}, "lexicographic"), " order). Decision theorist Peter Fishburn (1975) proved that any consistent ranking of multi-part scores that never lets lower factors outvote higher ones must be a strict priority order; linguist Giorgio Magri (2026) recently classified every additive scoring rule for sound grammars that stays consistent when words are joined together, placing strict rankings and weighted sums inside one family. Inside that family, strict rankings are uniquely the rules where multiplying any single constraint’s violation counts by a positive whole number never changes which candidate wins (", go("claim-c-008", "Claim C-008"), "). That is why lower marks can never gang up—and why score gaps can grow without bound."),
            h("li", {}, h("b", {}, "Fractional weights are the exact cut-off (C-010)."), " Consider any fixed-memory rulebook of allowed sound changes where every change has a non-negative cost and the grammar cannot insert infinitely many sounds for free. An additive scoring rule guarantees that every strictly local grammar runs on fixed memory if and only if its scores can be written as whole-number multiples of one smallest positive unit—that is, rational weights (", go("claim-c-010", "Claim C-010"), "). Strict rankings break fixed memory by stacking an infinite hierarchy of incomparable levels; ", h("i", {}, "irrational"), " weight ratios like 1 : √2 keep score gaps inside a bounded interval yet can pack infinitely many distinct gap sizes into that interval, still breaking fixed memory."),
            h("li", {}, h("b", {}, "Size limits, non-local rules, and decidability (C-003, C-004, C-011)."), " Fixed memory does not guarantee a small machine: a family of strictly local weighted grammars (weights 3 and 1, banning patterns of length ", h("i", {}, "p"), ") needs only 2", h("i", {}, "p"), " − 1 states just to scan and score a candidate, yet every transducer that takes an input and outputs the optimal winner needs at least 2", h("sup", {}, h("i", {}, "p"), "−1"), " states (", go("claim-c-004", "Claim C-004"), "). Dropping locality breaks weights too: a single non-local rule with a three-state memory of its own lets Harmonic Grammar count majorities (", go("claim-c-003", "Claim C-003"), "). Finally, ", go("claim-c-011", "Claim C-011"), " shows that a fixed-memory machine can output a grammar’s winners exactly when another fixed-memory machine can compute each word’s lowest cost along at most one accepting computation path per input (without ambiguity)—which makes it ", h("b", {}, "decidable"), " (guaranteed to have a terminating yes-or-no test) whether a rational-weight grammar compiles to fixed memory.")))),

      stage("step-3", "03", "Words act like layered graphs, not flat strings—and unconstrained layers make locality empty",
        h("p", {}, "Step 02 treated words as flat lines of letters, where “local” meant inspecting immediate neighbours. Real speech sounds rarely stay that tidy: a sound rule routinely skips over consonants or syllables in between. To keep those long-range patterns local—and still checkable on fixed memory—linguists represent a word as parallel layers, called ", h("b", {}, "tiers"), ", pinned to a shared timeline of syllables or timing beats (called ", h("b", {}, "moras"), ", where a short vowel takes one beat and a long vowel takes two). Lines called ", h("b", {}, "links"), " connect a single sound property—such as one high pitch or one nasal stretch—to all the beats that share it, turning each word into a multi-layer ", h("b", {}, "graph"), " of ", h("b", {}, "multipartite tiers"), ". Open the ", go("words", "Words"), " section—or ", go("word-paraguayan-guarani-CS23-14b--structure--3d", "spin Guarani “I help” directly in 3D"), "—to inspect these graphs flat or as rotatable 3D pages hinged on a spine."),
        h("p", {}, "Real languages rely on these layers constantly. In Finnish, vowels made toward the front of the mouth (", say("ä, ö, y"), ") and toward the back (", say("a, o, u"), ") avoid mixing inside a word, however many consonants sit between them: ", h("b", {}, "vowel harmony"), ". In Tsonga, a high pitch spreads rightward until a buzzing or breathy consonant stops it. In Kinyarwanda, the language of Rwanda, a high pitch shifts leftward while tracking which meaningful word-piece (", h("b", {}, "morpheme"), ", such as a verb root or ending) it belongs to."),
        h("p", {}, `Our database holds ${words.length} words from ${tongues(DATA.languages)} languages (${DATA.languages.length} word lists, because Tlingit—an Indigenous language of Alaska and northwestern Canada—has two published sources that disagree on certain tone patterns). Strip away every layer except the single target layer the grammar is predicting (called the `, h("b", {}, "surface tier"), ` on this site—for example, tone alone without consonants or word-pieces), and check whether two words with different spoken outputs collapse into identical inputs. In ${needExtra} of the ${DATA.deletions.length} lists, any grammar that assigns one winner per input and sees only that target layer must get words wrong (`, go("choice-tiers", "layer-deletion test"), "). Extra context—voicing, stress, or word-piece boundaries—is forced by the data."),
        h("p", {}, "Giving that context its own layer makes long-distance patterns local again, and the fixed-memory theorem for rational weights carries over to layered graphs under one stated condition (", go("claim-c-005", "Claim C-005"), ")."),
        h("p", {}, "There is a well-known loophole, however. Any fixed-memory pattern can be disguised as a simple neighbour check on a graph: run the memory machine ahead of time on the input, write its current memory state onto every slot as a brand-new layer, and then merely check that each adjacent pair of states and symbols matches a legal step. Because you can smuggle arbitrary memory into a fake layer, saying “this pattern is local on some layer” proves nothing unless something restricts which layers you are allowed to posit."),
        deeper("Go deeper: When layered graphs stay on fixed memory",
          h("p", {}, "Placing that extra context on parallel layers turns long-distance patterns into local checks on their own layer (", h("b", {}, "tier-local"), " rules). A fixed-memory machine reads one vertical slice of all layers per timing slot, and even when a layer skips empty slots, cutting a word in half severs at most one link per layer. So the fixed-memory theorem for rational weights (", go("claim-c-002", "Claim C-002"), ") carries over to multi-layer graphs (", go("claim-c-005", "Claim C-005"), ") whenever every constraint has ", h("b", {}, "bounded carry-over"), ": swapping the second half of one candidate pronunciation onto the first half of another (for the same input) changes the violation count by at most a fixed constant, no matter how long the word is."))),

      stage("step-4", "04", "Minimum Description Length replaces a hardcoded universal menu",
        h("p", {}, "There are two ways to stop linguistic theories from inventing arbitrary layers and categories. The first is the mainstream one: build every grammar from a preset universal menu. That menu is a small table of on/off sound properties called ", h("b", {}, "features"), ", such as ", h("code", {}, "[±voice]"), " (buzzing vs. not), and in classical Optimality Theory also a single list of constraints shared by all languages. It worked remarkably well, turning messy sound changes into explicit, falsifiable systems across hundreds of languages. Our objection is not that it failed, but that it bakes a language’s categories in from the start instead of asking how they earn their keep."),
        h("p", {}, "The second way—the one this site tests—is ", h("b", {}, "Minimum Description Length (MDL)"), ", also called ", h("b", {}, "economy"), " across the other sections (", go("note-economy", "who judges the grammars?"), "). Instead of hardcoding a universal menu of layers and features, fix one explicit yardstick: count everything you have to write down, in ", h("b", {}, "bits"), " (yes-or-no answers)—the grammar’s layers, labels, memory states, and constraints, plus the cost of spelling out the words and any remaining exceptions—and prefer the shortest total."),
        h("div", { class: "ledger" },
          ledgerItem("choice-finnish", "Finnish (91,636 words)", "67 → 33,529 bits", "Vowel layer cost vs. saved"),
          ledgerItem("choice-aga", "Kinyarwanda (94 verbs)", "12–19 vs. 41–56", "Tagging -aga vs. 4 exceptions"),
          ledgerItem("choice-ranking", "Ranking vs. weights (7)", "4 · 2 · 1 tie", "Weights beat rankings in 2")),
        h("p", {}, "The Finnish test uses a separate dictionary, not one of our word lists. A vowel layer with a single penalty for front/back clashes, added to a baseline that predicts each letter only from its neighbour, costs 67 bits to state and saves 33,529. In Kinyarwanda, the four verbs our first grammar gets wrong all end in the suffix ", say("-aga"), ", and tagging that ending beats listing the verbs one by one. On a list of only 94 verbs, though, differences of a few dozen bits depend partly on how the rules are coded. Two other rules fix the same four verbs, so ", go("grammar-kinyarwanda-aga--misses", "the reason is undecided"), "."),
        h("p", {}, "The same measurements also show what economy does ", h("i", {}, "not"), " settle:"),
        h("ul", {},
          h("li", {}, h("b", {}, "Real distinctions win; rival representations often tie."), " In Finnish, a flat three-state machine with no separate layer that simply remembers the most recent vowel makes the exact same predictions and costs only 101 bits more to write down (0.3% of the total gain—small enough that a slightly different coding scheme could flip the winner). In Kinyarwanda, tagging ", say("-aga"), " (12–19 bits) overlaps with giving a rule extra memory states to count how many beats follow the root (15–52 bits). Economy cleanly separates genuine patterns from noise, but often cannot decide between a layer, memory states, and an arbitrary dictionary tag attached to specific words (a ", h("b", {}, "lexical mark"), ")."),
          h("li", {}, h("b", {}, "Economy does not explain strict ranking."), " We guessed that a fitting ranking would always take fewer bits to specify than fitting weights. We tested 7 of the 9 main grammars in our earlier 8-language set, and the guess was refuted (", go("choice-ranking", "see the numbers"), "): rankings took fewer bits in 4, weights in 2, and 1 tied."),
          h("li", {}, h("b", {}, "Not assumption-free—and searching for rules stays hard."), " The notation you use to write grammars still sets the exchange rate between a label and a memory state, so economy removes a preset universal menu of sound features, not every built-in assumption about simplicity. Nor does it make discovering new constraints easy: when no ranking fits a word list, deciding whether banning one new class of sounds repairs the grammar is computationally as hard as classic search puzzles (", go("claim-c-009", "Claim C-009"), ")."),
          h("li", {}, h("b", {}, "A flat bit-price cannot tell a constraint from its mirror image before seeing data."), " Our scorer charges the same number of bits for every label on a layer. Swapping every label for the next label on its layer leaves all ", h("b", {}, "46 of 46"), " label-naming rules at the exact same bit price: Tsonga’s ban on high tone after a pitch-lowering consonant (20.40 bits) costs the exact same as the unattested ban on low tone after it (", go("note-architecture", "what the measure cannot see yet"), "). Given data, bit-counting still chooses; before data, it faces the same symmetry gap linguists Noam Chomsky and Morris Halle noted in 1968.")),
        h("h3", {}, "What should an exception cost on a small printed list?"),
        h("p", {}, "On a dictionary of 91,636 Finnish words, harmony pays for itself 500 times over. On our 69 printed Uyghur forms (62 roots), harmony misses paying by 3 bits (190 bits against 187 for no harmony at all), because a rule costs 20–28 bits while a missed binary suffix vowel costs only 4–6.5. Charging every missed form as much as a constraint flips the verdict to a 13-root labelled repair—but at that price any label fixing two words pays, repeating the trap of Copperbelt Bemba’s three-noun ", h("code", {}, "noun_end"), " rule (", go("grammar-copperbelt-bemba-bounded", "contradicted by the next noun entered"), ")."),
        h("p", {}, "Our literature review (", go("note-exception-price", "What should an exception cost?"), ") found no universal published exchange rate and no weighting rule for a linguist’s printed examples. Bayesian and MDL learners are known to prefer memorization or an empty grammar on small samples (at 67 types in Perfors, Tenenbaum & Regier 2011; Rasin et al. 2021 multiply data bits by 10 or 50 to simulate a larger corpus), while Connor Mayer’s (2021) real Uyghur corpus explains why uniform scaling fails on printed papers: the paper prints all 3 of the language’s 43 exceptional front-vowel + uvular roots alongside just 2 regular ones, inflating that exception rate from 7% to 60%."),
        deeper("Go deeper: Where the universal menu and the yardstick came from, and how ranking and compilers were tested",
          h("p", {}, "The first is the mainstream Chomskyan method: build each language’s formal grammar out of a preset universal menu of built-in sound categories. In 1952, linguists Roman Jakobson, Gunnar Fant, and Morris Halle proposed a small universal table of acoustic on/off sound properties called ", h("b", {}, "features"), "—written with ", h("code", {}, "+"), " or ", h("code", {}, "−"), ", such as ", h("code", {}, "[±voice]"), " (buzzing vs. not), ", h("code", {}, "[±nasal]"), " (nasal vs. oral), and ", h("code", {}, "[±back]"), " (back vs. front vowel). In 1968, Noam Chomsky and Morris Halle rebuilt that universal feature table around vocal-tract movements and paired it with step-by-step ordered sound rules; classical Optimality Theory later extended the same universal-menu approach by proposing a single universal inventory of constraints shared by all languages. To be fair, that paradigm worked remarkably well: it turned messy sound changes into explicit, falsifiable systems and unified patterns across hundreds of languages. Our objection is not that it failed, but that it bakes a language’s categories in from the start instead of asking how they earn their keep. (Within phonology, Larry Hyman—who studied how automatic physical effects of speech harden into grammar rules—Juliette Blevins—who proposed ", h("i", {}, "Evolutionary Phonology"), ", tracing sound patterns to recurring mishearings and shifts across generations—and Jeff Mielke—who surveyed hundreds of languages to argue that sound classes emerge from usage and history rather than an innate feature table—have long argued for emergent categories instead.)"),
          h("p", {}, "The yardstick descends from Noam Chomsky’s 1950s proposal that linguistics needs an explicit simplicity metric to score competing grammars: linguists John Goldsmith and Jason Riggle (2012) measured Finnish vowel harmony in bits to show that a vowel layer compresses a word list dramatically, and Ezer Rasin and Roni Katzir (2016) applied Minimum Description Length to Optimality Theory to select both constraints and rankings from examples."),
          h("p", {}, h("b", {}, "Rankings against weights."), " We wondered whether economy might explain why languages would use strict rankings instead of weights—if a fitting ranking always took fewer bits to specify than fitting weights. In information theory, picking a fitting option out of all possibilities costs −log₂(", h("i", {}, "p"), ") bits (the base-2 logarithm of the share ", h("i", {}, "p"), " that fits: 1 in 4 costs 2 bits; 1 in 8 costs 3 bits). When we ran that test on our earlier 8-language set (before Uyghur was added), it held 9 main grammars alongside 2 deliberately weaker test variants (leaving aside the few known out-of-scope misses in Kinyarwanda and Tlingit). We tested 7—omitting the two largest, Copperbelt Bemba and Kinyarwanda—and refuted the guess (", go("choice-ranking", "see the numbers"), "): rankings took fewer bits in 4 grammars, weights in 2, and 1 tied. When two lower rules can team up against a higher one, a larger share of weightings fit the data than strict rankings do—so economy gives no automatic edge to strict ranking over the weighted grammars of Step 02."),
          h("p", {}, h("b", {}, "Pricing the compiler and source-given layers too."), " Linguist John Goldsmith (2007, 2015) warned that a simplicity metric cheats if it hides complexity inside a free compiler. Testing our own 6-template constraint compiler against a leaner classical 3-template compiler across all 9 modelled languages shows the trade-off: the leaner compiler is 3–8 bits cheaper on the 5 simpler languages, while the 6-template compiler wins overall by 9,301 bits (7,203 vs. 16,504 bits, including 105 bits of compiler overhead) because 17 rules otherwise fall back to raw program length. Auditing the 21 “free” non-surface layers copied from published sources likewise shows that 10 are forced by minimal pairs, 10 save bits in models, and 1 (Kinyarwanda’s syllable layer) is completely idle (", go("note-architecture", "full audit"), ")."))),

      stage("step-5", "05", "Compression only filters; history supplies the differences",
        h("p", {}, "Economy filters; it does not create. Counting bits only sees today’s words and asks what compresses them. If layers and sound features are not switched on from an inborn universal menu, something else has to supply the raw distinctions: history and the physics of speech."),
        h("p", {}, "Look at ", h("b", {}, "Tsua"), "—entered in our database as a diachronic cline source (40 printed roots, ", go("word-tsua-M15-T25-3--structure--3d", "spin ‘moon’ in 3D"), ")—a ", h("b", {}, "click"), " language (using sharp suction consonants made with the tongue) spoken in Botswana (", go("choice-tsua", "why ‘moon’ keeps its high tone"), "). Normally, voiced clicks in Tsua lower a following high pitch. Yet “moon” starts with the exact same voiced click as “chest” today and keeps its high pitch. Comparing Tsua with closely related click languages Gǀui and Kua, linguist Timothy Mathes (2014, 2015) reconstructed that “moon” once began with a ", h("i", {}, "nasal"), " click—still heard in Gǀui and Kua—which did not lower pitch:"),
        table(["Related (Gǀui, Kua)", "Modern Tsua", "Meaning", "What happened"], [
          [h("span", { class: "ipa" }, "ŋǁóē"), h("span", { class: "ipa" }, "ɡǁóē"), "moon", "Nasal click merged into voiced click; high pitch survived."],
          [h("span", { class: "ipa" }, "ɡǁuu"), h("span", { class: "ipa" }, "ɡǁuu"), "chest", "Voiced click lowered the following pitch as usual."],
        ], "prose tsua"),
        h("p", { class: "key" }, "Reading the symbols: ", h("code", {}, "ǁ"), " is a lateral click (like the sound used to urge a horse); ", h("code", {}, "ŋ"), " marks a nasal click and ", h("code", {}, "ɡ"), " a voiced one; acute accent (", h("code", {}, "ó"), ") is high pitch, macron (", h("code", {}, "ē"), ") is mid pitch, and unmarked vowels (", h("code", {}, "uu"), ") are low."),
        h("p", {}, "On those 40 entered Tsua roots, even keeping both present-day layers (pitch and starting consonant) leaves ", h("b", {}, "15 unavoidable clashes"), "—such as “moon” against “chest”—whereas in Western Bade and Tsonga, where the triggering consonant contrast is still alive, the consonant layer cuts clashes to zero (", go("choice-tiers", "layer-deletion test"), "). The consonant contrast vanished, yet the pitch split outlived it—what linguist Larry Hyman calls ", h("b", {}, "phonemicization"), ", the second step after ", h("b", {}, "phonologization"), " (where a physical pitch by-product becomes a rule while its consonant trigger is still present, as in Bade and Tsonga). Now price what a modern learner should store across the 212 Tsua roots in Mathes’s 2015 counts where lowering is expected (41 unlowered). Every analysis pays the same bits to record which roots resist lowering, so they differ only in the rule overhead. Keeping a vanished starting nasal in memory plus an extra rule to erase it before speaking loses by 12 to 30 bits across two ways of coding rules. This echoes, in bits, linguist Paul Kiparsky’s 1968 argument against “abstract” stored sounds that are never heard in any form of a word. Storing a pitch directly or storing a plain dictionary tag (a lexical mark) both beat the vanished nasal (and tie each other). History lays down the difference; economy keeps only the residue that pays for itself.")),

      stage("step-6", "06", "Active difference, strata, and why formal grammars still matter alongside AI",
        h("p", {}, "Formal phonology often begins from a preset table of static on/off switches (", h("code", {}, "[±voice]"), ", ", h("code", {}, "[±nasal]"), "). French philosopher ", h("b", {}, "Gilles Deleuze"), " flips that order in ", h("i", {}, "Difference and Repetition"), " (1968): static oppositions are the cooled-down residue of active difference, live physical and historical forces pulling sounds apart. In ", h("i", {}, "A Thousand Plateaus"), " (1980), Deleuze and psychoanalyst and philosopher ", h("b", {}, "Félix Guattari"), " borrow the geological term ", h("b", {}, "strata"), " for settled layers locked into repeatable code. Put phonological tiers and economy beside that image and the division of labour is plain: the scoring yardstick (compression) is general, but the categories are not. They emerge as historical sediment, kept only while they pay for themselves in bits."),
        h("p", {}, "Deleuze and Guattari would still object. They reject Chomsky’s formal linguistics and formal rule-systems alike, whereas economy here descends from Chomsky’s own 1950s simplicity metric (", go("note-chomsky", "where Chomsky is still right"), "). And this reading is an interpretive lens, not a theorem: as Step 04 showed, economy often ties between layers, memory states, and plain dictionary marks. The fuller discussion is in ", go("note-deleuze", "Deleuze, Guattari, and phonological strata"), ". A second essay, ", go("note-architecture", "What kind of object this project is"), ", lays out the layered architecture of the repository itself—Universal Grammar as the stratifying apparatus, why history lives in the bit-length ties, and the blind spot where a flat bit price cannot yet tell a constraint from its unattested mirror image."),
        deeper("Go deeper: Continuous variation, and the wall it meets",
          h("p", {}, "In Chapter 4 of ", h("i", {}, "A Thousand Plateaus"), " (“Postulates of Linguistics”), Deleuze and Guattari go further—and they had to do serious work to get there. Chomsky’s method of writing each language’s formal grammar from fixed universal constants worked well enough as a scientific engine that they devoted an entire chapter to challenging it. Rejecting ", h("b", {}, "tree-like"), " models—hierarchies anchored in fixed universal constants at a single root, like a branching syntax tree or a preset universal table of sound features—they proposed a ", h("b", {}, "rhizome"), " (an underground stem network with no central root or top-down hierarchy) and a ", h("b", {}, "chromatic linguistics"), " of continuous variation, more like a continuous pitch glide than a keyboard with pre-set frets. ", h("code", {}, "fsot"), " moves partway toward that goal and meets an instructive mathematical wall. Dropping preset feature menus lets historical variation supply a language’s categories, and moving from strict rankings to Harmonic Grammar lets pressures trade off instead of dominating absolutely. Yet our models are already built from discrete symbols rather than continuous sound waves, and ", go("claim-c-010", "Claim C-010"), " adds a second, structural echo: even inside a symbolic grammar, letting trade-off weights vary continuously (irrational ratios like 1 : √2) can break fixed memory over arbitrarily long words. Fixed memory forces any single finite-state grammar’s weights back onto discrete fractions.")),
        h("h3", {}, "A thin formal apparatus over dated historical deposits"),
        h("p", {}, "Pull back from any single language and look at the repository itself. The dashed layers below are thin and purely formal—how rules compete, how fixed memory works, and how grammars are priced in bits—without hardcoding a single sound feature, tier, or constraint. The solid layers are historical deposits added with dates and forcing words by agents and a person, and this site is a generated snapshot nobody edits by hand. On this reading, what linguists call ", h("b", {}, "Universal Grammar"), " need not be a preset menu of sound categories at all; it can be the shared apparatus that turns fluid speech pressures into discrete strata, while history supplies the deposits."),
        h("p", {}, "That joins two traditions that usually talk past each other: linguist ", h("b", {}, "John Goldsmith"), " (who argued that grammars compete on bit length, compiler included, but worked strictly on single-moment snapshots without language history) and linguist ", h("b", {}, "Salikoko Mufwene"), " (who models languages as historical populations of competing features shaped by founder effects—where early arrivals constrain what fits later—but rejects bit-length scoring). History lives in the close bit-length ties, where compression is indifferent and languages drift apart; sharp bit-length wins mark what compression enforces."),
        architectureDiagram(),
        h("div", { class: "ledger" },
          ledgerItem("note-architecture", "Old-stock reuse (9 languages)", "0 / 9 fit", "Carry-over never reaches full fit"),
          ledgerItem("note-architecture", "Entry-order replay (9! orders)", "47–52 / 75 rules", "Core rule-shape pressures hit by step 2"),
          ledgerItem("note-architecture", "Mirror-image price (46 rules)", "46 / 46 tie", "Flat pricing is symmetric before data")),
        h("p", {}, "Testing those claims on our own data produced both confirmations and self-corrections. Reusing rules from the other 8 languages never fits a 9th language on its own, yet generic faithfulness and closely related consonant-tone blocking do carry over (Tsonga reaches 28 of 29 forms; Uyghur reaches 55 of 59, needing only one rule for velar disharmony). Replaying all 9! = 362,880 possible orders in which our 9 modelled languages could have been entered overturned our earlier guess that Bantu languages biased our rule-shape account: all five core pressures on what a constraint may look like arrive at median step 2 regardless of entry order, while engine features such as contour tones and owner links stay genuinely order-dependent (median step 5). Read ", go("note-architecture", "What kind of object this project is"), " for the full argument and the filterable stratigraphic log of every dated deposit."),
        deeper("Go deeper: The Archimedean inversion—how scores inside a grammar differ from scores between grammars",
          h("p", {}, "In mathematics, an ordered scale is ", h("b", {}, "Archimedean"), " if enough small penalties eventually outweigh a big one. Numerical weights inside a grammar are Archimedean (", go("claim-c-002", "Claim C-002"), ", ", go("claim-c-010", "Claim C-010"), "), while strict Optimality Theory rankings are not (", go("claim-c-001", "Claim C-001"), ", ", go("claim-c-008", "Claim C-008"), "). Between rival grammars, bit-counting is Archimedean too: enough missed words will always buy a new rule or layer. By contrast, a fixed-stock universal-menu theory claims an external “Archimedean point” outside every language, yet runs a ", h("i", {}, "non-Archimedean"), " theory of evidence—no number of real words can ever buy a new feature outside the preset list.")),
        h("h3", {}, "Why formal grammars still matter alongside AI language models"),
        h("p", {}, "Do large language models make all of this obsolete? They estimate how likely a piece of text is to appear next, and grammaticality does not work that way. A word you have never met, like ", say("wug-z"), ", can be completely grammatical, while a common slip of the tongue can appear often and still violate the sound pattern. Raw text probability conflates what is merely rare with what is structurally ruled out."),
        h("p", {}, "For predicting the next sound or word, neural models will likely win. What millions of neural weights do not give you is the compact core of a grammar: a short, readable statement you can measure in bits, argue with, and prove memory bounds on. If a language model helps write or extract such a grammar, that confirms the explicit structure it uncovered rather than replacing it (", go("note-models", "do language models make formal grammars obsolete?"), ").")),

      h("h2", {}, "What is proved, what is measured, and what is open?"),
      table(["", ""], [
        ["Origins", "Continues my 2018 thesis (James Waugh, under computational linguist Jason Riggle)—a fixed-memory engine for string-based ranked sound grammars—rewritten in Python 3 and Rust and expanded into emergent multipartite tiers (drawn flat and in interactive 3D), fixed-memory theorems, and bit-length tests."],
        ["Long known", "Optimality Theory and Harmonic Grammar; that strict ranking can demand unbounded counting (Frank & Satta 1998); parallel sound layers (called autosegmental tiers in linguistics); arguments against abstract underlying sounds (Kiparsky 1968); phonologization and emergent-category arguments (Hyman, Blevins, Mielke); scoring grammars by description length (Goldsmith & Riggle 2012; Rasin & Katzir 2016)."],
        ["Proved here", ["Whole-number or fractional weights mark the exact fixed-memory zone for strictly local grammars (", go("claim-c-002", "C-002"), ", ", go("claim-c-010", "C-010"), "); tier-local weighted grammars with bounded carry-over stay fixed-memory (", go("claim-c-005", "C-005"), "); fixed-memory machines can still grow exponentially as banned patterns get longer (", go("claim-c-004", "C-004"), "); our ranked Tsonga tone grammar and an earlier seven-rule Copperbelt Bemba one run on fixed memory, with Bemba certified on valid tone-graph inputs (", go("claim-c-006", "C-006"), ", ", go("claim-c-007", "C-007"), "); repairing a broken ranking with one banned sound class is as hard as classic NP-complete search puzzles (", go("claim-c-009", "C-009"), "); and fixed-memory compilability matches minimum-cost machines with at most one accepting path per input (", go("claim-c-011", "C-011"), "). Each proof has been checked once by a fresh AI reader; none has been refereed by a person."]],
        ["Measured here", [`${words.length} words from ${tongues(DATA.languages)} languages (${DATA.languages.length} word lists, since Tlingit has two sources), copied from published sources and coded by us; ${built.length} hand-written grammars covering ${tongues(built.map((g) => g.lang))} of those languages (${unmodelledNames.length} languages—${cap(unmodelledNames)}—are entered as word lists without grammars yet) plus ${grammars.filter((g) => g.origin === "claim").length} synthetic grammars built to test claims and ${grammars.filter((g) => g.origin === "thesis").length} from my 2018 thesis (${grammars.length} grammars total); minimum error counts when layers are removed (`, go("choice-tiers", "layer-deletion test"), "); economy comparisons on our database (", go("choice-aga", "Kinyarwanda"), ", ", go("choice-ranking", "ranking vs. weights"), ", and ", go("choice-tsua", "Tsua"), " alongside its 40 entered roots) plus a separate dictionary test outside it (", go("choice-finnish", "Finnish"), "); and architecture audits across our ", tongues(built.map((g) => g.lang)), " modelled languages—leave-one-language-out rule reuse, all 9! order-of-entry replays, rival-template and source-layer audits, and the 46/46 mirror-price check (", go("note-architecture", "architecture essay"), ")."]],
        ["Not shown", "That our grammars predict new words. They were written by hand with these words in view, so a good fit only shows that the rules are internally consistent. Nor can our flat bit-price tell a constraint from its unattested mirror image before seeing data (such as final devoicing against final voicing), and we do not know whether real speakers rank or add up, whether economy uniquely chooses layers over memory states, or whether inborn phonological universals exist—the emergent-strata picture is a working programme, not a theorem."],
      ]),

      h("h2", { id: "at-essays", tabindex: "-1" }, "Where next?"),
      why([[go("note-reading", next("reading").title), next("reading").hook], [go("words", "Browse the words"), "Real words, with their layers in 3D and the competing pronunciations each one beat."], [go("comparisons", "Browse the economy comparisons"), "Bit-length comparisons on Finnish, Kinyarwanda, Tsua, layer deletion, and ranking vs. weights."], [go("note-economy", next("economy").title), next("economy").hook], [go("note-machines", next("machines").title), next("machines").hook]]),
      h("h3", {}, "Essays and philosophical notes"),
      why(["architecture", "exception-price", "models", "chomsky", "deleuze"].map((id) => [go("note-" + id, next(id).title), next(id).hook])),
      further([
        { title: "Jean Berko 1958, the study with wugs", url: "https://doi.org/10.1080/00437956.1958.11659661" },
        { title: "Optimality Theory, an overview", url: "https://en.wikipedia.org/wiki/Optimality_theory" },
        { title: "German Rad and Rat, and other final consonants that stop buzzing", url: "https://en.wikipedia.org/wiki/Final-obstruent_devoicing" },
        { title: "Eric Baković 2011, on sound changes whose original reasons are hidden (opacity)", url: "https://linguistics.ucla.edu/people/hayes/201A/BakovicOnOpacity2011.pdf" },
        { title: "Andrew Lamont 2021, on strictly ranked rules that have to count", url: "https://www.cambridge.org/core/product/FED28F38483DEEA3ADA5160048297D2F/core-reader" },
        { title: "Goldsmith and Riggle 2012, pricing a vowel harmony layer in bits", url: "https://sites.socsci.uci.edu/~rfutrell/teaching/itl-davis/readings/goldsmith2012information.pdf" },
        { title: "Rasin and Katzir 2016, scoring Optimality Theory grammars by description length", url: "https://dspace.mit.edu/handle/1721.1/106917" },
        { title: "Timothy Mathes 2014, on Tsua tone and lost nasals", url: "https://www.isca-archive.org/tal_2014/mathes14_tal.pdf" },
      ]),
    )];
}

// ---- lists

const fold = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const by = (items, group) => { const out = new Map(); for (const i of items) { const k = group(i); if (!out.has(k)) out.set(k, []); out.get(k).push(i); } return out; };
const select = (id, name, options, value) => ({ id, name, options, value });

// ---- overviews: what a section opens on

const overview = (name, lead, ...body) => [h("header", {}, h("h1", { tabindex: "-1" }, name), h("p", { class: "lead" }, lead)), h("div", { class: "body overview" }, body)];
const filtered = (section, picks) => [section, ...Object.entries(picks).filter(([, v]) => v).map(([k, v]) => `${k}-${v}`)].join("--");
const VERDICTS = ["Right", UNDECIDED, "Wrong", "Not judged"];
const verdictId = (v) => slug(v).toLowerCase();

function languagesPage() {
  return overview("Languages", `${DATA.languages.length} word lists from ${tongues(DATA.languages)} languages, copied from published work. Where a language has more than one grammar, the fit is the best one’s.`,
    table(["Language", "Family", "Words", "Grammar’s fit", "Layers"], DATA.languages.map((l) => {
      const count = (v) => l.forms.filter((f) => f.fit === v).length, wrong = count("Wrong"), open = count(UNDECIDED), judged = wrong + open + count("Right");
      return [go(slug("source", l.id), l.name), l.family, go(filtered("words", { language: l.id }), l.forms.length),
        !l.best ? h("span", { class: "muted" }, "No grammar written") : [`${judged - wrong} of ${judged} right`, wrong ? [", ", go(filtered("words", { language: l.id, verdict: "wrong" }), `${wrong} wrong`)] : null, open ? [", ", go(filtered("words", { language: l.id, verdict: verdictId(UNDECIDED) }), `${open} for an undecided reason`)] : null],
        Object.keys(l.tiers).join(", ")];
    })));
}

// Languages down, kinds of word across. Under each count, the words a grammar gets wrong and those not judged.
function wordsPage() {
  const cell = (list, picks) => {
    if (!list.length) return h("span", { class: "muted" }, "0");
    const where = [picks.shows && KINDS[picks.shows].toLowerCase(), picks.language ? languages[picks.language].name : "all languages"].filter(Boolean).join(", ");
    const link = (n, text, verdict) => h("a", { class: "n", href: "#" + filtered("words", { ...picks, verdict }), "aria-label": `${n} ${text || "words"}: ${where}` }, n, text ? " " + text : "");
    const wrong = list.filter((f) => f.fit === "Wrong").length, open = list.filter((f) => f.fit === UNDECIDED).length, unjudged = list.filter((f) => f.fit === "Not judged").length;
    return [picks.language || picks.shows ? link(list.length) : h("span", { class: "n" }, list.length),
      wrong ? h("small", { class: "wrong" }, link(wrong, "wrong", verdictId("Wrong"))) : null, open ? h("small", {}, link(open, "undecided", verdictId(UNDECIDED))) : null, unjudged ? h("small", {}, link(unjudged, "unjudged", verdictId("Not judged"))) : null];
  };
  const row = (name, list, picks) => [name, ...Object.keys(KINDS).map((shows) => cell(list.filter((f) => f.kind === shows), { ...picks, shows })), cell(list, picks)];
  const box = table(["Language", "Change happens", "Change blocked", "No change expected", "All"], DATA.languages.map((l) => row(l.name, l.forms, { language: l.id }))), [name, ...rest] = row("All languages", words, {});
  box.querySelector("table").classList.add("counts");
  box.querySelector("table").append(h("tfoot", {}, h("tr", {}, h("th", { scope: "row" }, name), rest.map((x) => h("td", {}, x)))));
  return overview("Words", "A good word list shows a sound change happening, shows what stops it, and includes words it should leave alone. A zero marks a kind of word we do not have for that language.", box,
    h("p", { class: "key" }, "Choose a number to list those words. A word is wrong when our grammar for its language does not pick the form printed in the source. It is unjudged when we have no grammar for it, or cannot code it yet. The rest came out right."));
}

function grammarsPage() {
  const section = SECTIONS.find((x) => x.id === "grammars");
  return overview("Grammars", "Each grammar is a list of rules in strict order. A grammar for a real language is scored by how many of its words come out right, and the worst fits come first, with rivals for the same language kept together. All were written by hand with most of these words in view, so a perfect score is no surprise. The misses teach more.",
    h("p", { class: "row" }, h("a", { class: "pill", href: "#rules" }, `Compare all ${rules.length} rules`)),
    [...by(grammars, section.group)].map(([name, list]) => {
      const run = list.some((g) => g.run);
      return [h("h2", {}, name), table(["Grammar", run ? "Words it gets wrong" : null, "Rules", "Runs on a fixed memory?"].filter(Boolean), list.map((g) => {
        const claim = memoryClaims(g), rivals = rivalsOf(g);
        return [[go(g.slug, g.title), rivals.length ? h("small", {}, "Compare: ", rivals.flatMap((o, i) => [i ? ", " : "", go(`${g.slug}--rival`, ruleName(o.analysis).toLowerCase())])) : null], ...(run ? [g.run ? go(`${g.slug}--misses`, `${g.run.misses.length || "None"} of ${g.judged.length}`) : ""] : []), g.rules.length, claim.length ? claim.map((c) => h("div", {}, go(c.slug, c.plain))) : h("span", { class: "muted", title: "Not shown" }, "—")];
      }))];
    }));
}

// Rules that share a name sit together. The ones that most grammars use come first.
function rulesPage() {
  const groups = [...by(rules, (r) => r.name)].sort(([a, x], [b, y]) => y.length - x.length || ruleName(a).localeCompare(ruleName(b)));
  const number = (r, list) => (r.grammar.run ? list.length : h("span", { class: "muted" }, "–"));
  return overview("Compare rules", "Rules with the same name are listed together, though each grammar defines its own. A rank means something only inside its own grammar.",
    h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, ["Rule", "Grammar", "Rank", "Words where it rules a candidate out", "Words it settles"].map((x) => h("th", { scope: "col" }, x)))),
      groups.map(([name, list]) => h("tbody", {}, list.map((r, i) => h("tr", { class: i < list.length - 1 ? "same" : "" },
        i ? h("td", {}) : h("th", { scope: "rowgroup" }, ruleName(name)), h("td", {}, go(r.slug, r.grammar.title)),
        h("td", { class: "n" }, `${r.rank} of ${r.grammar.rules.length}`), h("td", { class: "n" }, number(r, r.excludes)), h("td", { class: "n" }, number(r, r.decides)))))))),
    h("p", { class: "key" }, "A dash means the grammar is not run on real words."));
}

const comparisonsPage = () => overview("Comparisons", "Where two accounts fit the same words, we count what each costs and see which is cheaper.",
  table(["Comparison", "Verdict", "Status"], choices.map((c) => [go(c.slug, c.title), c.verdict, badge(title(c.status))])));

const claimsPage = () => overview("Claims", ["What we say about grammars in general, how far each proof has been checked, and how new it is. ", go("source-novelty", "Closest published results"), "."],
  table(["Claim", "Proof", "How new it is"], claims.map((c) => [[go(c.slug, c.plain), h("small", {}, `${c.id}, ${c.status === "draft" ? "draft " : ""}${c.kind}`)], go(c.slug + (c.proof ? "--proof" : "--argument"), checked(c)), markdown(title(c.novelty))]), "prose claims"));

function literaturePage() {
  const used = by(DATA.languages.flatMap((l) => l.publications.map((p) => ({ ...p, lang: l }))), (p) => p.name);
  return overview("Literature", ["What the words were copied from, and the published results our claims rest on. The word lists themselves are under ", go("languages", "Languages"), "."],
    h("h2", {}, "Background"), table(["Table", "What it holds"], tables.map((x) => [go(x.slug, x.name), x.sub])),
    h("h2", {}, "Where the words come from"), table(["Publication", "Used for", "Reference"], [...used].map(([name, list]) => [name, list.map((p) => h("div", {}, go(slug("source", p.lang.id), p.lang.name))), linkify(list[0].text)])));
}

// ---- sections

// Only a section with a list keeps the list column. `page` is what its own address shows.
const lists = sources.filter((x) => x.lang), tables = sources.filter((x) => x.table);
const layerCounts = [...new Set(words.map((f) => f.layers).filter((n) => typeof n === "number"))].sort().map((n) => [String(n), String(n)]);
const SECTIONS = [
  { id: "start", name: "Guide", items: notes, draw: noteRecord, page: start, up: ["essays", "All essays"] },
  { id: "languages", name: "Languages", group_: "Evidence", items: lists, count: lists.length, draw: sourceRecord, page: languagesPage },
  {
    id: "words", name: "Words", group_: "Evidence", items: words, count: words.length, draw: wordRecord, page: wordsPage, group: (f) => f.lang.name,
    cols: ["Word", "Layers", "Verdict"], row: (f) => [f.gloss, f.layers === "short" ? ">" + Object.keys(f.lang.tiers).length : f.layers === "alone" ? h("span", { class: "muted", title: LAYERS.alone }, "–") : f.layers || "", f.fit === "Not judged" ? h("span", { class: "muted" }, "None") : badge(f.fit === UNDECIDED ? "Undecided" : f.fit)], sub: (f) => arrows(f.printed), ipa: true,
    text: (f) => `${f.id} ${f.gloss} ${f.printed} ${f.lang.name}`,
    filters: [
      select("language", "Language", DATA.languages.map((l) => [l.id, l.name]), (f) => f.lang.id),
      select("verdict", "Verdict", VERDICTS.map((v) => [verdictId(v), v]), (f) => verdictId(f.fit)),
      select("layers", "Layers", [...layerCounts, ...Object.entries(LAYERS)], (f) => String(f.layers)),
      select("shows", "Shows", Object.entries(KINDS), (f) => f.kind),
    ],
  },
  { id: "grammars", name: "Grammars", group_: "Analysis", items: grammars, count: grammars.length, draw: grammarRecord, page: grammarsPage, group: (g) => ({ language: "Real languages", thesis: "From the 2018 thesis", claim: "Made up, to test claims" })[g.origin], cols: ["Grammar", "Fit"], row: (g) => [g.title, g.run ? `${g.judged.length - g.run.misses.length}/${g.judged.length}` : ""], sub: (g) => plural(g.rules.length, "rule"), text: (g) => `${g.title} ${g.about} ${g.rules.map((r) => ruleName(r.name)).join(" ")}` },
  { id: "comparisons", name: "Comparisons", group_: "Results", items: choices, count: choices.length, draw: choiceRecord, page: comparisonsPage },
  { id: "claims", name: "Claims", group_: "Results", items: claims, count: claims.length, draw: claimRecord, page: claimsPage },
  { id: "literature", name: "Literature", items: tables, draw: sourceRecord, page: literaturePage },
];
// Addresses from before the sidebar.
const RENAMED = { choices: "comparisons", sources: "literature" };
// Everything with an address: sections, their records, the Guide's steps, and rules, which belong to their grammar.
const places = new Map([
  ...SECTIONS.flatMap((section) => [[section.id, { section, draw: section.page }], ...section.items.map((item) => [item.slug, { section, draw: (...more) => section.draw(item, ...more), row: item.slug }])]),
  ...STEPS.map(([id]) => [id, { section: SECTIONS[0], draw: start, step: id }]),
]);
{
  const section = SECTIONS.find((x) => x.id === "grammars");
  places.set("rules", { section, draw: rulesPage });
  for (const r of rules) places.set(r.slug, { section, draw: () => ruleRecord(r), row: r.grammar.slug, up: [r.grammar.slug, r.grammar.title] });
}

const index = document.querySelector(".index"), pane = document.querySelector(".record"), bar = document.querySelector(".bar"), nav = bar.querySelector("nav"), menu = bar.querySelector(".menu");
const steps = h("ul", { class: "steps" }, STEPS.map(([id, name]) => h("li", {}, h("a", { href: "#" + id, "data-step": id }, name))));
for (const [group, list] of by(SECTIONS, (x) => x.group_ || x.name)) {
  const link = (x) => h("a", { href: "#" + x.id, "data-id": x.id }, x.name, x.count ? h("span", {}, x.count) : null);
  if (list[0].group_) nav.append(h("h2", { id: "group-" + slug(group) }, group), h("ul", { "aria-labelledby": "group-" + slug(group) }, list.map((x) => h("li", {}, link(x)))));
  else nav.append(...list.map(link), ...(group === "Guide" ? [steps] : []));
}
const openMenu = (on) => menu.setAttribute("aria-expanded", String(on));
menu.addEventListener("click", () => openMenu(menu.getAttribute("aria-expanded") !== "true"));
nav.addEventListener("click", (e) => { if (e.target.closest("a")) openMenu(false); });
document.addEventListener("click", (e) => { if (!bar.contains(e.target)) openMenu(false); });
bar.addEventListener("keydown", (e) => { if (e.key === "Escape" && menu.getAttribute("aria-expanded") === "true") { openMenu(false); menu.focus(); } });
document.querySelector(".skip").addEventListener("click", (e) => { e.preventDefault(); pane.querySelector("h1").focus(); });
{
  const isDark = () => (document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches);
  const btn = h("button", { type: "button", class: "theme-btn" });
  const sync = () => { const d = isDark(); btn.textContent = d ? "Light" : "Dark"; btn.setAttribute("aria-label", `Switch to ${d ? "light" : "dark"} theme`); };
  try { const saved = localStorage.getItem("fsot-theme"); if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved; } catch {}
  btn.addEventListener("click", () => {
    const nextTheme = isDark() ? "light" : "dark";
    document.documentElement.dataset.theme = nextTheme;
    try { localStorage.setItem("fsot-theme", nextTheme); } catch {}
    sync();
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", sync);
  sync();
  bar.append(btn);
}

// ---- the list column

// What the list is narrowed to. Filters are in a section's address. The search text cannot be, since it may hold
// any letter, so both are also kept with each entry in the browser's history.
let browse = { picks: {}, text: "" };
let current = { place: null, address: null, tab: null, key: null };
const keepState = (address) => history.replaceState({ key: current.key, ...browse }, "", "#" + address);

function list(section) {
  const holder = h("div", { class: "rows" }), count = h("p", { class: "count", "aria-live": "polite" });
  const paint = () => {
    const q = fold(browse.text), kept = section.items.filter((i) => (!q || fold(section.text(i)).includes(q))
      && (section.filters || []).every((f) => !browse.picks[f.id] || f.value(i) === browse.picks[f.id]));
    count.textContent = kept.length === section.items.length ? plural(kept.length, "record") : `${kept.length} of ${section.items.length} records`;
    holder.replaceChildren(kept.length ? h("table", {}, h("thead", {}, h("tr", {}, section.cols.map((c) => h("th", { scope: "col" }, c)))),
      [...by(kept, section.group)].map(([name, items]) => h("tbody", {}, h("tr", { class: "group" }, h("th", { colspan: section.cols.length, scope: "rowgroup" }, name)),
        items.map((i) => { const [first, ...rest] = section.row(i); return h("tr", { "data-slug": i.slug, "aria-current": current.place && i.slug === current.place.row && "true" },
          h("td", {}, h("a", { href: "#" + i.slug }, first), h("small", { class: section.ipa ? "ipa" : "" }, section.sub(i))), rest.map((v) => h("td", {}, v))); }))))
      : h("p", { class: "none" }, "No record matches. ", h("button", { class: "pill", onclick: () => { change({ picks: {}, text: "" }); index.replaceChildren(...list(section)); index.querySelector("input").focus(); } }, "Clear the filters")));
  };
  // On the section's own page the address follows the filters. On a record it stays the record's.
  const change = (to) => { browse = to; keepState(current.address === section.id ? filtered(section.id, browse.picks) : location.hash.slice(1)); paint(); };
  paint();
  // Arrow keys move through the rows. Enter opens one, since each is a link.
  holder.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    const all = [...holder.querySelectorAll("a")], to = all[all.indexOf(document.activeElement) + (e.key === "ArrowDown" ? 1 : -1)];
    if (to) { e.preventDefault(); to.focus(); }
  });
  const label = `Search ${section.name.toLowerCase()}`;
  return [h("div", { class: "tools" },
    h("input", { type: "search", "aria-label": label, placeholder: label, value: browse.text, oninput: (e) => change({ ...browse, text: e.target.value }) }),
    (section.filters || []).map((f) => h("select", { "aria-label": f.name, onchange: (e) => change({ ...browse, picks: { ...browse.picks, [f.id]: e.target.value } }) },
      h("option", { value: "" }, `${f.name}: all`), f.options.map(([v, t]) => h("option", { value: v, selected: browse.picks[f.id] === v }, t)))), count), holder];
}

// ---- moving between addresses

// Where each entry in the browser's history was scrolled to, and which of its fold-outs were open.
history.scrollRestoration = "manual";
let spots = {};
try { spots = JSON.parse(sessionStorage.getItem("fsot-spots")) || {}; } catch {}
function remember() {
  const rows = index.querySelector(".rows");
  if (current.key) spots[current.key] = { pane: pane.scrollTop, rows: rows ? rows.scrollTop : 0, page: scrollY, open: [...pane.querySelectorAll("details")].map((d) => d.open) };
}
addEventListener("pagehide", () => { remember(); try { sessionStorage.setItem("fsot-spots", JSON.stringify(spots)); } catch {} });
const newKey = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

const mark = (el, on) => (on ? el.setAttribute("aria-current", "true") : el.removeAttribute("aria-current"));
// In the Guide the sidebar follows the reader.
function follow() {
  if (!current.place || current.place.section !== SECTIONS[0]) return;
  const seen = STEPS.map(([id]) => id).filter((id) => { const el = document.getElementById("at-" + id); return el && el.getBoundingClientRect().top < innerHeight * 0.4; }).at(-1);
  for (const a of steps.querySelectorAll("a")) mark(a, a.dataset.step === (current.place.row ? "essays" : seen));
}
for (const el of [pane, window]) el.addEventListener("scroll", follow, { passive: true });

// Opening a record from the list keeps the focus in the list, so the arrow keys go on from there.
function route() {
  remember();
  const visited = history.state && history.state.key ? history.state : null;
  let [address, ...more] = location.hash.slice(1).split("--");
  address = RENAMED[address] || address || "start";
  const place = places.get(address) || { section: SECTIONS[0], draw: null }, { section } = place, listed = Boolean(section.cols), whole = address === section.id;
  const before = current, sameSection = before.place && before.place.section === section, same = before.address === address;
  const browsing = index.contains(document.activeElement);

  const picks = {};
  if (whole) for (const part of more) for (const f of section.filters || []) for (const [v] of f.options) if (part === `${f.id}-${v}`) picks[f.id] = v;
  const was = browse;
  browse = visited ? { picks: whole ? picks : visited.picks || {}, text: visited.text || "" } : whole || !sameSection ? { picks, text: "" } : was;
  current = { place, address, key: visited ? visited.key : newKey() };
  if (place.draw) keepState(whole ? filtered(address, picks) : [address, ...more].join("--")); else keepState(location.hash.slice(1));

  document.body.dataset.list = listed ? "yes" : "no";
  document.body.dataset.screen = !listed || !whole ? "record" : Object.keys(picks).length ? "list" : "both";
  document.querySelector(".here").textContent = section.name;
  for (const a of nav.querySelectorAll("[data-id]")) mark(a, place.draw && a.dataset.id === section.id);
  steps.hidden = section !== SECTIONS[0];
  if (!listed) index.replaceChildren();
  else if (!sameSection || was.text !== browse.text || filtered("", was.picks) !== filtered("", browse.picks)) index.replaceChildren(...list(section));
  for (const row of index.querySelectorAll("[data-slug]")) {
    const on = row.dataset.slug === place.row;
    mark(row, on);
    if (on && !same) row.scrollIntoView({ block: "nearest" });
  }

  // Moving between steps leaves the Guide as it is, with its rankings and fold-outs as the reader left them.
  const inGuide = place.draw === start && before.place && before.place.draw === start;
  if (!inGuide) {
    const [to, label] = place.up || section.up || [filtered(section.id, listed ? browse.picks : {}), Object.values(browse.picks).some(Boolean) ? `Back to these ${section.name.toLowerCase()}` : `All ${section.name.toLowerCase()}`];
    pane.replaceChildren(...[whole || place.step || !place.draw ? null : h("a", { class: "back", href: "#" + to }, label), ...(place.draw ? place.draw(...more) : [
      h("h1", { tabindex: "-1" }, "No such record"), h("p", {}, `Nothing here has the address “${address}”. It may have been renamed since the link was made. Look for it under `, go("words", "Words"), " or go to the ", go("start", "guide"), "."),
    ])].flat(Infinity).filter(Boolean));
  }
  const name = pane.querySelector("h1"), spot = visited && spots[visited.key], step = !whole && (place.step || more[0]) && document.getElementById("at-" + (place.step || more[0]));
  document.title = name.textContent;
  if ((!same || whole || step) && before.place && !(browsing && sameSection && index.offsetParent)) (step || name).focus({ preventScroll: true });
  if (spot) {
    pane.querySelectorAll("details").forEach((d, i) => { d.open = Boolean(spot.open[i]); });
    const rows = index.querySelector(".rows");
    if (rows) rows.scrollTop = spot.rows;
    pane.scrollTop = spot.pane;
    scrollTo(0, spot.page);
  } else if (step) step.scrollIntoView({ behavior: inGuide && !matchMedia("(prefers-reduced-motion: reduce)").matches ? "smooth" : "auto", block: "start" });
  else if (!same || whole) { pane.scrollTop = 0; scrollTo(0, 0); }
  follow();
}
addEventListener("hashchange", route);
route();
