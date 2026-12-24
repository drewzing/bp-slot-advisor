// Runs the script inside index.html. Needs Node and nothing else: node --test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const read = f => readFileSync(new URL(`../${f}`, import.meta.url), "utf8");
const html = read("index.html");
const script = html.slice(html.indexOf("const SYMS ="), html.indexOf("// ---------- UI ----------"));

// The page's solver and counting code, as if the page were open at `hostname`.
function load({ hostname = "drewzing.github.io", site = "example", navigator = {}, referrer = "" } = {}) {
  const sent = [];
  const src = script.replace(/const SITE = "[^"]*";/, `const SITE = ${JSON.stringify(site)};`);
  const page = new Function("globalThis", "navigator", "document", "fetch",
    `${src}\nreturn { score, options, spinEV, countUrl, count, COUNT_NAMES };`)(
    { location: { hostname } }, navigator, { referrer },
    (url, init) => { sent.push({ url: new URL(url), init }); return Promise.resolve(); });
  return { ...page, sent };
}

test("the page agrees with slot_policy_full.csv on every hand", () => {
  const { score, options } = load();
  const [, ...rows] = read("slot_policy_full.csv").trim().split(/\r?\n/).map(l => l.split(","));
  assert.equal(rows.length, 330 * 5);
  const near = (a, b, at) => assert.ok(Math.abs(a - b) <= 0.000501, `${at}: page ${a}, CSV ${b}`);
  for (const r of rows) {
    const hand = r.slice(0, 4), [left, payout, best, bestEV, next, nextEV] = r.slice(4);
    const at = r.slice(0, 5).join(" ");
    const got = options(hand, +left);
    const name = o => o.act === "stop" ? "stop" : `reroll ${o.act}`;
    assert.equal(score(hand), +payout, at);
    assert.equal(name(got[0]), best, at);
    assert.equal(name(got[1]), next, at);
    near(got[0].ev, +bestEV, at);
    near(got[1].ev, +nextEV, at);
  }
});

test("EV per spin matches the README", () => {
  const { spinEV } = load();
  assert.deepEqual([3, 5, 0].map(r => spinEV(r).toFixed(2)), ["0.43", "0.80", "-0.12"]);
});

test("a visit sends the page, and only the origin of the referrer", () => {
  const p = load({ referrer: "https://www.reddit.com/r/BluePrince/?q=private" });
  p.count(); p.count();
  assert.equal(p.sent.length, 1);
  const { url, init } = p.sent[0];
  assert.equal(url.origin + url.pathname, "https://example.goatcounter.com/count");
  const { rnd, ...q } = Object.fromEntries(url.searchParams);
  assert.deepEqual(q, { p: "/bp-slot-advisor/", t: "Blue Prince Casino Advisor", r: "https://www.reddit.com" });
  assert.equal(init.referrerPolicy, "no-referrer");
  assert.equal(init.credentials, "omit");
});

test("internal, missing and non-web referrers are left out", () => {
  for (const referrer of ["", "https://drewzing.github.io/anagrammar/", "android-app://com.example/", "junk"])
    assert.equal(new URL(load().countUrl(undefined, referrer)).searchParams.has("r"), false, referrer);
});

test("only listed names are sent, as events with no referrer", () => {
  const p = load({ referrer: "https://www.reddit.com/" });
  p.count("crown crown crown blank");
  assert.equal(p.sent.length, 0);
  for (const n of p.COUNT_NAMES) p.count(n);
  assert.deepEqual(p.sent.map(s => s.url.searchParams.get("p")), [...p.COUNT_NAMES]);
  assert.ok(p.sent.every(s => s.url.searchParams.get("e") === "true" && !s.url.searchParams.has("r")));
});

test("every count(...) call on the page uses a listed name", () => {
  const { COUNT_NAMES } = load();
  const used = [...html.slice(html.indexOf("// ---------- UI ----------")).matchAll(/\bcount\("([^"]+)"\)/g)].map(m => m[1]);
  assert.deepEqual([...used].sort(), [...COUNT_NAMES].sort());
});

test("nothing is sent off the public page, unconfigured, automated, or opted out", () => {
  for (const o of [{ hostname: "" }, { hostname: "localhost" }, { hostname: "fork.github.io" }, { site: "" },
    { navigator: { webdriver: true } }, { navigator: { globalPrivacyControl: true } }, { navigator: { doNotTrack: "1" } }]) {
    const p = load(o);
    p.count(); p.count("slots: symbol picked");
    assert.equal(p.sent.length, 0, JSON.stringify(o));
  }
});

test("opening the page loads nothing from another site", () => {
  assert.doesNotMatch(html, /<(?:script|img|iframe)\b[^>]*\bsrc="(?:https?:)?\/\//);
  assert.doesNotMatch(html, /<link\b[^>]*rel="(?:stylesheet|preconnect)"/);
  assert.doesNotMatch(html, /url\(["']?(?:https?:)?\/\//);
});
