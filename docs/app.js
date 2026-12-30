// Sharpen - short reps for business judgment. Plain JS, no build step, data stays on the device (localStorage).
"use strict";

// ------------------------------------------------------------------ storage
const KEY = "sharpen.v1";
const LOGS = ["sprints", "items", "casemath", "structure", "fermi", "calibration", "answer", "books"];
let store = load();
function load() {
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.logs) { LOGS.forEach(k => s.logs[k] ||= []); return s; } } catch (e) {}
  return { logs: Object.fromEntries(LOGS.map(k => [k, []])) };
}
function save() { localStorage.setItem(KEY, JSON.stringify(store)); }
function log(kind, row) { store.logs[kind].push({ ts: new Date().toISOString(), ...row }); save(); }
const L = (k) => store.logs[k];

// ------------------------------------------------------------------ helpers
const $ = (sel, root = document) => root.querySelector(sel);
const app = $("#app");
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const pickW = (obj) => { const t = Object.values(obj).reduce((a, b) => a + b, 0); let r = Math.random() * t;
  for (const [k, w] of Object.entries(obj)) { if ((r -= w) <= 0) return k; } return Object.keys(obj)[0]; };
const avg = (xs) => xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null;
const pct = (x) => `${Math.round(x * 100)}%`;
function parseNum(txt) {
  let t = String(txt).trim().toLowerCase().replace(/[,$%\s]/g, "").replace(/−/g, "-");
  let mult = 1;
  for (const [suf, m] of [["t", 1e12], ["b", 1e9], ["m", 1e6], ["k", 1e3]]) if (t.endsWith(suf)) { t = t.slice(0, -1); mult = m; break; }
  if (!/^-?\d*\.?\d+$/.test(t) && !/^-?\d+\.$/.test(t)) return null;
  return parseFloat(t) * mult;
}
function fmt(x) {
  const a = Math.abs(x);
  if (a >= 1e12) return (x / 1e12).toFixed(2) + "T";
  if (a >= 1e9) return (x / 1e9).toFixed(2) + "B";
  if (a >= 1e6) return (x / 1e6).toFixed(2) + "M";
  if (a >= 1e4) return Math.round(x).toLocaleString("en-US");
  return String(Math.round(x * 100) / 100);
}
function pickItems(items, kind, k = 1) {      // unseen first, then least recently seen
  const last = {}; L(kind).forEach((r, i) => { last[r.id] = i; });
  return items.map(it => [last[it[0]] ?? -1, Math.random(), it]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).slice(0, k).map(x => x[2]);
}

// one active timer + one active key handler at a time
let timerId = null, keyHandler = null;
function stopTimer() { if (timerId) clearInterval(timerId); timerId = null; }
function countdown(secs, el, onEnd) {
  stopTimer(); const end = Date.now() + secs * 1000;
  const tick = () => { const left = (end - Date.now()) / 1000;
    if (left <= 0) { stopTimer(); el.textContent = "0s"; onEnd(); return; }
    el.textContent = `${Math.ceil(left)}s`; el.classList.toggle("low", left < 10); };
  tick(); timerId = setInterval(tick, 100);
}
document.addEventListener("keydown", (e) => {
  if (!keyHandler) return;
  const inText = /TEXTAREA|INPUT/.test(document.activeElement?.tagName || "");
  if (inText && !(e.key === "Enter" && (e.ctrlKey || e.metaKey))) return;
  if (keyHandler(e) === true) e.preventDefault();
});

// ------------------------------------------------------------------ flow: single reps and the daily stack
const MODES = {
  zetamac:     { title: "⏱ Mental math", desc: "120 s arithmetic sprint", run: zetamac },
  casemath:    { title: "📊 Case math", desc: "5 business-math questions", run: casemath },
  structure:   { title: "🧭 Structure it", desc: "Break a problem into parts", run: structure },
  books:       { title: "📚 Book models", desc: "Teachable lessons · 8 pillars", run: books },
  fermi:       { title: "🔭 Fermi estimate", desc: "Size anything in 150 s", run: fermi },
  calibration: { title: "🎯 Calibration", desc: "90% confidence ranges", run: calibration },
  answer:      { title: "🗣 Answer first", desc: "Answer in sentence one", run: answer },
};
const WEIGHTS = { zetamac: 36, structure: 22, casemath: 14, books: 10, fermi: 6, calibration: 6, answer: 6 };
const STACK = ["zetamac", "casemath", "fermi", "calibration", "structure", "answer", "books"];
let queue = [], total = 0;

function start(list) { queue = list.slice(); total = list.length; nextInQueue(); }
function nextInQueue() {
  stopTimer(); keyHandler = null;
  const m = queue.shift();
  if (!m) return home();
  window.scrollTo(0, 0);
  MODES[m].run();
}
const nextLabel = () => queue.length ? `Next: ${MODES[queue[0]].title} →` : "Done";
function quit() { stopTimer(); keyHandler = null; queue = []; home(); }

