import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Reading { model: string; label: string; pairs: number; skipped_resampled: number; tv_v: number; tv_seq: number; tv_resampled_v: number | null }
interface Cluster { id: string; source: string; name: string; models: Reading[] }
interface ModelD { model: string; label: string; D: number }
type Data = StudyData & { run: string; clusters: Cluster[]; model_d: ModelD[]; pooled_D: number; pooled_D_ci95: [number, number]; margin: number };

const SAVED_EXAMPLE = "c016";
const PREFS_KEY = "study-123-bench";
const SVG = "http://www.w3.org/2000/svg";


const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const f3 = (x: number) => (x < 0 ? "-" : "") + Math.abs(x).toFixed(3);
const dOf = (r: Reading) => (r.tv_resampled_v === null ? null : r.tv_seq - r.tv_resampled_v);

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent?.appendChild(node);
  return node;
}

function claim(data: Data, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

// One ruler per model on a 0 to 1 TV scale: V, the 30-draw sample of V, Seq, and D drawn between the last two.
function rulers(cluster: Cluster, active = -1): HTMLElement {
  const x = (v: number) => `${(2 + v * 96).toFixed(2)}%`;
  const wrap = document.createElement("div");
  wrap.className = "ruler-list";
  wrap.setAttribute("role", "img");
  wrap.setAttribute("aria-label", `Distance rulers for ${cluster.name}: TV from 0 to 1 for V, the 30-draw sample of V and Seq, per model; values in the evidence table`);
  cluster.models.forEach((m, i) => {
    const row = document.createElement("div");
    row.className = i === active ? "rrow active" : "rrow";
    const label = document.createElement("span");
    label.className = "rlabel";
    label.textContent = m.label;
    const svg = el("svg", { "aria-hidden": "true" });
    el("line", { x1: x(0), x2: x(1), y1: 10, y2: 10, class: "axis" }, svg);
    if (m.tv_resampled_v !== null) {
      const d = m.tv_seq - m.tv_resampled_v;
      el("line", { x1: x(m.tv_resampled_v), x2: x(m.tv_seq), y1: 10, y2: 10, class: d >= 0 ? "dseg" : "dseg neg" }, svg);
      el("circle", { cx: x(m.tv_resampled_v), cy: 10, r: 5, class: "mk-r" }, svg);
    }
    el("circle", { cx: x(m.tv_v), cy: 10, r: 4, class: "mk-v" }, svg);
    el("svg", { x: x(m.tv_seq), y: 10, overflow: "visible" }, svg).appendChild(el("rect", { x: -4.5, y: -4.5, width: 9, height: 9, class: "mk-s" }));
    row.append(label, svg);
    wrap.append(row);
  });
  const ticks = document.createElement("div");
  ticks.className = "rrow ticks";
  ticks.innerHTML = '<span class="rlabel">TV</span><span class="tickrow"><span>0</span><span>0.5</span><span>1</span></span>';
  wrap.append(ticks);
  return wrap;
}

function dChart(data: Data): HTMLElement {
  const lo = -0.03, hi = 0.13;
  const x = (v: number) => `${(2 + ((v - lo) / (hi - lo)) * 96).toFixed(2)}%`;
  const rows = [...data.model_d.map((m) => ({ label: m.label, d: m.D, ci: null as [number, number] | null })), { label: "Pooled", d: data.pooled_D, ci: data.pooled_D_ci95 }];
  const wrap = document.createElement("div");
  wrap.className = "ruler-list dchart";
  wrap.setAttribute("role", "img");
  wrap.setAttribute("aria-label", "D per model and pooled, against zero and the 0.015 margin");
  for (const r of rows) {
    const row = document.createElement("div");
    row.className = "rrow";
    const label = document.createElement("span");
    label.className = "rlabel";
    label.textContent = r.label;
    const svg = el("svg", { "aria-hidden": "true" });
    el("line", { x1: x(lo), x2: x(hi), y1: 10, y2: 10, class: "grid" }, svg);
    el("line", { x1: x(0), x2: x(0), y1: 0, y2: 20, class: "zero" }, svg);
    el("line", { x1: x(data.margin), x2: x(data.margin), y1: 0, y2: 20, class: "margin" }, svg);
    if (r.ci) el("line", { x1: x(r.ci[0]), x2: x(r.ci[1]), y1: 10, y2: 10, class: "ci" }, svg);
    el("circle", { cx: x(r.d), cy: 10, r: 5, class: r.d > data.margin ? "dot over" : "dot" }, svg);
    const val = document.createElement("span");
    val.className = "val";
    val.textContent = r.ci ? `${f3(r.d)} [${f3(r.ci[0])}, ${f3(r.ci[1])}]` : f3(r.d);
    row.append(label, svg, val);
    wrap.append(row);
  }
  return wrap;
}

function render(data: Data): void {
  const byId = new Map(data.clusters.map((c) => [c.id, c]));
  const example = byId.get(SAVED_EXAMPLE) ?? data.clusters[0];

  $("#finding").textContent = claim(data, "C1") + " " + claim(data, "C2");
  $("#control").textContent = "Control: " + claim(data, "C7");
  $("#example-cap").textContent = `Saved example, ${example.source}: ${example.name}. One of the 335 clusters, chosen because it shows the spread across models; every cluster is in the bench.`;
  $("#example").replaceChildren(rulers(example));

  const facts = $("#ours-facts");
  for (const [k, id] of [["Result", "C3"], ["Raw gap", "C4"], ["Share explained", "C5"], ["GPT-3.5-Turbo", "C6"], ["Reruns", "C8"], ["Validator", "C9"]]) {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = claim(data, id);
    facts.append(dt, dd);
  }
  $("#repro").textContent = claim(data, "C10") + " Our scorer matches answer options by key, so it gives the key-matched value.";
  const list = (sel: string, ids: string[]) => $(sel).replaceChildren(...ids.map((id) => { const li = document.createElement("li"); li.textContent = claim(data, id); return li; }));
  list("#extended", ["C1", "C2", "C7"]);
  list("#limits", ["C11", "C12"]);
  $("#evidence-list").replaceChildren(...data.claims.map((c) => { const li = document.createElement("li"); li.textContent = `${c.id}: ${c.text}`; return li; }));
  $("#chart-note").textContent = "Dots mark D for each model; the pooled row carries its 95% interval. The dashed line is the preregistered 0.015 margin. " + claim(data, "C11");
  $("#dchart").replaceChildren(dChart(data));

  const sel = $<HTMLSelectElement>("#cluster");
  for (const c of data.clusters) sel.add(new Option(`${c.source}: ${c.name}`, c.id));
  const models = example.models;
  for (const id of ["#cmp-a", "#cmp-b"]) for (const m of models) $<HTMLSelectElement>(id).add(new Option(m.label, m.model));

  const prefs = readPrefs(PREFS_KEY, { cluster: example.id, a: "gpt-3.5-turbo-0125", b: "anthropic_opus" });
  sel.value = byId.has(prefs.cluster) ? prefs.cluster : example.id;
  $<HTMLSelectElement>("#cmp-a").value = models.some((m) => m.model === prefs.a) ? prefs.a : "gpt-3.5-turbo-0125";
  $<HTMLSelectElement>("#cmp-b").value = models.some((m) => m.model === prefs.b) ? prefs.b : "anthropic_opus";

  let active = -1;
  const current = () => byId.get(sel.value)!;
  const draw = () => {
    const c = current();
    $("#case-title").textContent = `${c.source}: ${c.name}`;
    $("#rulers").replaceChildren(rulers(c, active));
    const tbody = $("#evidence tbody");
    tbody.replaceChildren(...c.models.map((m, i) => {
      const tr = document.createElement("tr");
      if (i === active) tr.setAttribute("aria-current", "true");
      const d = dOf(m);
      const cells = [m.label, String(m.pairs), f3(m.tv_v), m.tv_resampled_v === null ? "undefined" : f3(m.tv_resampled_v), f3(m.tv_seq), d === null ? "undefined" : f3(d)];
      cells.forEach((v, j) => { const td = document.createElement(j === 0 ? "th" : "td"); if (j === 0) td.setAttribute("scope", "row"); td.textContent = v; tr.append(td); });
      return tr;
    }));
    const a = c.models.find((m) => m.model === $<HTMLSelectElement>("#cmp-a").value)!;
    const b = c.models.find((m) => m.model === $<HTMLSelectElement>("#cmp-b").value)!;
    const da = dOf(a), db = dOf(b);
    $("#compare").textContent = da === null || db === null
      ? `D is undefined for one of the two models in this cluster, because every pair's V is all zero.`
      : `In this cluster, D is ${f3(da)} for ${a.label} and ${f3(db)} for ${b.label}; ${Math.abs(da - db) < 1e-9 ? "they tie" : (da > db ? a.label : b.label) + " keeps the larger gap after noise"}.`;
    writePrefs(PREFS_KEY, { cluster: sel.value, a: a.model, b: b.model });
  };
  for (const id of ["#cluster", "#cmp-a", "#cmp-b"]) $(id).addEventListener("change", () => { active = -1; draw(); });
  draw();
  $("a.action").addEventListener("click", () => { sel.value = example.id; active = -1; draw(); });

  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const playState = $("#playstate");
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  const playback = new Playback(models.length, 900, (i) => { active = i; draw(); }, (s) => { playState.textContent = s; playBtn.setAttribute("aria-pressed", String(s === "playing")); });
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());

  $("#export").addEventListener("click", () => {
    const c = current();
    const readings = c.models.map((m) => ({ model: m.model, pairs: m.pairs, tv_v: m.tv_v, tv_resampled_v: m.tv_resampled_v, tv_seq: m.tv_seq, D: dOf(m) }));
    downloadJson(`study-123-${c.id}.json`, { run: data.run, cluster_id: c.id, cluster: `${c.source}: ${c.name}`, compare: [$<HTMLSelectElement>("#cmp-a").value, $<HTMLSelectElement>("#cmp-b").value], readings }, data, ["C1", "C3", "C11"]);
  });
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.clusters) || !Array.isArray(data.model_d)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
