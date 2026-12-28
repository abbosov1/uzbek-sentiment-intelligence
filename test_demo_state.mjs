import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const paths = ["webapp/demo.js", "webapp/service/demo.js", "infrastructure/space/demo.js"];
const copies = paths.map(path => readFileSync(new URL(path, import.meta.url), "utf8"));
test("all shipped demo handlers are identical", () => {
  assert.ok(copies.every(source => source === copies[0]));
});

// Exercise the actual demo.js event handlers with controlled worker response timing.
// This is a DOM/worker behavior regression, not a model accuracy benchmark.
function harness() {
  const elements = new Map(), requests = [], downloads = [];
  class Node {
    constructor(tag) {
      this.tag = tag;
      this.children = [];
      this._text = "";
      this.style = {};
      this.disabled = false;
      this.value = "";
      this.className = "";
      this.files = [];
    }
    set textContent(value) { this._text = String(value); this.children = []; }
    get textContent() { return this._text + this.children.map(c => c.textContent).join(""); }
    replaceChildren(...children) {
      this._text = "";
      this.children = children;
      if (this.tag === "column") this.value = children[0]?.value || "";
    }
    append(...children) { this.children.push(...children); }
    createTHead() { const head = new Node("thead"); this.append(head); return head; }
    insertRow() { const row = new Node("tr"); this.append(row); return row; }
    click() { if (this.tag === "a") downloads.push(this.download); }
  }
  const get = id => {
    if (!elements.has(id)) elements.set(id, new Node(id));
    return elements.get(id);
  };
  for (const id of ["batch", "column", "csv", "xlsx"]) get(id).disabled = true;
  let worker;
  class Worker {
    constructor() { worker = this; }
    postMessage(data) { requests.push(data); }
  }
  const scope = vm.createContext({
    document: { getElementById: get, createElement: tag => new Node(tag) },
    Worker, Option: class extends Node {
      constructor(text, value) { super("option"); this.textContent = text; this.value = value; }
    },
    URL: { createObjectURL: () => "blob:test", revokeObjectURL() {} },
    setTimeout() {},
    fetch: async () => ({ json: async () => ({
      version: "usi-test-fixture", test: { n: 2, macro_f1: 0.5 }, external_f1: 0.5, external_n: 2
    }) }),
  });
  vm.runInContext(copies[0], scope);
  const respond = (action, data) => {
    const index = requests.findIndex(r => r.action === action);
    assert.ok(index >= 0, "missing request " + action);
    const [request] = requests.splice(index, 1);
    worker.onmessage({ data: { id: request.id, ...data } });
    return request;
  };
  return {
    get, downloads, requests, respond,
    edit(text) { get("text").value = text; get("text").oninput?.(); },
    column(value) { get("column").value = value; get("column").onchange?.(); },
    async load() {
      get("file").files = [{ name: "reviews.csv" }];
      const work = get("file").onchange();
      respond("load", { result: { columns: ["matn", "izoh"], n: 2 } });
      await work;
    },
    async single(text) {
      this.edit(text);
      const work = get("go").onclick();
      assert.equal(respond("single", { result: prediction }).text, text);
      await work;
    },
    async batch(text = "Yaxshi") {
      const work = get("batch").onclick();
      respond("batch", { result: batchResult(text) });
      await work;
    }
  };
}
const prediction = { label: "POS", confidence: .8, probs: [.1,.1,.8], status: "NEEDS_REVIEW", review_messages: ["Tekshiring."] };
function batchResult(text, cancelled = false) {
  return { totals: {POS: 1, NEG: 0, NEU: 0, INVALID: 0}, n: 1, total: cancelled ? 2 : 1,
    cancelled, reviewCount: 1, preview: [[1, text, "POS", .8, "NEEDS_REVIEW"]] };
}

test("single valid output and review explanation stay intact", async () => {
  const h = harness();
  await h.single("Xizmat yaxshi.");
  assert.match(h.get("result").textContent, /Ijobiy.*80\.0%/);
  assert.match(h.get("result").textContent, /Tekshiring/);
  assert.equal(h.get("go").disabled, false);
});

