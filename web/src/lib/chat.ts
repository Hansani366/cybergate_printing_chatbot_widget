// The customer chat: the token in localStorage and the reply stream and uploads.

import { ApiError, api, json, request, type Card, type ChatMessage, type ChatView } from "./api";
import { errorText } from "./text";

const TOKEN_KEY = "cp_chat_token";

export function savedToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_KEY);
  } catch {
    return null; // storage blocked. The chat still works until the page closes.
  }
}

function saveToken(token: string | null) {
  try {
    if (token) window.localStorage.setItem(TOKEN_KEY, token);
    else window.localStorage.removeItem(TOKEN_KEY);
  } catch {
    // ignore
  }
}

let memoryToken: string | null = null;

export function token(): string {
  return memoryToken ?? "";
}

export const chatHeaders = (): HeadersInit => ({ "X-Chat-Token": token() });

/** Open the saved chat or start a new one (FR-004: closing the widget keeps the chat). */
export async function openChat(forceNew = false): Promise<ChatView> {
  const saved = forceNew ? null : savedToken();
  if (saved) {
    memoryToken = saved;
    try {
      return await api<ChatView>("/api/chat", { headers: chatHeaders() });
    } catch (err) {
      if (!(err instanceof ApiError) || err.status !== 404) throw err;
    }
  }
  const started = await api<ChatView & { token: string }>("/api/chats", { method: "POST" });
  memoryToken = started.token;
  saveToken(started.token);
  return started;
}

export interface StreamHandlers {
  onText: (text: string) => void;
  onCard: (card: Card) => void;
  onDone: (messageId: number) => void;
  onError: (code: string) => void;
}

type StreamEvent =
  | { type: "text"; text: string }
  | { type: "card"; card: Card }
  | { type: "done"; message_id: number }
  | { type: "error"; error: string };

/** Send a message and read the reply stream. EventSource cannot POST, so this uses fetch. */
export async function sendMessage(text: string, afterUpload: boolean, handlers: StreamHandlers): Promise<void> {
  const res = await request("/api/chat/messages", {
    ...json("POST", { text, after_upload: afterUpload }),
    headers: chatHeaders(),
  });
  if (!res.body) throw new ApiError(0, "network_error");
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";
    for (const raw of parts) {
      if (!raw.startsWith("data: ")) continue;
      const event = JSON.parse(raw.slice(6)) as StreamEvent;
      if (event.type === "text") handlers.onText(event.text);
      else if (event.type === "card") handlers.onCard(event.card);
      else if (event.type === "done") handlers.onDone(event.message_id);
      else if (event.type === "error") handlers.onError(event.error);
    }
  }
}

export interface UploadResult {
  message: ChatMessage;
  file_id: number;
  file_name: string;
  page_count: number;
}

/** Upload with a progress bar. fetch has no upload progress, so this uses XMLHttpRequest. */
export function uploadFile(file: File, onProgress: (percent: number) => void): Promise<UploadResult> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/chat/files");
    xhr.setRequestHeader("X-Chat-Token", token());
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(Math.round((e.loaded / e.total) * 100));
    };
    xhr.onload = () => {
      let body: { detail?: string } & Partial<UploadResult> = {};
      try {
        body = JSON.parse(xhr.responseText);
      } catch {
        // not JSON
      }
      if (xhr.status === 201) resolve(body as UploadResult);
      else if (xhr.status === 413) reject(new ApiError(413, "file_too_large"));
      else reject(new ApiError(xhr.status, typeof body.detail === "string" ? body.detail : `http_${xhr.status}`));
    };
    xhr.onerror = () => reject(new ApiError(0, "network_error"));
    const form = new FormData();
    form.append("file", file);
    xhr.send(form);
  });
}

export function messageOf(err: unknown): string {
  return err instanceof ApiError ? err.message : errorText("unknown");
}
