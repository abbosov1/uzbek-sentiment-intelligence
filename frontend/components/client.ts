export type Label = "POS" | "NEU" | "NEG";
export const labels: Record<Label, string> = {
  POS: "Ijobiy",
  NEG: "Salbiy",
  NEU: "Neytral",
};
export const allLabels: Label[] = ["POS", "NEU", "NEG"];
export const number = (v: number) => new Intl.NumberFormat("fr-FR").format(v);
export const percent = (v: number) =>
  new Intl.NumberFormat("uz", {
    style: "percent",
    maximumFractionDigits: 1,
  }).format(v);
export const dateTime = (v: string) =>
  new Date(/(Z|[+-]\d\d:\d\d)$/.test(v) ? v : v + "Z").toLocaleString("uz-UZ", {
    timeZone: "Asia/Tashkent",
    dateStyle: "short",
    timeStyle: "short",
  });
export interface Session {
  user: { id: string; email: string; name: string; is_demo: boolean };
  workspace: { id: string; name: string; retention_days: number };
  role: string;
  csrf: string;
  workspaces: { id: string; name: string; role: string }[];
  recovery_code?: string;
}
export interface Pred {
  id: string;
  text: string;
  label?: Label;
  confidence?: number;
  status: string;
  review_messages?: string[];
  probabilities?: Record<Label, number>;
  model_version: string;
  processing_time_ms: number;
  script: string;
  language: string;
  domain: string;
  created_at: string;
  row_no?: number;
  error?: string;
  is_demo: boolean;
}
export interface Stats {
  total: number;
  counts: Record<Label, number>;
  average_confidence: number | null;
  needs_review: number;
  domains: Record<string, Partial<Record<Label, number>>>;
  trend: ({ date: string } & Partial<Record<Label, number>>)[];
  confidence_bands: Record<string, number>;
}
export interface Version {
  id: string;
  version: number;
  filename: string;
  columns: string[];
  rows: number;
  sha256: string;
}
export interface Dataset {
  id: string;
  name: string;
  domain: string;
  versions: Version[];
  is_demo: boolean;
  created_at: string;
}
export interface Job {
  id: string;
  status: string;
  done: number;
  failed: number;
  total: number;
  version_id: string;
  column: string;
  model_version: string;
  error?: string;
}
export interface Report {
  id: string;
  title: string;
  format: string;
  created_at: string;
  summary: { rows: number };
}
export const stateNames: Record<string, string> = {
  QUEUED: "Navbatda",
  PROCESSING: "Tahlil qilinmoqda",
  COMPLETED: "Yakunlandi",
  PARTIALLY_COMPLETED: "Qisman yakunlandi",
  FAILED: "Xato",
  CANCELLED: "Bekor qilindi",
  PREDICTED: "Tahlil qilindi",
  NEEDS_REVIEW: "Tekshiruv kerak",
  INVALID: "Yaroqsiz qator",
};
let csrf = "";
export function setSession(s?: Session) {
  csrf = s?.csrf || "";
}
export class ApiError extends Error {
  constructor(
    public status: number,
    msg: string,
  ) {
    super(msg);
  }
}
export async function api<T>(
  path: string,
  method = "GET",
  data?: unknown,
): Promise<T> {
  const form = data instanceof FormData;
  const headers: Record<string, string> = {};
  if (method !== "GET") {
    headers["X-CSRF-Token"] = csrf;
    if (!form && data !== undefined)
      headers["Content-Type"] = "application/json";
  }
  let r: Response;
  try {
    r = await fetch("/api/v1" + path, {
      method,
      headers,
      credentials: "same-origin",
      cache: "no-store",
      body: form ? data : data !== undefined ? JSON.stringify(data) : undefined,
    });
  } catch {
    throw new Error(
      "Serverga ulanib bo‘lmadi. Internet va ilova ishlayotganini tekshirib, qayta urinib ko‘ring.",
    );
  }
  if (r.status === 401 && csrf && !path.startsWith("/auth/")) {
    setSession();
    window.dispatchEvent(new Event("usi-session-expired"));
  }
  if (!r.ok) {
    let msg = "So‘rov bajarilmadi.";
    try {
      const d = (await r.json()).detail;
      msg =
        typeof d === "string"
          ? d
          : Array.isArray(d)
            ? d.map((i) => i.msg).join(", ")
            : msg;
    } catch {}
    throw new ApiError(r.status, msg);
  }
  return r.json();
}
export const toQuery = (f: Record<string, string>) =>
  new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
export const fail = (e: unknown) =>
  e instanceof Error ? e.message : "Amalni bajarib bo‘lmadi.";
