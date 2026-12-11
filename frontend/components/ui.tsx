"use client";
import { useState, useEffect, useCallback, useRef } from "react";
import { ArrowDownToLine, RotateCw, BookOpen, ArrowRight } from "lucide-react";
import {
  Label,
  labels,
  Pred,
  dateTime,
  percent,
  fail,
  allLabels,
  Stats,
  number,
  api,
} from "./client";
export function useLoad<T>(load: () => Promise<T>, key: string) {
  const [state, set] = useState<{
    data: T | null;
    error: string;
    loading: boolean;
  }>({ data: null, error: "", loading: true });
  const [revision, rev] = useState(0);
  const fn = useRef(load);
  fn.current = load;
  useEffect(() => {
    let active = true;
    set({ data: null, error: "", loading: true });
    fn.current()
      .then((data) => active && set({ data, error: "", loading: false }))
      .catch(
        (e) => active && set({ data: null, error: fail(e), loading: false }),
      );
    return () => {
      active = false;
    };
  }, [key, revision]);
  return { ...state, refresh: useCallback(() => rev((i) => i + 1), []) };
}
export function Status({
  error,
  loading,
  retry,
}: {
  error?: string;
  loading?: boolean;
  retry?: () => void;
}) {
  if (error)
    return (
      <div className="notice error" role="alert">
        {error}{" "}
        {retry && (
          <button onClick={retry}>
            <RotateCw size={14} />
            Qayta urinish
          </button>
        )}
      </div>
    );
  return loading ? (
    <div className="skeleton" role="status">
      Yuklanmoqda…
    </div>
  ) : null;
}
export function Badge({ label }: { label?: Label }) {
  return (
    <span className={"badge " + (label || "")}>
      {label ? labels[label] : "Yaroqsiz"}
    </span>
  );
}
export function Empty({
  title,
  children,
}: {
  title: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="empty">
      <BookOpen size={24} />
      <h3>{title}</h3>
      {children}
    </div>
  );
}
export function Bars({ counts }: { counts: Partial<Record<Label, number>> }) {
  const sum = Object.values(counts).reduce((a, b) => a + b, 0);
  return (
    <div className="bars">
      {allLabels.map((l) => (
        <div key={l}>
          <div className="between">
            <span>
              <i className={"dot " + l} />
              {labels[l]}
            </span>
            <b>
              {number(counts[l] || 0)} ·{" "}
              {percent(sum ? (counts[l] || 0) / sum : 0)}
            </b>
          </div>
          <div className="track">
            <i
              className={l}
              style={{ width: ((counts[l] || 0) * 100) / (sum || 1) + "%" }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
export function History({
  items,
  onPick,
}: {
  items: Pred[];
  onPick?: (p: Pred) => void;
}) {
  if (!items.length) return <Empty title="Bu tanlovda izohlar yo‘q" />;
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th>Izoh</th>
            <th>Sentiment</th>
            <th>Ishonch</th>
            <th>Sana</th>
          </tr>
        </thead>
        <tbody>
          {items.map((p) => (
            <tr key={p.id}>
              <td>
                {onPick ? (
                  <button className="table-link" onClick={() => onPick(p)}>
                    {p.text || "Bo‘sh qator"}
                  </button>
                ) : (
                  <span className="snippet">{p.text || "Bo‘sh qator"}</span>
                )}
                <small>{p.error || p.domain}</small>
              </td>
              <td>
                <Badge label={p.label} />
              </td>
              <td>{p.confidence != null ? percent(p.confidence) : "—"}</td>
              <td>{dateTime(p.created_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function ExportButton({
  batchId,
  format,
}: {
  batchId: string;
  format: "csv" | "xlsx";
}) {
  const [busy, set] = useState(false),
    [err, error] = useState("");
  async function go() {
    set(true);
    error("");
    try {
      const r = await api<{ id: string }>("/reports", "POST", {
        title: "Fayl tahlili",
        format,
        filters: { batch_id: batchId },
      });
      location.href = "/api/v1/reports/" + r.id + "/download";
    } catch (e) {
      error(fail(e));
    } finally {
      set(false);
    }
  }
  return (
    <>
      <button disabled={busy} onClick={go}>
        <ArrowDownToLine size={15} />
        {busy ? "Tayyorlanmoqda" : format.toUpperCase()}
      </button>
      <Status error={err} />
    </>
  );
}
export function PageTitle({
  title,
  sub,
  children,
}: {
  title: string;
  sub?: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="page-title">
      <div>
        <h1>{title}</h1>
        {sub && <p>{sub}</p>}
      </div>
      {children}
    </div>
  );
}
