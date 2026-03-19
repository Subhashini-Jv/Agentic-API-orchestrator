import { Terminal, History, ChevronRight, Activity, Clock, Database } from 'lucide-react';
import type { HistoricalExecution, StepExecutionResult } from '../../types/workflow';

interface ExecutionLogPanelProps {
  results: StepExecutionResult[];
  history: HistoricalExecution[];
}

function badgeClasses(status: string) {
  if (status === 'success') {
    return 'border-emerald-500/20 bg-emerald-500/10 text-emerald-400';
  }
  if (status === 'failed') {
    return 'border-rose-500/20 bg-rose-500/10 text-rose-400';
  }
  if (status === 'skipped') {
    return 'border-citrus/20 bg-citrus/10 text-citrus';
  }
  return 'border-white/10 bg-white/5 text-slate-400';
}

function formatHistoryTime(value: string) {
  const normalized = /z$/i.test(value) || /[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`;
  const parsed = new Date(normalized);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }

  return parsed.toLocaleString(undefined, {
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  });
}

export function ExecutionLogPanel({ results, history }: ExecutionLogPanelProps) {
  return (
    <div className="flex flex-col gap-6">
      <article className="panel flex flex-col border-white/5 bg-white/5 overflow-hidden group p-0 min-h-[500px]">
        <header className="flex items-center justify-between px-6 py-4 border-b border-white/10 bg-white/5">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-emerald-500/20 shadow-lg shadow-emerald-500/10 border border-emerald-500/20">
              <Terminal className="h-4 w-4 text-emerald-400" />
            </div>
            <div>
              <h2 className="text-sm font-bold tracking-tight text-white leading-none">Execution <span className="text-emerald-400">Logs</span></h2>
              <p className="text-[9px] font-bold tracking-widest text-slate-500 uppercase mt-1">Real-time Pipeline Telemetry</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-black/40 border border-white/5">
              <Activity className="h-3 w-3 text-emerald-500 animate-pulse" />
              <span className="text-[10px] font-mono text-slate-400 tracking-tighter">LIVE_STREAM</span>
            </div>
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-6 space-y-4 scrollbar-thin scrollbar-thumb-white/10 bg-black/20">
          {results.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center space-y-4 opacity-30 py-20 border-2 border-dashed border-white/5 rounded-3xl m-4">
              <Terminal className="h-10 w-10 text-slate-500" />
              <div>
                <p className="text-sm font-bold text-slate-400 uppercase tracking-widest">No active telemetry</p>
                <p className="text-xs text-slate-500 mt-1">Execute a pipeline to see raw logs</p>
              </div>
            </div>
          ) : (
            results.map((result) => (
              <details 
                key={result.id} 
                className="group/log rounded-2xl border border-white/5 bg-white/5 p-4 transition-all hover:bg-white/[0.08] hover:border-emerald-500/30 open:bg-white/[0.08] open:border-emerald-500/30" 
                open
              >
                <summary className="flex cursor-pointer list-none flex-col gap-3 md:flex-row md:items-center md:justify-between outline-none">
                  <div className="flex items-center gap-4">
                    <ChevronRight className="h-4 w-4 text-slate-600 group-open/log:rotate-90 transition-transform" />
                    <div>
                      <div className="text-sm font-bold text-slate-200 group-hover/log:text-white transition-colors">
                        {result.service.toUpperCase()}<span className="text-emerald-500/50">.</span>{result.action.toUpperCase()}
                      </div>
                      <div className="mt-1 text-xs text-slate-500 font-medium italic group-open/log:hidden">{result.reason}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 pl-8 md:pl-0">
                    <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-bold uppercase tracking-widest ${badgeClasses(result.status)}`}>
                      {result.status}
                    </span>
                    <span className="text-[10px] font-mono font-bold text-slate-500">{result.duration_ms}ms</span>
                  </div>
                </summary>

                <div className="mt-6 grid gap-4 md:grid-cols-2 pt-4 border-t border-white/5">
                  <JsonBlock title="Request payload" value={result.request_payload} />
                  <JsonBlock title="Response data" value={result.response_data} />
                </div>
              </details>
            ))
          )}
        </div>
      </article>

      <article className="panel flex flex-col border-white/5 bg-white/5 overflow-hidden group p-0">
        <header className="flex items-center justify-between px-6 py-4 border-b border-white/10 bg-white/5">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-amber-500/20 shadow-lg shadow-amber-500/10 border border-amber-500/20">
              <History className="h-4 w-4 text-amber-400" />
            </div>
            <div>
              <h2 className="text-sm font-bold tracking-tight text-white leading-none">Workflow <span className="text-amber-400">Memory</span></h2>
              <p className="text-[9px] font-bold tracking-widest text-slate-500 uppercase mt-1">Cross-Session Pattern Storage</p>
            </div>
          </div>
          <div className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-mono text-slate-400 uppercase tracking-widest">
            {history.length} Saved
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-4 space-y-3 scrollbar-thin scrollbar-thumb-white/10 bg-black/20">
          {history.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-20 text-center space-y-3 opacity-30">
              <Database className="h-8 w-8 text-slate-500" />
              <p className="text-xs font-bold text-slate-400 uppercase tracking-widest">Memory Cold</p>
            </div>
          ) : (
            history.map((item) => (
              <article 
                key={item.execution_id} 
                className="group/hist p-4 rounded-xl border border-white/5 bg-white/5 transition-all hover:bg-white/[0.08] hover:border-amber-500/20 active:scale-[0.99] cursor-pointer"
              >
                <div className="mb-3 flex items-center justify-between gap-4">
                  <span className={`rounded-full border px-2 py-0.5 text-[9px] font-bold uppercase tracking-widest ${badgeClasses(item.status)}`}>
                    {item.status}
                  </span>
                  <div className="flex items-center gap-1.5 text-slate-500">
                    <Clock className="h-3 w-3" />
                    <span className="text-[10px] font-mono font-bold">
                      {formatHistoryTime(item.created_at)}
                    </span>
                  </div>
                </div>
                <div className="text-[13px] font-bold text-slate-200 group-hover/hist:text-amber-400 transition-colors line-clamp-2 leading-snug">
                  {item.prompt}
                </div>
                <div className="mt-2 text-xs text-slate-500 font-medium line-clamp-2 italic leading-relaxed">
                  {item.summary}
                </div>
              </article>
            ))
          )}
        </div>
      </article>
    </div>
  );
}

interface JsonBlockProps {
  title: string;
  value: Record<string, unknown>;
}

function JsonBlock({ title, value }: JsonBlockProps) {
  return (
    <div className="rounded-xl border border-white/5 bg-black/40 p-4 group/json">
      <div className="mb-3 text-[10px] font-bold uppercase tracking-[0.2em] text-slate-500 border-b border-white/5 pb-2 flex justify-between">
        <span>{title}</span>
        <span className="text-[8px] font-mono opacity-0 group-hover/json:opacity-100 transition-opacity">APPLICATION_JSON</span>
      </div>
      <pre className="mono overflow-x-auto text-[10px] leading-relaxed text-emerald-400/90 font-medium scrollbar-thin scrollbar-thumb-emerald-500/10 max-h-[200px]">{JSON.stringify(value, null, 2)}</pre>
    </div>
  );
}
