"use client";

// Orders and LLM cost per day (FR-059 and ISD-015). Admin only.

import { useEffect, useState } from "react";
import { adminApi } from "@/lib/admin";
import { messageOf } from "@/lib/chat";
import { Card, ErrorNote } from "@/components/ui";

interface Usage {
  days: { date: string; orders: number; tokens_in: number; tokens_out: number; cost_usd: number }[];
  daily_limit_usd: number;
}

export default function UsagePage() {
  const [data, setData] = useState<Usage | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    adminApi<Usage>("/api/admin/usage?days=30").then(setData).catch((e) => setError(messageOf(e)));
  }, []);

  const total = data?.days.reduce((s, d) => s + d.cost_usd, 0) ?? 0;
  return (
    <>
      <h1 className="mb-1 text-xl font-bold">Usage</h1>
      <p className="mb-4 text-sm text-muted">
        Last 30 days: USD {total.toFixed(2)} for the LLM. The chat stops for the day at USD {data?.daily_limit_usd ?? "-"} and the order form takes over.
      </p>
      <ErrorNote message={error} />
      <Card className="overflow-x-auto p-0">
        <table className="w-full min-w-[480px] text-sm">
          <thead className="bg-brand-soft text-left">
            <tr>
              {["Date", "Orders", "Tokens in", "Tokens out", "Cost (USD)"].map((h) => (
                <th key={h} className="px-3 py-2 font-semibold">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data?.days.map((d) => (
              <tr key={d.date} className="border-t border-line">
                <td className="px-3 py-1.5">{d.date}</td>
                <td className="px-3 py-1.5">{d.orders}</td>
                <td className="px-3 py-1.5 tabular-nums">{d.tokens_in.toLocaleString()}</td>
                <td className="px-3 py-1.5 tabular-nums">{d.tokens_out.toLocaleString()}</td>
                <td className="px-3 py-1.5 tabular-nums">{d.cost_usd.toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </>
  );
}