function header(mode, extra = "") {
  const pos = total > 1 ? `<span class="dim small">${total - queue.length}/${total}</span>` : "";
  return `<div class="top"><span class="title">${MODES[mode].title}</span>
    <span class="right">${pos}<span id="status" class="ok mono small">${extra}</span><span id="timer" class="timer"></span>
    <button class="x" id="quit" aria-label="Quit">✕</button></span></div>`;
}
function bindQuit() { $("#quit").onclick = quit; }
function doneButton() { return `<div class="spacer"></div><button class="btn" id="next">${nextLabel()}</button>`; }
function bindNext() { const b = $("#next"); b.onclick = nextInQueue; keyHandler = (e) => { if (e.key === "Enter") { nextInQueue(); return true; } }; }

// ------------------------------------------------------------------ number pad (iPhone-friendly, works with a keyboard too)
function pad(layout, onKey) {
  const html = layout.map(k => {
    const [label, cls] = k === "⌫" || k === "C" ? [k, "fn"] : k.startsWith("go:") ? [k.slice(3), "go"] : [k, ""];
    return `<button class="key ${cls}" data-k="${esc(k)}">${esc(label)}</button>`;
  }).join("");
  const el = document.createElement("div"); el.className = "pad"; el.innerHTML = html;
  el.querySelectorAll(".key").forEach(b => b.addEventListener("click", () => onKey(b.dataset.k.startsWith("go:") ? "go" : b.dataset.k)));
  if (layout.length % 4 === 3) el.lastElementChild.style.gridColumn = "span 2";
  return el;
}
function keyFromEvent(e) {
  if (/^[0-9.]$/.test(e.key)) return e.key;
  if (e.key === "-") return "−";
  if (/^[kmb]$/i.test(e.key)) return e.key.toLowerCase() === "k" ? "k" : e.key.toUpperCase();
  if (e.key === "Backspace") return "⌫";
  if (e.key === "Escape") return "C";
  if (e.key === "Enter") return "go";
  return null;
}
function editBuffer(buf, k) {
  if (k === "⌫") return buf.slice(0, -1);
  if (k === "C") return "";
  if (k === "−") return buf.startsWith("−") ? buf.slice(1) : "−" + buf;
  if (k === "." && buf.includes(".")) return buf;
  if (/^[kMB]$/.test(k)) return buf.replace(/[kMB]$/, "") + k;
  if (/[kMB]$/.test(buf)) return buf;
  return buf.length < 14 ? buf + k : buf;
}
const NUMPAD = ["7", "8", "9", "⌫", "4", "5", "6", "k", "1", "2", "3", "M", "−", "0", ".", "B"];

