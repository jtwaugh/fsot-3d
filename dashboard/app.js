"use strict";
// Everything shown here comes from tools/dashboard.py. Text is only ever added as text nodes.
const DATA = JSON.parse(document.getElementById("data").textContent);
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
const link = (...parts) => "#/" + parts.map(encodeURIComponent).join("/");
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const title = (word) => word[0].toUpperCase() + word.slice(1);

function external(url, text) {
  return url.startsWith("https://") ? h("a", { href: url, target: "_blank", rel: "noreferrer" }, text) : text;
}
// The part of markdown the lit tables use: links, code and bold.
function markdown(text) {
  return text.split(/(\[[^\]]+\]\([^)\s]+\)|`[^`]+`|\*\*[^*]+\*\*)/).map((part) => {
    const a = part.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (a) return external(a[2], a[1]);
    if (/^`.+`$/.test(part)) return h("code", {}, part.slice(1, -1));
    if (/^\*\*.+\*\*$/.test(part)) return h("strong", {}, part.slice(2, -2));
    return part;
  });
}
const linkify = (text) => text.split(/(https:\/\/[^\s,]+)/).map((p) => external(p, p));

// ---- digraphs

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

// ---- constraints

const grammarOf = (lang, analysis) => DATA.grammars.find((g) => g.language === lang.id && g.analysis === analysis);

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

function matrix(g, chosen) {
  const lang = DATA.languages.find((l) => l.id === g.language);
  const analysis = lang.analyses.find((a) => a.id === g.analysis);
  const forms = lang.forms.filter((f) => f.tableaux && f.tableaux[g.analysis]);
  const wrong = new Set(analysis.misses);
  return [
    h("h3", {}, "What the winners violate"),
    h("p", {}, `This ranking gets ${forms.length - wrong.size} of ${forms.length} forms right. `,
      analysis.conflict.length ? `No ranking of these constraints fits ${analysis.conflict.join(" and ")} together.` : "Some ranking fits every form."),
    h("div", { class: "scroll" }, h("table", { class: "num" },
      h("thead", {}, h("tr", {}, h("th", {}, "Form"), analysis.ranking.map((name) =>
        h("th", { class: name === chosen ? "col" : "" }, constraintLink(g, name))))),
      h("tbody", {}, forms.map((f) => h("tr", {},
        h("td", {}, h("a", { href: link("corpus", lang.id, f.id), onclick: () => { view.analysis = g.analysis; } }, f.id), wrong.has(f.id) ? " ✕ wrong winner" : ""),
        f.tableaux[g.analysis][0].profile.map((n, k) =>
          h("td", { class: (analysis.ranking[k] === chosen ? "col " : "") + (n ? "" : "zero") }, n))))))),
  ];
}
// Break long names after underscores.
const breakable = (name) => name.split(/(?<=_)/).flatMap((p, i) => (i ? [h("wbr"), p] : [p]));
const constraintLink = (g, name) => h("a", { href: link("constraints", g.id, name) }, breakable(name));

function constraintDetail(g, c) {
  const claim = g.claim && DATA.claims[g.claim];
  return [
    h("h2", {}, c.name),
    h("p", { class: "muted" }, `${title(c.kind)} · ${g.title}`),
    h("p", {}, c.about),
    c.machine ? [
      h("h3", {}, "Automaton"),
      h("p", { class: "muted" }, c.reads ? `Reads the ${c.reads.join(" and ")} tier, slot by slot. -H means the element started on an earlier slot. ` : "",
        c.seesInput ? "(input H) means an input element H starts on that slot. " : "",
        "Dashed arcs marked ✱ are violations."),
      machineGraph(c.machine), walker(c.machine),
    ] : c.unbuilt ? h("p", { class: "muted" }, "Its machine is too large to draw. It is computed only where a form reaches it.") : [
      h("h3", {}, c.kind === "per slot" ? "Slots that violate it" : "Changes it penalizes"),
      c.rows.flat(2).some((v) => /^-/.test(v)) ? h("p", { class: "muted" }, "-H means the element started on an earlier slot.") : null,
      slotTable(c),
    ],
    h("h3", {}, "Grammar"),
    h("p", {}, g.about),
    claim ? h("p", {}, `Used in ${g.claim} (${claim.kind}, ${claim.status}): ${claim.title}.`) : null,
    g.forbidden && g.forbidden.length ? h("p", {}, "Outputs may not contain: ", h("code", {}, g.forbidden.join("  "))) : null,
    g.language ? matrix(g, c.name) : null,
  ];
}

// ---- corpus

const view = { analysis: null, candidate: 0, order: true, form: null };

function surfaceLabels(lang, graph) {
  const labels = Array(graph.slots).fill(null);
  for (const [label, first, last] of graph.tiers[lang.surface] || []) labels.fill(label, first, last + 1);
  return labels;
}
const differing = (a, b) => new Set(b.flatMap((v, i) => (v === a[i] ? [] : [i])));

function tableau(lang, analysis, rows, redraw) {
  const best = rows[0].profile;
  return h("div", { class: "scroll" }, h("table", { class: "num" },
    h("thead", {}, h("tr", {}, h("th", {}, "Candidate"), analysis.ranking.map((n) => h("th", {}, constraintLink(grammarOf(lang, analysis.id), n))))),
    h("tbody", {}, rows.map((row, k) => {
      const fatal = row.profile.findIndex((n, i) => n !== best[i]);
      const name = row.outputs.map((o) => surfaceLabels(lang, o).map((v) => v || "·").join(" ")).join(" / ");
      return h("tr", { class: k === view.candidate ? "chosen" : "" },
        h("td", {}, h("button", { "aria-pressed": String(k === view.candidate), onclick: () => { view.candidate = k; redraw(k); } }, name),
          k ? "" : " ☞ winner", row.attested ? " ✓ attested" : ""),
        row.profile.map((n, i) => h("td", { class: fatal >= 0 && i > fatal ? "past" : n ? "" : "zero" }, n, i === fatal ? "!" : "")));
    }))));
}

function cite(lang, f) {
  const where = lang.pageUnit === "slide" ? "slide" : "p.";
  return `${lang.source.split(/,? https:/)[0]}, ${where} ${f.page}`;
}

function formDetail(lang, f) {
  const box = h("div");
  const ids = lang.analyses.map((a) => a.id).filter((id) => f.tableaux && f.tableaux[id]);
  if (view.form !== lang.id + f.id) { view.form = lang.id + f.id; view.candidate = 0; }
  if (ids.length && !ids.includes(view.analysis)) view.analysis = ids[0];
  const draw = (focus) => {
    const input = f.input, graphs = [], extra = [];
    if (!input) {
      extra.push(h("p", {}, `Not drawn: the corpus format does not cover ${f.needs.join(" or ")} yet.`));
    } else if (ids.length) {
      const analysis = lang.analyses.find((a) => a.id === view.analysis), rows = f.tableaux[view.analysis];
      const row = rows[view.candidate] || rows[0];
      graphs.push(formGraph(lang, input, "Input", new Set(), view.order));
      row.outputs.forEach((o, k) => graphs.push(formGraph(lang, o,
        (row === rows[0] ? "Output: winner" : "Output: losing candidate") + (row.outputs.length > 1 ? ` (tie ${k + 1})` : ""),
        differing(surfaceLabels(lang, input), surfaceLabels(lang, o)), view.order)));
      extra.push(
        h("h3", {}, "Candidates"),
        h("div", { class: "row" }, h("label", { class: "inline" }, "Analysis", h("select", {
          onchange: (e) => { view.analysis = e.target.value; view.candidate = 0; draw("select"); },
        }, ids.map((id) => h("option", { value: id, selected: id === view.analysis }, id)))),
        h("span", {}, rows[0].attested ? "✓ The winner matches the published form." : `✕ The winner does not match the published form, ${f.target.join(" ")}.`)),
        tableau(lang, analysis, rows, draw),
        h("p", { class: "muted" }, "Constraints in ranking order. Only candidates that win under some ranking are listed. Pick one to draw it."));
    } else {
      graphs.push(formGraph(lang, input, "Input", new Set(), view.order));
      const from = surfaceLabels(lang, input), changed = differing(from, f.target);
      extra.push(h("h3", {}, "Attested output"), h("table", { class: "num" },
        h("tbody", {}, [["Input", from], ["Output", f.target]].map(([name, row], k) => h("tr", {}, h("th", {}, name),
          row.map((v, i) => h("td", { class: k && changed.has(i) ? "col" : "" }, v || "none")))))),
      h("p", { class: "muted" }, "No analysis entered for this language. The output is shown as labels because the source does not say which slots share an element."));
    }
    box.replaceChildren(...(graphs.length ? [
      h("h3", {}, "Digraph"),
      h("div", { class: "row" }, h("label", { class: "inline" }, h("input", {
        type: "checkbox", checked: view.order, onchange: (e) => { view.order = e.target.checked; draw("input"); },
      }), "Show order arrows"), h("span", { class: "muted" }, `Arrows give order; plain lines link an element to its slots.${ids.length ? ` Blue rings mark a changed ${lang.surface}.` : ""}`)),
      h("div", { class: "graphs" }, graphs)] : []), ...extra);
    if (typeof focus === "number") box.querySelectorAll("td button")[focus].focus();
    else if (focus) box.querySelector(focus).focus();
  };
  draw();
  return [
    h("h2", {}, `${f.id} · ${f.gloss}`),
    h("p", { class: "ipa" }, f.printed),
    h("p", { class: "muted" }, `${title(f.kind)} · ${lang.name} · `, h("a", { href: link("citations", lang.id) }, cite(lang, f)),
      f.needs ? null : [" · ", h("a", { href: "tiers.html#" + encodeURIComponent(`${lang.id}/${f.id}`) }, "Tiers in 3D")]),
    f.note ? h("p", {}, f.note) : null, box,
  ];
}

// ---- tabs

const fold = (text) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

// A filterable list on the left and one item on the right.
function browser(heading, about, groups, filters, detail) {
  const list = h("div", { class: "list" }), pane = h("section", { class: "detail", "aria-label": "Details" });
  let current = null;
  const paint = () => {
    const shown = groups.map((g) => ({ ...g, items: g.items.filter((i) => filters.every((f) => f.keep(i))) })).filter((g) => g.items.length);
    list.replaceChildren(...(shown.length ? shown.flatMap((g) => [h("h3", {}, g.title), ...g.items.map((i) =>
      h("a", { href: i.href, "aria-current": i.href === current && "true" }, i.name, h("span", { class: i.ipa ? "ipa" : "" }, i.sub)))]) : [h("p", { class: "muted" }, "Nothing matches.")]));
  };
  filters.forEach((f) => f.node.addEventListener("input", paint));
  main.replaceChildren(h("h1", {}, heading), h("p", { class: "muted" }, about),
    h("div", { class: "split" }, h("div", { class: "browse" }, h("div", { class: "filters" }, filters.map((f) => f.node)), list), pane));
  const all = groups.flatMap((g) => g.items);
  return (parts) => {
    const item = all.find((i) => i.href === link(...parts)) || all[0];
    current = item.href;
    paint();
    pane.replaceChildren(...detail(item).flat(Infinity).filter(Boolean));
    const active = list.querySelector("[aria-current]");
    if (active) {
      const a = active.getBoundingClientRect(), b = list.getBoundingClientRect();
      if (a.top < b.top || a.bottom > b.bottom) list.scrollTop += a.top - b.top - b.height / 3;
    }
  };
}
function search(label) {
  const node = h("input", { type: "search", placeholder: label, "aria-label": label });
  return { node, keep: (i) => fold(i.text).includes(fold(node.value.trim())) };
}
function choice(label, options, get) {
  const node = h("select", { "aria-label": label }, h("option", { value: "" }, label), options.map(([v, t]) => h("option", { value: v }, t)));
  return { node, keep: (i) => !node.value || get(i) === node.value };
}

const count = (rows) => rows.reduce((n, r) => n + r, 0);
const TABS = {
  constraints: {
    size: count(DATA.grammars.map((g) => g.constraints.length)),
    open: () => browser("Constraints", "Every constraint in the repository, by grammar. Drawn from the code the engine runs.",
      DATA.grammars.map((g) => ({ title: g.title, items: g.constraints.map((c) => ({
        g, c, name: c.name, sub: c.about, href: link("constraints", g.id, c.name), text: `${c.name} ${c.about} ${g.title}`, kind: c.kind })) })),
      [search("Search constraints"), choice("All kinds", [["markedness", "Markedness"], ["faithfulness", "Faithfulness"], ["per slot", "Per slot"]], (i) => i.kind)],
      (i) => constraintDetail(i.g, i.c)),
  },
  corpus: {
    size: count(DATA.languages.map((l) => l.forms.length)),
    open: () => browser("Corpus", "Published forms, each drawn as a graph of tiers linked to a timeline.",
      DATA.languages.map((l) => ({ title: l.name, items: l.forms.map((f) => ({
        l, f, name: `${f.id} · ${f.gloss}`, sub: f.printed, ipa: true, href: link("corpus", l.id, f.id), text: `${f.id} ${f.gloss} ${f.printed} ${l.name}` })) })),
      [search("Search forms"), choice("All languages", DATA.languages.map((l) => [l.id, l.name]), (i) => i.l.id),
        choice("All kinds", [...new Set(DATA.languages.flatMap((l) => l.forms.map((f) => f.kind)))].map((k) => [k, title(k)]), (i) => i.f.kind)],
      (i) => formDetail(i.l, i.f)),
  },
  citations: {
    size: DATA.languages.length + DATA.background.rows.length,
    open: () => {
      const table = (t) => h("div", { class: "scroll" }, h("table", { class: "prose" },
        h("thead", {}, h("tr", {}, t.header.map((c) => h("th", {}, c)))),
        h("tbody", {}, t.rows.map((r) => h("tr", {}, r.map((c) => h("td", {}, markdown(c))))))));
      const card = (name, ...kids) => h("section", { class: "card" }, h("h2", {}, name), kids);
      main.replaceChildren(h("h1", {}, "Citations"),
        h("p", { class: "muted" }, "Where each form comes from, and how closely each source was read."),
        DATA.languages.map((l) => {
          const [seen, via] = l.source.split(", citing "), pages = new Map();
          for (const f of l.forms) pages.set(f.page, [...(pages.get(f.page) || []), f]);
          return fill(card(l.name,
            h("p", {}, linkify(seen)),
            h("p", {}, `Read: ${l.read}.`),
            via ? h("p", {}, `Second-hand: that source cites ${via}, which has not been checked here.`) : null,
            h("div", { class: "scroll" }, h("table", {},
              h("thead", {}, h("tr", {}, h("th", {}, title(l.pageUnit)), h("th", {}, "Forms"))),
              h("tbody", {}, [...pages].sort((a, b) => a[0] - b[0]).map(([page, forms]) => h("tr", {}, h("td", {}, page),
                h("td", {}, forms.map((f, k) => [k ? ", " : "", h("a", { href: link("corpus", l.id, f.id), title: f.gloss }, f.id)])))))))),
          { "data-id": l.id }, []);
        }).reduce((frag, el) => (frag.append(el), frag), document.createDocumentFragment()),
        card("Languages considered", table(DATA.candidates)),
        card("Literature", table(DATA.background)),
        card("Novelty of each claim", table(DATA.novelty)));
      return (parts) => {
        const at = parts[1] && [...main.querySelectorAll("[data-id]")].find((el) => el.dataset.id === parts[1]);
        if (at) at.scrollIntoView();
      };
    },
  },
};

document.querySelector("nav").append(...Object.entries(TABS).map(([id, t]) => h("a", { href: link(id) }, title(id), h("span", {}, t.size))));
document.querySelector(".revision").textContent = `Built from ${DATA.revision}`;

let tab = null, show = null;
function route() {
  const parts = location.hash.slice(2).split("/").filter(Boolean).map(decodeURIComponent);
  if (!Object.hasOwn(TABS, parts[0])) parts.splice(0, parts.length, "constraints");
  if (parts[0] !== tab) {
    tab = parts[0];
    show = TABS[tab].open();
    scrollTo(0, 0);
    document.title = `${title(tab)} · fsot dashboard`;
    document.querySelectorAll("nav a").forEach((a) => {
      if (a.getAttribute("href") === link(tab)) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
  }
  show(parts);
}
addEventListener("hashchange", route);
route();
