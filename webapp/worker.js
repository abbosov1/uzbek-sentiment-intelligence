"use strict";
const N = 131072,
  SIZE = 2 * N,
  labels = ["NEG", "NEU", "POS"],
  encoded = new TextEncoder();
let weights, meta;
let loading;
async function readAsset(path, type) {
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      const response = await fetch(path, {
        cache: attempt ? "reload" : "default",
        signal: AbortSignal.timeout(30000),
      });
      if (!response.ok) throw Error("Model fayli ochilmadi.");
      return await response[type]();
    } catch (err) {
      if (attempt === 2)
        throw Error("Model yuklanmadi. Internetni tekshirib, qayta bosing.");
      await new Promise((resolve) => setTimeout(resolve, 350 * (attempt + 1)));
    }
  }
}
function ready() {
  if (!loading) {
    loading = Promise.all([
      readAsset("./coefficients.bin", "arrayBuffer"),
      readAsset("./model.json", "json"),
    ])
      .then(async ([b, m]) => {
        const digest = await crypto.subtle.digest("SHA-256", b);
        const hash = [...new Uint8Array(digest)]
          .map((n) => n.toString(16).padStart(2, "0"))
          .join("");
        if (m.coefficients_sha256 && hash !== m.coefficients_sha256)
          throw Error("Model fayli versiyaga mos kelmadi. Sahifani yangilang.");
        const decoded = new Float32Array(b);
        if (decoded.length !== 4 * SIZE + 3)
          throw Error("Model hajmi mos emas.");
        weights = decoded;
        meta = m;
      })
      .catch((err) => {
        loading = undefined;
        throw err;
      });
  }
  return loading;
}
const lower = "абвгғдеёжзийкқлмнопрстуўфхҳцчшщъыьэюя";
const letters = [
  "a",
  "b",
  "v",
  "g",
  "g‘",
  "d",
  "e",
  "yo",
  "j",
  "z",
  "i",
  "y",
  "k",
  "q",
  "l",
  "m",
  "n",
  "o",
  "p",
  "r",
  "s",
  "t",
  "u",
  "o‘",
  "f",
  "x",
  "h",
  "ts",
  "ch",
  "sh",
  "shch",
  "’",
  "i",
  "",
  "e",
  "yu",
  "ya",
];
const alphabet = Object.fromEntries(
  Array.from(lower).flatMap((c, i) => [
    [c, letters[i]],
    [
      c.toUpperCase(),
      letters[i].slice(0, 1).toUpperCase() + letters[i].slice(1),
    ],
  ]),
);
function clean(t) {
  t = t
    .normalize("NFC")
    .trim()
    .replace(/\s+/gu, " ")
    .replace(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/gu, "[email]")
    .replace(/(?<!\d)\+?998(?:[ ()-]*\d){9}(?!\d)/gu, "[telefon]");
  if (/[А-Яа-яЁёҚқҒғҲҳЎў]/u.test(t) && !/[A-Za-z]/u.test(t)) {
    t = t.replace(
      /(^|[^А-Яа-яЁёҚқҒғҲҳЎў]|[аеёиоуўъьюяАЕЁИОУЎЪЬЮЯ])([Ее])/gu,
      (_, a, b) => a + (b === "Е" ? "Ye" : "ye"),
    );
    t = Array.from(t, (c) => alphabet[c] ?? c).join("");
  }
  return t
    .replace(/(?<=\p{L})['‘’ʻʼ`´](?=\p{L})/gu, "’")
    .replace(/(?<=[OoGg])’(?=\p{L})/gu, "‘")
    .toLowerCase();
}
function hash(word) {
  const b = encoded.encode(word),
    e = b.length - (b.length % 4);
  let h = 0,
    k = 0;
  function mix(k) {
    k = Math.imul(k, 0xcc9e2d51);
    k = (k << 15) | (k >>> 17);
    return Math.imul(k, 0x1b873593);
  }
  for (let i = 0; i < e; i += 4) {
    k = b[i] | (b[i + 1] << 8) | (b[i + 2] << 16) | (b[i + 3] << 24);
    h ^= mix(k);
    h = (h << 13) | (h >>> 19);
    h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  k = 0;
  for (let j = b.length - 1; j >= e; j--) k = (k << 8) | b[j];
  h ^= mix(k);
  h ^= b.length;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return Math.abs(h) % N;
}
function infer(original) {
  if (!original.trim() || Array.from(original).length > 5000)
    throw Error("1–5 000 belgili matn kiriting.");
  const text = clean(original),
    f = new Map();
  const add = (s, offset = 0) => {
    const key = hash(s) + offset;
    f.set(key, (f.get(key) || 0) + 1);
  };
  const words = text.match(/[\p{L}\p{N}_]+|[^\p{L}\p{N}_\s]/gu) || [];
  words.forEach((s, i) => {
    add(s);
    if (i) add(words[i - 1] + " " + s);
  });
  for (const word of text.split(/\s+/u).filter(Boolean)) {
    const letters = Array.from(" " + word + " ");
    for (let n = 3; n <= 5; n++) {
      const last = Math.max(0, letters.length - n);
      for (let i = 0; i <= last; i++) add(letters.slice(i, i + n).join(""), N);
      if (!last) break;
    }
  }
  const score = [0, 0, 0];
  let norm = 0;
  for (const [i, c] of f) {
    const v = (1 + Math.log(c)) * weights[i];
    norm += v * v;
    for (let k = 0; k < 3; k++) score[k] += v * weights[SIZE * (k + 1) + i];
  }
  norm = Math.sqrt(norm) || 1;
  for (let k = 0; k < 3; k++)
    score[k] = score[k] / norm + weights[4 * SIZE + k];
  const max = Math.max(...score),
    exp = score.map((x) => Math.exp(x - max)),
    sum = exp.reduce((a, b) => a + b, 0),
    probs = exp.map((x) => x / sum),
    confidence = Math.max(...probs);
  const reasons = [];
  if (confidence < meta.threshold) reasons.push("low_confidence");
  const latin = /[a-z\u00c0-\u024f]/iu.test(original),
    cyrillic = /[\u0400-\u052f]/u.test(original);
  if (!latin && !cyrillic) reasons.push("no_letters");
  if (latin && cyrillic) reasons.push("mixed_script");
  // The model keeps the original [telefon] mask. For review cues only, a
  // recognized phone must not make otherwise Cyrillic input appear mixed.
  // Never remove genuine Latin text or change any model features.
  const normalizedInput = !latin && cyrillic
    ? original.normalize("NFC").trim().replace(/\s+/gu, " ")
    : original;
  const withoutPhone = !latin && cyrillic
    ? normalizedInput.replace(/(?<!\d)\+?998(?:[ ()-]*\d){9}(?!\d)/gu, " ")
    : normalizedInput;
  const cueText = withoutPhone !== normalizedInput ? clean(withoutPhone) : text;

  if (
    /(^|[^\p{L}])(?:lekin|ammo|biroq|but|но|однако)(?=$|[^\p{L}])/iu.test(
      original,
    ) ||
    /(^|[^\p{L}])(?:lekin|ammo|biroq)(?=$|[^\p{L}])/iu.test(text) ||
    (cueText !== text &&
      /(^|[^\p{L}])(?:lekin|ammo|biroq)(?=$|[^\p{L}])/iu.test(cueText))
  )
    reasons.push("contrast");
  if (
    /(?<![\p{L}\p{N}_])(?:yo[\x27‘’ʻʼ`´]q|йўқ)(?![\p{L}\p{N}_])/iu.test(original) ||
    (cueText === text ? [text] : [text, cueText]).some((value) =>
      (value.match(/[\p{L}]+/gu) || []).some((word) =>
        /^(?:emas(?:man|san|miz|siz)?|[\p{L}]*(?:madim|madi|maydi|magan))$/iu.test(word),
      ),
    )
  )
    reasons.push("negation");
  return {
    label: labels[probs.indexOf(confidence)],
    confidence,
    probs,
    status: reasons.length ? "NEEDS_REVIEW" : "PREDICTED",
    review_messages: reasons.map(
      (code) => meta.review_messages?.[code] || "Sharhni tekshiring.",
    ),
  };
}
function csvDelimiter(raw) {
  const hits = new Map([
    [",", 0],
    [";", 0],
    ["\t", 0],
  ]);
  let quoted = false;
  for (let i = 0; i < raw.length; i++) {
    const c = raw[i];
    if (c === '"') {
      if (quoted && raw[i + 1] === '"') i++;
      else quoted = !quoted;
    } else if (!quoted) {
      if (c === "\r" || c === "\n") break;
      if (hits.has(c)) hits.set(c, hits.get(c) + 1);
    }
  }
  return [...hits].sort((a, b) => b[1] - a[1])[0][0];
}
function csvRows(raw, delimiter) {
  const rows = [];
  let row = [],
    value = "",
    quoted = false,
    closed = false,
    touched = false;
  for (let i = 0; i < raw.length; i++) {
    const c = raw[i];
    if (quoted) {
      if (c === '"') {
        if (raw[i + 1] === '"') {
          value += '"';
          i++;
        } else {
          quoted = false;
          closed = true;
        }
      } else value += c;
      continue;
    }
    if (closed && c !== delimiter && c !== "\r" && c !== "\n")
      throw Error("CSV qo‘shtirnog‘idan keyin ajratgich bo‘lishi kerak.");
    if (c === delimiter) {
      row.push(value);
      value = "";
      closed = false;
      touched = true;
    } else if (c === "\r" || c === "\n") {
      if (c === "\r" && raw[i + 1] === "\n") i++;
      row.push(value);
      rows.push(row);
      if (rows.length > 50001) throw Error("50 000 qator chegarasi.");
      row = [];
      value = "";
      closed = false;
      touched = false;
    } else if (c === '"' && !touched) {
      quoted = true;
      touched = true;
    } else {
      value += c;
      touched = true;
    }
    if (c === delimiter) touched = false;
  }
  if (quoted) throw Error("CSV qo‘shtirnog‘i yopilmagan.");
  if (touched || closed || row.length) {
    row.push(value);
    rows.push(row);
  }
  return rows;
}
// Inspect the ZIP directory before expanding an uploaded workbook in memory.
function checkWorkbookSize(buffer) {
  const data = new DataView(buffer);
  let end = buffer.byteLength - 22;
  const min = Math.max(0, end - 65535);
  while (end >= min && data.getUint32(end, true) !== 0x06054b50) end--;
  if (end < min) throw Error("XLSX faylini o‘qib bo‘lmadi.");
  const entries = data.getUint16(end + 10, true);
  if (entries > 1500) throw Error("XLSX tarkibi juda katta.");
  let offset = data.getUint32(end + 16, true),
    total = 0;
  for (let i = 0; i < entries; i++) {
    if (offset + 46 > end || data.getUint32(offset, true) !== 0x02014b50)
      throw Error("XLSX tarkibi noto‘g‘ri.");
    total += data.getUint32(offset + 24, true);
    if (total > 80 * 1024 * 1024) throw Error("XLSX ochilgandagi hajmi katta.");
    offset +=
      46 +
      data.getUint16(offset + 28, true) +
      data.getUint16(offset + 30, true) +
      data.getUint16(offset + 32, true);
  }
}
let running = false,
  cancelled = false;
let dataset = null,
  lastRows = null;
self.onmessage = async function (event) {
  const { action, id } = event.data;
  try {
    if (action === "cancel") {
      cancelled = true;
      self.postMessage({ id, result: { ok: true } });
      return;
    }
    if (running) throw Error("Avval joriy tahlilni yakunlang.");
    await ready();
    let result;
    if (action === "single") result = infer(event.data.text);
    else if (action === "load") {
      const file = event.data.file;
      if (file.size > 10 * 1024 * 1024) throw Error("10 MB hajm chegarasi.");
      let rows;
      if (/\.csv$/i.test(file.name)) {
        const raw = new TextDecoder("utf-8", { fatal: true }).decode(
          await file.arrayBuffer(),
        );
        if (raw.includes("\0")) throw Error("CSV formati noto‘g‘ri.");
        const sep = csvDelimiter(raw);
        rows = csvRows(raw, sep);
      } else if (/\.xlsx$/i.test(file.name)) {
        if (!self.ExcelJS) importScripts("./exceljs.min.js");
        const book = new ExcelJS.Workbook();
        const buffer = await file.arrayBuffer();
        checkWorkbookSize(buffer);
        await book.xlsx.load(buffer);
        const sheet = book.worksheets[0];
        if (sheet.rowCount > 50001 || sheet.columnCount > 80)
          throw Error("Jadval haddan tashqari katta.");
        rows = [];
        sheet.eachRow({ includeEmpty: true }, (row) => {
          rows.push(
            Array.from(
              { length: sheet.columnCount },
              (_, i) => row.getCell(i + 1).text,
            ),
          );
        });
      } else throw Error("CSV yoki XLSX faylni tanlang.");
      const header = (rows.shift() || []).map((x) => x.trim());
      if (
        !header.length ||
        header.length > 80 ||
        rows.some((r) => r.length > header.length) ||
        header.some((x) => !x || x.length > 160) ||
        new Set(header).size !== header.length ||
        !rows.length ||
        rows.length > 50000
      )
        throw Error("Ustun nomlarini va qatorlar sonini tekshiring.");
      dataset = { header, rows };
      lastRows = null;
      result = { columns: header, n: rows.length };
    } else if (action === "batch") {
      if (!dataset) throw Error("Fayl tanlang.");
      const idx = dataset.header.indexOf(event.data.column);
      if (idx < 0) throw Error("Ustun topilmadi.");
      const totals = { POS: 0, NEG: 0, NEU: 0, INVALID: 0 };
      let reviewCount = 0;
      running = true;
      cancelled = false;
      lastRows = [];
      for (const [i, row] of dataset.rows.entries()) {
        if (i % 64 === 0) {
          self.postMessage({ id, progress: i, total: dataset.rows.length });
          await new Promise((resolve) => setTimeout(resolve, 0));
          if (cancelled) break;
        }
        const text = row[idx] || "";
        let r;
        try {
          r = infer(text);
        } catch {
          r = { label: "INVALID", confidence: null, status: "INVALID" };
        }
        totals[r.label]++;
        if (r.status === "NEEDS_REVIEW") reviewCount++;
        lastRows.push([
          i + 1,
          text,
          r.label,
          r.confidence ?? "",
          r.status,
          meta.version,
        ]);
      }
      running = false;
      result = {
        totals,
        reviewCount,
        n: lastRows.length,
        cancelled,
        total: dataset.rows.length,
        preview: lastRows.slice(0, 15),
      };
    } else if (action === "export") {
      if (!lastRows) throw Error("Avval faylni tahlil qiling.");
      const safe = (v) =>
        typeof v === "string" && /^(\s*[=+@-]|[\t\r\n])/u.test(v) ? "'" + v : v;
      const rows = [
        ["qator", "matn", "sentiment", "ishonch", "holat", "model"],
        ...lastRows.map((row) => row.map(safe)),
      ];
      if (event.data.format === "xlsx") {
        if (!self.ExcelJS) importScripts("./exceljs.min.js");
        const b = new ExcelJS.Workbook();
        b.addWorksheet("Natijalar").addRows(rows);
        result = new Blob([await b.xlsx.writeBuffer()]);
      } else
        result = new Blob(
          [
            "\ufeff" +
              rows
                .map((row) =>
                  row
                    .map((v) => '"' + String(v).replaceAll('"', '""') + '"')
                    .join(","),
                )
                .join("\r\n"),
          ],
          { type: "text/csv;charset=utf-8" },
        );
    }
    self.postMessage({ id, result });
  } catch (e) {
    if (action === "batch") running = false;
    self.postMessage({ id, error: e.message || "Amal bajarilmadi." });
  }
};
