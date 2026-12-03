// The full order page (FR-005 and FR-069). The same chat as the widget with a price
// calculator and a status check next to it.

import ChatPanel from "@/components/ChatPanel";
import PriceCalculator from "@/components/PriceCalculator";
import StatusCheck from "@/components/StatusCheck";
import { Logo } from "@/components/ui";

export default function OrderPage() {
  return (
    <div className="flex min-h-full flex-col">
      <header className="bg-brand text-white">
        <div className="mx-auto flex max-w-6xl items-center gap-3 px-4 py-3">
          <Logo light />
          <div>
            <h1 className="text-lg font-bold leading-tight">Cybergate Printing</h1>
            <p className="text-xs opacity-80">Check a price or place a printing order</p>
          </div>
        </div>
      </header>
      <main className="mx-auto grid w-full max-w-6xl flex-1 gap-4 px-3 py-4 sm:px-4 lg:grid-cols-[minmax(0,1fr)_360px]">
        <section className="h-[78vh] min-h-[480px] overflow-hidden rounded-2xl border border-line bg-white shadow-sm lg:h-[calc(100vh-8rem)]">
          <ChatPanel />
        </section>
        <aside className="space-y-4">
          <PriceCalculator />
          <StatusCheck />
        </aside>
      </main>
    </div>
  );
}
