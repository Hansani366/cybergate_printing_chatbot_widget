"use client";

import { useEffect, useState } from "react";
import { api, json } from "@/lib/api";
import { messageOf } from "@/lib/chat";
import { errorText } from "@/lib/text";
import { Card, ErrorNote, Field, Logo, btn, input } from "@/components/ui";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const reason = new URLSearchParams(window.location.search).get("reason");
    // Read the reason from the URL once.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (reason && reason !== "not_logged_in") setError(errorText(reason));
  }, []);

  async function login(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/api/auth/login", json("POST", { email, password }));
      // A full page load clears the data held in memory.
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign("/admin");
    } catch (err) {
      setError(messageOf(err));
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-full items-center justify-center p-4">
      <Card className="w-full max-w-sm">
        <div className="mb-4 flex items-center gap-3">
          <Logo />
          <h1 className="text-lg font-bold">Printing admin</h1>
        </div>
        <form className="space-y-3" onSubmit={login}>
          <Field label="Email">
            <input className={input} type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </Field>
          <Field label="Password">
            <input className={input} type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </Field>
          <ErrorNote message={error} />
          <button type="submit" className={`${btn.primary} w-full`} disabled={busy}>
            Log in
          </button>
        </form>
      </Card>
    </main>
  );
}
