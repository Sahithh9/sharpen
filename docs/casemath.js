// Case-math generators (port of bank.py CASE_MATH). Each returns
// [kind, prompt, answer, absTol, relTol, method].
const R = {
  int: (a, b) => a + Math.floor(Math.random() * (b - a + 1)),
  pick: (xs) => xs[Math.floor(Math.random() * xs.length)],
};
const comma = (n) => n.toLocaleString("en-US");

const CASE_MATH = [
  function pctChange() {
    const a = R.int(40, 400), g = R.pick([-1, 1]) * R.int(5, 60) / 100, b = Math.round(a * (1 + g));
    return ["% change", `Price went from $${a} to $${b}. % change?`, (b - a) / a * 100, 0.5, 0,
      "(new − old) / old. Find 10% first, then scale."];
  },
  function grossMargin() {
    const rev = R.int(20, 900) / 10, cogs = Math.round(rev * R.int(25, 75) / 10) / 10;
    return ["Gross margin", `Revenue $${rev}M, COGS $${cogs}M. Gross margin %?`, (rev - cogs) / rev * 100, 0.5, 0,
      "(rev − COGS) / rev. Estimate COGS/rev first, then 100 − that."];
  },
  function ebitMargin() {
    const rev = R.int(20, 200) / 10, gm = R.int(40, 80), opex = Math.round(rev * R.int(20, gm - 5) / 10) / 10;
    return ["EBIT margin", `Revenue $${rev}M, gross margin ${gm}%, opex $${opex}M. EBIT margin %?`,
      (rev * gm / 100 - opex) / rev * 100, 0.5, 0, "EBIT margin = GM% − opex/revenue. Convert opex to % of revenue."];
  },
  function cagr() {
    const s = R.int(5, 80), n = R.int(2, 5), g = R.int(5, 40) / 100, e = Math.round(s * (1 + g) ** n * 10) / 10;
    return ["CAGR", `Revenue grew from $${s}M to $${e}M in ${n} years. CAGR %?`, ((e / s) ** (1 / n) - 1) * 100, 1.0, 0,
      "Simple avg = (ratio−1)/n is too high; CAGR is a bit lower. 2× in 5 yrs ≈ 15%, in 3 yrs ≈ 26%, in 2 ≈ 41%."];
  },
  function breakeven() {
    const fixed = R.int(20, 500) * 1000, price = R.pick([19, 29, 39, 49, 59, 79, 89, 99, 149]);
    const v = Math.round(price * R.int(20, 70) / 100);
    return ["Break-even", `Fixed costs $${comma(fixed)}, price $${price}, variable cost $${v}/unit. Break-even units?`,
      fixed / (price - v), 0, 0.02, "Fixed / (price − variable cost) = fixed / contribution per unit."];
  },
  function marketSize() {
    const pop = R.pick([10, 20, 40, 80, 120, 330]), pen = R.pick([2, 5, 10, 15, 25, 40]);
    const freq = R.pick([1, 2, 4, 6, 12]), price = R.pick([5, 10, 25, 40, 60, 100]);
    return ["Market size", `${pop}M people × ${pen}% buy × ${freq} times/yr × $${price}. Market size in $M?`,
      pop * pen / 100 * freq * price, 0, 0.02, "Multiply in the easiest order; track zeros separately."];
  },
  function ltv() {
    const arpu = R.pick([20, 30, 50, 80, 100, 150]), gm = R.pick([50, 60, 70, 75, 80]), ch = R.pick([2, 3, 4, 5, 8]);
    return ["LTV", `Monthly revenue per customer $${arpu}, gross margin ${gm}%, monthly churn ${ch}%. LTV in $?`,
      arpu * gm / 100 / (ch / 100), 0, 0.02, "LTV = monthly gross profit / monthly churn. Avg life = 1/churn months."];
  },
  function payback() {
    const cac = R.pick([100, 150, 200, 300, 450, 600, 900]), arpu = R.pick([20, 30, 40, 50, 75, 100]), gm = R.pick([50, 60, 75, 80]);
    return ["CAC payback", `CAC $${cac}, monthly revenue/customer $${arpu}, gross margin ${gm}%. Payback months?`,
      cac / (arpu * gm / 100), 0, 0.02, "CAC / monthly gross profit per customer."];
  },
  function priceCut() {
    const gm = R.pick([30, 40, 50, 60, 70]); let c = R.pick([5, 10, 15, 20]);
    if (c >= gm) c = 5;
    return ["Price cut", `Gross margin ${gm}%. Cut price ${c}%. Volume increase needed to keep gross profit flat, %?`,
      c / (gm - c) * 100, 1.0, 0, "Cut / (margin − cut). At 50% margin, a 10% cut needs +25% volume."];
  },
  function perpetuity() {
    const cf = R.pick([2, 5, 8, 10, 12, 20, 50]), rr = R.pick([8, 9, 10, 12]), g = R.pick([2, 3, 4]);
    return ["Valuation", `Cash flow $${cf}M next year, growing ${g}%/yr forever, discount rate ${rr}%. Value in $M?`,
      cf / ((rr - g) / 100), 0, 0.02, "Growing perpetuity = CF / (r − g)."];
  },
  function share() {
    const tot = R.int(50, 900), x = R.int(5, tot - 5);
    return ["Share", `Segment $${x}M of total $${tot}M. Share %?`, x / tot * 100, 0.5, 0,
      "Find 10% of total, count how many tens, adjust."];
  },
  function rule72() {
    const g = R.pick([3, 4, 6, 8, 9, 12, 18, 24]);
    return ["Doubling time", `Growing ${g}% per year. Years to double (rule of 72)?`, 72 / g, 0.6, 0, "72 / growth rate."];
  },
  function perUnit() {
    const units = R.pick([20, 40, 50, 80, 120, 250]), price = R.pick([12, 18, 25, 35, 45, 60, 85]);
    const rev = Math.round(units * price / 10) / 100;
    return ["Per unit", `Revenue $${rev}M on ${units}K units. Average price per unit $?`, rev * 1e6 / (units * 1000), 0, 0.02,
      "$M / K units = $ thousands per unit → move decimal: $1M/20K = $50."];
  },
  function mixMargin() {
    const a = R.pick([20, 30, 40, 60, 70]), m1 = R.pick([20, 30, 40]), m2 = R.pick([50, 60, 70, 80]);
    return ["Mix margin", `${a}% of revenue at ${m1}% margin, the rest at ${m2}% margin. Blended margin %?`,
      (a * m1 + (100 - a) * m2) / 100, 0.5, 0, "Weighted average: start at one margin, move toward the other by the mix share."];
  },
];

function caseProblem() {
  const [kind, prompt, ans, absTol, relTol, method] = R.pick(CASE_MATH)();
  return { kind, prompt: `[${R.pick(BANK.INDUSTRIES)}] ${prompt}`, ans, tol: Math.max(absTol, relTol * Math.abs(ans)), method };
}
