"use client";

// Order details with the files and the status change and the chat (FR-052 and FR-053 and FR-058).

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { json, type OrderDetail } from "@/lib/api";
import { adminApi } from "@/lib/admin";
import { messageOf } from "@/lib/chat";
import { StatusBadge } from "@/components/Cards";
import { Card, ErrorNote, Lkr, btn, input } from "@/components/ui";

export default function OrderDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [order, setOrder] = useState<OrderDetail | null>(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    adminApi<OrderDetail>(`/api/admin/orders/${id}`)
      .then((o) => {
        setOrder(o);
        setStatus(o.status);
      })
      .catch((e) => setError(messageOf(e)));
  }, [id]);

  async function save() {
    setError(null);
    setSaved(false);
    try {
      await adminApi(`/api/admin/orders/${id}`, json("PATCH", { status }));
      setOrder((o) => (o ? { ...o, status } : o));
      setSaved(true);
    } catch (e) {
      setError(messageOf(e));
    }
  }

  if (!order) return <ErrorNote message={error} />;
  const rows: [string, React.ReactNode][] = [
    ["Placed", order.created_at],
    ["Customer", order.customer_name],
    ["Phone", order.phone],
    ["Email", order.email],
    ["Paper", `${order.material} ${order.paper_size}`],
    ["Colour", order.colour_mode],
    ["Sides", order.sides],
    ["Binding", order.binding],
    ["Pages", order.pages],
    ["Copies", order.copies],
    ["Estimate", <Lkr key="e" value={order.estimate_lkr} />],
    ["Delivery", order.delivery_type === "pickup" ? "Pickup" : order.address],
    ["Needed by", order.required_date || "Not given"],
  ];

  return (
    <>
      <Link href="/admin" className="text-sm text-brand underline">
        Back to orders
      </Link>
      <div className="my-3 flex flex-wrap items-center gap-3">
        <h1 className="text-xl font-bold">{order.order_no}</h1>
        <StatusBadge status={order.status} />
      </div>
      <ErrorNote message={error} />
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5 text-sm">
            {rows.map(([k, v]) => (
              <div key={k} className="contents">
                <dt className="text-muted">{k}</dt>
                <dd className="break-words font-medium">{v}</dd>
              </div>
            ))}
          </dl>
        </Card>
        <div className="space-y-4">
          <Card>
            <h2 className="mb-2 font-semibold">Status</h2>
            <div className="flex gap-2">
              <select className={input} value={status} onChange={(e) => setStatus(e.target.value)}>
                {order.statuses.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
              <button type="button" className={btn.primary} onClick={save} disabled={status === order.status}>
                Save
              </button>
            </div>
            {saved && <p className="mt-2 text-sm text-accent">Saved. The leads sheet is updated. A Ready order emails the customer.</p>}
          </Card>
          <Card>
            <h2 className="mb-2 font-semibold">Files</h2>
            <ul className="space-y-2 text-sm">
              {order.files.map((f) => (
                <li key={f.id} className="flex items-center justify-between gap-2">
                  <span className="min-w-0 truncate">
                    {f.file_name} ({f.page_count} pages, print {f.page_range})
                  </span>
                  {f.deleted ? (
                    <span className="text-xs text-muted">Deleted after 30 days</span>
                  ) : (
                    <a className={btn.small} href={`/api/admin/files/${f.id}/download`}>
                      Download
                    </a>
                  )}
                </li>
              ))}
            </ul>
          </Card>
        </div>
      </div>
      {order.chat.length > 0 && (
        <Card className="mt-4">
          <h2 className="mb-2 font-semibold">Chat</h2>
          <ol className="space-y-2 text-sm">
            {order.chat.map((m, i) => (
              <li key={i} className={m.sender === "customer" ? "text-right" : ""}>
                <span className={`inline-block max-w-[85%] whitespace-pre-wrap rounded-xl px-3 py-1.5 ${m.sender === "customer" ? "bg-brand text-white" : "bg-page"}`}>
                  {m.text || "(card)"}
                </span>
              </li>
            ))}
          </ol>
        </Card>
      )}
    </>
  );
}
