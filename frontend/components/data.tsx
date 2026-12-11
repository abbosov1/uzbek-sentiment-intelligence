"use client";
import { useEffect, useState } from "react";
import {
  Archive,
  FileSpreadsheet,
  UploadCloud,
  Play,
  Plus,
  Download,
  ChevronRight,
} from "lucide-react";
import {
  api,
  Dataset,
  Job,
  Session,
  Pred,
  Version,
  fail,
  number,
  stateNames,
} from "./client";
import { Empty, ExportButton, History, PageTitle, Status, useLoad } from "./ui";
type Preview = {
  columns: string[];
  preview: string[][];
  sha256: string;
  rows: number;
};
function Upload({ onDone, id }: { onDone: (d: Dataset) => void; id?: string }) {
  const [file, f] = useState<File | null>(null),
    [name, n] = useState(""),
    [domain, dm] = useState("e-commerce"),
    [err, e] = useState(""),
    [busy, b] = useState(false);
  async function upload() {
    if (!file) return;
    b(true);
    e("");
    try {
      if (file.size > 10 * 1024 * 1024)
        throw new Error("10 MB dan kichik fayl tanlang.");
      const d = new FormData();
      d.append("file", file);
      d.append("name", name || file.name);
      d.append("domain", domain);
      if (id) d.append("dataset_id", id);
      const out = await api<Dataset>("/datasets", "POST", d);
      onDone(out);
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  return (
    <div className="upload">
      <label
        className="drop"
        onDragOver={(v) => v.preventDefault()}
        onDrop={(v) => {
          v.preventDefault();
          f(v.dataTransfer.files[0] || null);
        }}
      >
        <UploadCloud size={28} />
        <b>{file ? file.name : "CSV yoki XLSX fayl tanlang"}</b>
        <small>Shu yerga tashlash mumkin · 10 MB · 50 000 qator</small>
        <input
          type="file"
          accept=".csv,.xlsx"
          aria-label="Fayl tanlash"
          onChange={(v) => f(v.target.files?.[0] || null)}
        />
      </label>
      {!id && (
        <div className="form-row">
          <label>
            Dataset nomi
            <input
              value={name}
              maxLength={160}
              onChange={(v) => n(v.target.value)}
              placeholder={file?.name || "Mijozlar sharhlari"}
            />
          </label>
          <label>
            Domen
            <input
              value={domain}
              maxLength={80}
              onChange={(v) => dm(v.target.value)}
            />
          </label>
        </div>
      )}
      <div className="between">
        <a className="link" href="/namuna.csv" download>
          <Download size={15} /> Namuna CSV
        </a>
        <button className="primary" disabled={busy || !file} onClick={upload}>
          {busy ? "Tekshirilmoqda…" : "Yuklash"}
        </button>
      </div>
      <Status error={err} />
    </div>
  );
}
function PreviewTable({ data }: { data: Preview }) {
  return (
    <>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              {data.columns.map((c) => (
                <th key={c}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.preview.slice(0, 20).map((r, i) => (
              <tr key={i}>
                {data.columns.map((_, j) => (
                  <td key={j}>{r[j] || "—"}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <small>
        SHA-256 · <code>{data.sha256.slice(0, 16)}…</code>
      </small>
    </>
  );
}
export function Datasets({ session }: { session: Session }) {
  const [rev, update] = useState(0),
    [selected, pick] = useState(""),
    [vid, v] = useState(""),
    [upload, u] = useState(""),
    [err, e] = useState(""),
    [search, s] = useState(""),
    [confirm, ask] = useState(false);
  const list = useLoad(() => api<Dataset[]>("/datasets"), String(rev)),
    ds = list.data?.find((x) => x.id === selected);
  const preview = useLoad(
    () =>
      ds
        ? api<Preview>(
            "/datasets/" +
              ds.id +
              "/preview" +
              (vid ? "?version_id=" + vid : ""),
          )
        : Promise.resolve(null),
    [ds?.id, vid, rev].join("/"),
  );
  const can = session.role !== "viewer";
  function uploaded(d: Dataset) {
    u("");
    pick(d.id);
    v(d.versions[0].id);
    update((i) => i + 1);
  }
  async function remove() {
    if (!ds) return;
    try {
      await api("/datasets/" + ds.id, "DELETE");
      ask(false);
      pick("");
      update((i) => i + 1);
    } catch (x) {
      e(fail(x));
    }
  }
  return (
    <>
      <PageTitle
        title="Datasetlar"
        sub="Workspace fayllari, versiyalari va asl ustunlari."
      >
        {can && (
          <button
            className="primary"
            onClick={() => u(upload === "new" ? "" : "new")}
          >
            <Plus size={16} /> Dataset qo‘shish
          </button>
        )}
      </PageTitle>
      {upload === "new" && (
        <article className="panel">
          <h2>Yangi dataset</h2>
          <Upload onDone={uploaded} />
        </article>
      )}
      <article className="panel">
        <div className="panel-head">
          <h2>Fayllar reyestri</h2>
          <input
            aria-label="Dataset qidirish"
            placeholder="Nom bo‘yicha qidirish"
            value={search}
            onChange={(v) => s(v.target.value)}
          />
        </div>
        <Status {...list} retry={list.refresh} />
        {list.data &&
          (list.data.length ? (
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Dataset</th>
                    <th>Domen</th>
                    <th>Versiya</th>
                    <th>Qator</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {list.data
                    .filter((d) =>
                      d.name.toLowerCase().includes(search.toLowerCase()),
                    )
                    .map((d) => (
                      <tr key={d.id}>
                        <td>
                          <button
                            className="table-link"
                            onClick={() => {
                              pick(d.id);
                              v(d.versions[0].id);
                              u("");
                              ask(false);
                            }}
                          >
                            {d.name}
                          </button>
                        </td>
                        <td>{d.domain}</td>
                        <td>v{d.versions[0].version}</td>
                        <td>{number(d.versions[0].rows)}</td>
                        <td>
                          <a className="link" href={"#batch/" + d.id}>
                            Tahlil →
                          </a>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty title="Workspace’da fayl yo‘q">
              <p>Sharhlar ustuni bor CSV yoki XLSX fayl qo‘shing.</p>
            </Empty>
          ))}
      </article>
      {ds && (
        <article className="panel">
          <div className="panel-head">
            <h2>{ds.name}</h2>
            <select
              aria-label="Dataset versiyasi"
              value={vid || ds.versions[0].id}
              onChange={(z) => v(z.target.value)}
            >
              {ds.versions.map((x) => (
                <option key={x.id} value={x.id}>
                  v{x.version} · {x.filename}
                </option>
              ))}
            </select>
          </div>
          <Status {...preview} />
          {preview.data && <PreviewTable data={preview.data} />}
          {can && (
            <div className="actions">
              <button onClick={() => u(upload === "version" ? "" : "version")}>
                Yangi versiya
              </button>
              <button className="danger" onClick={() => ask(true)}>
                Datasetni o‘chirish
              </button>
            </div>
          )}
          {upload === "version" && <Upload id={ds.id} onDone={uploaded} />}
          {confirm && (
            <div className="notice">
              Bu dataset, uning versiyalari va batch natijalari o‘chiriladi.
              <div className="actions">
                <button className="danger" onClick={remove}>
                  O‘chirishni tasdiqlash
                </button>
                <button onClick={() => ask(false)}>Qoldirish</button>
              </div>
            </div>
          )}
          <Status error={err} />
        </article>
      )}
    </>
  );
}
export function Batches({
  session,
  initial,
}: {
  session: Session;
  initial: string;
}) {
  const [rev, refresh] = useState(0),
    [selected, select] = useState(initial),
    [vid, version] = useState(""),
    [column, col] = useState(""),
    [active, jobId] = useState(""),
    [err, e] = useState(""),
    [busy, b] = useState(false),
    [showUpload, u] = useState(false),
    [offset, off] = useState(0),
    [tick, poll] = useState(0);
  const ds = useLoad(() => api<Dataset[]>("/datasets"), String(rev));
  const file = ds.data?.find((d) => d.id === selected),
    v = file?.versions.find((x) => x.id === vid) || file?.versions[0];
  const jobs = useLoad(() => api<Job[]>("/batches"), [rev, tick].join("-"));
  const current = useLoad(
    () => (active ? api<Job>("/batches/" + active) : Promise.resolve(null)),
    active + tick,
  );
  const j = current.data;
  const working = j && ["QUEUED", "PROCESSING"].includes(j.status);
  useEffect(() => {
    if (!working) return;
    const timer = setTimeout(() => poll((i) => i + 1), 1200);
    return () => clearTimeout(timer);
  }, [working, tick, j]);
  const results = useLoad(
    () =>
      active
        ? api<{ total: number; items: Pred[] }>(
            "/batches/" + active + "/results?limit=12&offset=" + offset,
          )
        : Promise.resolve(null),
    [active, offset, j?.status, j?.done].join("/"),
  );
  async function go() {
    if (!v) return;
    b(true);
    e("");
    try {
      const p = await api<Job>("/batches", "POST", {
        version_id: v.id,
        column: column || v.columns[0],
      });
      jobId(p.id);
      off(0);
      refresh((n) => n + 1);
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  async function change(op: string) {
    b(true);
    try {
      await api("/batches/" + active + "/" + op, "POST");
      poll((i) => i + 1);
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  const can = session.role !== "viewer";
  return (
    <>
      <PageTitle
        title="Fayl tahlili"
        sub="Faylni tanlang, matn ustunini belgilang va barcha sharhlarni birga tahlil qiling."
      />
      <div className="columns">
        <article className="panel">
          <div className="panel-head">
            <h2>
              <FileSpreadsheet size={18} /> Tahlil manbasi
            </h2>
            {can && (
              <button onClick={() => u(!showUpload)}>
                <Plus size={15} /> Fayl
              </button>
            )}
          </div>
          {(showUpload || ds.data?.length === 0) && can && (
            <Upload
              onDone={(d) => {
                select(d.id);
                version(d.versions[0].id);
                col("");
                u(false);
                refresh((n) => n + 1);
              }}
            />
          )}
          <Status {...ds} />
          {!!ds.data?.length && (
            <label>
              Dataset
              <select
                value={selected}
                onChange={(z) => {
                  select(z.target.value);
                  version("");
                  col("");
                }}
              >
                <option value="">Faylni tanlang</option>
                {ds.data.map((d) => (
                  <option value={d.id} key={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </label>
          )}
          {file && v && (
            <>
              <div className="form-row">
                <label>
                  Versiya
                  <select
                    value={v.id}
                    onChange={(z) => {
                      version(z.target.value);
                      col("");
                    }}
                  >
                    {file.versions.map((v) => (
                      <option value={v.id} key={v.id}>
                        v{v.version} · {v.rows} qator
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Matn ustuni
                  <select
                    value={column || v.columns[0]}
                    onChange={(z) => col(z.target.value)}
                  >
                    {v.columns.map((c) => (
                      <option key={c}>{c}</option>
                    ))}
                  </select>
                </label>
              </div>
              <button className="primary" disabled={!can || busy} onClick={go}>
                <Play size={15} /> Tahlilni boshlash
              </button>
            </>
          )}
          <Status error={err} />
        </article>
        <article className="panel">
          <h2>Jarayon holati</h2>
          <Status error={current.error} />
          {j ? (
            <>
              <div className="job-status">
                {stateNames[j.status]}{" "}
                <strong>
                  {Math.round(((j.done + j.failed) / j.total) * 100)}%
                </strong>
              </div>
              <progress value={j.done + j.failed} max={j.total} />
              <p>
                {j.done} ta tahlil qilindi · {j.failed} ta yaroqsiz · {j.total}{" "}
                ta jami
              </p>
              <small>{j.model_version}</small>
              {j.error && <p>{j.error}</p>}
              <div className="actions">
                {can && working && (
                  <button disabled={busy} onClick={() => change("cancel")}>
                    Bekor qilish
                  </button>
                )}
                {can && ["FAILED", "CANCELLED"].includes(j.status) && (
                  <button onClick={() => change("retry")}>
                    Qayta boshlash
                  </button>
                )}
                {can &&
                  ["PARTIALLY_COMPLETED", "COMPLETED"].includes(j.status) && (
                    <>
                      <ExportButton batchId={j.id} format="csv" />
                      <ExportButton batchId={j.id} format="xlsx" />
                    </>
                  )}
              </div>
            </>
          ) : (
            <Empty title="Jarayon tanlanmagan" />
          )}
        </article>
      </div>
      {active && results.data && (
        <article className="panel">
          <div className="panel-head">
            <h2>Qatorlar natijasi</h2>
            <small>{results.data.total} ta</small>
          </div>
          <History items={results.data.items} />
          <div className="pager">
            <button disabled={!offset} onClick={() => off(offset - 12)}>
              Oldingi
            </button>
            <button
              disabled={offset + 12 >= results.data.total}
              onClick={() => off(offset + 12)}
            >
              Keyingi
            </button>
          </div>
        </article>
      )}
      <article className="panel">
        <h2>Oxirgi jarayonlar</h2>
        <Status {...jobs} />
        {jobs.data &&
          (jobs.data.length ? (
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Jarayon</th>
                    <th>Holat</th>
                    <th>Matn ustuni</th>
                    <th>Qator</th>
                  </tr>
                </thead>
                <tbody>
                  {jobs.data.map((j) => (
                    <tr key={j.id}>
                      <td>
                        <button
                          className="table-link"
                          onClick={() => {
                            jobId(j.id);
                            off(0);
                            poll((n) => n + 1);
                          }}
                        >
                          {j.id.slice(0, 8)} →
                        </button>
                      </td>
                      <td>{stateNames[j.status]}</td>
                      <td>{j.column}</td>
                      <td>
                        {j.done + j.failed} / {j.total}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty title="Hali fayl tahlili bajarilmagan" />
          ))}
      </article>
    </>
  );
}
