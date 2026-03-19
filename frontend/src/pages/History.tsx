import { useEffect, useState } from 'react';

import { fetchHistory } from '../lib/api';
import type { HistoricalExecution } from '../types/workflow';

function statusClass(status: string) {
  if (status === 'success') {
    return 'border-emerald-400/25 bg-emerald-400/10 text-emerald-200';
  }
  if (status === 'failed') {
    return 'border-rose-400/25 bg-rose-400/10 text-rose-200';
  }
  if (status === 'skipped') {
    return 'border-citrus/25 bg-citrus/10 text-citrus';
  }
  return 'border-white/10 bg-white/5 text-mist';
}

export function HistoryPage() {
  const [history, setHistory] = useState<HistoricalExecution[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadHistory() {
      try {
        const response = await fetchHistory();
        setHistory(response);
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : 'Failed to load workflow history');
      } finally {
        setLoading(false);
      }
    }

    void loadHistory();
  }, []);

  return (
    <main className="relative overflow-hidden px-4 py-8 md:px-8 xl:px-12">
      <div className="pointer-events-none absolute inset-0 bg-grid bg-[size:22px_22px] opacity-10" />
      <div className="relative mx-auto flex max-w-[1200px] flex-col gap-6">
        <section className="panel p-6">
          <p className="text-xs uppercase tracking-[0.28em] text-citrus">History</p>
          <h1 className="mt-2 text-3xl font-semibold text-white md:text-4xl">Workflow Memory Timeline</h1>
          {error ? <div className="mt-4 rounded-2xl border border-rose-400/25 bg-rose-400/10 px-4 py-3 text-sm text-rose-100">{error}</div> : null}
        </section>

        {loading ? (
          <section className="panel p-6 text-sm text-mist/70">Loading history...</section>
        ) : history.length === 0 ? (
          <section className="panel p-6 text-sm text-mist/70">No execution history stored yet.</section>
        ) : (
          <section className="space-y-4">
            {history.map((item) => (
              <article key={item.execution_id} className="panel p-5">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
                  <span className={`rounded-full border px-3 py-1 text-xs uppercase tracking-[0.24em] ${statusClass(item.status)}`}>
                    {item.status}
                  </span>
                  <span className="mono text-xs text-mist/55">{new Date(item.created_at).toLocaleString()}</span>
                </div>
                <div className="text-base font-semibold text-white">{item.prompt}</div>
                <div className="mt-2 text-sm text-mist/70">{item.summary}</div>
              </article>
            ))}
          </section>
        )}
      </div>
    </main>
  );
}
