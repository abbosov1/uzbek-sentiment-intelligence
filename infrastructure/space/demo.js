"use strict";
const $ = (id) => document.getElementById(id),
  w = new Worker("./worker.js"),
  waiting = new Map(),
  names = { POS: "Ijobiy", NEG: "Salbiy", NEU: "Neytral", INVALID: "Yaroqsiz" };
let seq = 0;
function request(action, data = {}) {
  const id = ++seq;
  return new Promise((resolve, reject) => {
    waiting.set(id, { resolve, reject });
    w.postMessage({ action, id, ...data });
  });
}
w.onmessage = ({ data }) => {
  if ("progress" in data) {
    $("status").textContent =
      data.progress + " / " + data.total + " qator tekshirildi…";
    return;
  }
  const task = waiting.get(data.id);
  if (task) {
    waiting.delete(data.id);
    data.error ? task.reject(Error(data.error)) : task.resolve(data.result);
  }
};
function element(tag, txt, cls) {
  const el = document.createElement(tag);
  el.textContent = txt;
  if (cls) el.className = cls;
  return el;
}
const pct = (v) => (100 * v).toFixed(1) + "%";
$("go").onclick = async () => {
  $("go").disabled = true;
  $("singleError").textContent = "";
  try {
    const r = await request("single", { text: $("text").value });
    const d = $("result");
    d.className = "";
    d.replaceChildren(
      element("span", names[r.label], "badge " + r.label),
      element("strong", " " + pct(r.confidence)),
    );
    const bars = element("div", "", "bars");
    ["NEG", "NEU", "POS"].forEach((k, i) => {
      const row = element("div", names[k] + " · " + pct(r.probs[i]));
      const track = element("div", "", "track"),
        bar = element("i", "", k);
      bar.style.width = pct(r.probs[i]);
      track.append(bar);
      row.append(track);
      bars.append(row);
    });
    d.append(bars);
    if (r.status === "NEEDS_REVIEW")
      d.append(
        element(
          "p",
          r.review_messages?.join(" ") || "Inson tekshiruvi tavsiya qilinadi.",
        ),
      );
  } catch (e) {
    $("singleError").textContent = e.message;
  } finally {
    $("go").disabled = false;
  }
};
$("file").onchange = async () => {
  for (const id of ["csv", "xlsx", "batch", "column"]) $(id).disabled = true;
  $("preview").replaceChildren();
  $("status").textContent = "";
  try {
    const file = $("file").files[0];
    if (!file) return;
    $("file").disabled = true;
    $("status").textContent = "Fayl o‘qilmoqda…";
    const d = await request("load", { file });
    $("column").replaceChildren(...d.columns.map((x) => new Option(x, x)));
    $("status").textContent = d.n + " qator tayyor.";
    $("batch").disabled = $("column").disabled = false;
  } catch (e) {
    $("status").textContent = e.message;
  } finally {
    $("file").disabled = false;
  }
};
$("cancel").onclick = async () => {
  $("cancel").disabled = true;
  try {
    await request("cancel");
  } catch (e) {
    $("status").textContent = e.message;
  }
};
$("batch").onclick = async () => {
  $("cancel").hidden = false;
  $("cancel").disabled = false;
  for (const id of ["csv", "xlsx", "column", "go"]) $(id).disabled = true;
  $("batch").disabled = $("file").disabled = true;
  try {
    const d = await request("batch", { column: $("column").value });
    $("status").textContent = Object.entries(d.totals)
      .map(([k, n]) => names[k] + " " + n)
      .join(" · ");
    if (d.cancelled)
      $("status").textContent =
        "To‘xtatildi. " +
        d.n +
        " / " +
        d.total +
        " qator tayyor. Natijani yuklab olish mumkin.";
    const table = document.createElement("table"),
      head = table.createTHead().insertRow();
    for (const v of ["Qator", "Matn", "Sentiment", "Ishonch"])
      head.append(element("th", v));
    for (const row of d.preview) {
      const tr = table.insertRow();
      for (const v of [
        row[0],
        row[1],
        names[row[2]],
        row[3] === "" ? "—" : pct(row[3]),
      ])
        tr.append(element("td", v));
    }
    $("preview").replaceChildren(table);
    $("csv").disabled = $("xlsx").disabled = false;
  } catch (e) {
    $("status").textContent = e.message;
  } finally {
    $("batch").disabled =
      $("file").disabled =
      $("column").disabled =
      $("go").disabled =
        false;
    $("cancel").hidden = true;
  }
};
for (const fmt of ["csv", "xlsx"])
  $(fmt).onclick = async () => {
    try {
      const blob = await request("export", { format: fmt });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "sentiment." + fmt;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 3000);
    } catch (e) {
      $("status").textContent = e.message;
    }
  };
fetch("./model.json")
  .then((r) => r.json())
  .then((m) => {
    $("version").textContent = m.version;
    $("metrics").textContent =
      "Ichki test · Macro F1 " +
      m.test.macro_f1.toFixed(3) +
      " (" +
      m.test.n +
      " yozuv). Tashqi test · Macro F1 " +
      m.external_f1.toFixed(3) +
      " (" +
      m.external_n +
      " yozuv).";
    if (m.full_url) {
      $("full").href = m.full_url;
      $("full").hidden = false;
    }
  })
  .catch(() => {
    $("metrics").textContent = "Model ma’lumoti ochilmadi.";
  });
