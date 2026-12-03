// The cards under agent replies: choices, file, price check, order summary, order and status.

import type { Breakdown, Card, Choice, OrderCardData, SummaryDetails } from "@/lib/api";
import { Lkr, btn } from "./ui";

export interface CardActions {
  active: boolean; // only the newest message has working buttons
  busy: boolean;
  send: (text: string) => void;
  confirm: (summaryId: string) => void;
}

const COLOUR: Record<string, string> = { colour: "Colour", bw: "Black and white" };
const SIDES: Record<string, string> = { single: "Single-sided", double: "Double-sided" };
const BINDING: Record<string, string> = { none: "No binding", stapling: "Stapling", spiral: "Spiral binding" };

function Rows({ rows }: { rows: [string, React.ReactNode][] }) {
  return (
    <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 text-sm">
      {rows.map(([k, v]) => (
        <div key={k} className="contents">
          <dt className="text-muted">{k}</dt>
          <dd className="min-w-0 break-words text-right font-medium">{v}</dd>
        </div>
      ))}
    </dl>
  );
}

function Choices({ options, actions }: { options: Choice[]; actions: CardActions }) {
  if (!actions.active) return null;
  return (
    <div className="mt-2 flex flex-wrap gap-2">
      {options.map((o) => (
        <button key={o.label} type="button" className={btn.chip} disabled={actions.busy} onClick={() => actions.send(o.send)}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

function BreakdownRows({ b }: { b: Breakdown }) {
  const rows: [string, React.ReactNode][] = [
    ["Paper", b.material],
    ["Colour", b.colour_name],
    ["Price per page", <Lkr key="p" value={b.price_per_page_lkr} />],
    ["Pages", b.pages],
    ["Copies", b.copies],
    ["Pages total", <Lkr key="t" value={b.page_total_lkr} />],
    ...b.extras.map((e): [string, React.ReactNode] => [e.name, <Lkr key={e.code} value={e.amount_lkr} />]),
  ];
  return <Rows rows={rows} />;
}

function Total({ b }: { b: Breakdown }) {
  return (
    <>
      <div className="mt-2 flex items-center justify-between border-t border-line pt-2 text-base font-bold">
        <span>Estimate</span>
        <Lkr value={b.total_lkr} />
      </div>
      <p className="mt-1 text-xs text-muted">{b.note}</p>
    </>
  );
}

function PriceCard({ b, compare, actions }: { b: Breakdown; compare: Breakdown | null; actions: CardActions }) {
  return (
    <div className="mt-2 rounded-xl border border-line bg-white p-3">
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-brand">Price check</p>
      <BreakdownRows b={b} />
      <Total b={b} />
      {compare && (
        <p className="mt-2 rounded-lg bg-brand-soft px-2 py-1.5 text-sm">
          {compare.colour_name}: <strong><Lkr value={compare.total_lkr} /></strong>
        </p>
      )}
      {actions.active && (
        <button type="button" className={`${btn.accent} mt-3 w-full`} disabled={actions.busy} onClick={() => actions.send("Place this order.")}>
          Place this order
        </button>
      )}
    </div>
  );
}

function SummaryCard({ id, d, b, actions }: { id: string; d: SummaryDetails; b: Breakdown; actions: CardActions }) {
  const files = d.files.map((f) => `${f.file_name} (${f.page_count} pages)`).join("; ");
  const rows: [string, React.ReactNode][] = [
    ["File", files],
    ["Pages", d.page_range === "all" ? `All (${b.pages})` : `${d.page_range} (${b.pages})`],
    ["Paper", `${b.material} ${d.paper_size}`],
    ["Colour", COLOUR[d.colour_mode]],
    ["Sides", SIDES[d.sides]],
    ["Copies", d.copies],
    ["Binding", BINDING[d.binding]],
    ["Name", d.customer_name],
    ["Phone", d.phone],
    ["Email", d.email],
    ["Delivery", d.delivery_type === "pickup" ? "Pickup" : d.address],
  ];
  if (d.required_date) rows.push(["Needed by", d.required_date.split("-").reverse().join("-")]);
  return (
    <div className="mt-2 rounded-xl border-2 border-brand/40 bg-white p-3">
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-brand">Order summary</p>
      <Rows rows={rows} />
      <Total b={b} />
      <p className="mt-1 text-xs text-muted">Pay at pickup or by bank transfer.</p>
      {actions.active && (
        <div className="mt-3 grid grid-cols-2 gap-2">
          <button type="button" className={btn.secondary} disabled={actions.busy} onClick={() => actions.send("I want to change something.")}>
            Change
          </button>
          <button type="button" className={btn.accent} disabled={actions.busy} onClick={() => actions.confirm(id)}>
            Confirm order
          </button>
        </div>
      )}
    </div>
  );
}

export function OrderCard({ o }: { o: OrderCardData }) {
  return (
    <div className="mt-2 rounded-xl border border-accent/40 bg-accent-soft p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-accent">Order placed</p>
      <p className="mt-1 text-xl font-bold tracking-wide">{o.order_no}</p>
      <ol className="mt-2 list-decimal space-y-0.5 pl-5 text-sm">
        <li>We will email the order details to {o.email}.</li>
        <li>The printing team checks the file and confirms the final price.</li>
        <li>{o.delivery_type === "pickup" ? "We tell you when it is ready for pickup." : "We tell you when it is on the way."}</li>
      </ol>
      <p className="mt-2 text-xs text-muted">Keep the order number. You need it and your phone number to check the status.</p>
    </div>
  );
}

const STATUS_STYLE: Record<string, string> = {
  Received: "bg-blue-100 text-blue-800",
  Printing: "bg-amber-100 text-amber-800",
  Ready: "bg-green-100 text-green-800",
  Completed: "bg-gray-200 text-gray-700",
  Cancelled: "bg-red-100 text-red-700",
};

export function StatusBadge({ status }: { status: string }) {
  return <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${STATUS_STYLE[status] ?? "bg-gray-100"}`}>{status}</span>;
}

export function CardView({ card, actions }: { card: Card; actions: CardActions }) {
  switch (card.type) {
    case "choices":
      return <Choices options={card.options} actions={actions} />;
    case "file":
      return (
        <div className="mt-1 flex items-center gap-2 rounded-lg border border-white/40 bg-white/15 px-2.5 py-1.5 text-xs">
          <span aria-hidden>📄</span>
          <span className="min-w-0 truncate font-medium">{card.file_name}</span>
          <span className="shrink-0 opacity-80">{card.page_count} {card.page_count === 1 ? "page" : "pages"}</span>
        </div>
      );
    case "price":
      return <PriceCard b={card.breakdown} compare={card.compare} actions={actions} />;
    case "summary":
      return <SummaryCard id={card.summary.id} d={card.summary.details} b={card.summary.breakdown} actions={actions} />;
    case "order":
      return <OrderCard o={card.order} />;
    case "status":
      return (
        <div className="mt-2 flex items-center justify-between rounded-xl border border-line bg-white p-3 text-sm">
          <span className="font-semibold">{card.order_no}</span>
          <StatusBadge status={card.status} />
        </div>
      );
  }
}
