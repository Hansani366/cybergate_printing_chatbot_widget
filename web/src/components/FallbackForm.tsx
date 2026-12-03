"use client";

// The order form for when the chat is not available (FR-060).
// It sends the same fields to /api/chat/form-order. The backend uses the same checks
// and the same n8n workflow as the chat (FR-061). It shows the estimate before the order.

import { useEffect, useRef, useState } from "react";
import { ApiError, api, json, type Breakdown, type Card, type ChatState, type Options } from "@/lib/api";
import { chatHeaders, messageOf, uploadFile } from "@/lib/chat";
import { Field, ErrorNote, Lkr, btn, input } from "./ui";

interface Props {
  files: ChatState["files"];
  onFile: (file: { file_id: number; file_name: string; page_count: number }) => void;
  onPlaced: (text: string, card: Card) => void;
  onClose?: () => void;
  reason?: string;
}

const EMPTY = {
  page_range: "all",
  material_id: "",
  paper_size: "A4",
  colour_mode: "bw",
  sides: "single",
  binding: "none",
  copies: "1",
  customer_name: "",
  phone: "",
  email: "",
  delivery_type: "pickup",
  address: "",
  required_date: "",
};

export default function FallbackForm({ files, onFile, onPlaced, onClose, reason }: Props) {
  const [options, setOptions] = useState<Options | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [fileIds, setFileIds] = useState<number[]>(files.filter((f) => f.in_order).map((f) => f.file_id));
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [preview, setPreview] = useState<Breakdown | null>(null);
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState<number | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  useEffect(() => {
    api<Options>("/api/options")
      .then((o) => {
        setOptions(o);
        setForm((f) => (f.material_id ? f : { ...f, material_id: String(o.materials[0]?.id ?? "") }));
      })
      .catch((e) => setError(messageOf(e)));
  }, []);

  const material = options?.materials.find((m) => String(m.id) === form.material_id);
  const set = (key: keyof typeof EMPTY) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm((f) => ({ ...f, [key]: e.target.value }));
    setPreview(null);
  };

  async function upload(file: File) {
    setError(null);
    setProgress(0);
    try {
      const res = await uploadFile(file, setProgress);
      onFile(res);
      setFileIds((ids) => [...ids, res.file_id]);
      setPreview(null);
    } catch (e) {
      setError(messageOf(e));
    } finally {
      setProgress(null);
    }
  }

  async function submit(confirm: boolean) {
    setBusy(true);
    setError(null);
    setErrors({});
    const body = {
      ...form,
      material_id: Number(form.material_id),
      copies: Number(form.copies),
      file_ids: fileIds,
      confirm,
    };
    try {
      const res = await api<{ breakdown?: Breakdown; text?: string; card?: Card }>("/api/chat/form-order", {
        ...json("POST", body),
        headers: chatHeaders(),
      });
      if (res.breakdown) setPreview(res.breakdown);
      if (res.text && res.card) onPlaced(res.text, res.card);
    } catch (e) {
      if (e instanceof ApiError) setErrors(e.fields);
      setError(messageOf(e));
    } finally {
      setBusy(false);
    }
  }

  const chosen = files.filter((f) => fileIds.includes(f.file_id));
  return (
    <form
      className="space-y-3"
      onSubmit={(e) => {
        e.preventDefault();
        submit(preview !== null);
      }}
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <h2 className="font-semibold">Order form</h2>
          {reason && <p className="text-sm text-muted">{reason}</p>}
        </div>
        {onClose && (
          <button type="button" className={btn.small} onClick={onClose}>
            Back to chat
          </button>
        )}
      </div>
      <ErrorNote message={error} />

      <Field label="Document" error={errors.file_ids}>
        <div className="space-y-1">
          {chosen.map((f) => (
            <p key={f.file_id} className="truncate rounded-lg bg-brand-soft px-2 py-1 text-xs">
              {f.file_name} ({f.page_count} pages)
            </p>
          ))}
          <button type="button" className={btn.small} onClick={() => fileInput.current?.click()} disabled={progress !== null}>
            {progress !== null ? `Uploading ${progress}%` : "Upload a file"}
          </button>
          <input
            ref={fileInput}
            type="file"
            hidden
            accept=".pdf,.docx,.jpg,.jpeg,.png"
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (f) upload(f);
            }}
          />
        </div>
      </Field>
      {chosen.length === 1 && (
        <Field label="Pages (all or a range such as 1-10)" error={errors.page_range}>
          <input className={input} value={form.page_range} onChange={set("page_range")} />
        </Field>
      )}
      <div className="grid grid-cols-2 gap-2">
        <Field label="Paper" error={errors.material_id}>
          <select className={input} value={form.material_id} onChange={set("material_id")}>
            {options?.materials.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Size" error={errors.paper_size}>
          <select className={input} value={form.paper_size} onChange={set("paper_size")}>
            {(material?.sizes ?? ["A4"]).map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </Field>
        <Field label="Colour" error={errors.colour_mode}>
          <select className={input} value={form.colour_mode} onChange={set("colour_mode")}>
            {options?.colour_modes.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Sides" error={errors.sides}>
          <select className={input} value={form.sides} onChange={set("sides")}>
            {options?.sides.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Copies" error={errors.copies}>
          <input className={input} type="number" min={1} max={options?.max_copies ?? 1000} value={form.copies} onChange={set("copies")} />
        </Field>
        <Field label="Binding" error={errors.binding}>
          <select className={input} value={form.binding} onChange={set("binding")}>
            {options?.bindings.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </Field>
      </div>
      <p className="text-xs text-muted">We need your name and phone and email to confirm the order and contact you.</p>
      <Field label="Name" error={errors.customer_name}>
        <input className={input} autoComplete="name" value={form.customer_name} onChange={set("customer_name")} />
      </Field>
      <div className="grid grid-cols-2 gap-2">
        <Field label="Phone" error={errors.phone}>
          <input className={input} type="tel" autoComplete="tel" placeholder="07XXXXXXXX" value={form.phone} onChange={set("phone")} />
        </Field>
        <Field label="Email" error={errors.email}>
          <input className={input} type="email" autoComplete="email" value={form.email} onChange={set("email")} />
        </Field>
      </div>
      <Field label="Pickup or delivery" error={errors.delivery_type}>
        <select className={input} value={form.delivery_type} onChange={set("delivery_type")}>
          <option value="pickup">Pickup</option>
          <option value="delivery">Delivery</option>
        </select>
      </Field>
      {form.delivery_type === "delivery" && (
        <Field label="Delivery address" error={errors.address}>
          <input className={input} autoComplete="street-address" value={form.address} onChange={set("address")} />
        </Field>
      )}

      {preview && (
        <div className="rounded-xl border border-brand/30 bg-brand-soft p-3 text-sm">
          <div className="flex justify-between font-bold">
            <span>Estimate</span>
            <Lkr value={preview.total_lkr} />
          </div>
          <p className="mt-1 text-xs text-muted">Final price is confirmed by the printing team. Pay at pickup or by bank transfer.</p>
        </div>
      )}
      <button type="submit" className={`${preview ? btn.accent : btn.primary} w-full`} disabled={busy || !options}>
        {preview ? "Place order" : "Show estimate"}
      </button>
    </form>
  );
}
