"use client";
import { useEffect, useState } from "react";
import {
  Activity,
  ChartNoAxesCombined,
  ChevronDown,
  Database,
  Files,
  FlaskConical,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PanelLeftClose,
  Settings2,
  Sun,
  Upload,
} from "lucide-react";
import { api, ApiError, fail, Session, setSession } from "../components/client";
import { Entry, Brand } from "../components/entry";
import { Analyzer } from "../components/analyzer";
import { Datasets, Batches } from "../components/data";
import { Dashboard, Models, Reports } from "../components/insights";
import { Settings } from "../components/settings";
import { Status } from "../components/ui";
const nav = [
  { id: "overview", name: "Umumiy ko‘rinish", icon: LayoutDashboard },
  { id: "analyzer", name: "Matn tahlili", icon: Activity },
  { id: "batch", name: "Fayl tahlili", icon: Upload },
  { id: "datasets", name: "Datasetlar", icon: Database },
  { id: "analytics", name: "Analitika", icon: ChartNoAxesCombined },
  { id: "reports", name: "Hisobotlar", icon: Files },
  { id: "models", name: "Model Lab", icon: FlaskConical },
  { id: "settings", name: "Sozlamalar", icon: Settings2 },
];
export default function App() {
  const [s, session] = useState<Session | null>(null),
    [loading, load] = useState(true),
    [err, error] = useState(""),
    [path, route] = useState("overview"),
    [drawer, menu] = useState(false),
    [dark, setDark] = useState(false);
  function apply(user: Session | null) {
    setSession(user || undefined);
    session(user);
  }
  async function boot() {
    load(true);
    error("");
    try {
      apply(await api<Session>("/me"));
    } catch (e) {
      if (!(e instanceof ApiError && e.status === 401)) error(fail(e));
    } finally {
      load(false);
    }
  }
  useEffect(() => {
    const expired = () => {
      apply(null);
      error("Sessiya tugadi. Davom etish uchun hisobga qayta kiring.");
    };
    window.addEventListener("usi-session-expired", expired);
    boot();
    const hash = () => {
      route(location.hash.slice(1) || "overview");
      menu(false);
      window.scrollTo(0, 0);
    };
    hash();
    window.addEventListener("hashchange", hash);
    const pref = localStorage.getItem("usi-theme");
    setDark(
      pref
        ? pref === "dark"
        : matchMedia("(prefers-color-scheme: dark)").matches,
    );
    return () => {
      window.removeEventListener("hashchange", hash);
      window.removeEventListener("usi-session-expired", expired);
    };
  }, []);
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
  }, [dark]);
  useEffect(() => {
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") menu(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, []);
  function theme() {
    localStorage.setItem("usi-theme", !dark ? "dark" : "light");
    setDark(!dark);
  }
  async function change(id: string) {
    try {
      apply(await api<Session>("/workspaces/" + id + "/activate", "POST"));
      location.hash = "overview";
    } catch (e) {
      error(fail(e));
    }
  }
  async function logout() {
    try {
      await api("/auth/logout", "POST");
      apply(null);
      location.hash = "";
    } catch (e) {
      error(fail(e));
    }
  }
  if (loading)
    return (
      <main className="startup">
        <Brand />
        <Status loading />
      </main>
    );
  if (!s)
    return (
      <>
        {err && <Status error={err} retry={boot} />}
        <Entry
          enter={(u) => {
            apply(u);
            location.hash = "overview";
          }}
        />
      </>
    );
  const [raw, param] = path.split("/"),
    active = nav.find((n) => n.id === raw) || nav[0];
  return (
    <div className="shell">
      <a
        className="skip"
        href="#main-content"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("main-content")?.focus();
        }}
      >
        Kontentga o‘tish
      </a>
      {drawer && (
        <button
          aria-label="Menyuni yopish"
          className="scrim"
          onClick={() => menu(false)}
        />
      )}
      <aside className={drawer ? "open" : ""}>
        <a href="#overview" className="brand-link">
          <Brand />
        </a>
        <div className="workspace-box">
          <span className="space-avatar">
            {s.workspace.name[0]?.toUpperCase()}
          </span>
          <label>
            Ish maydoni
            <select
              aria-label="Ish maydoni"
              value={s.workspace.id}
              onChange={(v) => change(v.target.value)}
            >
              {s.workspaces.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name}
                </option>
              ))}
            </select>
          </label>
        </div>
        <nav aria-label="Asosiy menyu">
          {nav.map((n) => (
            <a
              key={n.id}
              href={"#" + n.id}
              aria-current={active.id === n.id ? "page" : undefined}
              onClick={() => menu(false)}
            >
              <n.icon size={18} />
              {n.name}
            </a>
          ))}
        </nav>
        <div className="side-bottom">
          <div className="avatar">{s.user.name.slice(0, 1).toUpperCase()}</div>
          <div>
            <b>{s.user.name}</b>
            <small>{s.role}</small>
          </div>
          <button title="Chiqish" aria-label="Chiqish" onClick={logout}>
            <LogOut size={17} />
          </button>
        </div>
      </aside>
      <div className="content">
        <header className="topbar">
          <div className="actions">
            <button
              className="mobile-only"
              aria-label="Menyu"
              onClick={() => menu(!drawer)}
            >
              <Menu size={18} />
            </button>
            <span className="bread">
              {s.workspace.name} <i>/</i> <b>{active.name}</b>
            </span>
          </div>
          <div className="actions">
            {s.user.is_demo && <span className="demo">Demo ma’lumotlari</span>}
            <button
              className="iconbtn"
              aria-label="Rang rejimi"
              onClick={theme}
            >
              {dark ? <Sun size={18} /> : <Moon size={18} />}
            </button>
          </div>
        </header>
        <main id="main-content" tabIndex={-1} key={s.workspace.id + active.id}>
          <Status error={err} />
          {active.id === "overview" || active.id === "analytics" ? (
            <Dashboard advanced={active.id === "analytics"} session={s} />
          ) : active.id === "analyzer" ? (
            <Analyzer session={s} />
          ) : active.id === "batch" ? (
            <Batches session={s} initial={param || ""} />
          ) : active.id === "datasets" ? (
            <Datasets session={s} />
          ) : active.id === "reports" ? (
            <Reports session={s} />
          ) : active.id === "models" ? (
            <Models />
          ) : (
            <Settings
              s={s}
              update={apply}
              exit={() => apply(null)}
              theme={theme}
            />
          )}
        </main>
      </div>
    </div>
  );
}
