"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { createContext, useContext, useEffect, useState } from "react";
import { api, type StaffUser } from "@/lib/api";
import { adminApi } from "@/lib/admin";
import { Logo } from "./ui";

const UserContext = createContext<StaffUser | null>(null);
export const useStaff = () => useContext(UserContext);

const LINKS = [
  { href: "/admin", label: "Orders", admin: false },
  { href: "/admin/materials", label: "Materials and prices", admin: true },
  { href: "/admin/staff", label: "Staff", admin: true },
  { href: "/admin/usage", label: "Usage", admin: true },
];

export default function AdminShell({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<StaffUser | null>(null);
  const path = usePathname();

  useEffect(() => {
    adminApi<StaffUser>("/api/auth/me").then(setUser).catch(() => undefined);
  }, []);

  async function logout() {
    await api("/api/auth/logout", { method: "POST" }).catch(() => undefined);
    // A full page load clears the data held in memory.
    // eslint-disable-next-line @next/next/no-location-assign-relative-destination
    window.location.assign("/admin/login");
  }

  if (!user) return <p className="p-6 text-sm text-muted">Loading...</p>;
  return (
    <UserContext.Provider value={user}>
      <div className="min-h-full">
        <header className="bg-brand text-white">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 gap-y-2 px-4 py-2.5">
            <Logo light />
            <span className="font-semibold">Printing admin</span>
            <nav className="flex flex-1 flex-wrap gap-1 text-sm">
              {LINKS.filter((l) => !l.admin || user.role === "admin").map((l) => {
                const active = l.href === "/admin" ? path === "/admin" || path.startsWith("/admin/orders") : path.startsWith(l.href);
                return (
                  <Link key={l.href} href={l.href} className={`rounded-lg px-2.5 py-1 ${active ? "bg-white/20" : "hover:bg-white/10"}`}>
                    {l.label}
                  </Link>
                );
              })}
            </nav>
            <span className="text-xs opacity-80">{user.email}</span>
            <button type="button" onClick={logout} className="rounded-lg px-2 py-1 text-sm hover:bg-white/10">
              Log out
            </button>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-5">{children}</main>
      </div>
    </UserContext.Provider>
  );
}
