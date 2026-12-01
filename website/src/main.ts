import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Case {
  z: number;
  objects: number;
  delta: number;
  delta_ci95: [number, number];
  discordant_objects_batch: number;
  ri_batch: number;
  ri_sequential: number;
  added_queueing_latency: { lru: number; lru_mad: number };
  verdict: string;
  claim_ids: string[];
  primary: boolean;
}

const PREFS_KEY = "study-035-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const f4 = (x: number) => x.toFixed(4);
const count = (x: number) => x.toLocaleString("en-US");

function reading(c: Case): string {
  if (c.verdict.startsWith("supports")) return "Interval above 0: supports the prediction, small effect";
  if (c.verdict.startsWith("tie")) return "Tie: interval inside the equivalence margin";
  return "Inconclusive: discordant objects below the floor of 20";
}

function el(tag: string, text?: string, cls?: string): HTMLElement {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function pairs(dl: HTMLElement, rows: [string, string][]): void {
  dl.replaceChildren();
  for (const [k, v] of rows) { dl.append(el("dt", k), el("dd", v)); }
}

function caseRows(c: Case): [string, string][] {
  const rows: [string, string][] = [
    ["Reading", reading(c)],
    ["Delta", f4(c.delta)],
    ["95% interval", `${f4(c.delta_ci95[0])} to ${f4(c.delta_ci95[1])}`],
    ["Discordant objects", `${c.discordant_objects_batch} (floor 20)`],
  ];
  if (c.primary) {
    rows.push(["Objects", count(c.objects)]);
    rows.push(["Improvement, batch release", f4(c.ri_batch)]);
    rows.push(["Improvement, sequential release", f4(c.ri_sequential)]);
    rows.push(["Added queueing latency", `${count(c.added_queueing_latency.lru_mad)} timesteps for LRU-MAD, ${count(c.added_queueing_latency.lru)} for LRU`]);
  }
  rows.push(["Claims", c.claim_ids.join(", ")]);
  return rows;
}

function drawChart(cases: Case[], chosen: number): void {
  const svg = $<HTMLElement>("#chart");
  const ns = "http://www.w3.org/2000/svg";
  const lo = -0.001, hi = 0.006, x0 = 120, x1 = 536;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  [...svg.querySelectorAll("g")].forEach((g) => g.remove());
  const g = document.createElementNS(ns, "g");
  const add = (name: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(ns, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    g.append(n);
  };
  add("line", { x1: x(0), y1: 16, x2: x(0), y2: 168, class: "zero" });
  add("text", { x: x(0), y: 188, "text-anchor": "middle", class: "tick" }, "0");
  cases.forEach((c, i) => {
    const y = 40 + i * 52;
    const on = c.z === chosen;
    add("text", { x: 16, y: y + 5, class: on ? "row on" : "row" }, `Z = ${c.z}`);
    add("line", { x1: x(c.delta_ci95[0]), y1: y, x2: x(c.delta_ci95[1]), y2: y, class: on ? "ci on" : "ci" });
    add("circle", { cx: x(c.delta), cy: y, r: 6, class: on ? "pt on" : "pt" });
    add("text", { x: x(c.delta), y: y - 12, "text-anchor": "middle", class: "val" }, f4(c.delta));
  });
  svg.append(g);
  $<HTMLElement>("#chart-desc").textContent = cases.map((c) => `Z = ${c.z}: delta ${f4(c.delta)}, interval ${f4(c.delta_ci95[0])} to ${f4(c.delta_ci95[1])}`).join("; ");
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const prefs = readPrefs(PREFS_KEY, { z: 20, compare: 5 });
  const valid = (z: unknown) => cases.some((c) => c.z === z);
  let chosen = valid(prefs.z) ? prefs.z : 20;
  let other = valid(prefs.compare) && prefs.compare !== chosen ? prefs.compare : cases.find((c) => c.z !== chosen)!.z;
  const byZ = (z: number) => cases.find((c) => c.z === z)!;

  const opts = $<HTMLElement>("#z-options");
  opts.replaceChildren();
  for (const c of cases) {
    const label = el("label", undefined, "z-row");
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "z";
    input.value = String(c.z);
    input.dataset.z = String(c.z);
    input.checked = c.z === chosen;
    input.addEventListener("change", () => { chosen = c.z; if (other === chosen) other = cases.find((k) => k.z !== chosen)!.z; update(); });
    label.append(input, el("span", `Z = ${c.z}`, "z-name"), el("span", reading(c).split(":")[0], "z-verdict"));
    opts.append(label);
  }
  const select = $<HTMLSelectElement>("#compare");
  select.addEventListener("change", () => { other = Number(select.value); update(); });

  function update(): void {
    const a = byZ(chosen), b = byZ(other);
    $<HTMLElement>("#evidence-title").textContent = `Evidence at Z = ${a.z}`;
    pairs($("#evidence"), caseRows(a));
    select.replaceChildren(...cases.filter((c) => c.z !== chosen).map((c) => {
      const o = document.createElement("option");
      o.value = String(c.z);
      o.textContent = `Z = ${c.z}`;
      o.selected = c.z === other;
      return o;
    }));
    const out = $<HTMLElement>("#compare-out");
    out.replaceChildren();
    for (const c of [a, b]) {
      const block = el("div", undefined, c === a ? "cmp on" : "cmp");
      block.append(el("p", `Z = ${c.z}`, "cmp-z"), el("p", `Delta ${f4(c.delta)}, interval ${f4(c.delta_ci95[0])} to ${f4(c.delta_ci95[1])}`), el("p", reading(c)));
      out.append(block);
    }
    drawChart(cases, chosen);
    $<HTMLElement>("#export-status").textContent = "";
    writePrefs(PREFS_KEY, { z: chosen, compare: other });
  }

  $<HTMLButtonElement>("#export").addEventListener("click", () => {
    const a = byZ(chosen), b = byZ(other);
    const strip = ({ claim_ids: _c, primary: _p, ...rest }: Case) => rest;
    const ids = [...new Set([...a.claim_ids, ...b.claim_ids])].sort();
    downloadJson(`delayed-hits-z${a.z}-vs-z${b.z}.json`, { kind: "z-comparison", chosen: strip(a), compared: strip(b) }, data, ids);
    $<HTMLElement>("#export-status").textContent = `Saved delayed-hits-z${a.z}-vs-z${b.z}.json with claims ${ids.join(", ")}`;
  });

  const list = $<HTMLElement>("#claim-list");
  list.replaceChildren(...data.claims.map((c) => el("li", `${c.id}: ${c.text}`)));

  update();
}

function setupTrace(): void {
  const groups = [...document.querySelectorAll<SVGGElement>("#trace [data-step]")];
  const state = $<HTMLElement>("#playstate");
  const labels = ["Before the miss", "Miss: the fetch starts", "A request queues", "More requests queue", "Fetch completes", "Batch: all served at once", "Sequential: one per timestep"];
  const show = (i: number) => groups.forEach((g) => g.classList.toggle("off", Number(g.dataset.step) > i));
  const pb = new Playback(7, 700, (i) => { show(i); state.textContent = labels[i]; }, (s) => {
    if (s === "paused") state.textContent = `Paused at: ${state.textContent?.replace(/^Paused at: /, "")}`;
    if (s === "done") state.textContent = "Done: full trace shown";
  });
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), reset = $<HTMLButtonElement>("#reset");
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    [play, pause, reset].forEach((b) => { b.hidden = reduce; });
    if (reduce) { show(6); state.textContent = "Full trace shown (reduced motion)"; }
  };
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
  play.addEventListener("click", () => { pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  reset.addEventListener("click", () => { pb.pause(); show(6); state.textContent = "Showing the full trace"; });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || data.cases.length !== 3) throw new Error("unexpected data shape");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

setupTrace();
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
