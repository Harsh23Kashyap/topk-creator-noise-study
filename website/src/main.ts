import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Cell { beta: number; n: number; K: number; bound: number; gumbel: number[]; gaussian: number[] }
interface Pick { beta: number; n: number; K: number }

const PREFS_KEY = "topk-creators-cell";
const DEFAULT_PICK: Pick = { beta: 0.5, n: 5, K: 2 };
const SVG_NS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const fmt = (x: number, digits = 3) => x.toFixed(digits);
const signed = (x: number) => (x < 0 ? "-" : x > 0 ? "+" : "") + Math.abs(x).toFixed(4);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

function picker(id: string, label: string, values: number[], current: number): HTMLElement {
  const wrap = el("div", { class: "field" });
  wrap.append(el("label", { for: id }, label));
  const sel = el("select", { id });
  for (const v of values) {
    const o = el("option", { value: String(v) }, String(v));
    if (v === current) o.selected = true;
    sel.append(o);
  }
  wrap.append(sel);
  return wrap;
}

function drawStrip(host: HTMLElement, cell: Cell, highlight: number | null): void {
  const W = 640, H = 230, L = 24, R = 24;
  const hi = Math.max(cell.bound, ...cell.gumbel, ...cell.gaussian);
  const x = (v: number) => L + ((v - 1) / (hi - 1 || 1)) * (W - L - R);
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "strip-title strip-desc" }) as SVGSVGElement;
  const title = svg("title", { id: "strip-title" });
  title.textContent = `PoA of 10 instances, beta ${cell.beta}, n ${cell.n}, K ${cell.K}`;
  const desc = svg("desc", { id: "strip-desc" });
  desc.textContent = `Gumbel from ${fmt(Math.min(...cell.gumbel))} to ${fmt(Math.max(...cell.gumbel))}, Gaussian from ${fmt(Math.min(...cell.gaussian))} to ${fmt(Math.max(...cell.gaussian))}, bound ${fmt(cell.bound)}.`;
  s.append(title, desc);
  const rows: [string, number[], number, string][] = [["Gumbel", cell.gumbel, 84, "mark-gumbel"], ["Gaussian", cell.gaussian, 150, "mark-gauss"]];
  s.append(svg("line", { x1: x(1), x2: W - R, y1: 180, y2: 180, class: "axis" }));
  for (const v of [1, (1 + cell.bound) / 2, cell.bound]) {
    s.append(svg("line", { x1: x(v), x2: x(v), y1: 180, y2: 186, class: "axis" }));
    const anchor = v === 1 ? "start" : v === cell.bound ? "end" : "middle";
    const t = svg("text", { x: x(v), y: 218, "text-anchor": anchor, class: v === 1 ? "tick axis-start" : "tick" });
    t.textContent = fmt(v);
    s.append(t);
  }
  s.append(svg("line", { x1: x(cell.bound), x2: x(cell.bound), y1: 34, y2: 180, class: "bound" }));
  const bt = svg("text", { x: x(cell.bound) - 6, y: 26, "text-anchor": "end", class: "tick bound-label" });
  bt.textContent = `bound ${fmt(cell.bound)}`;
  s.append(bt);
  for (const [name, vals, y, cls] of rows) {
    const lab = svg("text", { x: L, y: y - 16, class: "row-label" });
    lab.textContent = name;
    s.append(lab, svg("line", { x1: x(1), x2: W - R, y1: y, y2: y, class: "guide" }));
    vals.forEach((v, i) => {
      const on = highlight === null || highlight === i;
      const mark = cls === "mark-gumbel"
        ? svg("rect", { x: x(v) - 6, y: y - 6, width: 12, height: 12, class: cls })
        : svg("circle", { cx: x(v), cy: y, r: 6, class: cls });
      if (!on) mark.setAttribute("opacity", "0.25");
      s.append(mark);
    });
  }
  const phoneBound = el("p", { class: "phone-bound" }, `PoA scale starts at 1. The vertical line marks the bound at ${fmt(cell.bound)}.`);
  host.replaceChildren(s, phoneBound);
}

