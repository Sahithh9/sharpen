# Sharpen

Short reps for business judgment. Two minutes at a time, it trains the six skills behind good calls on numbers:

| Drill | What it trains |
|---|---|
| ⏱ Mental math | 120-second arithmetic sprint (Zetamac ranges), adapts to your slowest facts |
| 📊 Case math | Margins, CAGR, break-even, LTV, payback, valuation - 5 questions |
| 🧭 Structure it | Break a business problem into parts that don't overlap (MECE), then compare with a reference |
| 🔭 Fermi estimate | Size anything in 150 seconds |
| 🎯 Calibration | Give 90% confidence ranges and learn whether you are overconfident |
| 🗣 Answer first | Put the answer in sentence one (Pyramid Principle) |
| 📚 Book models | Teachable mental models & active-recall drills across 8 pillars (20 books) |

## Windows: popups every 30 minutes

1. Download **Sharpen.exe** from [Releases](../../releases/latest).
2. Double-click it. Windows may say "Windows protected your PC" because the app isn't code-signed: click **More info → Run anyway**.
3. That's it. A drill pops up every 30 minutes, Monday-Friday 9 AM-6 PM, and Sharpen starts with Windows from then on.

- Skip a popup: **Esc**.
- Remove it from Startup: run `Sharpen.exe --uninstall`, then end *Sharpen* in Task Manager.
- Your scores are saved in `%LOCALAPPDATA%\Sharpen` as CSV files.

Run from source instead (Python 3.10+, no extra packages): `pythonw desktop/sharpen.py`, and `python desktop/sharpen.py --install` to start it with Windows.

## iPhone, Android, Mac: the web app

Open **https://sahithh9.github.io/sharpen/** in Safari, tap **Share → Add to Home Screen**. It works offline and keeps your scores on your phone.
Phones can't pop up on a timer by themselves; on iPhone use Shortcuts → Automation → Time of Day → Open App → Sharpen.

## Add your own questions

Questions live in `desktop/bank.py`. After editing, regenerate the web copy:

```
cd desktop
python -c "import json,bank;d={k:getattr(bank,k) for k in ['STRUCTURE','FERMI','CALIB','ANSWER','ANSWER_CHECKLIST','INDUSTRIES','BOOKS']};open('../docs/bank.js','w',encoding='utf-8').write('const BANK = '+json.dumps(d,ensure_ascii=False)+';\n')"
```

and bump `VERSION` in `docs/sw.js` so installed phones pick up the change.

Facts in the Fermi and calibration questions are approximate (mostly 2023-2024 public figures). Corrections welcome.

## License

MIT © 2026 Sahith Kesina
