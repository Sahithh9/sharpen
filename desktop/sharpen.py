"""Zetamac-style mental-math sprint popup (adaptive).

Every 30 minutes (Mon-Fri, 9 AM - 6 PM) a small always-on-top window offers a
120-second Zetamac sprint with the same default ranges:
    addition        (2-100) + (2-100)
    subtraction     addition problems in reverse
    multiplication  (2-12) x (2-100)
    division        multiplication problems in reverse
Like Zetamac, a correct answer advances automatically - no Enter needed.
Score = number correct in 120 s, so it is directly comparable to your Zetamac score.

Adaptive: operations and single-digit factors you are slow on come up more often
(every op still appears at least ~12% of the time), and the end screen names your
slowest fact with the fastest method for it.

Press Enter to start the sprint, Esc to skip. Logs: sprints.csv (scores), items.csv (every problem).

v2 (2026-12-21): each popup rotates between modes (see MODE_WEIGHTS):
    zetamac 40% | structure 25% | casemath 15% | fermi 6% | calibration 6% | answer 8%
Content lives in bank.py (cross-industry). Each mode logs to its own CSV in this folder.
Run: pythonw sharpen.py      Test now: python sharpen.py --now [--mode structure]
Start with Windows: python sharpen.py --install   (remove: --uninstall)
Sharpen.exe (from GitHub Releases) installs itself to Startup the first time you open it.
"""
import csv, datetime as dt, math, os, random, socket, subprocess, sys, time
import bank
import tkinter as tk
from collections import defaultdict
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)
# scores live in %LOCALAPPDATA%\Sharpen for the .exe, next to the script when run from source
HERE = (Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Sharpen") if FROZEN else Path(__file__).resolve().parent
HERE.mkdir(parents=True, exist_ok=True)
SPRINTS, ITEMS = HERE / "sprints.csv", HERE / "items.csv"
DURATION = 120
INTERVAL_MIN = 30
START_HOUR, END_HOUR = 9, 18
WEEKDAYS_ONLY = True
OPS = ["+", "-", "×", "÷"]

TIPS = {
    "+": "Add left to right: 47+38 -> 70+15 = 85.",
    "-": "Count up: 91-37 -> 37 to 40 is 3, to 91 is 51 -> 54.",
    "×": "Split: 7×48 = 7×50 - 7×2 = 350 - 14 = 336.",
    ("÷", 2): "Halve: split into tens and ones.",
    ("÷", 3): "Chunk by 30s: 267 = 240+27 -> 80+9 = 89.",
    ("÷", 4): "Halve twice.",
    ("÷", 5): "Double, then drop a zero: 435 -> 870 -> 87.",
    ("÷", 6): "Halve, then ÷3: 474 -> 237 -> 79.",
    ("÷", 7): "Chunk by 70s: 455 = 420+35 -> 60+5 = 65. Last digit: 7×5 ends in 5.",
    ("÷", 8): "Halve three times: 528 -> 264 -> 132 -> 66.",
    ("÷", 9): "Chunk by 90s: 513 = 450+63 -> 50+7 = 57.",
    ("÷", 10): "Drop the zero.",
    ("÷", 11): "Chunk by 110s: 594 = 550+44 -> 50+4 = 54.",
    ("÷", 12): "÷4 then ÷3: 552 -> 138 -> 46.",
}


# ---------------------------------------------------------------- history / adaptivity
def history():
    """avg seconds per op and per (op, small factor), from the last ~600 problems"""
    by_op, by_fact = defaultdict(list), defaultdict(list)
    if ITEMS.exists():
        rows = list(csv.DictReader(ITEMS.open(encoding="utf-8")))[-600:]
        for r in rows:
            s = float(r["seconds"])
            by_op[r["op"]].append(s)
            if r["op"] in ("×", "÷"):
                by_fact[(r["op"], int(r["small"]))].append(s)
    avg = lambda xs: sum(xs) / len(xs) if xs else None
    return {k: avg(v) for k, v in by_op.items()}, {k: avg(v) for k, v in by_fact.items()}, by_fact


def op_weights(op_avg):
    default = {"+": 2.5, "-": 3.0, "×": 4.0, "÷": 6.0}          # assume division is slowest until measured
    t = {o: (op_avg.get(o) or default[o]) for o in OPS}
    tot = sum(t.values())
    w = {o: max(0.12, t[o] / tot) for o in OPS}                # slower op -> more often, floor 12%
    s = sum(w.values())
    return {o: w[o] / s for o in OPS}


def make_problem(weights, fact_avg):
    op = random.choices(OPS, weights=[weights[o] for o in OPS])[0]
    if op in "+-":
        a, b = random.randint(2, 100), random.randint(2, 100)
        return (op, f"{a} + {b}", a + b, 0) if op == "+" else (op, f"{a + b} − {a}", b, 0)
    smalls = list(range(2, 13))
    sw = [(fact_avg.get((op, s)) or (6.0 if op == "÷" else 4.0)) ** 1.5 for s in smalls]   # slow facts more often
    s = random.choices(smalls, weights=sw)[0]
    big = random.randint(2, 100)
    return (op, f"{s} × {big}", s * big, s) if op == "×" else (op, f"{s * big} ÷ {s}", big, s)


def append(path, header, row):
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def past_scores():
    if not SPRINTS.exists():
        return []
    return [int(r["score"]) for r in csv.DictReader(SPRINTS.open(encoding="utf-8"))]


# ---------------------------------------------------------------- window
def zetamac():
    op_avg, fact_avg, _ = history()
    weights = op_weights(op_avg)
    scores = past_scores()
    pb = max(scores) if scores else 0
    sid = dt.datetime.now().strftime("%Y%m%d-%H%M%S")

    BG, FG, ACC, DIM = "#1f2430", "#f2f2f2", "#7fc8ff", "#9aa3b2"
    root = tk.Tk()
    root.title("Zetamac sprint")
    root.attributes("-topmost", True)
    root.resizable(False, False)
    root.configure(bg=BG, padx=24, pady=18)

    top = tk.Frame(root, bg=BG); top.pack(fill="x")
    tk.Label(top, text="⏱  Zetamac sprint", bg=BG, fg=ACC, font=("Segoe UI", 10, "bold")).pack(side="left")
    timer = tk.Label(top, text=f"{DURATION}s", bg=BG, fg=DIM, font=("Consolas", 11)); timer.pack(side="right")
    scorel = tk.Label(top, text="", bg=BG, fg="#a6e3a1", font=("Consolas", 11)); scorel.pack(side="right", padx=12)

    prob = tk.Label(root, text="Press Enter to start", bg=BG, fg=FG, font=("Consolas", 26), width=16)
    prob.pack(pady=(14, 8))
    e = tk.Entry(root, font=("Consolas", 22), width=8, justify="center")
    e.pack()
    last = f"PB {pb}" + (f"  ·  last {scores[-1]}" if scores else "  ·  first sprint")
    info = tk.Label(root, text=f"120 s · Zetamac ranges · {last}\nEnter = start   ·   Esc = skip",
                    bg=BG, fg=DIM, font=("Segoe UI", 9), justify="center", wraplength=380)
    info.pack(pady=(10, 0))

    st = {"running": False, "score": 0, "cur": None, "t_item": 0, "t_end": 0, "items": []}

    def next_problem():
        st["cur"] = make_problem(weights, fact_avg)
        st["t_item"] = time.time()
        prob.config(text=st["cur"][1] + " =")
        e.delete(0, "end")

    def tick():
        if not st["running"]:
            return
        left = st["t_end"] - time.time()
        if left <= 0:
            return end()
        timer.config(text=f"{int(left) + 1}s", fg="#ff8a8a" if left < 10 else DIM)
        root.after(100, tick)

    def on_key(_=None):
        if not st["running"]:
            return
        txt = e.get().strip()
        if txt.lstrip("-").isdigit() and int(txt) == st["cur"][2]:      # auto-advance on correct, like Zetamac
            op, text, ans, small = st["cur"]
            secs = round(time.time() - st["t_item"], 2)
            st["items"].append((op, text, ans, small, secs))
            st["score"] += 1
            scorel.config(text=f"score {st['score']}")
            next_problem()

    def start(_=None):
        if st["running"] or st["t_end"]:
            return
        st["running"], st["t_end"] = True, time.time() + DURATION
        info.config(text="Type the answer - it moves on automatically when right. Esc = quit.")
        scorel.config(text="score 0")
        e.focus_set()
        next_problem(); tick()

    def end():
        st["running"] = False
        now = dt.datetime.now().isoformat(timespec="seconds")
        for op, text, ans, small, secs in st["items"]:
            append(ITEMS, ["timestamp", "sprint_id", "op", "problem", "answer", "small", "seconds"],
                   [now, sid, op, text, ans, small, secs])
        append(SPRINTS, ["timestamp", "sprint_id", "score", "duration_s"], [now, sid, st["score"], DURATION])
        # summary
        per = defaultdict(list)
        for op, _, _, small, secs in st["items"]:
            per[op].append(secs)
        op_txt = "   ".join(f"{o} {sum(v)/len(v):.1f}s" for o, v in sorted(per.items(), key=lambda x: OPS.index(x[0])))
        _, fact_avg2, by_fact = history()
        slow = [(k, v) for k, v in fact_avg2.items() if len(by_fact[k]) >= 3]
        tip = ""
        if slow:
            (op, s), v = max(slow, key=lambda kv: kv[1])
            tip = f"\nSlowest fact: {op}{s} ({v:.1f}s avg). {TIPS.get((op, s), TIPS.get(op, ''))}"
        elif per:
            o = max(per, key=lambda k: sum(per[k]) / len(per[k]))
            tip = f"\nSlowest op: {o}. {TIPS.get(o, '')}"
        new_pb = st["score"] > pb
        hist = past_scores()[-6:]
        prob.config(text=f"Score {st['score']}" + ("  🏆 PB!" if new_pb else ""), fg="#a6e3a1" if new_pb else FG)
        timer.config(text="done")
        e.config(state="disabled")
        info.config(text=f"Avg per problem:  {op_txt or '-'}\nLast sprints: {' → '.join(map(str, hist))}   (PB {max(pb, st['score'])}){tip}",
                    fg=FG, font=("Segoe UI", 10), justify="left")
        root.after(15000, root.destroy)
        root.bind("<Return>", lambda _e: root.destroy())

    def skip(_=None):
        st["running"] = False          # quitting mid-sprint is not logged (keeps scores comparable)
        root.destroy()

    root.bind("<Return>", start)
    e.bind("<KeyRelease>", on_key)
    root.bind("<Escape>", skip)
    root.protocol("WM_DELETE_WINDOW", skip)
    root.update_idletasks()
    w, h = root.winfo_width(), root.winfo_height()
    root.geometry(f"+{root.winfo_screenwidth() - w - 40}+{root.winfo_screenheight() - h - 90}")
    root.after(200, lambda: (root.focus_force(), e.focus_set()))
    root.mainloop()




# ================================================================ v2 modes
BG, FG, ACC, DIM, OK, BAD = "#1f2430", "#f2f2f2", "#7fc8ff", "#9aa3b2", "#a6e3a1", "#ff8a8a"
LOGS = {m: HERE / f"{m}.csv" for m in ("casemath", "structure", "fermi", "calibration", "answer", "books")}
MODE_WEIGHTS = {"zetamac": 36, "structure": 22, "casemath": 14, "books": 10, "fermi": 6, "calibration": 6, "answer": 6}
MODE_TITLES = {"structure": "🧭  Structure it", "casemath": "📊  Case math", "fermi": "🔭  Fermi estimate",
               "calibration": "🎯  Calibration", "answer": "🗣  Answer first", "books": "📚  Book models"}


def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")


def read_log(mode):
    p = LOGS[mode]
    return list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []


def pick(items, mode, k=1):
    """unseen items first, then least recently seen"""
    last = {}
    for i, row in enumerate(read_log(mode)):
        last[row["id"]] = i
    order = sorted(items, key=lambda it: (last.get(it[0], -1), random.random()))
    return order[:k]


def parse_num(txt):
    t = txt.strip().lower().replace(",", "").replace("$", "").replace("%", "").replace(" ", "")
    mult = 1
    for suf, m in (("t", 1e12), ("b", 1e9), ("m", 1e6), ("k", 1e3)):
        if t.endswith(suf):
            t, mult = t[:-1], m
            break
    try:
        return float(t) * mult
    except ValueError:
        return None


def fmt(x):
    if abs(x) >= 1e9: return f"{x/1e9:,.2f}B"
    if abs(x) >= 1e6: return f"{x/1e6:,.2f}M"
    if abs(x) >= 1e4: return f"{x:,.0f}"
    return f"{x:,.2f}".rstrip("0").rstrip(".")


class Popup:
    """Shared window: header (mode + timer), prompt, body built by each mode, info line."""
    def __init__(self, mode, width=560):
        self.root = tk.Tk()
        self.root.title(MODE_TITLES[mode])
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)
        self.root.configure(bg=BG, padx=22, pady=16)
        top = tk.Frame(self.root, bg=BG); top.pack(fill="x")
        tk.Label(top, text=MODE_TITLES[mode], bg=BG, fg=ACC, font=("Segoe UI", 10, "bold")).pack(side="left")
        self.timer = tk.Label(top, text="", bg=BG, fg=DIM, font=("Consolas", 11)); self.timer.pack(side="right")
        self.status = tk.Label(top, text="", bg=BG, fg=OK, font=("Consolas", 11)); self.status.pack(side="right", padx=12)
        self.prompt = tk.Label(self.root, text="", bg=BG, fg=FG, font=("Segoe UI", 14), wraplength=width,
                               justify="left", anchor="w")
        self.prompt.pack(fill="x", pady=(12, 8))
        self.body = tk.Frame(self.root, bg=BG); self.body.pack(fill="x")
        self.info = tk.Label(self.root, text="", bg=BG, fg=DIM, font=("Segoe UI", 10), wraplength=width,
                             justify="left", anchor="w")
        self.info.pack(fill="x", pady=(10, 0))
        self.t_end = None
        self.on_timeout = None
        self.root.bind("<Escape>", lambda _e: self.close())
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def entry(self, width=14):
        return tk.Entry(self.body, font=("Consolas", 18), width=width, justify="center")

    def text(self, height=7):
        return tk.Text(self.body, font=("Consolas", 11), width=64, height=height, wrap="word",
                       bg="#2a3040", fg=FG, insertbackground=FG, relief="flat", padx=8, pady=6)

    def countdown(self, secs, on_timeout):
        self.t_end, self.on_timeout = time.time() + secs, on_timeout
        self._tick()

    def stop_timer(self):
        self.t_end = None
        self.timer.config(text="")

    def _tick(self):
        if self.t_end is None:
            return
        left = self.t_end - time.time()
        if left <= 0:
            self.stop_timer(); self.on_timeout(); return
        self.timer.config(text=f"{int(left) + 1}s", fg=BAD if left < 10 else DIM)
        self.root.after(200, self._tick)

    def reposition(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        self.root.geometry(f"+{self.root.winfo_screenwidth() - w - 40}+{max(10, self.root.winfo_screenheight() - h - 90)}")

    def show(self, focus=None):
        self.reposition()
        self.root.after(200, lambda: (self.root.focus_force(), focus.focus_set() if focus else None))
        self.root.mainloop()

    def close(self):
        self.t_end = None
        try:
            self.root.destroy()
        except tk.TclError:
            pass


def self_score(p, on_score):
    """bind keys 0-3 for a self score"""
    def key(e):
        if e.char and e.char in "0123":
            for c in "0123":
                p.root.unbind(c)
            on_score(int(e.char))
    for c in "0123":
        p.root.bind(c, key)


# ---------------------------------------------------------------- Structure it
def structure_mode():
    sid, typ, prompt, ref = pick(bank.STRUCTURE, "structure")[0]
    p = Popup("structure", width=600)
    p.prompt.config(text=prompt)
    box = p.text(8); box.pack(fill="x")
    p.info.config(text=f"[{typ}]  Break it into 3-5 parts that don't overlap and leave no gaps (MECE). "
                       "Start from an equation if one exists (Profit = Rev − Cost...). Say your first hypothesis.\n"
                       "Ctrl+Enter = reveal reference · 90 s · Esc = skip")
    t0 = time.time()
    st = {"done": False}

    def reveal(_=None):
        if st["done"]:
            return "break"
        st["done"] = True; p.stop_timer()
        resp = box.get("1.0", "end").strip()
        secs = round(time.time() - t0)
        box.config(state="disabled", height=min(8, max(3, resp.count("\n") + 2)))
        p.info.config(text="REFERENCE\n" + ref + "\n\nScore yourself - press 0, 1, 2 or 3 (1 point each):\n"
                      "  • Parts don't overlap and nothing big is missing (MECE)\n"
                      "  • Started from an equation / driver tree, not a list of buzzwords\n"
                      "  • Named a first hypothesis or what to check first", fg=FG)
        p.reposition()
        p.root.focus_force()

        def done(score):
            append(LOGS["structure"], ["timestamp", "id", "type", "prompt", "response", "seconds", "self_score"],
                   [now_iso(), sid, typ, prompt, resp, secs, score])
            rows = read_log("structure")[-10:]
            avg = sum(int(r_["self_score"]) for r_ in rows) / len(rows)
            p.status.config(text=f"{score}/3 · last {len(rows)} avg {avg:.1f}")
            p.root.after(2500, p.close)
        self_score(p, done)
        return "break"

    box.bind("<Control-Return>", reveal)
    p.countdown(90, reveal)
    p.show(box)


# ---------------------------------------------------------------- Case math
def casemath_mode(n=5):
    p = Popup("casemath", width=520)
    e = p.entry(); e.pack(anchor="w")
    st = {"i": 0, "score": 0, "cur": None, "t": 0, "wait": False, "rows": []}
    sid = dt.datetime.now().strftime("%Y%m%d-%H%M%S")

    def nxt():
        if st["i"] == n:
            return finish()
        st["i"] += 1; st["wait"] = False
        st["cur"] = bank.case_problem(); st["t"] = time.time()
        p.prompt.config(text=st["cur"][1], fg=FG)
        p.status.config(text=f"Q {st['i']}/{n} · {st['score']} right")
        p.info.config(text="Type the number (no % or $ needed) · Enter = submit · ±2% or ±0.5 pt counts", fg=DIM)
        e.config(state="normal"); e.delete(0, "end"); e.focus_set()

    def submit(_=None):
        _submit()
        return "break"              # stop the window-level Enter binding firing too

    def _submit():
        if st["wait"]:
            return nxt()
        if e.cget("state") == "disabled":
            return
        v = parse_num(e.get())
        if v is None:
            return
        kind, prompt, ans, tol, method = st["cur"]
        ok = abs(v - ans) <= tol
        secs = round(time.time() - st["t"], 1)
        st["rows"].append([now_iso(), sid, kind, prompt, round(ans, 3), v, int(ok), secs])
        e.config(state="disabled")
        if ok:
            st["score"] += 1
            p.info.config(text=f"✓  {fmt(ans)}  ({secs}s)", fg=OK)
            p.root.after(900, nxt)
        else:
            st["wait"] = True
            p.info.config(text=f"✗  Answer: {fmt(ans)}   (you: {fmt(v)})\nMethod: {method}\nEnter = next", fg=BAD)
            p.root.focus_set()

    def finish():
        for row in st["rows"]:
            append(LOGS["casemath"], ["timestamp", "sprint_id", "kind", "problem", "answer", "response", "correct", "seconds"], row)
        by = defaultdict(list)
        for r_ in read_log("casemath")[-200:]:
            by[r_["kind"]].append(int(r_["correct"]))
        weak = sorted((sum(v) / len(v), k) for k, v in by.items() if len(v) >= 2)[:2]
        avg_s = sum(r_[-1] for r_ in st["rows"]) / max(1, len(st["rows"]))
        p.prompt.config(text=f"Case math: {st['score']}/{n}   ·   {avg_s:.0f}s per question",
                        fg=OK if st["score"] >= 4 else FG)
        p.info.config(text=("Weakest types (all-time): " + ", ".join(f"{k} {a:.0%}" for a, k in weak) +
                            "\nTarget: 5/5 at under 20 s each. Enter = close") if weak else
                      "Target: 5/5 at under 20 s each. Enter = close", fg=FG)
        e.pack_forget(); p.status.config(text="done")
        p.root.bind("<Return>", lambda _e: p.close()); p.root.after(12000, p.close)

    e.bind("<Return>", submit)
    p.root.bind("<Return>", lambda _e: nxt() if st["wait"] else None)
    nxt()
    p.show(e)


# ---------------------------------------------------------------- Fermi
def fermi_mode():
    fid, prompt, ans, unit, note = pick(bank.FERMI, "fermi")[0]
    p = Popup("fermi", width=560)
    p.prompt.config(text=prompt)
    tk.Label(p.body, text="Your estimate (12k, 3.5M, 2B ok):", bg=BG, fg=DIM, font=("Segoe UI", 9)).pack(anchor="w")
    e = p.entry(16); e.pack(anchor="w")
    tk.Label(p.body, text="How you got it (one line: A × B ÷ C):", bg=BG, fg=DIM,
             font=("Segoe UI", 9)).pack(anchor="w", pady=(8, 0))
    why = tk.Entry(p.body, font=("Consolas", 11), width=64); why.pack(anchor="w")
    p.info.config(text="Enter on the number → reasoning · Enter on reasoning = submit · 150 s · Esc = skip")
    t0 = time.time(); st = {"done": False}

    def submit(_=None):
        _submit()
        return "break"

    def _submit():
        if st["done"]:
            return
        v = parse_num(e.get())
        if v is None or v <= 0:
            if p.t_end is None:          # timed out with no answer: close without logging
                return p.close()
            p.info.config(text="Enter a positive number first (e.g. 120k).", fg=BAD); e.focus_set(); return
        st["done"] = True; p.stop_timer()
        ratio = max(v / ans, ans / v)
        verdict = ("great (within 1.5×)" if ratio <= 1.5 else "good (within 2×)" if ratio <= 2 else
                   "ok (within 3×)" if ratio <= 3 else "off - find the assumption that broke")
        append(LOGS["fermi"], ["timestamp", "id", "prompt", "guess", "actual", "ratio", "reasoning", "seconds"],
               [now_iso(), fid, prompt, v, ans, round(ratio, 2), why.get().strip(), round(time.time() - t0)])
        rows = read_log("fermi")
        hit2 = sum(float(r_["ratio"]) <= 2 for r_ in rows) / len(rows)
        p.prompt.config(text=f"{prompt}\nActual ≈ {fmt(ans)} {unit}   ·   You: {fmt(v)}   ·   off by {ratio:.1f}×")
        p.info.config(text=f"{verdict}\nOne way to get there: {note}\n\nAll-time within 2×: {hit2:.0%} of {len(rows)} "
                           "(target 70%+). Enter = close", fg=FG)
        p.status.config(text=verdict.split(" ")[0])
        e.config(state="disabled"); why.config(state="disabled")
        p.root.focus_set()
        p.root.bind("<Return>", lambda _e: p.close()); p.root.after(20000, p.close)

    e.bind("<Return>", lambda _e: (why.focus_set(), "break")[1])
    why.bind("<Return>", submit)
    p.countdown(150, _submit)
    p.show(e)


# ---------------------------------------------------------------- Calibration
def calibration_mode(n=3):
    qs = pick(bank.CALIB, "calibration", n)
    p = Popup("calibration", width=520)
    row = tk.Frame(p.body, bg=BG); row.pack(anchor="w")
    tk.Label(row, text="Low", bg=BG, fg=DIM, font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
    tk.Label(row, text="High", bg=BG, fg=DIM, font=("Segoe UI", 9)).grid(row=0, column=1, sticky="w", padx=(12, 0))
    lo = tk.Entry(row, font=("Consolas", 16), width=12, justify="center"); lo.grid(row=1, column=0)
    hi = tk.Entry(row, font=("Consolas", 16), width=12, justify="center"); hi.grid(row=1, column=1, padx=(12, 0))
    st = {"i": -1, "wait": False, "hits": 0, "over": False}

    def nxt():
        st["i"] += 1; st["wait"] = False
        if st["i"] == len(qs):
            return finish()
        cid, q, ans, unit = qs[st["i"]]
        p.prompt.config(text=f"{q}  ({unit})", fg=FG)
        p.status.config(text=f"Q {st['i'] + 1}/{len(qs)}")
        p.info.config(text="Give a range you are 90% sure contains the answer.\n"
                           "Enter on Low → High · Enter on High = submit", fg=DIM)
        for w in (lo, hi):
            w.config(state="normal"); w.delete(0, "end")
        lo.focus_set()

    def submit(_=None):
        if st["wait"] or st["over"]:
            return
        a, b = parse_num(lo.get()), parse_num(hi.get())
        if a is None or b is None:
            return
        a, b = min(a, b), max(a, b)
        cid, q, ans, unit = qs[st["i"]]
        hit = a <= ans <= b
        st["hits"] += hit; st["wait"] = True
        append(LOGS["calibration"], ["timestamp", "id", "question", "low", "high", "actual", "hit"],
               [now_iso(), cid, q, a, b, ans, int(hit)])
        for w in (lo, hi):
            w.config(state="disabled")
        p.info.config(text=f"{'✓ inside' if hit else '✗ outside'} your range - answer: {fmt(ans)} {unit}\nEnter = next",
                      fg=OK if hit else BAD)
        p.root.focus_set()
        return "break"

    def finish():
        st["over"] = True
        rows = read_log("calibration")
        rate = sum(int(r_["hit"]) for r_ in rows) / len(rows)
        advice = ("Overconfident - widen your ranges." if rate < 0.8 else
                  "Well calibrated." if rate <= 0.95 else "Ranges too wide - tighten them.")
        p.prompt.config(text=f"This round {st['hits']}/{len(qs)}   ·   All-time hit rate {rate:.0%} of {len(rows)} (target 90%)")
        p.info.config(text=advice + "  Most people start at 40-60%. Enter = close", fg=FG)
        row.pack_forget(); p.status.config(text="done")
        p.root.bind("<Return>", lambda _e: p.close()); p.root.after(12000, p.close)

    lo.bind("<Return>", lambda _e: (hi.focus_set(), "break")[1])
    hi.bind("<Return>", submit)
    p.root.bind("<Return>", lambda _e: nxt() if st["wait"] and not st["over"] else None)
    nxt()
    p.show(lo)


# ---------------------------------------------------------------- Answer first
def answer_mode():
    aid, prompt = pick(bank.ANSWER, "answer")[0]
    p = Popup("answer", width=580)
    p.prompt.config(text=prompt)
    box = p.text(6); box.pack(fill="x")
    p.info.config(text="Answer in the first sentence. Then 2-3 reasons. Under 60 words.\n"
                       "Ctrl+Enter = done · 120 s · Esc = skip")
    t0 = time.time(); st = {"done": False}

    def reveal(_=None):
        if st["done"]:
            return "break"
        st["done"] = True; p.stop_timer()
        resp = box.get("1.0", "end").strip()
        secs = round(time.time() - t0)
        box.config(state="disabled")
        words = len(resp.split())
        p.info.config(text=f"{words} words.\n\n" + bank.ANSWER_CHECKLIST + "\n\nPress 0, 1, 2 or 3.", fg=FG)
        p.reposition()
        p.root.focus_force()

        def done(score):
            append(LOGS["answer"], ["timestamp", "id", "prompt", "response", "words", "seconds", "self_score"],
                   [now_iso(), aid, prompt, resp, words, secs, score])
            p.status.config(text=f"{score}/3 · logged for Monday review")
            p.root.after(2500, p.close)
        self_score(p, done)
        return "break"

    box.bind("<Control-Return>", reveal)
    p.countdown(120, reveal)
    p.show(box)


# ---------------------------------------------------------------- Book models (8 pillars)
def books_mode():
    bid, pillar, book, lesson, prompt, ref = pick(bank.BOOKS, "books")[0]
    p = Popup("books", width=600)
    p.prompt.config(text=f"{pillar} · {book}\n\n{lesson}\n\nAPPLY IT: {prompt}")
    box = p.text(5); box.pack(fill="x")
    p.info.config(text="Write your 1–3 sentence application · Ctrl+Enter = reveal reference · 90 s · Esc = skip")
    t0 = time.time(); st = {"done": False}

    def reveal(_=None):
        if st["done"]:
            return "break"
        st["done"] = True; p.stop_timer()
        resp = box.get("1.0", "end").strip()
        secs = round(time.time() - t0)
        box.config(state="disabled", height=min(7, max(3, resp.count("\n") + 2)))
        p.info.config(text="REFERENCE\n" + ref + "\n\nScore yourself - press 0, 1, 2 or 3 (1 point each):\n"
                      "  • Named the book's core mechanism accurately\n"
                      "  • Applied it to a concrete decision or metric\n"
                      "  • Identified the trade-off, failure mode, or guardrail", fg=FG)
        p.reposition()
        p.root.focus_force()

        def done(score):
            append(LOGS["books"], ["timestamp", "id", "pillar", "book", "prompt", "response", "seconds", "self_score"],
                   [now_iso(), bid, pillar, book, prompt, resp, secs, score])
            rows = read_log("books")[-10:]
            avg = sum(int(r_["self_score"]) for r_ in rows) / len(rows)
            p.status.config(text=f"{score}/3 · last {len(rows)} avg {avg:.1f}")
            p.root.after(2500, p.close)
        self_score(p, done)
        return "break"

    box.bind("<Control-Return>", reveal)
    p.countdown(90, reveal)
    p.show(box)


# ---------------------------------------------------------------- scheduler
MODES = {"zetamac": zetamac, "structure": structure_mode, "casemath": casemath_mode,
         "fermi": fermi_mode, "calibration": calibration_mode, "answer": answer_mode, "books": books_mode}


def choose_mode():
    return random.choices(list(MODE_WEIGHTS), weights=list(MODE_WEIGHTS.values()))[0]


def run(mode):
    try:
        MODES[mode]()
    except Exception as ex:          # never let one bad popup kill the 30-minute scheduler
        append(HERE / "errors.csv", ["timestamp", "mode", "error"], [now_iso(), mode, repr(ex)])


def active(now):
    return (not WEEKDAYS_ONLY or now.weekday() < 5) and START_HOUR <= now.hour < END_HOUR


STARTUP = Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup" / "Sharpen.lnk"


def install():
    """Create a Startup shortcut so the popups run whenever Windows starts."""
    if FROZEN:
        target, args, wd = sys.executable, "", str(Path(sys.executable).parent)
    else:
        pyw = Path(sys.executable).with_name("pythonw.exe")
        target, args, wd = str(pyw if pyw.exists() else sys.executable), f'"{Path(__file__).resolve()}"', str(Path(__file__).resolve().parent)
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK);"
          "$s.TargetPath=$env:TGT;$s.Arguments=$env:ARGS;$s.WorkingDirectory=$env:WD;$s.Save()")
    env = dict(os.environ, LNK=str(STARTUP), TGT=target, ARGS=args, WD=wd)
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], env=env, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def uninstall():
    if STARTUP.exists():
        STARTUP.unlink()


