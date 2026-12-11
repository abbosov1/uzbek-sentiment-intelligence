"use client";
import { FormEvent, useState } from "react";
import { api, Session, fail } from "./client";
import { PageTitle, Status, useLoad } from "./ui";
type Member = { id: string; name: string; email: string; role: string };
export function Settings({
  s,
  update,
  exit,
  theme,
}: {
  s: Session;
  update: (s: Session) => void;
  exit: () => void;
  theme: () => void;
}) {
  const [msg, m] = useState(""),
    [err, e] = useState(""),
    [busy, b] = useState(false),
    [rev, r] = useState(0),
    [danger, d] = useState(false);
  const members = useLoad(() => api<Member[]>("/members"), String(rev));
  async function submit(
    ev: FormEvent<HTMLFormElement>,
    path: string,
    method: string,
  ) {
    ev.preventDefault();
    const data: Record<string, FormDataEntryValue | number> =
      Object.fromEntries(new FormData(ev.currentTarget));
    if (data.retention_days) data.retention_days = Number(data.retention_days);
    b(true);
    e("");
    m("");
    try {
      const z = await api<Session>(path, method, data);
      if (path === "/auth/delete") {
        exit();
        return;
      }
      if (z.user) update(z);
      r((i) => i + 1);
      m("Saqlandi.");
    } catch (x) {
      e(fail(x));
    } finally {
      b(false);
    }
  }
  async function remove(id: string) {
    try {
      await api("/members/" + id, "DELETE");
      r((i) => i + 1);
    } catch (x) {
      e(fail(x));
    }
  }
  return (
    <>
      <PageTitle
        title="Sozlamalar"
        sub="Profil, ish maydoni va jamoa huquqlarini boshqaring."
      />
      <Status error={err} />
      {msg && (
        <div role="status" className="notice">
          {msg}
        </div>
      )}
      <div className="columns">
        <form className="panel" onSubmit={(v) => submit(v, "/me", "PATCH")}>
          <h2>Profil</h2>
          <label>
            Ism
            <input
              name="name"
              required
              maxLength={80}
              defaultValue={s.user.name}
            />
          </label>
          <label>
            Email
            <input disabled value={s.user.email || "Demo hisob"} />
          </label>
          <button disabled={busy}>Profilni saqlash</button>
        </form>
        <form
          className="panel"
          onSubmit={(v) => submit(v, "/workspace", "PATCH")}
        >
          <h2>Ish maydoni</h2>
          <fieldset disabled={s.role !== "owner"}>
            <label>
              Nomi
              <input
                name="name"
                required
                maxLength={80}
                defaultValue={s.workspace.name}
              />
            </label>
            <label>
              Ma’lumotni saqlash muddati (kun)
              <input
                type="number"
                name="retention_days"
                required
                min={1}
                max={365}
                defaultValue={s.workspace.retention_days}
              />
            </label>
            <button disabled={busy}>Workspace’ni saqlash</button>
          </fieldset>
        </form>
      </div>
      <article className="panel">
        <h2>Jamoa</h2>
        <Status {...members} />
        {members.data?.map((x) => (
          <div className="lineitem" key={x.id}>
            <div>
              <b>{x.name}</b>
              <small>{x.email}</small>
            </div>
            <span>
              {x.role}{" "}
              {s.role === "owner" && x.role !== "owner" && (
                <button className="link" onClick={() => remove(x.id)}>
                  Olib tashlash
                </button>
              )}
            </span>
          </div>
        ))}
        {s.role === "owner" && (
          <form
            className="filters"
            onSubmit={(v) => submit(v, "/members", "POST")}
          >
            <label>
              Ro‘yxatdan o‘tgan a’zo emaili
              <input type="email" name="email" required />
            </label>
            <label>
              Rol
              <select name="role">
                <option value="analyst">Analyst</option>
                <option value="viewer">Viewer</option>
              </select>
            </label>
            <button disabled={busy}>A’zoni saqlash</button>
          </form>
        )}
      </article>
      <div className="columns">
        <form
          className="panel"
          onSubmit={(v) => submit(v, "/workspaces", "POST")}
        >
          <h2>Yangi ish maydoni</h2>
          <label>
            Nomi
            <input name="name" required maxLength={80} />
          </label>
          <button disabled={busy}>Yaratish</button>
        </form>
        <article className="panel">
          <h2>Ko‘rinish va hisob</h2>
          <div className="actions">
            <button onClick={theme}>Rang rejimini almashtirish</button>
            <button className="danger" onClick={() => d(!danger)}>
              Hisobni o‘chirish
            </button>
          </div>
          {danger && (
            <form onSubmit={(v) => submit(v, "/auth/delete", "POST")}>
              <p>
                Hisobingiz va siz egasi bo‘lgan maydonlardagi ma’lumotlar
                o‘chiriladi.
              </p>
              <label>
                Parol
                <input
                  name="password"
                  type="password"
                  required={!s.user.is_demo}
                />
              </label>
              <button className="danger" disabled={busy}>
                O‘chirishni tasdiqlash
              </button>
            </form>
          )}
        </article>
      </div>
    </>
  );
}
