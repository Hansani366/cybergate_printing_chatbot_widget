"use client";

// Materials and prices (FR-054 and FR-055) and the extras (FR-037). Admin only.
// A change here is used by the next chat message. No code change is needed (NFR-020).

import { useCallback, useEffect, useState } from "react";
import { json, type ExtraRow, type MaterialRow } from "@/lib/api";
import { adminApi } from "@/lib/admin";
import { messageOf } from "@/lib/chat";
import { Card, ErrorNote, Field, btn, input } from "@/components/ui";

interface Data {
  materials: MaterialRow[];
  extras: ExtraRow[];
  sizes: string[];
}

function PriceInput({ value, onSave }: { value: string | null; onSave: (v: string) => Promise<void> }) {
  const [text, setText] = useState(value ?? "");
  const changed = text !== (value ?? "");
  return (
    <div className="flex gap-1">
      <input className={`${input} w-24`} inputMode="decimal" value={text} onChange={(e) => setText(e.target.value)} />
      {changed && (
        <button type="button" className={btn.small} onClick={() => onSave(text)}>
          Save
        </button>
      )}
    </div>
  );
}

export default function MaterialsPage() {
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [draft, setDraft] = useState({ name: "", gsm: "80", sizes: ["A4"], price_colour_lkr: "", price_bw_lkr: "" });

  const load = useCallback(() => {
    adminApi<Data>("/api/admin/materials").then(setData).catch((e) => setError(messageOf(e)));
  }, []);
  useEffect(load, [load]);

  async function run(fn: () => Promise<unknown>, done: string) {
    setError(null);
    setNote(null);
    try {
      await fn();
      setNote(done);
      load();
    } catch (e) {
      setError(messageOf(e));
    }
  }

  const setPrice = (material_id: number, colour_mode: string) => (v: string) =>
    run(() => adminApi("/api/admin/prices", json("PUT", { material_id, colour_mode, price_per_page_lkr: v })), "Price saved.");

  return (
    <>
      <h1 className="mb-1 text-xl font-bold">Materials and prices</h1>
      <p className="mb-4 text-sm text-muted">Prices are in LKR per printed page. New chats use a new price at once.</p>
      <ErrorNote message={error} />
      {note && <p className="mb-3 text-sm text-accent">{note}</p>}
      <Card className="overflow-x-auto p-0">
        <table className="w-full min-w-[720px] text-sm">
          <thead className="bg-brand-soft text-left">
            <tr>
              {["Material", "GSM", "Sizes", "Colour price", "Black and white price", "In the chat"].map((h) => (
                <th key={h} className="px-3 py-2 font-semibold">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data?.materials.map((m) => (
              <tr key={`${m.id}-${m.price_colour_lkr}-${m.price_bw_lkr}`} className="border-t border-line">
                <td className="px-3 py-2 font-medium">{m.name}</td>
                <td className="px-3 py-2">{m.gsm}</td>
                <td className="px-3 py-2">
                  <div className="flex gap-2">
                    {data.sizes.map((s) => (
                      <label key={s} className="flex items-center gap-1">
                        <input
                          type="checkbox"
                          checked={m.sizes.includes(s)}
                          onChange={(e) => {
                            const sizes = e.target.checked ? [...m.sizes, s] : m.sizes.filter((x) => x !== s);
                            if (sizes.length) run(() => adminApi(`/api/admin/materials/${m.id}`, json("PATCH", { sizes })), "Sizes saved.");
                          }}
                        />
                        {s}
                      </label>
                    ))}
                  </div>
                </td>
                <td className="px-3 py-2">
                  <PriceInput value={m.price_colour_lkr} onSave={setPrice(m.id, "colour")} />
                </td>
                <td className="px-3 py-2">
                  <PriceInput value={m.price_bw_lkr} onSave={setPrice(m.id, "bw")} />
                </td>
                <td className="px-3 py-2">
                  <button
                    type="button"
                    className={m.is_active ? btn.small : `${btn.small} text-muted`}
                    onClick={() => run(() => adminApi(`/api/admin/materials/${m.id}`, json("PATCH", { is_active: !m.is_active })), "Saved.")}
                  >
                    {m.is_active ? "On (turn off)" : "Off (turn on)"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="mb-3 font-semibold">Extras</h2>
          <ul className="space-y-2 text-sm">
            {data?.extras.map((x) => (
              <li key={`${x.code}-${x.price_lkr}`} className="flex items-center justify-between gap-2">
                <span>
                  {x.name} <span className="text-muted">({x.unit === "per_page" ? "per printed page" : "per copy"})</span>
                </span>
                <PriceInput
                  value={x.price_lkr}
                  onSave={(v) => run(() => adminApi("/api/admin/extras", json("PUT", { code: x.code, price_lkr: v })), "Price saved.")}
                />
              </li>
            ))}
          </ul>
        </Card>
        <Card>
          <h2 className="mb-3 font-semibold">Add a material</h2>
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              run(async () => {
                await adminApi("/api/admin/materials", json("POST", { ...draft, gsm: Number(draft.gsm) }));
                setDraft({ name: "", gsm: "80", sizes: ["A4"], price_colour_lkr: "", price_bw_lkr: "" });
              }, "Material added.");
            }}
          >
            <div className="grid grid-cols-[1fr_6rem] gap-2">
              <Field label="Name">
                <input className={input} value={draft.name} onChange={(e) => setDraft({ ...draft, name: e.target.value })} required />
              </Field>
              <Field label="GSM">
                <input className={input} type="number" min={1} value={draft.gsm} onChange={(e) => setDraft({ ...draft, gsm: e.target.value })} />
              </Field>
            </div>
            <div className="flex gap-3 text-sm">
              {data?.sizes.map((s) => (
                <label key={s} className="flex items-center gap-1">
                  <input
                    type="checkbox"
                    checked={draft.sizes.includes(s)}
                    onChange={(e) => setDraft({ ...draft, sizes: e.target.checked ? [...draft.sizes, s] : draft.sizes.filter((x) => x !== s) })}
                  />
                  {s}
                </label>
              ))}
            </div>
            <div className="grid grid-cols-2 gap-2">
              <Field label="Colour price">
                <input className={input} inputMode="decimal" value={draft.price_colour_lkr} onChange={(e) => setDraft({ ...draft, price_colour_lkr: e.target.value })} required />
              </Field>
              <Field label="Black and white price">
                <input className={input} inputMode="decimal" value={draft.price_bw_lkr} onChange={(e) => setDraft({ ...draft, price_bw_lkr: e.target.value })} required />
              </Field>
            </div>
            <button type="submit" className={btn.primary}>
              Add material
            </button>
          </form>
        </Card>
      </div>
    </>
  );
}