def message(title, text):
    r = tk.Tk(); r.withdraw()
    from tkinter import messagebox
    messagebox.showinfo(title, text, parent=r); r.destroy()


def single_instance():
    """Return a socket that holds the lock, or None if Sharpen is already running."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 47613)); return s
    except OSError:
        return None


def main():
    if "--uninstall" in sys.argv:
        uninstall(); return message("Sharpen", "Removed from Startup. Popups stop after you restart or end Sharpen in Task Manager.")
    if "--install" in sys.argv:
        install(); print(f"Installed: {STARTUP}"); return
    if "--now" not in sys.argv:
        lock = single_instance()
        if lock is None:
            return                     # already running (e.g. started at login, then double-clicked)
        if FROZEN and not STARTUP.exists():
            install()
            message("Sharpen is running", "A 2-minute drill will pop up every 30 minutes, Mon-Fri 9 AM - 6 PM.\n\n"
                    "It starts automatically with Windows from now on.\n"
                    "To remove: run  Sharpen.exe --uninstall")
    if "--now" in sys.argv:
        run(sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else choose_mode())
        if "--once" in sys.argv:
            return
    while True:
        time.sleep(INTERVAL_MIN * 60)
        if active(dt.datetime.now()):
            run(choose_mode())


if __name__ == "__main__":
    main()
