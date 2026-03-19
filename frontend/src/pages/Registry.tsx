import { useEffect, useMemo, useState } from 'react';

import { fetchRegistry } from '../lib/api';
import type { RegistryResponse } from '../types/workflow';

export function RegistryPage() {
  const [registry, setRegistry] = useState<RegistryResponse>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadRegistry() {
      try {
        const response = await fetchRegistry();
        setRegistry(response);
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : 'Failed to load registry');
      } finally {
        setLoading(false);
      }
    }

    void loadRegistry();
  }, []);

  const totalEndpoints = useMemo(
    () => Object.values(registry).reduce((count, endpoints) => count + endpoints.length, 0),
    [registry]
  );

  return (
    <main className="relative overflow-hidden px-4 py-8 md:px-8 xl:px-12">
      <div className="pointer-events-none absolute inset-0 bg-grid bg-[size:22px_22px] opacity-10" />
      <div className="relative mx-auto flex max-w-[1600px] flex-col gap-6">
        <section className="panel p-6">
          <p className="text-xs uppercase tracking-[0.28em] text-citrus">Registry</p>
          <h1 className="mt-2 text-3xl font-semibold text-white md:text-4xl">Discovered API Endpoints</h1>
          <p className="mt-3 text-sm text-mist/70">
            Services: {Object.keys(registry).length} | Endpoints: {totalEndpoints}
          </p>
          {error ? <div className="mt-4 rounded-2xl border border-rose-400/25 bg-rose-400/10 px-4 py-3 text-sm text-rose-100">{error}</div> : null}
        </section>

        {loading ? (
          <section className="panel p-6 text-sm text-mist/70">Loading registry...</section>
        ) : (
          <section className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            {Object.entries(registry).map(([service, endpoints]) => (
              <article key={service} className="panel p-6">
                <div className="mb-4 flex items-center justify-between gap-3">
                  <h2 className="text-lg font-semibold text-white">{service}</h2>
                  <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs uppercase tracking-[0.2em] text-mist/70">
                    {endpoints.length} endpoints
                  </span>
                </div>

                <div className="space-y-3">
                  {endpoints.map((endpoint) => (
                    <div key={`${endpoint.operation_id}-${endpoint.path}`} className="rounded-2xl border border-white/10 bg-night/60 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <span className="mono text-xs text-citrus">{endpoint.method}</span>
                        <span className="mono text-xs text-mist/60">{endpoint.operation_id}</span>
                      </div>
                      <div className="mt-2 text-sm font-semibold text-white">{endpoint.path}</div>
                      <div className="mt-2 text-sm text-mist/70">{endpoint.summary || 'No summary provided.'}</div>
                    </div>
                  ))}
                </div>
              </article>
            ))}
          </section>
        )}
      </div>
    </main>
  );
}
