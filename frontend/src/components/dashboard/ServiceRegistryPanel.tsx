import { useMemo, useState } from 'react';
import { Search, Database, Globe, Layers } from 'lucide-react';
import type { RegistryEndpoint, RegistryResponse } from '../../types/workflow';

interface ServiceRegistryPanelProps {
  registry: RegistryResponse;
}

function flattenRegistry(registry: RegistryResponse): RegistryEndpoint[] {
  return Object.values(registry).flat();
}

export function ServiceRegistryPanel({ registry }: ServiceRegistryPanelProps) {
  const [query, setQuery] = useState('');
  const [selectedService, setSelectedService] = useState('all');

  const services = useMemo(() => ['all', ...Object.keys(registry).sort()], [registry]);

  const endpoints = useMemo(() => {
    return flattenRegistry(registry).filter((endpoint) => {
      const matchesService = selectedService === 'all' || endpoint.service === selectedService;
      const normalizedQuery = query.trim().toLowerCase();
      const matchesQuery =
        normalizedQuery.length === 0 ||
        endpoint.operation_id.toLowerCase().includes(normalizedQuery) ||
        endpoint.path.toLowerCase().includes(normalizedQuery) ||
        endpoint.summary.toLowerCase().includes(normalizedQuery);

      return matchesService && matchesQuery;
    });
  }, [query, registry, selectedService]);

  return (
    <section className="panel flex flex-col border-white/5 bg-white/5 overflow-hidden group p-0">
      <header className="flex items-center justify-between px-6 py-4 border-b border-white/10 bg-white/5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-emerald-500/20 shadow-lg shadow-emerald-500/10 border border-emerald-500/20">
            <Database className="h-4 w-4 text-emerald-400" />
          </div>
          <div>
            <h2 className="text-sm font-bold tracking-tight text-white leading-none">Service <span className="text-emerald-400">Registry</span></h2>
            <p className="text-[9px] font-bold tracking-widest text-slate-500 uppercase mt-1">Foundational API Discovery</p>
          </div>
        </div>
        <div className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-mono text-slate-400 uppercase tracking-widest">
          {endpoints.length} Active
        </div>
      </header>

      <div className="p-4 bg-black/20 border-b border-white/5 space-y-3">
        <div className="relative group/search">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-slate-500 group-focus-within/search:text-emerald-400 transition-colors" />
          <input
            className="w-full rounded-xl border border-white/5 bg-black/40 pl-10 pr-4 py-2 text-xs font-medium text-white placeholder-slate-600 outline-none focus:border-emerald-500/50 transition-all hover:bg-black/60"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search discovered endpoints..."
          />
        </div>
        <div className="flex items-center gap-2">
           <Layers className="h-3.5 w-3.5 text-slate-600 shrink-0" />
           <select
            className="w-full rounded-xl border border-white/5 bg-black/40 px-3 py-1.5 text-xs font-bold text-slate-400 outline-none focus:border-emerald-500/50 transition-all hover:bg-black/60 uppercase tracking-widest"
            value={selectedService}
            onChange={(event) => setSelectedService(event.target.value)}
            aria-label="Filter by service"
          >
            {services.map((service) => (
              <option key={service} value={service}>
                {service === 'all' ? 'All Modules' : service}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3 scrollbar-thin scrollbar-thumb-white/10">
        {endpoints.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center space-y-3 opacity-30">
            <Globe className="h-6 w-6 text-slate-500" />
            <p className="text-xs font-bold text-slate-400 uppercase tracking-widest">Registry Empty</p>
          </div>
        ) : (
          endpoints.map((endpoint) => (
            <article 
              key={`${endpoint.service}-${endpoint.operation_id}-${endpoint.path}`} 
              className="group/endpoint p-4 rounded-xl border border-white/5 bg-white/5 transition-all hover:bg-white/[0.08] hover:border-emerald-500/20 active:scale-[0.98]"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="px-2 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-[9px] font-bold text-emerald-400 uppercase tracking-widest">
                  {endpoint.service}
                </span>
                <span className="text-[9px] font-mono font-bold text-slate-500 group-hover/endpoint:text-slate-300 transition-colors">
                  {endpoint.method}
                </span>
              </div>
              <h3 className="text-[13px] font-bold text-slate-200 group-hover/endpoint:text-white transition-colors tracking-tight">
                {endpoint.operation_id}
              </h3>
              <div className="mt-2 p-1.5 rounded-lg bg-black/40 font-mono text-[9px] text-slate-500 truncate border border-white/5">
                {endpoint.path}
              </div>
              <p className="mt-2 text-[11px] text-slate-500 leading-relaxed font-medium line-clamp-2 italic">
                {endpoint.summary}
              </p>
            </article>
          ))
        )}
      </div>
    </section>
  );
}
