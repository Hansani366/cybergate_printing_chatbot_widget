"use client";

// Orders with the newest first (FR-051). Filters by status and date (FR-057).

import Link from "next/link";
import { useEffect, useState } from "react";
import type { OrderRow } from "@/lib/api";
import { adminApi } from "@/lib/admin";
import { messageOf } from "@/lib/chat";
import { StatusBadge } from "@/components/Cards";
import { Card, ErrorNote, Lkr, input } from "@/components/ui";

const STATUSES = ["", "Received", "Printing", "Ready", "Completed", "Cancelled"];

export default function OrdersPage() {
  const [rows, setRows] = useState<OrderRow[] | null>(null);
  const [status, setStatus] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const q = new URLSearchParams();
    if (status) q.set("status", status);
    if (from) q.set("date_from", from);
    if (to) q.set("date_to", to);
    adminApi<OrderRow[]>(`/api/admin/orders?${q}`)
      .then((r) => {
        setRows(r);
        setError(null);
      })
      .catch((e) => setError(messageOf(e)));
  }, [status, from, to]);

  return (
    <>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <h1 className="text-xl font-bold">Orders</h1>
        <div className="flex flex-wrap gap-2 text-sm">
          <select className={`${input} w-auto`} value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Status">
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s || "All statuses"}
              </option>
            ))}
          </select>
          <input className={`${input} w-auto`} type="date" value={from} onChange={(e) => setFrom(e.target.value)} aria-label="From date" />
          <input className={`${input} w-auto`} type="date" value={to} onChange={(e) => setTo(e.target.value)} aria-label="To date" />
        </div>
      </div>
      <ErrorNote message={error} />
      <Card className="overflow-x-auto p-0">
        <table className="w-full min-w-[640px] text-sm">
          <thead className="bg-brand-soft text-left">
            <tr>
              {["Order", "Date", "Customer", "Job", "Estimate", "Status"].map((h) => (
                <th key={h} className="px-3 py-2 font-semibold">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows?.map((o) => (
              <tr key={o.id} className="border-t border-line hover:bg-page">
                <td className="px-3 py-2 font-semibold">
                  <Link href={`/admin/orders/${o.id}`} className="text-brand underline">
                    {o.order_no}
                  </Link>
                  {o.source === "form" && <span className="ml-1 text-xs text-muted">(form)</span>}
                </td>
                <td className="px-3 py-2 whitespace-nowrap">{o.created_at}</td>
                <td className="px-3 py-2">{o.customer_name}</td>
                <td className="px-3 py-2">
                  {o.pages} pages x {o.copies} on {o.material} {o.paper_size} ({o.colour_mode})
                </td>
                <td className="px-3 py-2 whitespace-nowrap">
                  <Lkr value={o.estimate_lkr} />
                </td>
                <td className="px-3 py-2">
                  <StatusBadge status={o.status} />
                </td>
              </tr>
            ))}
            {rows?.length === 0 && (
              <tr>
                <td colSpan={6} className="px-3 py-6 text-center text-muted">
                  No orders match.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </Card>
    </>
  );
}
