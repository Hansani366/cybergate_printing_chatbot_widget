"use client";

// Check an order with the order number and the phone number (FR-047).

import { useState } from "react";
import { api, json } from "@/lib/api";
import { messageOf } from "@/lib/chat";
import { StatusBadge } from "./Cards";
import { Card, ErrorNote, Field, btn, input } from "./ui";

export default function StatusCheck() {
  const [orderNo, setOrderNo] = useState("");
  const [phone, setPhone] = useState("");
  const [result, setResult] = useState<{ order_no: string; status: string; created_at: string } | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function check(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    try {
      setResult(await api("/api/orders/status", json("POST", { order_no: orderNo, phone })));
    } catch (err) {
      setError(messageOf(err));
    }
  }

  return (
    <Card>
      <h2 className="mb-3 font-semibold">Check my order</h2>
      <form className="space-y-3" onSubmit={check}>
        <div className="grid grid-cols-2 gap-2">
          <Field label="Order number">
            <input className={input} placeholder="CP-2026-0001" value={orderNo} onChange={(e) => setOrderNo(e.target.value)} required />
          </Field>
          <Field label="Phone number">
            <input className={input} type="tel" placeholder="07XXXXXXXX" value={phone} onChange={(e) => setPhone(e.target.value)} required />
          </Field>
        </div>
        <ErrorNote message={error} />
        <button type="submit" className={`${btn.secondary} w-full`}>
          Check status
        </button>
      </form>
      {result && (
        <p className="mt-3 flex items-center justify-between rounded-xl bg-brand-soft p-3 text-sm">
          <span>
            <strong>{result.order_no}</strong> placed on {result.created_at}
          </span>
          <StatusBadge status={result.status} />
        </p>
      )}
    </Card>
  );
}