function render(data: StudyData): void {
  const cells = data.cells as Cell[];
  const seeds = data.seeds as number[];
  const betas = [...new Set(cells.map((c) => c.beta))];
  const ns = [...new Set(cells.map((c) => c.n))];
  const saved = readPrefs<Pick>(PREFS_KEY, DEFAULT_PICK);
  const valid = (p: Pick) => cells.some((c) => c.beta === p.beta && c.n === p.n && c.K === p.K);
  let pick: Pick = valid(saved) ? saved : DEFAULT_PICK;
  let highlight: number | null = null;

  const controls = el("div", { class: "controls" });
  const result = el("p", { id: "result", class: "result", "aria-live": "polite" });
  const chart = el("figure", { class: "chart" });
  const plot = el("div", { id: "strip" });
  const legend = el("figcaption", {}, "Hollow squares: Gumbel noise, the paper's model. Filled circles: Gaussian noise at matched variance. Vertical line: the Theorem 1 bound for this cell.");
  chart.append(plot, legend);
  const tableWrap = el("div", { class: "scroll-region", role: "region", "aria-label": "Instances in the selected cell", tabindex: "0" });
  const motion = el("div", { class: "motion" });
  const play = el("button", { id: "play", type: "button", class: "secondary" }, "Step through instances");
  const pause = el("button", { id: "pause", type: "button", class: "secondary" }, "Pause");
  const playstate = el("span", { id: "playstate", class: "muted" }, "stopped");
  motion.append(play, pause, playstate);
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playstate.textContent = "all instances shown"; }
  const exportBtn = el("button", { id: "export", type: "button", class: "primary" }, "Export this cell");

  const current = () => cells.find((c) => c.beta === pick.beta && c.n === pick.n && c.K === pick.K)!;

  function kValues(n: number): number[] { return cells.filter((c) => c.beta === pick.beta && c.n === n).map((c) => c.K); }

  function buildControls(): void {
    controls.replaceChildren(picker("beta", "Noise scale beta", betas, pick.beta), picker("n", "Creators n", ns, pick.n), picker("K", "Slots K", kValues(pick.n), pick.K));
    for (const id of ["beta", "n", "K"]) {
      controls.querySelector<HTMLSelectElement>(`#${id}`)!.addEventListener("change", (ev) => {
        const v = Number((ev.target as HTMLSelectElement).value);
        pick = { ...pick, [id]: v };
        if (!valid(pick)) pick.K = Math.min(...kValues(pick.n));
        writePrefs(PREFS_KEY, pick);
        playback.reset();
        highlight = null;
        buildControls();
        update();
        controls.querySelector<HTMLSelectElement>(`#${id}`)!.focus();
      });
    }
  }

  function update(): void {
    const c = current();
    const d = c.gaussian.map((g, i) => g - c.gumbel[i]);
    const mean = d.reduce((a, b) => a + b, 0) / d.length;
    const above = d.filter((v) => v > 1e-9).length;
    result.textContent = `beta ${c.beta}, n ${c.n}, K ${c.K}: worst Gumbel PoA ${fmt(Math.max(...c.gumbel))}, worst Gaussian PoA ${fmt(Math.max(...c.gaussian))}, bound ${fmt(c.bound)}. Mean difference ${signed(mean)}; Gaussian higher in ${above} of ${d.length} instances.`;
    drawStrip(plot, c, highlight);
    const table = el("table");
    table.append(el("caption", {}, `Each instance in beta ${c.beta}, n ${c.n}, K ${c.K}`));
    const head = el("tr");
    for (const h of ["Seed", "Gumbel PoA", "Gaussian PoA", "Difference"]) head.append(el("th", { scope: "col" }, h));
    table.append(el("thead"), el("tbody"));
    table.tHead!.append(head);
    c.gumbel.forEach((g, i) => {
      const tr = el("tr");
      if (highlight === i) tr.className = "on";
      tr.append(el("th", { scope: "row" }, String(seeds[i])), el("td", {}, fmt(g, 4)), el("td", {}, fmt(c.gaussian[i], 4)), el("td", {}, signed(d[i])));
      table.tBodies[0].append(tr);
    });
    tableWrap.replaceChildren(table);
  }

  const playback = new Playback(seeds.length, 700, (i) => { highlight = i; update(); }, (s) => {
    playstate.textContent = s;
    if (s === "done") { highlight = null; update(); }
  });
  play.addEventListener("click", () => { highlight = 0; playback.jump(0); playback.play(); });
  pause.addEventListener("click", () => playback.pause());
  exportBtn.addEventListener("click", () => {
    const c = current();
    const d = c.gaussian.map((g, i) => g - c.gumbel[i]);
    downloadJson(`topk-creators-beta${c.beta}-n${c.n}-K${c.K}.json`, {
      cell: { beta: c.beta, n: c.n, K: c.K, bound: c.bound, seeds, gumbel: c.gumbel, gaussian: c.gaussian, difference: d, mean_difference: d.reduce((a, b) => a + b, 0) / d.length },
    }, data, ["C1", "C3", "C4"]);
  });

  buildControls();
  update();
  const actions = el("div", { class: "actions" });
  actions.append(exportBtn, el("span", { class: "muted" }, "JSON with the data hash and claim ids"));
  app.replaceChildren(controls, result, chart, motion, tableWrap, actions);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cells) || !Array.isArray(data.seeds)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
