"use client";
import { useState, useRef, useEffect, FormEvent } from "react";
import {
  Activity,
  ArrowRight,
  AudioLines,
  Eye,
  EyeOff,
  Sparkles,
  X,
} from "lucide-react";
import { api, fail, Pred, Session, percent } from "./client";
import { Badge, Status } from "./ui";
export function Brand() {
  return (
    <div className="brand">
      <span className="brandmark">
        <AudioLines size={23} />
      </span>
      <span>
        Uzbek Sentiment<small>Intelligence</small>
      </span>
    </div>
  );
}
export function Entry({ enter }: { enter: (s: Session) => void }) {
  const [mode, m] = useState(""),
    [busy, b] = useState(false),
    [err, e] = useState(""),
    [show, s] = useState(false),
    [code, c] = useState(""),
    [session, hold] = useState<Session | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (mode) dialog.current?.showModal();
  }, [mode]);
  const [text, t] = useState(
      "Mahsulot sifatli ekan, xaridimdan juda mamnunman!",
    ),
    [result, r] = useState<Pred | null>(null),
    [predicting, p] = useState(false),
    [pe, perr] = useState("");
  async function preview() {
    p(true);
    perr("");
    try {
      r(await api<Pred>("/public/analyze", "POST", { text }));
    } catch (x) {
      perr(fail(x));
    } finally {
      p(false);
    }
  }
  async function guest() {
    b(true);
    e("");
    try {
      enter(await api<Session>("/auth/demo", "POST"));
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  function open(v: string) {
    m(v);
    e("");
    c("");
    hold(null);
  }
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const d = Object.fromEntries(new FormData(event.currentTarget));
    b(true);
    e("");
    try {
      if (d.confirm !== undefined && d.password !== d.confirm)
        throw new Error("Parollar bir xil bo‘lishi kerak.");
      delete d.confirm;
      if (mode === "reset") {
        const z = await api<{ recovery_code: string }>(
          "/auth/reset",
          "POST",
          d,
        );
        c(z.recovery_code);
      } else {
        const z = await api<Session>("/auth/" + mode, "POST", d);
        if (z.recovery_code) {
          hold(z);
          c(z.recovery_code);
        } else enter(z);
      }
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  return (
    <div className="entry">
      <header>
        <Brand />
        <div className="actions">
          <button className="quiet" onClick={() => open("login")}>
            Kirish
          </button>
          <button className="primary" onClick={() => open("register")}>
            Hisob ochish <ArrowRight size={16} />
          </button>
        </div>
      </header>
      <main className="welcome">
        <div className="welcome-copy">
          <h1>
            Mijoz fikrini <em>o‘zbekcha</em> tushuning.
          </h1>
          <p>
            Sharhlardagi ijobiy, salbiy va neytral fikrlarni aniqlang. Bir
            matndan minglab qatorli hisobotgacha.
          </p>
          <div className="actions">
            <button className="primary large" onClick={guest} disabled={busy}>
              Demoni ochish <ArrowRight size={18} />
            </button>
            <button className="large" onClick={() => open("register")}>
              Ish maydoni yaratish
            </button>
          </div>
          {!mode && <Status error={err} />}
        </div>
        <article className="live-card">
          <div className="between">
            <div className="with-icon">
              <Sparkles size={20} />
              <h2>Matnni sinab ko‘ring</h2>
            </div>
            <span className="live">
              <i /> Jonli
            </span>
          </div>
          <label htmlFor="quick">O‘zbekcha sharh</label>
          <textarea
            id="quick"
            maxLength={5000}
            value={text}
            onChange={(v) => {
              t(v.target.value);
              r(null);
            }}
          />
          <div className="between">
            <small>{text.length} / 5 000</small>
            <button
              className="primary"
              disabled={predicting || !text.trim()}
              onClick={preview}
            >
              <Activity size={16} />
              {predicting ? "Tahlil qilinmoqda…" : "Tahlil qilish"}
            </button>
          </div>
          <Status error={pe} />
          {result && (
            <div className="quick-result" aria-live="polite">
              <Badge label={result.label} />
              <b>{percent(result.confidence || 0)} ishonch</b>
              <small>{result.model_version}</small>
              {result.status === "NEEDS_REVIEW" && (
                <p className="notice">
                  {result.review_messages?.join(" ") ||
                    "Sharhni inson tekshirishi tavsiya qilinadi."}
                </p>
              )}
            </div>
          )}
        </article>
      </main>
      <div className="welcome-foot">
        <strong>Uzbek Sentiment Intelligence</strong>
        <span>Lotin va kirill · CSV va XLSX · Model metrikalari</span>
      </div>
      {mode && (
        <dialog
          ref={dialog}
          onCancel={(event) => {
            event.preventDefault();
            if (!code) open("");
          }}
          aria-label="Hisob"
          className="modal auth-dialog"
        >
          <div className="between">
            <Brand />
            <button
              disabled={!!code}
              aria-label="Yopish"
              onClick={() => (session ? enter(session) : open(""))}
            >
              <X size={17} />
            </button>
          </div>
          {code ? (
            <>
              <h2>Tiklash kodingiz</h2>
              <p>
                Bu kod parolni tiklash uchun kerak. Uni hozir xavfsiz joyga
                saqlang.
              </p>
              <code className="recovery">{code}</code>
              <button
                className="primary"
                onClick={() => (session ? enter(session) : open("login"))}
              >
                Saqladim, davom etish
              </button>
            </>
          ) : (
            <form key={mode} onSubmit={submit}>
              <h2>
                {mode === "register"
                  ? "Ish maydoni yaratish"
                  : mode === "reset"
                    ? "Parolni tiklash"
                    : "Hisobga kirish"}
              </h2>
              {mode === "register" && (
                <>
                  <label>
                    Ismingiz
                    <input
                      name="name"
                      required
                      maxLength={80}
                      autoComplete="given-name"
                    />
                  </label>
                  <label>
                    Ish maydoni nomi
                    <input
                      required
                      name="workspace"
                      defaultValue="Mening biznesim"
                      maxLength={80}
                    />
                  </label>
                </>
              )}
              <label>
                Email
                <input
                  name="email"
                  required
                  type="email"
                  autoComplete="email"
                />
              </label>
              {mode === "reset" && (
                <label>
                  Tiklash kodi
                  <input name="recovery_code" required minLength={16} />
                </label>
              )}
              <label>
                {mode === "reset" ? "Yangi parol" : "Parol"}
                <span className="pass">
                  <input
                    required
                    name="password"
                    minLength={8}
                    maxLength={128}
                    type={show ? "text" : "password"}
                    autoComplete={
                      mode === "login" ? "current-password" : "new-password"
                    }
                  />
                  <button
                    type="button"
                    aria-label="Parol ko‘rinishi"
                    onClick={() => s(!show)}
                  >
                    {show ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </span>
              </label>
              {mode === "register" && (
                <label>
                  Parolni tasdiqlang
                  <input
                    required
                    name="confirm"
                    minLength={8}
                    type={show ? "text" : "password"}
                  />
                </label>
              )}
              <Status error={err} />
              <button className="primary" disabled={busy}>
                {busy
                  ? "Kutilmoqda…"
                  : mode === "register"
                    ? "Hisob ochish"
                    : mode === "reset"
                      ? "Parolni yangilash"
                      : "Kirish"}
              </button>
              <div className="between">
                <button
                  type="button"
                  className="link"
                  onClick={() => open(mode === "login" ? "register" : "login")}
                >
                  {mode === "login" ? "Hisob yaratish" : "Hisobga kirish"}
                </button>
                {mode === "login" && (
                  <button
                    type="button"
                    className="link"
                    onClick={() => open("reset")}
                  >
                    Parolni unutdim
                  </button>
                )}
              </div>
            </form>
          )}
        </dialog>
      )}
    </div>
  );
}
