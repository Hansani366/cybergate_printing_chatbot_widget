// Small shared pieces of the UI.

export const btn = {
  primary:
    "inline-flex items-center justify-center gap-2 rounded-xl bg-brand px-4 py-2.5 text-sm font-semibold text-white hover:bg-brand-dark disabled:opacity-50",
  accent:
    "inline-flex items-center justify-center gap-2 rounded-xl bg-accent px-4 py-2.5 text-sm font-semibold text-white hover:opacity-90 disabled:opacity-50",
  secondary:
    "inline-flex items-center justify-center gap-2 rounded-xl border border-line bg-white px-4 py-2.5 text-sm font-medium text-ink hover:bg-brand-soft disabled:opacity-50",
  small:
    "inline-flex items-center justify-center gap-1 rounded-lg border border-line bg-white px-2.5 py-1.5 text-xs font-medium text-ink hover:bg-brand-soft disabled:opacity-50",
  chip: "rounded-full border border-brand/30 bg-white px-3 py-1.5 text-sm font-medium text-brand hover:bg-brand-soft disabled:opacity-50",
};

export const input =
  "w-full rounded-xl border border-line bg-white px-3 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/20";

export function Field({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block font-medium text-ink">{label}</span>
      {children}
      {error && <span className="mt-1 block text-xs text-danger">{error}</span>}
    </label>
  );
}

export function ErrorNote({ message }: { message: string | null }) {
  if (!message) return null;
  return (
    <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-danger">
      {message}
    </p>
  );
}

export function Card({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return <section className={`rounded-2xl border border-line bg-white p-4 shadow-sm ${className}`}>{children}</section>;
}

export function Lkr({ value }: { value: string }) {
  return <span className="tabular-nums">LKR {Number(value).toLocaleString("en-LK", { minimumFractionDigits: 2 })}</span>;
}

export function Logo({ light = false }: { light?: boolean }) {
  // A placeholder until the Cybergate team sends the real logo file.
  return (
    <span
      className={`inline-flex h-8 w-14 items-center justify-center rounded-md text-[10px] font-semibold uppercase tracking-wide ${
        light ? "bg-white/20 text-white" : "bg-gray-200 text-gray-500"
      }`}
    >
      Logo
    </span>
  );
}
