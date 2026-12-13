"use client";
import { useState, useDeferredValue } from "react";
import {
  ArrowRight,
  Clock3,
  History as HistoryIcon,
  Sparkles,
  Trash2,
} from "lucide-react";
import {
  api,
  Pred,
  Session,
  allLabels,
  labels,
  percent,
  fail,
  dateTime,
  stateNames,
} from "./client";
import { Badge, Empty, History, PageTitle, Status, useLoad } from "./ui";
export function Result({ p, editable }: { p: Pred; editable: boolean }) {
  const [correct, c] = useState(""),
    [note, n] = useState(""),
    [err, e] = useState(""),
    [busy, b] = useState(false),
    [done, d] = useState(false);
  async function save() {
    b(true);
    e("");
    try {
      await api("/predictions/" + p.id + "/feedback", "POST", {
        label: correct,
        note,
      });
      d(true);
      c("");
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  return (
    <article className="panel result">
      <div className="between">
        <h2>Tahlil natijasi</h2>
        <Sparkles size={19} />
      </div>
      <div className="result-major">
        <Badge label={p.label} />
        <strong>{percent(p.confidence || 0)}</strong>
        <small>Model ishonchi</small>
      </div>
      {p.status === "NEEDS_REVIEW" && (
        <div className="notice">
          {(p.review_messages?.length
            ? p.review_messages
            : ["Bu izohni inson tekshirishi tavsiya qilinadi."]
          ).map((message) => (
            <p key={message}>{message}</p>
          ))}
        </div>
      )}
      <div className="bars">
        {allLabels.map((k) => (
          <div key={k}>
            <div className="between">
              <span>{labels[k]}</span>
              <b>{percent(p.probabilities?.[k] || 0)}</b>
            </div>
            <div className="track">
              <i
                className={k}
                style={{ width: (p.probabilities?.[k] || 0) * 100 + "%" }}
              />
            </div>
          </div>
        ))}
      </div>
      <div className="meta">
        <span>{p.model_version}</span>
        <span>
          {p.script} · {p.processing_time_ms} ms
        </span>
      </div>
      {editable && p.label && (
        <div className="correction">
          {done ? (
            <small role="status">Tuzatish saqlandi.</small>
          ) : (
            <>
              <label>
                Inson bahosi
                <select value={correct} onChange={(v) => c(v.target.value)}>
                  <option value="">Labelni tuzatish…</option>
                  {allLabels.map((k) => (
                    <option key={k} value={k}>
                      {labels[k]}
                    </option>
                  ))}
                  <option value="MIX">Aralash</option>
                </select>
              </label>
              {correct && (
                <>
                  <input
                    placeholder="Izoh (ixtiyoriy)"
                    value={note}
                    maxLength={500}
                    onChange={(v) => n(v.target.value)}
                  />
                  <button disabled={busy} onClick={save}>
                    Tuzatishni saqlash
                  </button>
                </>
              )}
            </>
          )}
        </div>
      )}
      <Status error={err} />
    </article>
  );
}
export function Analyzer({ session }: { session: Session }) {
  const [text, t] = useState(""),
    [domain, dm] = useState("general"),
    [p, set] = useState<Pred | null>(null),
    [busy, b] = useState(false),
    [err, e] = useState(""),
    [offset, off] = useState(0),
    [rev, up] = useState(0);
  const [search, setSearch] = useState("");
  const [reviewOnly, setReviewOnly] = useState(false);
  const query = useDeferredValue(search);
  const h = useLoad(
    () =>
      api<{ items: Pred[]; total: number }>(
        "/predictions?limit=10&offset=" +
          offset +
          "&q=" +
          encodeURIComponent(query) +
          (reviewOnly ? "&status=NEEDS_REVIEW" : ""),
      ),
    [offset, rev, query, reviewOnly].join("/"),
  );
  async function go() {
    b(true);
    e("");
    try {
      const result = await api<Pred>("/predictions", "POST", { text, domain });
      set(result);
      off(0);
      up((n) => n + 1);
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  function select(q: Pred) {
    t(q.text);
    dm(q.domain);
    set(q);
    scrollTo({ top: 0, behavior: "smooth" });
  }
  return (
    <>
      <PageTitle
        title="Matn tahlili"
        sub="Sharhni kiriting va modelning uchta sentiment bo‘yicha bahosini ko‘ring."
      />
      <div className="columns">
        <article className="panel">
          <div className="between">
            <h2>Yangi tahlil</h2>
            <span className="live">
              <i /> Model faol
            </span>
          </div>
          <label>
            Sharh matni
            <textarea
              aria-label="Sharh matni"
              maxLength={5000}
              value={text}
              placeholder="Masalan, mahsulot sifati yaxshi ekan…"
              onChange={(v) => {
                t(v.target.value);
                set(null);
              }}
            />
          </label>
          <div className="between">
            <small>{text.length} / 5 000 belgi</small>
            <button
              className="link"
              onClick={() => {
                t("");
                set(null);
              }}
            >
              <Trash2 size={14} />
              Tozalash
            </button>
          </div>
          <label>
            Domen
            <select value={domain} onChange={(v) => dm(v.target.value)}>
              {Array.from(
                new Set([
                  "general",
                  "e-commerce",
                  "service",
                  "delivery",
                  "tech",
                  "restaurant",
                  "med",
                  domain,
                ]),
              ).map((d) => (
                <option key={d}>{d}</option>
              ))}
            </select>
          </label>
          <Status error={err} />
          <button
            className="primary"
            disabled={busy || !text.trim() || session.role === "viewer"}
            onClick={go}
          >
            <Sparkles size={16} />
            {busy ? "Tahlil qilinmoqda…" : "Tahlil qilish"}
          </button>
        </article>
        {p ? (
          <Result key={p.id} p={p} editable={session.role !== "viewer"} />
        ) : (
          <article className="panel">
            <h2>Tahlil natijasi</h2>
            <Empty title="Natija shu yerda ko‘rinadi">
              <p>Matnni kiritib, “Tahlil qilish”ni bosing.</p>
            </Empty>
          </article>
        )}
      </div>
      <article className="panel">
        <div className="panel-head">
          <h2>
            <HistoryIcon size={18} /> Tahlillar tarixi
          </h2>
          <small>{h.data?.total || 0} ta yozuv</small>
        </div>
        <div className="form-row">
          <label>
            Tarixdan qidirish
            <input
              type="search"
              maxLength={300}
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                off(0);
              }}
              placeholder="Sharhdagi so‘z yoki jumla"
            />
          </label>
          <label>
            Natijalar
            <select
              value={reviewOnly ? "review" : "all"}
              onChange={(event) => {
                setReviewOnly(event.target.value === "review");
                off(0);
              }}
            >
              <option value="all">Barcha tahlillar</option>
              <option value="review">Inson tekshiruvi kerak</option>
            </select>
          </label>
        </div>
        <Status {...h} retry={h.refresh} />
        {h.data && (
          <>
            <History items={h.data.items} onPick={select} />
            <div className="pager">
              <button
                disabled={!offset}
                onClick={() => off(Math.max(0, offset - 10))}
              >
                Oldingi
              </button>
              <button
                disabled={offset + 10 >= h.data.total}
                onClick={() => off(offset + 10)}
              >
                Keyingi
              </button>
            </div>
          </>
        )}
      </article>
    </>
  );
}
