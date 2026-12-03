"use client";

// Staff accounts (FR-056). Admin only.

import { useCallback, useEffect, useState } from "react";
import { json, type StaffUser } from "@/lib/api";
import { adminApi } from "@/lib/admin";
import { messageOf } from "@/lib/chat";
import { useStaff } from "@/components/AdminShell";
import { Card, ErrorNote, Field, btn, input } from "@/components/ui";

export default function StaffPage() {
  const me = useStaff();
  const [rows, setRows] = useState<StaffUser[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ email: "", full_name: "", role: "staff", password: "" });

  const load = useCallback(() => {
    adminApi<StaffUser[]>("/api/admin/staff").then(setRows).catch((e) => setError(messageOf(e)));
  }, []);
  useEffect(load, [load]);

  async function run(fn: () => Promise<unknown>) {
    setError(null);
    try {
      await fn();
      load();
    } catch (e) {
      setError(messageOf(e));
    }
  }

  return (
    <>
      <h1 className="mb-4 text-xl font-bold">Staff accounts</h1>
      <ErrorNote message={error} />
      <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_340px]">
        <Card className="overflow-x-auto p-0">
          <table className="w-full min-w-[480px] text-sm">
            <thead className="bg-brand-soft text-left">
              <tr>
                {["Name", "Email", "Role", ""].map((h) => (
                  <th key={h} className="px-3 py-2 font-semibold">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((s) => (
                <tr key={s.id} className={`border-t border-line ${s.is_active ? "" : "text-muted"}`}>
                  <td className="px-3 py-2">{s.full_name}</td>
                  <td className="px-3 py-2">{s.email}</td>
                  <td className="px-3 py-2">{s.role === "admin" ? "Admin" : "Printing staff"}</td>
                  <td className="space-x-1 whitespace-nowrap px-3 py-2 text-right">
                    <button
                      type="button"
                      className={btn.small}
                      onClick={() => {
                        const password = window.prompt(`New password for ${s.email} (10 characters or more)`);
                        if (password) run(() => adminApi(`/api/admin/staff/${s.id}`, json("PATCH", { password })));
                      }}
                    >
                      Set password
                    </button>
                    {s.id !== me?.id && (
                      <button type="button" className={btn.small} onClick={() => run(() => adminApi(`/api/admin/staff/${s.id}`, json("PATCH", { is_active: !s.is_active })))}>
                        {s.is_active ? "Disable" : "Enable"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card>
          <h2 className="mb-3 font-semibold">Create an account</h2>
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              run(async () => {
                await adminApi("/api/admin/staff", json("POST", form));
                setForm({ email: "", full_name: "", role: "staff", password: "" });
              });
            }}
          >
            <Field label="Name">
              <input className={input} value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
            </Field>
            <Field label="Email">
              <input className={input} type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
            </Field>
            <Field label="Role">
              <select className={input} value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                <option value="staff">Printing staff</option>
                <option value="admin">Admin</option>
              </select>
            </Field>
            <Field label="First password (10 characters or more)">
              <input className={input} type="password" autoComplete="new-password" minLength={10} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
            </Field>
            <button type="submit" className={btn.primary}>
              Create account
            </button>
          </form>
        </Card>
      </div>
    </>
  );
}