// ------------------------------------------------------------------ 1. Mental math (Zetamac rules, adaptive)
const OPS = ["+", "−", "×", "÷"];
const TIPS = {
  "+": "Add left to right: 47+38 → 70+15 = 85.", "−": "Count up: 91−37 → 37 to 40 is 3, to 91 is 51 → 54.",
  "×": "Split: 7×48 = 7×50 − 7×2 = 350 − 14 = 336.",
  "÷2": "Halve: split into tens and ones.", "÷3": "Chunk by 30s: 267 = 240+27 → 80+9 = 89.", "÷4": "Halve twice.",
  "÷5": "Double, then drop a zero: 435 → 870 → 87.", "÷6": "Halve, then ÷3: 474 → 237 → 79.",
  "÷7": "Chunk by 70s: 455 = 420+35 → 60+5 = 65.", "÷8": "Halve three times: 528 → 264 → 132 → 66.",
  "÷9": "Chunk by 90s: 513 = 450+63 → 50+7 = 57.", "÷10": "Drop the zero.",
  "÷11": "Chunk by 110s: 594 = 550+44 → 50+4 = 54.", "÷12": "÷4 then ÷3: 552 → 138 → 46.",
};
function mathHistory() {
  const byOp = {}, byFact = {};
  L("items").slice(-600).forEach(r => {
    (byOp[r.op] ||= []).push(r.secs);
    if (r.op === "×" || r.op === "÷") (byFact[r.op + r.small] ||= []).push(r.secs);
  });
  return { byOp, byFact };
}
function makeProblem(h) {
  const dflt = { "+": 2.5, "−": 3, "×": 4, "÷": 6 };
  const t = Object.fromEntries(OPS.map(o => [o, avg(h.byOp[o] || []) ?? dflt[o]]));
  const tot = OPS.reduce((a, o) => a + t[o], 0);
  const op = pickW(Object.fromEntries(OPS.map(o => [o, Math.max(0.12, t[o] / tot)])));   // slower op → more often
  const ri = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
  if (op === "+" || op === "−") { const a = ri(2, 100), b = ri(2, 100);
    return op === "+" ? { op, text: `${a} + ${b}`, ans: a + b, small: 0 } : { op, text: `${a + b} − ${a}`, ans: b, small: 0 }; }
  const w = {}; for (let s = 2; s <= 12; s++) w[s] = (avg(h.byFact[op + s] || []) ?? (op === "÷" ? 6 : 4)) ** 1.5;
  const s = +pickW(w), big = ri(2, 100);
  return op === "×" ? { op, text: `${s} × ${big}`, ans: s * big, small: s } : { op, text: `${s * big} ÷ ${s}`, ans: big, small: s };
}
function zetamac() {
  const DURATION = 120, scores = L("sprints").map(r => r.score), pb = scores.length ? Math.max(...scores) : 0;
  const h = mathHistory();
  app.innerHTML = `${header("zetamac")}
    <div class="big" id="prob">Ready?</div>
    <div class="display" id="disp">&nbsp;</div>
    <p class="dim small" id="info">120 seconds. Answers move on automatically when right, like Zetamac.
      ${scores.length ? `PB ${pb} · last ${scores.at(-1)}` : "First sprint - this sets your baseline."}</p>
    <div class="spacer"></div><button class="btn" id="go">Start</button><div id="padwrap"></div>`;
  bindQuit();
  const st = { running: false, score: 0, cur: null, t: 0, buf: "", items: [] };
  const disp = $("#disp"), prob = $("#prob");
  const next = () => { st.cur = makeProblem(h); st.t = performance.now(); st.buf = ""; prob.textContent = st.cur.text; disp.innerHTML = "&nbsp;"; };
  const press = (k) => {
    if (!st.running) return;
    st.buf = editBuffer(st.buf, k).replace(/[^0-9]/g, "");
    disp.textContent = st.buf || " ";
    if (st.buf && +st.buf === st.cur.ans) {
      st.items.push({ ...st.cur, secs: +((performance.now() - st.t) / 1000).toFixed(2) });
      st.score++; $("#status").textContent = `score ${st.score}`; next();
    }
  };
  const begin = () => {
    st.running = true; $("#go").remove(); $("#info").textContent = "";
    $("#padwrap").appendChild(pad(["1", "2", "3", "⌫", "4", "5", "6", "C", "7", "8", "9", "0"], press));
    $("#status").textContent = "score 0"; next();
    countdown(DURATION, $("#timer"), finish);
  };
  const finish = () => {
    st.running = false; keyHandler = null;
    const sid = Date.now().toString(36);
    st.items.forEach(it => log("items", { sid, op: it.op, problem: it.text, ans: it.ans, small: it.small, secs: it.secs }));
    log("sprints", { sid, score: st.score, duration: DURATION });
    const per = {}; st.items.forEach(it => (per[it.op] ||= []).push(it.secs));
    const opTxt = OPS.filter(o => per[o]).map(o => `${o} ${avg(per[o]).toFixed(1)}s`).join(" · ");
    const h2 = mathHistory();
    const slow = Object.entries(h2.byFact).filter(([, v]) => v.length >= 3).map(([k, v]) => [k, avg(v)]).sort((a, b) => b[1] - a[1])[0];
    let tip = "";
    if (slow) tip = `Slowest fact: ${slow[0]} (${slow[1].toFixed(1)}s avg). ${TIPS[slow[0]] || TIPS[slow[0][0]] || ""}`;
    else if (opTxt) { const o = Object.keys(per).sort((a, b) => avg(per[b]) - avg(per[a]))[0]; tip = `Slowest: ${o}. ${TIPS[o] || ""}`; }
    const newPb = st.score > pb, hist = L("sprints").slice(-6).map(r => r.score).join(" → ");
    app.innerHTML = `${header("zetamac", "done")}
      <div class="big ${newPb ? "ok" : ""}">Score ${st.score}${newPb ? " 🏆" : ""}</div>
      <div class="card small"><p><b>Avg per problem:</b> ${opTxt || "-"}</p>
        <p><b>Last sprints:</b> ${hist} (PB ${Math.max(pb, st.score)})</p>${tip ? `<p class="acc">${esc(tip)}</p>` : ""}</div>
      ${doneButton()}`;
    bindQuit(); bindNext();
  };
  $("#go").onclick = begin;
  keyHandler = (e) => {
    if (!st.running) { if (e.key === "Enter") { begin(); return true; } return; }
    const k = keyFromEvent(e); if (k && k !== "go") { press(k); return true; }
  };
}

