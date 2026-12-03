"use client";

// The order chat. The widget (/embed) and the full order page (/) both use it (FR-005).

import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, api, json, type Card, type ChatMessage, type ChatState } from "@/lib/api";
import { chatHeaders, messageOf, openChat, sendMessage, uploadFile } from "@/lib/chat";
import { errorText } from "@/lib/text";
import { CardView } from "./Cards";
import FallbackForm from "./FallbackForm";
import { ErrorNote, btn } from "./ui";

interface Props {
  header?: React.ReactNode;
}

const LOCAL_ID = () => -Math.floor(Math.random() * 1e9);

export default function ChatPanel({ header }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [state, setState] = useState<ChatState>({ files: [], order_no: null });
  const [privacy, setPrivacy] = useState("");
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [typing, setTyping] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState<number | null>(null);
  const [formReason, setFormReason] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const list = useRef<HTMLDivElement>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const load = useCallback(async (forceNew = false) => {
    setLoading(true);
    setError(null);
    try {
      const view = await openChat(forceNew);
      setMessages(view.messages);
      setState(view.state);
      setPrivacy(view.privacy_note);
      setFormReason(null);
    } catch (e) {
      setError(messageOf(e));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Load the saved chat once on mount.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    load();
  }, [load]);

  useEffect(() => {
    list.current?.scrollTo({ top: list.current.scrollHeight, behavior: "smooth" });
  }, [messages, typing]);

  const patchLast = (fn: (m: ChatMessage) => ChatMessage) =>
    setMessages((all) => (all.length ? [...all.slice(0, -1), fn(all[all.length - 1])] : all));

  async function ask(message: string, afterUpload = false) {
    if (busy) return;
    setBusy(true);
    setTyping(true);
    setError(null);
    if (!afterUpload) setMessages((all) => [...all, { id: LOCAL_ID(), sender: "customer", text: message, cards: [] }]);
    setMessages((all) => [...all, { id: LOCAL_ID(), sender: "agent", text: "", cards: [] }]);
    let failed = false;
    try {
      await sendMessage(message, afterUpload, {
        onText: (t) => {
          setTyping(false);
          patchLast((m) => ({ ...m, text: m.text + t }));
        },
        onCard: (card) => patchLast((m) => ({ ...m, cards: [...m.cards, card] })),
        onDone: (id) => patchLast((m) => ({ ...m, id })),
        onError: (code) => {
          failed = true;
          setFormReason(errorText(code));
        },
      });
    } catch (e) {
      failed = true;
      const code = e instanceof ApiError ? e.code : "";
      if (code === "chat_unavailable") setFormReason(errorText(code));
      else if (code === "chat_not_found") {
        await load(true);
        return;
      } else setError(messageOf(e));
    } finally {
      setTyping(false);
      setBusy(false);
    }
    if (failed) setMessages((all) => (all.length && all[all.length - 1].sender === "agent" && !all[all.length - 1].text ? all.slice(0, -1) : all));
    refreshState();
  }

  async function refreshState() {
    try {
      const view = await api<{ state: ChatState }>("/api/chat", { headers: chatHeaders() });
      setState(view.state);
    } catch {
      // the next message tries again
    }
  }

  async function upload(file: File) {
    setError(null);
    setProgress(0);
    try {
      const res = await uploadFile(file, setProgress);
      setMessages((all) => [...all, res.message]);
      setState((s) => ({ ...s, files: [...s.files.map((f) => ({ ...f })), { ...res, in_order: true }] }));
      setProgress(null);
      if (!formReason) await ask("", true);
    } catch (e) {
      setError(messageOf(e));
    } finally {
      setProgress(null);
    }
  }

  async function confirm(summaryId: string) {
    setBusy(true);
    setError(null);
    try {
      const res = await api<{ text: string; card: Card }>("/api/chat/confirm", {
        ...json("POST", { summary_id: summaryId }),
        headers: chatHeaders(),
      });
      setMessages((all) => [
        ...all,
        { id: LOCAL_ID(), sender: "customer", text: "Confirm order", cards: [] },
        { id: LOCAL_ID(), sender: "agent", text: res.text, cards: [res.card] },
      ]);
      refreshState();
    } catch (e) {
      setError(messageOf(e));
    } finally {
      setBusy(false);
    }
  }

  function placed(textOut: string, card: Card) {
    setMessages((all) => [...all, { id: LOCAL_ID(), sender: "agent", text: textOut, cards: [card] }]);
    setFormReason(null);
    refreshState();
  }

  const lastAgent = [...messages].reverse().find((m) => m.sender === "agent");

  return (
    <div className="flex h-full min-h-0 flex-col bg-page">
      {header}
      {formReason !== null ? (
        <div className="min-h-0 flex-1 overflow-y-auto p-4">
          <FallbackForm
            files={state.files}
            reason={formReason}
            onFile={(f) => setState((s) => ({ ...s, files: [...s.files, { ...f, in_order: true }] }))}
            onPlaced={placed}
            onClose={() => setFormReason(null)}
          />
        </div>
      ) : (
        <>
          <div ref={list} className="min-h-0 flex-1 space-y-3 overflow-y-auto px-3 py-4" aria-live="polite">
            {loading && <p className="text-center text-sm text-muted">Loading the chat...</p>}
            {messages.map((m) => {
              const mine = m.sender === "customer";
              if (!mine && !m.text && m.cards.length === 0) return null;
              const actions = { active: m === lastAgent && !busy, busy, send: (t: string) => ask(t), confirm };
              return (
                <div key={m.id} className={`flex ${mine ? "justify-end" : "justify-start"}`}>
                  <div className={`max-w-[88%] ${mine ? "" : "w-full"}`}>
                    {m.text && (
                      <div
                        className={`inline-block whitespace-pre-wrap break-words rounded-2xl px-3.5 py-2 text-sm ${
                          mine ? "rounded-br-md bg-brand text-white" : "rounded-bl-md border border-line bg-white"
                        }`}
                      >
                        {m.text}
                        {mine && m.cards.map((c, i) => <CardView key={i} card={c} actions={actions} />)}
                      </div>
                    )}
                    {!mine && m.cards.map((c, i) => <CardView key={i} card={c} actions={actions} />)}
                  </div>
                </div>
              );
            })}
            {typing && (
              <div className="flex gap-1 rounded-2xl border border-line bg-white px-3 py-3 w-14" aria-label="The assistant is typing">
                <span className="dot" />
                <span className="dot" />
                <span className="dot" />
              </div>
            )}
          </div>

          <div className="border-t border-line bg-white p-2">
            <ErrorNote message={error} />
            {progress !== null && (
              <div className="mb-2 h-1.5 overflow-hidden rounded-full bg-line" role="progressbar" aria-valuenow={progress}>
                <div className="h-full bg-accent transition-all" style={{ width: `${progress}%` }} />
              </div>
            )}
            <form
              className="flex items-end gap-2"
              onSubmit={(e) => {
                e.preventDefault();
                const t = text.trim();
                if (!t) return;
                setText("");
                ask(t);
              }}
            >
              <button
                type="button"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-line text-lg text-muted hover:bg-brand-soft disabled:opacity-50"
                title="Upload a PDF or DOCX or JPG or PNG file (25 MB at most)"
                aria-label="Upload a file"
                disabled={busy || progress !== null || loading}
                onClick={() => fileInput.current?.click()}
              >
                📎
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
              <textarea
                className="max-h-28 min-h-10 flex-1 resize-none rounded-2xl border border-line px-3 py-2 text-sm outline-none focus:border-brand"
                rows={1}
                maxLength={1000}
                placeholder="Type a message"
                value={text}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    e.currentTarget.form?.requestSubmit();
                  }
                }}
                aria-label="Message"
                disabled={loading}
              />
              <button type="submit" className={`${btn.primary} h-10 shrink-0 rounded-full px-4`} disabled={busy || !text.trim()}>
                Send
              </button>
            </form>
            <div className="mt-1.5 flex flex-wrap items-center justify-between gap-x-3 px-1 text-[11px] text-muted">
              <span>{privacy}</span>
              <span className="flex gap-3">
                <button type="button" className="underline" onClick={() => setFormReason("Fill in the form to place your order.")}>
                  Use the order form
                </button>
                <button type="button" className="underline" onClick={() => load(true)} disabled={busy}>
                  New chat
                </button>
              </span>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