test("editing clears old single output before a new analysis", async () => {
  const h = harness();
  await h.single("Xizmat yaxshi.");
  h.edit("Yetkazish kechikdi.");
  assert.equal(h.get("result").className, "empty");
  assert.doesNotMatch(h.get("result").textContent, /Ijobiy|80\.0%/);
});

test("a delayed prediction cannot attach to changed text", async () => {
  const h = harness();
  h.edit("Xizmat yaxshi.");
  const work = h.get("go").onclick();
  h.edit("Yetkazish kechikdi.");
  h.respond("single", { result: prediction });
  await work;
  assert.equal(h.get("result").className, "empty");
  assert.doesNotMatch(h.get("result").textContent, /Ijobiy/);
  assert.equal(h.get("go").disabled, false);
});

test("a delayed error cannot attach to changed text", async () => {
  const h = harness();
  h.edit("Xizmat yaxshi.");
  const work = h.get("go").onclick();
  h.edit("Yetkazish kechikdi.");
  h.respond("single", { error: "old model error" });
  await work;
  assert.equal(h.get("singleError").textContent, "");
});

test("a failed current analysis cannot retain a previous prediction", async () => {
  const h = harness();
  await h.single("Xizmat yaxshi.");
  const work = h.get("go").onclick();
  h.respond("single", { error: "model unavailable" });
  await work;
  assert.equal(h.get("singleError").textContent, "model unavailable");
  assert.doesNotMatch(h.get("result").textContent, /Ijobiy|80\.0%/);
});

test("changing the selected column removes previous preview and both export actions", async () => {
  const h = harness();
  await h.load();
  await h.batch("Birinchi ustun");
  h.column("izoh");
  assert.equal(h.get("preview").children.length, 0);
  assert.equal(h.get("csv").disabled, true);
  assert.equal(h.get("xlsx").disabled, true);
  const work = h.get("batch").onclick();
  const request = h.respond("batch", { result: batchResult("Ikkinchi ustun") });
  assert.equal(request.column, "izoh");
  await work;
  assert.match(h.get("preview").textContent, /Ikkinchi ustun/);
  assert.doesNotMatch(h.get("preview").textContent, /Birinchi ustun/);
  assert.equal(h.get("csv").disabled, false);
});

test("a failed batch retry cannot keep the earlier batch preview", async () => {
  const h = harness();
  await h.load();
  await h.batch("old preview");
  const work = h.get("batch").onclick();
  h.respond("batch", { error: "retry failed" });
  await work;
  assert.equal(h.get("preview").children.length, 0);
  assert.equal(h.get("csv").disabled, true);
  assert.equal(h.get("xlsx").disabled, true);
});

test("delayed XLSX download discarded when the user changes column", async () => {
  const h = harness();
  await h.load();
  await h.batch();
  const work = h.get("xlsx").onclick();
  h.column("izoh");
  h.respond("export", { result: {} });
  await work;
  assert.deepEqual(h.downloads, []);
});

test("failed new load clears stale column options and batch results", async () => {
  const h = harness();
  await h.load();
  await h.batch();
  h.get("file").files = [{ name: "bad.csv" }];
  const work = h.get("file").onchange();
  h.respond("load", { error: "bad file" });
  await work;
  assert.equal(h.get("column").children.length, 0);
  assert.equal(h.get("column").disabled, true);
  assert.equal(h.get("batch").disabled, true);
  assert.equal(h.get("preview").children.length, 0);
  assert.equal(h.get("csv").disabled, true);
});

test("completed or cancelled partial results remain exportable until input changes", async () => {
  const h = harness();
  await h.load();
  for (const cancelled of [false, true]) {
    const work = h.get("batch").onclick();
    h.respond("batch", { result: batchResult("Yaxshi", cancelled) });
    await work;
    assert.equal(h.get("csv").disabled, false);
    assert.equal(h.get("xlsx").disabled, false);
    assert.match(h.get("preview").textContent, /Yaxshi/);
    if (cancelled) assert.match(h.get("status").textContent, /To‘xtatildi/);
    for (const format of ["csv", "xlsx"]) {
      const exportWork = h.get(format).onclick();
      assert.equal(h.respond("export", { result: {} }).format, format);
      await exportWork;
    }
  }
  assert.deepEqual(h.downloads, ["sentiment.csv","sentiment.xlsx","sentiment.csv","sentiment.xlsx"]);
});

