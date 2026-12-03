// Fetch wrapper and the shapes of the API.
// Customers send the chat token in X-Chat-Token. Staff use an httpOnly cookie.

import { errorText } from "./text";

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    public fields: Record<string, string> = {},
  ) {
    super(errorText(code, status));
  }
}

async function errorOf(res: Response): Promise<ApiError> {
  try {
    const body = await res.json();
    if (typeof body.detail === "string") return new ApiError(res.status, body.detail);
    if (body.detail && typeof body.detail === "object" && "code" in body.detail) {
      return new ApiError(res.status, body.detail.code, body.detail.errors ?? {});
    }
    if (Array.isArray(body.detail)) return new ApiError(res.status, "invalid_input");
  } catch {
    // not JSON
  }
  return new ApiError(res.status, `http_${res.status}`);
}

export async function request(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  let res: Response;
  try {
    res = await fetch(path, { ...init, headers, credentials: "same-origin" });
  } catch {
    throw new ApiError(0, "network_error");
  }
  if (!res.ok) throw await errorOf(res);
  return res;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await request(path, init);
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const json = (method: string, body?: unknown): RequestInit => ({
  method,
  body: body === undefined ? undefined : JSON.stringify(body),
});

// ---------- Shapes ----------
export interface Choice {
  label: string;
  send: string;
}

export interface ExtraLine {
  code: string;
  name: string;
  detail: string;
  amount_lkr: string;
}

export interface Breakdown {
  material_id: number;
  material: string;
  colour_mode: string;
  colour_name: string;
  sides: string;
  binding: string;
  price_per_page_lkr: string;
  pages: number;
  copies: number;
  page_total_lkr: string;
  extras: ExtraLine[];
  total_lkr: string;
  note: string;
}

export interface SummaryDetails {
  files: { file_id: number; file_name: string; page_count: number }[];
  page_range: string;
  paper_size: string;
  colour_mode: string;
  sides: string;
  binding: string;
  copies: number;
  customer_name: string;
  phone: string;
  email: string;
  delivery_type: "pickup" | "delivery";
  address: string;
  required_date: string | null;
}

export interface OrderCardData {
  order_no: string;
  status: string;
  customer_name: string;
  phone: string;
  email: string;
  material: string;
  paper_size: string;
  colour_mode: string;
  sides: string;
  binding: string;
  pages: number;
  copies: number;
  estimate_lkr: string;
  delivery_type: string;
  address: string;
  required_date: string;
  created_at: string;
  payment: string;
}

export type Card =
  | { type: "choices"; options: Choice[] }
  | { type: "file"; file_id: number; file_name: string; page_count: number }
  | { type: "price"; breakdown: Breakdown; compare: Breakdown | null }
  | { type: "summary"; summary: { id: string; details: SummaryDetails; breakdown: Breakdown } }
  | { type: "order"; order: OrderCardData }
  | { type: "status"; order_no: string; status: string; created_at: string };

export interface ChatMessage {
  id: number;
  sender: "customer" | "agent";
  text: string;
  cards: Card[];
  created_at?: string;
}

export interface ChatState {
  files: { file_id: number; file_name: string; page_count: number; in_order: boolean }[];
  order_no: string | null;
}

export interface ChatView {
  session_id: string;
  messages: ChatMessage[];
  state: ChatState;
  privacy_note: string;
}

export interface Material {
  id: number;
  name: string;
  gsm: number;
  sizes: string[];
}

export interface Options {
  materials: Material[];
  colour_modes: { value: string; label: string }[];
  sides: { value: string; label: string }[];
  bindings: { value: string; label: string }[];
  max_copies: number;
  upload_max_mb: number;
}

export interface StaffUser {
  id: number;
  email: string;
  full_name: string;
  role: "staff" | "admin";
  is_active: boolean;
}

export interface OrderRow extends OrderCardData {
  id: number;
  source: "chat" | "form";
}

export interface OrderDetail extends OrderRow {
  statuses: string[];
  breakdown: Breakdown;
  files: { id: number; file_name: string; file_type: string; page_count: number; page_range: string; deleted: boolean }[];
  chat: { sender: string; text: string; created_at: string }[];
}

export interface MaterialRow {
  id: number;
  name: string;
  gsm: number;
  sizes: string[];
  is_active: boolean;
  price_colour_lkr: string | null;
  price_bw_lkr: string | null;
}

export interface ExtraRow {
  code: string;
  name: string;
  unit: "per_page" | "per_copy";
  price_lkr: string;
}