// ------------------------------------------------------------------ 2. Case math
function casemath(n = 5) {
  const sid = Date.now().toString(36), st = { i: 0, score: 0, cur: null, t: 0, buf: "", wait: false, rows: [] };
  app.innerHTML = `${header("casemath")}<div class="prompt" id="q"></div>
    <div class="display" id="disp">&nbsp;</div><div class="feedback small" id="fb"></div>
    <div class="spacer"></div><div id="padwrap"></div>`;
  bindQuit();
  const q = $("#q"), disp = $("#disp"), fb = $("#fb");
  $("#padwrap").appendChild(pad(["7", "8", "9", "⌫", "4", "5", "6", "C", "1", "2", "3", "−", "0", ".", "go:Check"], (k) => press(k)));
  const ask = () => {
    if (st.i === n) return finish();
    st.i++; st.wait = false; st.buf = ""; st.cur = caseProblem(); st.t = performance.now();
    q.textContent = st.cur.prompt; disp.innerHTML = "&nbsp;";
    fb.className = "feedback small dim"; fb.textContent = "Within ±2% (or ±0.5 pt) counts. No % or $ needed.";
    $("#status").textContent = `Q ${st.i}/${n} · ${st.score} right`;
  };
  const press = (k) => {
    if (st.wait) { if (k === "go") ask(); return; }
    if (k === "go") return submit();
    st.buf = editBuffer(st.buf, k); disp.textContent = st.buf || " ";
  };
  const submit = () => {
    const v = parseNum(st.buf); if (v === null) return;
    const ok = Math.abs(v - st.cur.ans) <= st.cur.tol, secs = +((performance.now() - st.t) / 1000).toFixed(1);
    st.rows.push({ sid, kind: st.cur.kind, problem: st.cur.prompt, answer: +st.cur.ans.toFixed(3), response: v, correct: ok ? 1 : 0, secs });
    if (ok) { st.score++; fb.className = "feedback ok"; fb.textContent = `✓ ${fmt(st.cur.ans)} (${secs}s)`; st.wait = true; setTimeout(() => { if (st.wait) ask(); }, 900); }
    else { st.wait = true; fb.className = "feedback bad"; fb.textContent = `✗ Answer: ${fmt(st.cur.ans)} (you: ${fmt(v)})\n${st.cur.method}\nTap Check for next`; }
  };
  const finish = () => {
    keyHandler = null; st.rows.forEach(r => log("casemath", r));
    const by = {}; L("casemath").slice(-200).forEach(r => (by[r.kind] ||= []).push(r.correct));
    const weak = Object.entries(by).filter(([, v]) => v.length >= 2).map(([k, v]) => [k, avg(v)]).sort((a, b) => a[1] - b[1]).slice(0, 2);
    const s = avg(st.rows.map(r => r.secs)) || 0;
    app.innerHTML = `${header("casemath", "done")}
      <div class="big ${st.score >= 4 ? "ok" : ""}">${st.score}/${n}</div>
      <p class="dim" style="text-align:center">${s.toFixed(0)} s per question · target 5/5 under 20 s each</p>
      ${weak.length ? `<div class="card small"><b>Weakest types (all-time):</b> ${weak.map(([k, a]) => `${esc(k)} ${pct(a)}`).join(", ")}</div>` : ""}
      ${doneButton()}`;
    bindQuit(); bindNext();
  };
  keyHandler = (e) => { const k = keyFromEvent(e); if (k) { press(k); return true; } };
  ask();
}

// ------------------------------------------------------------------ 3. Structure it
function structure() {
  const [id, type, prompt, ref] = pickItems(BANK.STRUCTURE, "structure")[0], t0 = Date.now();
  app.innerHTML = `${header("structure")}<p class="dim small">${esc(type)}</p><div class="prompt">${esc(prompt)}</div>
    <textarea id="resp" rows="8" placeholder="Break it into 3-5 parts that don't overlap and leave no gaps. Start from an equation if one exists (Profit = Revenue − Costs). Name your first hypothesis."></textarea>
    <div class="spacer"></div><button class="btn" id="go">Show reference</button>`;
  bindQuit();
  let done = false;
  const reveal = () => {
    if (done) return; done = true; stopTimer();
    const resp = $("#resp").value.trim(), secs = Math.round((Date.now() - t0) / 1000);
    selfScore("structure", prompt, resp, `<div class="ref">${esc(ref)}</div>`,
      ["Parts don't overlap and nothing big is missing (MECE)", "Started from an equation / driver tree, not buzzwords", "Named a first hypothesis or what to check first"],
      (score) => { log("structure", { id, type, prompt, response: resp, secs, score });
        const last = L("structure").slice(-10); return `${score}/3 · last ${last.length} avg ${avg(last.map(r => r.score)).toFixed(1)} (target 2.5)`; });
  };
  $("#go").onclick = reveal;
  keyHandler = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { reveal(); return true; } };
  countdown(90, $("#timer"), reveal);
}
function selfScore(mode, prompt, resp, refHtml, checks, onScore) {
  app.innerHTML = `${header(mode)}<div class="prompt">${esc(prompt)}</div>
    ${resp ? `<div class="card small mono" style="white-space:pre-wrap">${esc(resp)}</div>` : `<p class="dim small">(no answer written)</p>`}
    ${refHtml}
    <h2>Score yourself - 1 point each</h2>
    <div class="list">${checks.map(c => `<div><span>• ${esc(c)}</span></div>`).join("")}</div>
    <div class="scores">${[0, 1, 2, 3].map(n => `<button data-s="${n}">${n}</button>`).join("")}</div>
    <p class="feedback ok" id="fb"></p><div id="after"></div>`;
  bindQuit();
  let scored = false;
  const score = (n) => { if (scored) return; scored = true;
    $("#fb").textContent = onScore(n);
    app.querySelectorAll(".scores button").forEach(b => { b.disabled = true; b.style.opacity = b.dataset.s == n ? 1 : .35; });
    $("#after").innerHTML = `<p></p><button class="btn" id="next">${nextLabel()}</button>`; bindNext(); };
  app.querySelectorAll(".scores button").forEach(b => b.onclick = () => score(+b.dataset.s));
  keyHandler = (e) => { if (/^[0-3]$/.test(e.key)) { score(+e.key); return true; } };
}