test("single completing during batch does not re-enable the submit button", async () => {
  const h = harness();
  await h.load();
  h.edit("Yaxshi");
  const single = h.get("go").onclick(), batch = h.get("batch").onclick();
  h.respond("single", { result: prediction });
  await single;
  assert.equal(h.get("go").disabled, true);
  h.respond("batch", { result: batchResult("Yaxshi") });
  await batch;
  assert.equal(h.get("go").disabled, false);
});

test("batch displays existing review status separately from prediction confidence and labels", async () => {
  const h = harness();
  await h.load();
  const work = h.get("batch").onclick();
  h.respond("batch", {result: {totals: {POS:1, NEG:0, NEU:1, INVALID:1},
    n:3, total:3, cancelled:false, reviewCount:1,
    preview: [[1,"Yaxshi","POS",.99,"PREDICTED"],
      [2,"=1+1","NEU",.908,"NEEDS_REVIEW"],
      [3,"","INVALID","","INVALID"]]}});
  await work;
  const rows = h.get("preview").children[0].children;
  assert.deepEqual(rows[0].children[0].children.map(c => c.textContent),
    ["Qator","Matn","Sentiment","Ishonch","Holat"]);
  assert.deepEqual(rows[1].children.map(c => c.textContent), ["1","Yaxshi","Ijobiy","99.0%","Bashorat"]);
  assert.deepEqual(rows[2].children.map(c => c.textContent), ["2","=1+1","Neytral","90.8%","Tekshirish kerak"]);
  assert.deepEqual(rows[3].children.map(c => c.textContent), ["3","","Yaroqsiz","—","Yaroqsiz"]);
  assert.equal(h.get("status").textContent, "Ijobiy 1 · Salbiy 0 · Neytral 1 · Yaroqsiz 1 · Tekshirish kerak 1");
  h.column("izoh");
  assert.equal(h.get("preview").children.length,0);
  assert.equal(h.get("csv").disabled,true);
  assert.equal(h.get("xlsx").disabled,true);
  assert.doesNotMatch(h.get("status").textContent,/Tekshirish kerak/);
});

test("review count refers to all processed rows, not only fifteen preview rows, including cancelled partial batch", async () => {
  const h = harness();
  await h.load();
  const work = h.get("batch").onclick();
  h.respond("batch", {result:{
    totals:{POS:15,NEG:0,NEU:16,INVALID:0}, n:31, total:100, cancelled:true, reviewCount:16,
    preview:Array.from({length:15},(_,i)=>[i+1,"Yaxshi","POS",.99,"PREDICTED"]) }});
  await work;
  assert.equal(h.get("preview").children[0].children.length,16);
  assert.doesNotMatch(h.get("preview").textContent,/Tekshirish kerak/);
  assert.match(h.get("status").textContent,/To‘xtatildi\. 31 \/ 100 qator tayyor/);
  assert.match(h.get("status").textContent,/Neytral 16 · Yaroqsiz 0 · Tekshirish kerak 16/);
  assert.equal(h.get("csv").disabled,false);
  assert.equal(h.get("xlsx").disabled,false);
});

test("mixed cached old worker response never invents a full review count from the preview", async () => {
  const h = harness();
  await h.load();
  const fixture = {totals:{POS:1,NEG:0,NEU:1,INVALID:0}, n:2, total:2, cancelled:false,
    preview:[[1,"Yaxshi","POS",.99,"PREDICTED"],[2,"=1+1","NEU",.908,"NEEDS_REVIEW"]]};
  for (const reviewCount of [undefined, null, "1", -1, 2.5, 3]) {
    const work = h.get("batch").onclick();
    h.respond("batch", {result:{...fixture, reviewCount}});
    await work;
    assert.equal(h.get("status").textContent, "Ijobiy 1 · Salbiy 0 · Neytral 1 · Yaroqsiz 0 · Tekshirish kerak soni mavjud emas");
    assert.match(h.get("preview").textContent,/90\.8%Tekshirish kerak/);
    assert.equal(h.get("csv").disabled,false);
    assert.equal(h.get("xlsx").disabled,false);
  }
});
