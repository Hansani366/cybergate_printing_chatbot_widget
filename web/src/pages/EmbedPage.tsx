// The chat inside the widget iframe. public/widget.js loads this page.
// The close button asks the parent page to close the popup. The chat stays (FR-004).

import ChatPanel from "@/components/ChatPanel";
import { Logo } from "@/components/ui";

function close() {
  window.parent?.postMessage({ type: "cp-widget-close" }, "*");
}

export default function EmbedPage() {
  return (
    <div className="h-dvh">
      <ChatPanel
        header={
          <header className="flex items-center gap-3 bg-brand px-3 py-2.5 text-white">
            <Logo light variant="mark" />
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold">Cybergate Printing</p>
              <p className="text-[11px] opacity-80">AI assistant. Orders and prices.</p>
            </div>
            <a href="/" target="_blank" rel="noopener" className="rounded-lg px-2 py-1 text-xs underline opacity-90 hover:bg-white/10">
              Full page
            </a>
            <button type="button" onClick={close} className="rounded-lg px-2 py-1 text-xl leading-none hover:bg-white/10" aria-label="Close the chat">
              ×
            </button>
          </header>
        }
      />
    </div>
  );
}
