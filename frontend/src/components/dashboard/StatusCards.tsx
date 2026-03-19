import { motion } from 'framer-motion';
import { cn } from '../../lib/utils';
import type { WorkflowExecutionResponse } from '../../types/workflow';

interface StatusCardsProps {
  workflow: WorkflowExecutionResponse | null;
  registryCount: number;
}

export function StatusCards({ workflow, registryCount }: StatusCardsProps) {
  const successCount = workflow?.results.filter((result) => result.status === 'success').length ?? 0;
  const failedCount = workflow?.results.filter((result) => result.status === 'failed').length ?? 0;
  const avgDuration =
    workflow && workflow.results.length > 0
      ? Math.round(workflow.results.reduce((total, result) => total + result.duration_ms, 0) / workflow.results.length)
      : 0;

  const cards = [
    {
      label: 'API Discovery',
      sublabel: 'Connected Specs',
      value: String(registryCount),
      accent: 'border-emerald-500/30 bg-emerald-500/5',
      indicator: 'bg-emerald-500'
    },
    {
      label: 'Pipeline Steps',
      sublabel: 'Workflow Graph Size',
      value: String(workflow?.plan.steps.length ?? 0),
      accent: 'border-indigo-500/30 bg-indigo-500/5',
      indicator: 'bg-indigo-500'
    },
    {
      label: 'Reliability',
      sublabel: 'Success Rate',
      value: workflow?.results.length ? `${Math.round((successCount / workflow.results.length) * 100)}%` : '0%',
      accent: 'border-amber-500/30 bg-amber-500/5',
      indicator: 'bg-amber-500'
    },
    {
      label: 'Neural Latency',
      sublabel: 'Avg Execution Time',
      value: `${avgDuration} ms`,
      accent: 'border-sky-500/30 bg-sky-500/5',
      indicator: 'bg-sky-500'
    },
    {
      label: 'Workflow Memory',
      sublabel: 'Execution Source',
      value: workflow?.reused_from_memory ? 'HITS' : 'MISS',
      accent: 'border-rose-500/30 bg-rose-500/5',
      indicator: 'bg-rose-500'
    }
  ];

  return (
    <section className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-5">
      {cards.map((card, idx) => (
        <motion.article
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: idx * 0.1 }}
          key={card.label}
          className={cn(
            "panel relative overflow-hidden p-6 border group transition-all duration-300 hover:shadow-2xl hover:shadow-white/5",
            card.accent
          )}
        >
          <div className="flex flex-col justify-between h-full space-y-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-[10px] uppercase font-bold tracking-[0.25em] text-slate-500">{card.label}</p>
                <p className="text-[9px] font-medium text-slate-600 uppercase mt-1 tracking-widest">{card.sublabel}</p>
              </div>
              <div className={cn("h-1.5 w-1.5 rounded-full animate-pulse", card.indicator)} />
            </div>
            <p className="text-4xl font-bold text-white tracking-tighter group-hover:scale-105 transition-transform origin-left">
              {card.value}
            </p>
          </div>
          <div className="absolute bottom-0 left-0 h-[2px] w-0 bg-white/20 transition-all duration-500 group-hover:w-full" />
        </motion.article>
      ))}
    </section>
  );
}