// ------------------------------------------------------------------ 4. Fermi
function fermi() {
  const [id, prompt, ans, unit, note] = pickItems(BANK.FERMI, "fermi")[0], t0 = Date.now();
  app.innerHTML = `${header("fermi")}<div class="prompt">${esc(prompt)}</div>
    <div class="display focus" id="disp"><span class="lbl">Your estimate (use k / M / B)</span><span id="val">&nbsp;</span></div>
    <input type="text" id="why" placeholder="How you got it, in one line: A × B ÷ C" autocomplete="off" style="margin-top:10px">
    <div class="feedback small dim" id="fb">Estimate, then write the one-line logic. 150 s.</div>
    <div class="spacer"></div><div id="padwrap"></div>`;
  bindQuit();
  let buf = "", done = false;
  $("#padwrap").appendChild(pad(["7", "8", "9", "⌫", "4", "5", "6", "k", "1", "2", "3", "M", ".", "0", "B", "go:Submit"], (k) => press(k)));
  const press = (k) => { if (done) return; if (k === "go") return submit();
    buf = editBuffer(buf, k); $("#val").textContent = buf || " "; };
  const submit = (timeout) => {
    if (done) return;
    const v = parseNum(buf);
    if (v === null || v <= 0) {
      if (timeout === true) { done = true; return result(null); }
      $("#fb").className = "feedback small bad"; $("#fb").textContent = "Enter a positive number first (e.g. 120k)."; return;
    }
    done = true; stopTimer();
    const ratio = Math.max(v / ans, ans / v);
    log("fermi", { id, prompt, guess: v, actual: ans, ratio: +ratio.toFixed(2), reasoning: $("#why").value.trim(), secs: Math.round((Date.now() - t0) / 1000) });
    result(v, ratio);
  };
  const result = (v, ratio) => {
    keyHandler = null;
    const rows = L("fermi"), hit2 = rows.length ? rows.filter(r => r.ratio <= 2).length / rows.length : 0;
    const verdict = v === null ? "Time's up" : ratio <= 1.5 ? "Great - within 1.5×" : ratio <= 2 ? "Good - within 2×" : ratio <= 3 ? "OK - within 3×" : "Off - find the assumption that broke";
    app.innerHTML = `${header("fermi", "done")}<div class="prompt">${esc(prompt)}</div>
      <div class="stats"><div class="stat"><b>${fmt(ans)}</b><span>actual (${esc(unit)})</span></div>
        <div class="stat"><b>${v === null ? "-" : fmt(v)}</b><span>you</span></div>
        <div class="stat"><b class="${ratio <= 2 ? "ok" : "bad"}">${v === null ? "-" : ratio.toFixed(1) + "×"}</b><span>off by</span></div></div>
      <p class="${v !== null && ratio <= 2 ? "ok" : "bad"}">${verdict}</p>
      <div class="ref">One way to get there: ${esc(note)}</div>
      <p class="dim small">All-time within 2×: ${pct(hit2)} of ${rows.length} (target 70%+)</p>${doneButton()}`;
    bindQuit(); bindNext();
  };
  keyHandler = (e) => { const k = keyFromEvent(e); if (k) { press(k); return true; } };
  countdown(150, $("#timer"), () => submit(true));
}

// ------------------------------------------------------------------ 5. Calibration
function calibration(n = 3) {
  const sid = Date.now().toString(36), qs = pickItems(BANK.CALIB, "calibration", n), st = { i: -1, hits: 0, wait: false, f: "lo", lo: "", hi: "" };
  app.innerHTML = `${header("calibration")}<div class="prompt" id="q"></div>
    <div class="row"><div class="display" id="lo"><span class="lbl">Low</span><span class="v">&nbsp;</span></div>
      <div class="display" id="hi"><span class="lbl">High</span><span class="v">&nbsp;</span></div></div>
    <div class="feedback small" id="fb"></div><div class="spacer"></div><div id="padwrap"></div>`;
  bindQuit();
  $("#padwrap").appendChild(pad([...NUMPAD.slice(0, 12), "C", "0", ".", "go:Next"], (k) => press(k)));
  ["lo", "hi"].forEach(f => $("#" + f).onclick = () => { if (!st.wait) { st.f = f; paint(); } });
  const paint = () => ["lo", "hi"].forEach(f => { $("#" + f).classList.toggle("focus", st.f === f && !st.wait); $(`#${f} .v`).textContent = st[f] || " "; });
  const ask = () => {
    st.i++; st.wait = false; st.f = "lo"; st.lo = st.hi = "";
    if (st.i === qs.length) return finish();
    const [, q, , unit] = qs[st.i];
    $("#q").textContent = `${q} (${unit})`; $("#status").textContent = `Q ${st.i + 1}/${qs.length}`;
    $("#fb").className = "feedback small dim"; $("#fb").textContent = "Give a range you are 90% sure contains the answer.";
    paint();
  };
  const press = (k) => {
    if (st.wait) { if (k === "go") ask(); return; }
    if (k === "go") { if (st.f === "lo" && parseNum(st.lo) !== null) { st.f = "hi"; return paint(); } return submit(); }
    st[st.f] = editBuffer(st[st.f], k); paint();
  };
  const submit = () => {
    let a = parseNum(st.lo), b = parseNum(st.hi); if (a === null || b === null) return;
    [a, b] = [Math.min(a, b), Math.max(a, b)];
    const [id, q, ans, unit] = qs[st.i], hit = a <= ans && ans <= b;
    st.hits += hit; st.wait = true;
    log("calibration", { sid, id, question: q, low: a, high: b, actual: ans, hit: hit ? 1 : 0 });
    $("#fb").className = "feedback " + (hit ? "ok" : "bad");
    $("#fb").textContent = `${hit ? "✓ Inside" : "✗ Outside"} your range - answer: ${fmt(ans)} ${unit}\nTap Next`;
    paint();
  };
  const finish = () => {
    keyHandler = null;
    const rows = L("calibration"), rate = avg(rows.map(r => r.hit));
    const advice = rate < 0.8 ? "Overconfident - widen your ranges." : rate <= 0.95 ? "Well calibrated." : "Ranges too wide - tighten them.";
    app.innerHTML = `${header("calibration", "done")}<div class="big">${st.hits}/${qs.length}</div>
      <p style="text-align:center">All-time hit rate <b>${pct(rate)}</b> of ${rows.length} (target 90%)</p>
      <p class="dim" style="text-align:center">${advice} Most people start at 40-60%.</p>${doneButton()}`;
    bindQuit(); bindNext();
  };
  keyHandler = (e) => { const k = keyFromEvent(e); if (k) { press(k); return true; } };
  ask();
}

