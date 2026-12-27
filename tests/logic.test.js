// Checks the timeline maths and the honesty of its wording.
// Run: node tests/logic.test.js   (no dependencies)
const fs = require("fs"), vm = require("vm"), path = require("path"), assert = require("assert");
const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");

// Pull the small pure helpers out of index.html and run them in a sandbox.
const grab = re => { const m = html.match(re); if (!m) throw new Error("missing " + re); return m[0]; };
const code = [
  grab(/const ym=s=>[^\n]*/), grab(/const months=[^\n]*/), grab(/const fmtYM=[^\n]*/),
  grab(/const topWhen=[^\n]*/), grab(/function stats\(p\)\{[\s\S]*?\n\}/), grab(/function stageFor\(p\)[^\n]*/),
  grab(/const PCT_WORDS=[^\n]*/), grab(/const pctShort=[^\n]*/), grab(/const dateLabel=[^\n]*/), grab(/const srcName=[^\n]*/),
  grab(/function verdict\(p,k\)\{[\s\S]*?\n\}/),
  grab(/function metres\(a,b\)[^\n]*/), grab(/const RADIUS=[^\n]*/), grab(/const fmtDay=[^\n]*|function fmtDay[^\n]*/), grab(/function photoProblem\([\s\S]*?\n\}/), grab(/function busiest\(\)\{[\s\S]*?return best\}/),
].join("\n");
const ctx = { P: [] }; vm.createContext(ctx); vm.runInContext(code + "\nthis.api={stats,verdict,stageFor,PCT_WORDS,pctShort,busiest,photoProblem};", ctx);
const { stats, verdict, stageFor, PCT_WORDS, pctShort, busiest, photoProblem } = ctx.api;

const ymOff = m => { const d = new Date(); d.setDate(1); d.setMonth(d.getMonth() + m); return d.toISOString().slice(0, 7); };
const bto = (launch, ecd, delayed = "") => ({ kind: "BTO", name: "Test", launch, ecd, delayed, remark: delayed ? "Covid19: May delay up to 6 months(s) 2027-01-01" : "" });
let n = 0; const t = (name, fn) => { fn(); n++; console.log("ok -", name); };

t("percentage is time elapsed, clamped 0-100", () => {
  assert.ok(Math.abs(stats(bto(ymOff(-12), ymOff(12))).pct - 50) < 5);  // within one month (~4%): "now" can be any day of the month
  assert.strictEqual(stats(bto(ymOff(-48), ymOff(-2))).pct, 100);
  assert.strictEqual(stats(bto(ymOff(2), ymOff(40))).pct, 0);
  assert.strictEqual(stats(bto("", ymOff(40))).pct, null);
});
t("announced delay moves the estimated date", () => {
  const k = stats(bto(ymOff(-24), ymOff(0), ymOff(6)));
  assert.ok(k.pct < 100 && k.delay === 6);
  assert.match(verdict(bto(ymOff(-24), ymOff(0), ymOff(6)), k).t, /Delay announced/);
});
t("estimated date passing never claims completion or keys", () => {
  for (const p of [bto(ymOff(-50), ymOff(-1)), { ...bto(ymOff(-50), ymOff(-1)), kind: "Condo" }]) {
    const v = verdict(p, stats(p)), text = (v.t + " " + v.d).toLowerCase().replace(/we have no confirmation[^.]*\./, "");
    assert.match(v.t, /Estimated date reached/);
    assert.match(v.d, /no confirmation/);
    assert.doesNotMatch(text, /due now|is complete|completed|ready|keys are ready/);
  }
  assert.strictEqual(stageFor(100), "Estimated date reached");
});
t("wording says estimated timeline, not progress", () => {
  assert.strictEqual(PCT_WORDS, "of estimated timeline elapsed");
  assert.doesNotMatch(html, /of the wait to keys is over|Due now|>Pace</);
});
t("not-launched projects show no percentage", () => {
  assert.strictEqual(pctShort(stats(bto("", ymOff(30)))), "Not launched");
});
t("first visit lands on the busiest cluster", () => {
  ctx.P = [{ ll: [1.30, 103.70] }, { ll: [1.301, 103.701] }, { ll: [1.302, 103.702] }, { ll: [1.40, 103.90] }];
  vm.runInContext("P=this.P", ctx);
  assert.deepStrictEqual(busiest().ll.slice(0, 1), [1.30]);
});
t("map sprites and sheet art never draw a finished building from dates alone", () => {
  assert.ok(html.includes("done=!!isDone") && html.includes("done=!!p.done"));
  assert.ok(!stats(bto(ymOff(-50), ymOff(-1))).done);
});
t("HDB's completed-block list marks partial progress, never from dates", () => {
  const p = { ...bto(ymOff(-50), ymOff(14)), part: { n: 3, of: 11, yr: 2026 } };
  const k = stats(p), v = verdict(p, k);
  assert.ok(!k.done && k.part.n === 3);
  assert.match(v.t, /3 of 11 blocks completed/);
  assert.match(pctShort(k), /3\/11/);
});
t("only a verified override marks a project complete", () => {
  const p = { ...bto(ymOff(-30), ymOff(18)), kind: "Condo", done: { top: ymOff(-1), keys: ymOff(0), how: "owners" } };
  const k = stats(p), v = verdict(p, k);
  assert.ok(k.done && k.pct === 100);
  assert.match(v.t, /Early completion/);
  assert.match(v.d, /owners/);
  assert.match(v.d, /about 19 months ahead/);
  const q = { ...bto(ymOff(-30), ymOff(-1)), kind: "Condo", done: { top: ymOff(-1), how: "owners" } };
  assert.match(verdict(q, stats(q)).t, /TOP obtained/);
  const y = { ...bto(ymOff(-40), "2028-12"), kind: "Condo", done: { top: "2026", how: "a report" } };
  const vy = verdict(y, stats(y));
  assert.match(vy.t, /Early completion/);
  assert.match(vy.d, /TOP reported in 2026\. That is about 2 years ahead of the Dec 2028 date/);
});
t("older photos need their own saved date and location", () => {
  const now = new Date(2026, 11, 28), day = n => new Date(now - n * 864e5), gps = [1.35, 103.85], launch = new Date(2025, 6, 1);
  assert.strictEqual(photoProblem({ date: day(90), gps }, launch, now), "");
  assert.strictEqual(photoProblem({ date: day(1), gps }, launch, now), "");
  assert.strictEqual(photoProblem({ date: day(1) }, launch, now), "");   // just taken: the page then asks for the current location
  assert.strictEqual(photoProblem({}, launch, now), "");
  assert.match(photoProblem({ date: day(90) }, launch, now), /no location saved/);
  assert.match(photoProblem({ gps }, launch, now), /date saved/);
  assert.match(photoProblem({ date: day(900), gps }, launch, now), /before this project launched/);
  assert.match(photoProblem({ date: day(-3), gps }, launch, now), /future/);
});
console.log(`\n${n} checks passed`);
