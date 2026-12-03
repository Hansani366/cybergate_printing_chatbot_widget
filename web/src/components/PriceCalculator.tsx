"use client";

// A price calculator on the full order page. It works without the LLM (FR-069).

import { useEffect, useState } from "react";
import { api, json, type Breakdown, type Options } from "@/lib/api";
import { messageOf } from "@/lib/chat";
import { Card, ErrorNote, Field, Lkr, btn, input } from "./ui";

export default function PriceCalculator() {
  const [options, setOptions] = useState<Options | null>(null);
  const [form, setForm] = useState({ material_id: "", colour_mode: "bw", pages: "10", copies: "1", sides: "single", binding: "none" });
  const [result, setResult] = useState<Breakdown | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Options>("/api/options")
      .then((o) => {
        setOptions(o);
        setForm((f) => ({ ...f, material_id: String(o.materials[0]?.id ?? "") }));
      })
      .catch((e) => setError(messageOf(e)));
  }, []);

  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm((f) => ({ ...f, [key]: e.target.value }));
    setResult(null);
  };

  async function calculate(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      setResult(
        await api<Breakdown>(
          "/api/price",
          json("POST", { ...form, material_id: Number(form.material_id), pages: Number(form.pages), copies: Number(form.copies) }),
        ),
      );
    } catch (err) {
      setError(messageOf(err));
    }
  }

  return (
    <Card>
      <h2 className="mb-3 font-semibold">Price calculator</h2>
      <form className="space-y-3" onSubmit={calculate}>
        <Field label="Paper">
          <select className={input} value={form.material_id} onChange={set("material_id")}>
            {options?.materials.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
        </Field>
        <div className="grid grid-cols-2 gap-2">
          <Field label="Colour">
            <select className={input} value={form.colour_mode} onChange={set("colour_mode")}>
              {options?.colour_modes.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Sides">
            <select className={input} value={form.sides} onChange={set("sides")}>
              {options?.sides.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Pages">
            <input className={input} type="number" min={1} max={5000} value={form.pages} onChange={set("pages")} />
          </Field>
          <Field label="Copies">
            <input className={input} type="number" min={1} max={options?.max_copies ?? 1000} value={form.copies} onChange={set("copies")} />
          </Field>
        </div>
        <Field label="Binding">
          <select className={input} value={form.binding} onChange={set("binding")}>
            {options?.bindings.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </Field>
        <ErrorNote message={error} />
        <button type="submit" className={`${btn.primary} w-full`} disabled={!options}>
          Calculate
        </button>
      </form>
      {result && (
        <div className="mt-3 rounded-xl bg-brand-soft p-3 text-sm">
          <p>
            {result.pages} pages x {result.copies} copies x <Lkr value={result.price_per_page_lkr} />
          </p>
          {result.extras.map((x) => (
            <p key={x.code}>
              {x.name}: <Lkr value={x.amount_lkr} />
            </p>
          ))}
          <p className="mt-1 flex justify-between text-base font-bold">
            <span>Estimate</span>
            <Lkr value={result.total_lkr} />
          </p>
          <p className="mt-1 text-xs text-muted">{result.note}</p>
        </div>
      )}
    </Card>
  );
}
