import { Cpu, Sparkles } from 'lucide-react';
import type { ReasoningEntry } from '../../types/workflow';

interface ReasoningPanelProps {
  reasoning: ReasoningEntry[];
}

export function ReasoningPanel({ reasoning }: ReasoningPanelProps) {
  return (
    <section className="panel flex flex-col h-full border-white/5 bg-white/5 overflow-hidden group p-0">
      <header className="flex items-center justify-between px-6 py-4 border-b border-white/10 bg-white/5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-indigo-500/20 shadow-lg shadow-indigo-500/10 border border-indigo-500/20">
            <Cpu className="h-4 w-4 text-indigo-400 animate-pulse" />
          </div>
          <div>
            <h2 className="text-sm font-bold tracking-tight text-white leading-none">Agent <span className="text-indigo-400">Reasoning</span></h2>
            <p className="text-[9px] font-bold tracking-widest text-slate-500 uppercase mt-1">Multi-Step Logical Synthesis</p>
          </div>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-6 space-y-4 scrollbar-thin scrollbar-thumb-white/10 bg-black/20">
        {reasoning.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center space-y-4 opacity-40 py-12">
            <div className="p-4 rounded-full bg-white/5 border border-white/10">
              <Sparkles className="h-8 w-8 text-slate-500" />
            </div>
            <div>
              <p className="text-sm font-bold text-slate-400 uppercase tracking-widest">Awaiting Intent</p>
              <p className="text-xs text-slate-500 mt-1 max-w-[200px]">The agent will evaluate discovered services and logical steps here</p>
            </div>
          </div>
        ) : (
          reasoning.map((item, index) => (
            <article 
              key={`${item.category}-${index}`} 
              className="relative p-5 rounded-2xl border border-white/5 bg-white/5 transition-all hover:bg-white/[0.08] hover:translate-x-1 group/item"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="px-2 py-1 rounded-md bg-indigo-500/10 border border-indigo-500/20 text-[10px] font-bold text-indigo-400 uppercase tracking-widest">
                  {item.category}
                </span>
                <div className="flex items-center gap-2">
                  <div className="h-1.5 w-1.5 rounded-full bg-indigo-500 shadow-[0_0_8px_rgba(99,102,241,0.6)] animate-pulse" />
                  <span className="text-[10px] font-mono text-slate-500">
                    CONF_{((item.confidence ?? 0) * 100).toFixed(0)}
                  </span>
                </div>
              </div>
              <p className="text-sm leading-relaxed text-slate-300 font-medium tracking-tight group-hover/item:text-white transition-colors">
                {item.message}
              </p>
            </article>
          ))
        )}
      </div>

      <footer className="px-6 py-4 bg-black/40 border-t border-white/5">
        <div className="flex items-center justify-between">
          <div className="flex -space-x-2">
            {[1, 2, 3].map(i => (
              <div key={i} className="w-6 h-6 rounded-full bg-white/5 border border-white/10 flex items-center justify-center overflow-hidden">
                <div className="w-1.5 h-1.5 rounded-full bg-indigo-500/40" />
              </div>
            ))}
          </div>
          <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Thought Pipeline active</span>
        </div>
      </footer>
    </section>
  );
}