// ------------------------------------------------------------------ 6. Answer first
function answer() {
  const [id, prompt] = pickItems(BANK.ANSWER, "answer")[0], t0 = Date.now();
  app.innerHTML = `${header("answer")}<div class="prompt">${esc(prompt)}</div>
    <textarea id="resp" rows="6" placeholder="Answer in the first sentence. Then 2-3 reasons. Under 60 words."></textarea>
    <p class="dim small" id="wc">0 words</p><div class="spacer"></div><button class="btn" id="go">Done</button>`;
  bindQuit();
  const box = $("#resp"); box.oninput = () => { $("#wc").textContent = `${box.value.trim().split(/\s+/).filter(Boolean).length} words`; };
  let done = false;
  const finish = () => {
    if (done) return; done = true; stopTimer();
    const resp = box.value.trim(), words = resp.split(/\s+/).filter(Boolean).length, secs = Math.round((Date.now() - t0) / 1000);
    const checks = BANK.ANSWER_CHECKLIST.split("\n").filter(l => /^\d\./.test(l)).map(l => l.replace(/^\d\.\s*/, ""));
    const shape = BANK.ANSWER_CHECKLIST.split("\n").find(l => l.startsWith("Strong shape")) || "";
    selfScore("answer", prompt, resp, `<p class="dim small">${words} words${words > 60 ? " - over 60, cut it" : ""}</p><div class="ref">${esc(shape)}</div>`,
      checks, (score) => { log("answer", { id, prompt, response: resp, words, secs, score }); return `${score}/3 · saved for your weekly review`; });
  };
  $("#go").onclick = finish;
  keyHandler = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { finish(); return true; } };
  countdown(120, $("#timer"), finish);
}

// ------------------------------------------------------------------ 7. Book models (8 pillars, teach + active recall)
function books(filterPillar = null) {
  const all = BANK.BOOKS || [];
  if (!filterPillar && total <= 1 && !queue.length) {
    const pillars = [...new Set(all.map(b => b[1]))];
    const seenIds = new Set(L("books").map(r => r.id));
    app.innerHTML = `${backBar("📚 Book models")}
      <p class="dim small">${all.length} teachable book briefs across ${pillars.length} pillars (${seenIds.size}/${all.length} studied).</p>
      <button class="btn" id="nextBook">Next unstudied book (2 min)</button>
      <h2>Study by pillar</h2>
      <div class="grid">${pillars.map(p => {
        const cnt = all.filter(b => b[1] === p).length;
        const doneCnt = all.filter(b => b[1] === p && seenIds.has(b[0])).length;
        return `<button class="tile" data-p="${esc(p)}"><b>${esc(p)}</b><span>${doneCnt}/${cnt} studied</span></button>`;
      }).join("")}</div>`;
    $("#quit").onclick = home;
    $("#nextBook").onclick = () => books("ALL");
    app.querySelectorAll(".tile").forEach(b => b.onclick = () => books(b.dataset.p));
    return;
  }

  const pool = filterPillar && filterPillar !== "ALL" ? all.filter(b => b[1] === filterPillar) : all;
  const [id, pillar, book, lesson, prompt, ref] = pickItems(pool, "books")[0], t0 = Date.now();
  app.innerHTML = `${header("books")}<p class="dim small">${esc(pillar)} · <b>${esc(book)}</b></p>
    <div class="ref" style="margin:8px 0">${esc(lesson)}</div>
    <div class="prompt" style="font-size:17px">${esc(prompt)}</div>
    <textarea id="resp" rows="5" placeholder="Apply the mental model in 1-3 sharp sentences before revealing the reference."></textarea>
    <div class="spacer"></div><button class="btn" id="go">Reveal reference & score</button>`;
  bindQuit();
  let done = false;
  const reveal = () => {
    if (done) return; done = true; stopTimer();
    const resp = $("#resp").value.trim(), secs = Math.round((Date.now() - t0) / 1000);
    selfScore("books", `${book}: ${prompt}`, resp, `<div class="ref">${esc(ref)}</div>`,
      ["Named the core mechanism accurately", "Applied it to a concrete decision or metric", "Included a guardrail, failure mode, or trade-off"],
      (score) => { log("books", { id, pillar, book, prompt, response: resp, secs, score });
        const last = L("books").slice(-10); return `${score}/3 · ${L("books").length} book reps logged (avg ${avg(last.map(r => r.score)).toFixed(1)})`; });
  };
  $("#go").onclick = reveal;
  keyHandler = (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { reveal(); return true; } };
  countdown(120, $("#timer"), reveal);
}

