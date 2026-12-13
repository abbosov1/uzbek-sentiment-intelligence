"use client";
import { useState } from "react";
import {
  Activity,
  ArrowRight,
  ChartColumnIncreasing,
  Check,
  Database,
  Download,
  FileChartColumn,
  Layers,
  MessageSquareText,
  ShieldCheck,
  ThumbsDown,
  ThumbsUp,
} from "lucide-react";
import {
  api,
  allLabels,
  Dataset,
  Stats,
  Pred,
  Report,
  Session,
  number,
  percent,
  labels,
  fail,
  dateTime,
  toQuery,
} from "./client";
import { Bars, Empty, History, PageTitle, Status, useLoad } from "./ui";
export function Filters({
  value,
  onChange,
  datasets,
}: {
  value: Record<string, string>;
  onChange: (v: Record<string, string>) => void;
  datasets: Dataset[];
}) {
  const change = (k: string, v: string) => onChange({ ...value, [k]: v });
  return (
    <div className="filters">
      <label>
        Boshlanish
        <input
          type="date"
          value={value.since || ""}
          onChange={(z) => change("since", z.target.value)}
        />
      </label>
      <label>
        Tugash
        <input
          type="date"
          value={value.until || ""}
          onChange={(z) => change("until", z.target.value)}
        />
      </label>
      <label>
        Dataset
        <select
          value={value.dataset_id || ""}
          onChange={(z) => change("dataset_id", z.target.value)}
        >
          <option value="">Barcha datasetlar</option>
          {datasets.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Domen
        <select
          value={value.domain || ""}
          onChange={(z) => change("domain", z.target.value)}
        >
          <option value="">Barcha domenlar</option>
          {Array.from(
            new Set([
              "general",
              "e-commerce",
              "service",
              "tech",
              "delivery",
              "restaurant",
              "med",
              ...datasets.map((d) => d.domain),
            ]),
          ).map((d) => (
            <option key={d}>{d}</option>
          ))}
        </select>
      </label>
      <button className="link" onClick={() => onChange({})}>
        Tozalash
      </button>
    </div>
  );
}
function Trend({ data }: { data: Stats["trend"] }) {
  if (!data.length) return <Empty title="Bu davrda tahlil yo‘q" />;
  const days = data.slice(-30),
    max = Math.max(
      ...days.map((d) => allLabels.reduce((s, k) => s + (d[k] || 0), 0)),
    );
  return (
    <>
      <div
        className="chart"
        role="img"
        aria-label="Oxirgi faol kunlar bo‘yicha tahlillar soni"
      >
        {days.map((d) => (
          <div
            className="chart-col"
            key={d.date}
            title={
              d.date +
              " · " +
              allLabels.map((l) => labels[l] + " " + (d[l] || 0)).join(", ")
            }
          >
            {allLabels.map((l) => (
              <i
                key={l}
                className={l}
                style={{ height: ((d[l] || 0) / max) * 100 + "%" }}
              />
            ))}
          </div>
        ))}
      </div>
      <div className="between">
        <small>{days[0].date}</small>
        <small>{days[days.length - 1].date}</small>
      </div>
      <details>
        <summary>Jadvalda ko‘rish</summary>
        <table>
          <thead>
            <tr>
              <th>Sana</th>
              {allLabels.map((l) => (
                <th key={l}>{labels[l]}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {days.map((d) => (
              <tr key={d.date}>
                <td>{d.date}</td>
                {allLabels.map((l) => (
                  <td key={l}>{d[l] || 0}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}
export function Dashboard({
  advanced,
  session,
}: {
  advanced: boolean;
  session: Session;
}) {
  const [f, filters] = useState<Record<string, string>>({}),
    [open, o] = useState(advanced);
  const query = toQuery(f);
  const ds = useLoad(() => api<Dataset[]>("/datasets"), "list"),
    stats = useLoad(() => api<Stats>("/analytics?" + query), query);
  const history = useLoad(
    () => api<{ items: Pred[] }>("/predictions?limit=6&" + query),
    query,
  );
  const a = stats.data;
  return (
    <>
      <PageTitle
        title={advanced ? "Analitika" : "Umumiy ko‘rinish"}
        sub={
          advanced
            ? "Davr va domenlar bo‘yicha mijoz kayfiyatini solishtiring."
            : session.workspace.name + " ish maydonidagi tahlillar."
        }
      >
        <div className="actions">
          <button onClick={() => o(!open)}>Filtrlar</button>
          <a className="btn primary" href="#analyzer">
            Yangi tahlil <ArrowRight size={16} />
          </a>
        </div>
      </PageTitle>
      {open && (
        <Filters value={f} onChange={filters} datasets={ds.data || []} />
      )}
      <Status {...stats} retry={stats.refresh} />
      {a && (
        <>
          <div className="metrics">
            <div className="metric feature">
              <span>
                <MessageSquareText /> Tahlil qilingan
              </span>
              <strong>{number(a.total)}</strong>
              <small>
                {session.user.is_demo
                  ? "Demo workspace natijalari"
                  : "Tanlangan davrdagi sharhlar"}
              </small>
            </div>
            {[
              { l: "POS" as const, i: ThumbsUp },
              { l: "NEG" as const, i: ThumbsDown },
              { l: "NEU" as const, i: Activity },
            ].map(({ l, i: Icon }) => (
              <div className="metric" key={l}>
                <span>
                  <Icon className={"ink-" + l} />
                  {labels[l]}
                </span>
                <strong>{number(a.counts[l])}</strong>
                <small>
                  {percent(a.total ? a.counts[l] / a.total : 0)} ulush
                </small>
              </div>
            ))}
          </div>
          {!a.total ? (
            <article className="panel">
              <Empty title="Bu tanlovda tahlil yo‘q">
                <a className="link" href="#analyzer">
                  Birinchi sharhni tahlil qilish →
                </a>
              </Empty>
            </article>
          ) : (
            <div className="columns">
              <article className="panel">
                <div className="panel-head">
                  <h2>Tahlil dinamikasi</h2>
                  <small>Kunlik</small>
                </div>
                <Trend data={a.trend} />
              </article>
              <article className="panel">
                <div className="panel-head">
                  <h2>Sentiment ulushi</h2>
                  <ChartColumnIncreasing size={18} />
                </div>
                <Bars counts={a.counts} />
                <div className="meta">
                  <span>
                    O‘rtacha ishonch <b>{percent(a.average_confidence || 0)}</b>
                  </span>
                  <span>
                    Tekshiruv kerak <b>{a.needs_review}</b>
                  </span>
                </div>
              </article>
            </div>
          )}
          {advanced && (
            <div className="columns">
              <article className="panel">
                <h2>Domenlar kesimi</h2>
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        <th>Domen</th>
                        {allLabels.map((l) => (
                          <th key={l}>{labels[l]}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(a.domains).map(([d, counts]) => (
                        <tr key={d}>
                          <td>{d}</td>
                          {allLabels.map((l) => (
                            <td key={l}>{counts[l] || 0}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </article>
              <article className="panel">
                <h2>Model ishonchi</h2>
                {["<60%", "60–80%", "80–100%"].map((k) => (
                  <div className="lineitem" key={k}>
                    <span>{k}</span>
                    <b>{number(a.confidence_bands[k] || 0)} ta</b>
                  </div>
                ))}
              </article>
            </div>
          )}
        </>
      )}
      <article className="panel">
        <div className="panel-head">
          <h2>So‘nggi tahlillar</h2>
          <a className="link" href="#analyzer">
            Tarixni ochish →
          </a>
        </div>
        <Status {...history} />
        {history.data && <History items={history.data.items} />}
      </article>
    </>
  );
}
export function Reports({ session }: { session: Session }) {
  const [rev, up] = useState(0),
    [name, n] = useState("Sentiment hisoboti"),
    [fmt, format] = useState("csv"),
    [f, filters] = useState<Record<string, string>>({}),
    [err, e] = useState(""),
    [busy, b] = useState(false);
  const ds = useLoad(() => api<Dataset[]>("/datasets"), "datasets"),
    rr = useLoad(() => api<Report[]>("/reports"), String(rev));
  async function go() {
    b(true);
    e("");
    try {
      await api("/reports", "POST", {
        title: name,
        format: fmt,
        filters: Object.fromEntries(Object.entries(f).filter(([, v]) => v)),
      });
      up((i) => i + 1);
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  return (
    <>
      <PageTitle
        title="Hisobotlar"
        sub="Tanlangan natijalar nusxasini fayl sifatida saqlang."
      />
      <article className="panel">
        <h2>Hisobot tayyorlash</h2>
        <Filters value={f} onChange={filters} datasets={ds.data || []} />
        <div className="form-row">
          <label>
            Nomi
            <input
              value={name}
              maxLength={160}
              onChange={(z) => n(z.target.value)}
            />
          </label>
          <label>
            Format
            <select value={fmt} onChange={(z) => format(z.target.value)}>
              <option value="csv">CSV · qatorlar</option>
              <option value="xlsx">XLSX · qatorlar</option>
              <option value="pdf">PDF · umumiy ko‘rsatkichlar</option>
            </select>
          </label>
        </div>
        <button
          className="primary"
          disabled={busy || !name.trim() || session.role === "viewer"}
          onClick={go}
        >
          <FileChartColumn size={16} />
          {busy ? "Tayyorlanmoqda…" : "Hisobot yaratish"}
        </button>
        <Status error={err} />
      </article>
      <article className="panel">
        <h2>Tayyor hisobotlar</h2>
        <Status {...rr} retry={rr.refresh} />
        {rr.data &&
          (rr.data.length ? (
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Hisobot</th>
                    <th>Qatorlar</th>
                    <th>Format</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {rr.data.map((r) => (
                    <tr key={r.id}>
                      <td>
                        {r.title}
                        <small>{dateTime(r.created_at)}</small>
                      </td>
                      <td>{number(r.summary.rows)}</td>
                      <td>{r.format.toUpperCase()}</td>
                      <td>
                        <a
                          className="link"
                          href={"/api/v1/reports/" + r.id + "/download"}
                        >
                          <Download size={16} />
                          Yuklash
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty title="Hali hisobot yaratilmagan" />
          ))}
      </article>
    </>
  );
}
type Metric = {
  accuracy: number;
  macro_f1: number;
  n: number;
  ece: number;
  confusion: number[][];
  class_report: Record<
    string,
    { precision: number; recall: number; "f1-score": number }
  >;
};
type Experiment = {
  train_n: number;
  validation_macro_f1: number;
  test: Metric;
};
type Registry = {
  active: {
    version: string;
    family: string;
    validation_macro_f1: number;
    train_n: number;
    test: Metric;
    threshold: number;
    dataset: string;
  };
  experiments: Record<string, Experiment | Record<string, Experiment>>;
};
export function Models() {
  const registry = useLoad(() => api<Registry>("/models"), "models");
  const r = registry.data,
    m = r?.active;
  const experiments: [string, Experiment][] = m ? [[m.version, m]] : [];
  if (r)
    for (const [key, entry] of Object.entries(r.experiments)) {
      if ("test" in entry) experiments.push([key, entry as Experiment]);
      else if (key === "classical-benchmark" || key === "release-comparison")
        Object.entries(entry).forEach(([n, v]) =>
          experiments.push([
            key === "release-comparison" ? n + " · v001" : n,
            v as Experiment,
          ]),
        );
    }
  return (
    <>
      <PageTitle
        title="Model Lab"
        sub="O‘lchangan natijalar, model versiyalari va mustaqil baholash."
      />
      <Status {...registry} retry={registry.refresh} />
      {m && (
        <>
          <div className="metrics three">
            <div className="metric feature">
              <span>
                <Layers />
                Faol model
              </span>
              <strong className="sm">{m.family}</strong>
              <small>{m.version}</small>
            </div>
            <div className="metric">
              <span>
                <ShieldCheck />
                Test Macro F1
              </span>
              <strong>{m.test.macro_f1.toFixed(3)}</strong>
              <small>{number(m.test.n)} test qatori</small>
            </div>
            <div className="metric">
              <span>
                <Database />
                Trening hajmi
              </span>
              <strong>{number(m.train_n)}</strong>
              <small>{m.dataset}</small>
            </div>
          </div>
          <article className="panel">
            <h2>Eksperimentlar</h2>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Model / baholash</th>
                    <th>Train</th>
                    <th>Test</th>
                    <th>Accuracy</th>
                    <th>Macro F1</th>
                  </tr>
                </thead>
                <tbody>
                  {experiments
                    .filter(([, v]) => v.test?.n)
                    .map(([k, v]) => (
                      <tr key={k}>
                        <td>{k}</td>
                        <td>{v.train_n ? number(v.train_n) : "—"}</td>
                        <td>{number(v.test.n)}</td>
                        <td>{percent(v.test.accuracy)}</td>
                        <td>{v.test.macro_f1.toFixed(3)}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </article>
          <div className="columns">
            <article className="panel">
              <h2>Klass bo‘yicha baho</h2>
              <table>
                <thead>
                  <tr>
                    <th>Label</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1</th>
                  </tr>
                </thead>
                <tbody>
                  {allLabels.map((l) => {
                    const c = m.test.class_report[l];
                    return (
                      <tr key={l}>
                        <td>{labels[l]}</td>
                        {[c.precision, c.recall, c["f1-score"]].map((v, i) => (
                          <td key={i}>{v.toFixed(3)}</td>
                        ))}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </article>
            <article className="panel">
              <h2>Confusion matrix</h2>
              <small>Qator — asl label, ustun — bashorat.</small>
              <table>
                <thead>
                  <tr>
                    <th>Asl</th>
                    {["NEG", "NEU", "POS"].map((k) => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {m.test.confusion.map((row, i) => (
                    <tr key={i}>
                      <th>{["NEG", "NEU", "POS"][i]}</th>
                      {row.map((x, j) => (
                        <td key={j} className={i === j ? "diag" : ""}>
                          {number(x)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </article>
          </div>
        </>
      )}
    </>
  );
}