// ------------------------------------------------------------------ home, progress, install
function days() {
  const set = new Set(); LOGS.filter(k => k !== "items").forEach(k => L(k).forEach(r => set.add(new Date(r.ts).toLocaleDateString("en-CA"))));
  return set;
}
function streak() {
  const set = days(); let n = 0; const d = new Date();
  if (!set.has(d.toLocaleDateString("en-CA"))) d.setDate(d.getDate() - 1);     // today not done yet doesn't break it
  while (set.has(d.toLocaleDateString("en-CA"))) { n++; d.setDate(d.getDate() - 1); }
  return n;
}
function repsToday() {
  const t = new Date().toLocaleDateString("en-CA"), sess = new Set();
  LOGS.filter(k => k !== "items").forEach(k => L(k).forEach(r => { if (new Date(r.ts).toLocaleDateString("en-CA") === t) sess.add(k + (r.sid || r.ts)); }));
  return sess.size;
}
function home() {
  stopTimer(); keyHandler = null; queue = [];
  const pb = L("sprints").length ? Math.max(...L("sprints").map(r => r.score)) : "-";
  app.innerHTML = `<h1>Sharpen</h1><p class="dim">Short reps for business judgment.</p>
    <div class="stats"><div class="stat"><b>${repsToday()}</b><span>reps today</span></div>
      <div class="stat"><b>${streak()}</b><span>day streak</span></div><div class="stat"><b>${pb}</b><span>math PB</span></div></div>
    <p></p><button class="btn" id="quick">Quick rep (2-3 min)</button>
    <p></p><button class="btn ghost" id="stack">Daily stack - all six (~15 min)</button>
    <h2>Pick a drill</h2>
    <div class="grid">${Object.entries(MODES).map(([k, m]) => `<button class="tile" data-m="${k}"><b>${m.title}</b><span>${m.desc}</span></button>`).join("")}</div>
    <p></p><div class="row"><button class="btn ghost" id="prog">Progress</button><button class="btn ghost" id="about">Install & reminders</button></div>
    <p class="foot">Your answers are saved only on this device.</p>`;
  $("#quick").onclick = () => start([pickW(WEIGHTS)]);
  $("#stack").onclick = () => start(STACK);
  app.querySelectorAll(".tile").forEach(b => b.onclick = () => start([b.dataset.m]));
  $("#prog").onclick = progress; $("#about").onclick = about;
}
function backBar(title) { return `<div class="top"><span class="title">${title}</span><button class="x" id="quit">✕</button></div>`; }
function progress() {
  const sp = L("sprints").slice(-24), cm = L("casemath"), stc = L("structure").slice(-10), fe = L("fermi"), ca = L("calibration"), an = L("answer"), bk = L("books");
  const max = Math.max(1, ...sp.map(r => r.score));
  const by = {}; cm.slice(-200).forEach(r => (by[r.kind] ||= []).push(r.correct));
  const kinds = Object.entries(by).map(([k, v]) => [k, avg(v), v.length]).sort((a, b) => a[1] - b[1]);
  const row = (a, b, good) => `<div><span>${a}</span><b class="${good === undefined ? "" : good ? "ok" : "bad"}">${b}</b></div>`;
  app.innerHTML = `${backBar("Progress")}
    <h2>Mental math (120 s sprints)</h2>
    <div class="card">${sp.length ? `<div class="bars">${sp.map(r => `<div style="height:${r.score / max * 100}%" title="${r.score}"></div>`).join("")}</div>
      <p class="small dim">Last ${sp.length}: ${sp.map(r => r.score).join(" · ")}</p>` : `<p class="dim">No sprints yet.</p>`}</div>
    <h2>Scorecard vs target</h2>
    <div class="card list">
      ${row("Mental math - avg of last 5", sp.length ? avg(sp.slice(-5).map(r => r.score)).toFixed(1) : "-")}
      ${row("Case math accuracy (target 100%)", cm.length ? pct(avg(cm.map(r => r.correct))) : "-", cm.length ? avg(cm.map(r => r.correct)) >= 0.9 : undefined)}
      ${row("Case math secs/question (target &lt;20)", cm.length ? avg(cm.slice(-25).map(r => r.secs)).toFixed(0) : "-", cm.length ? avg(cm.slice(-25).map(r => r.secs)) < 20 : undefined)}
      ${row("Structure self-score, last 10 (target 2.5)", stc.length ? avg(stc.map(r => r.score)).toFixed(1) : "-", stc.length ? avg(stc.map(r => r.score)) >= 2.5 : undefined)}
      ${row("Fermi within 2× (target 70%)", fe.length ? pct(fe.filter(r => r.ratio <= 2).length / fe.length) : "-", fe.length ? fe.filter(r => r.ratio <= 2).length / fe.length >= 0.7 : undefined)}
      ${row("Calibration hit rate (target 90%)", ca.length ? pct(avg(ca.map(r => r.hit))) : "-", ca.length ? Math.abs(avg(ca.map(r => r.hit)) - 0.9) <= 0.05 : undefined)}
      ${row("Answer-first self-score (target 2.5)", an.length ? avg(an.slice(-10).map(r => r.score)).toFixed(1) : "-", an.length ? avg(an.slice(-10).map(r => r.score)) >= 2.5 : undefined)}
      ${row(`Book models (${new Set(bk.map(r => r.id)).size}/${(BANK.BOOKS || []).length} studied)`, bk.length ? avg(bk.slice(-10).map(r => r.score)).toFixed(1) : "-", bk.length ? avg(bk.slice(-10).map(r => r.score)) >= 2.5 : undefined)}
    </div>
    ${kinds.length ? `<h2>Case math by type (weakest first)</h2><div class="card list">${kinds.map(([k, a, n]) => row(`${esc(k)} <span class="dim">(${n})</span>`, pct(a), a >= 0.8)).join("")}</div>` : ""}
    ${an.length ? `<h2>Recent answer-first replies (review weekly)</h2>${an.slice(-3).reverse().map(r => `<div class="card small"><b>${esc(r.prompt)}</b><p class="mono">${esc(r.response || "(blank)")}</p><span class="dim">${r.score}/3 · ${r.words} words</span></div>`).join("")}` : ""}
    <h2>Your data</h2>
    <div class="row"><button class="btn ghost" id="exp">Export</button><button class="btn ghost" id="imp">Import</button></div>
    <input type="file" id="file" accept="application/json" hidden>
    <p class="foot"><a href="#" id="reset">Reset all data</a></p>`;
  $("#quit").onclick = home;
  $("#exp").onclick = () => {
    const blob = new Blob([JSON.stringify(store, null, 1)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob);
    a.download = `sharpen-${new Date().toLocaleDateString("en-CA")}.json`; a.click();
  };
  $("#imp").onclick = () => $("#file").click();
  $("#file").onchange = async (e) => {
    try { const s = JSON.parse(await e.target.files[0].text()); if (!s.logs) throw 0;
      LOGS.forEach(k => { const seen = new Set(L(k).map(r => r.ts + JSON.stringify(r)));
        (s.logs[k] || []).forEach(r => { if (!seen.has(r.ts + JSON.stringify(r))) L(k).push(r); }); L(k).sort((a, b) => a.ts < b.ts ? -1 : 1); });
      save(); progress(); } catch { alert("That file isn't a Sharpen export."); }
  };
  $("#reset").onclick = (e) => { e.preventDefault(); if (confirm("Delete all your scores on this device?")) { store = { logs: Object.fromEntries(LOGS.map(k => [k, []])) }; save(); progress(); } };
}
function about() {
  app.innerHTML = `${backBar("Install & reminders")}
    <h2>Put it on your iPhone</h2>
    <div class="card"><p>1. Open this page in <b>Safari</b>.</p><p>2. Tap <b>Share</b> (square with arrow) → <b>Add to Home Screen</b>.</p>
      <p>3. Open it from the icon - full screen, works offline.</p></div>
    <h2>Get a nudge every 30 minutes</h2>
    <div class="card small"><p>Shortcuts app → <b>Automation</b> → <b>+</b> → <b>Time of Day</b> (e.g. 9:30 AM, weekdays) → <b>Run Immediately</b> → action <b>Open App → Sharpen</b>.</p>
      <p>Add one per slot you want (9:30, 10:00, 10:30 …) or just two or three a day.</p></div>
    <h2>How it works</h2>
    <div class="card small"><p><b>Quick rep</b> picks a drill weighted toward the high-frequency skills: mental math 40%, structuring 25%, case math 15%, answer-first 8%, Fermi 6%, calibration 6%.</p>
      <p>Mental math adapts: the operations and times-table facts you're slowest on come up more often.</p>
      <p>Questions you haven't seen come first. All data stays in this browser - export it from Progress.</p></div>`;
  $("#quit").onclick = home;
}

// ------------------------------------------------------------------ boot
if ("serviceWorker" in navigator && location.protocol.startsWith("http")) navigator.serviceWorker.register("sw.js").catch(() => {});
home();
