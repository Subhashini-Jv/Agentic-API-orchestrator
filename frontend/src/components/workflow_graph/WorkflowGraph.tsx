import { Background, Controls, MarkerType, ReactFlow, type Edge, type Node } from '@xyflow/react';
import { Layers } from 'lucide-react';
import type { StepExecutionResult, WorkflowPlan } from '../../types/workflow';

interface WorkflowGraphProps {
  plan: WorkflowPlan | null;
  results: StepExecutionResult[];
}

function statusClasses(status: string | undefined) {
  if (status === 'success') {
    return {
      node: 'w-[235px] border-emerald-500/50 bg-emerald-500/10 shadow-emerald-500/5',
      badge: 'border border-emerald-500/60 text-emerald-400 bg-emerald-500/10'
    };
  }
  if (status === 'failed') {
    return {
      node: 'w-[235px] border-rose-500/50 bg-rose-500/10 shadow-rose-500/5',
      badge: 'border border-rose-500/60 text-rose-400 bg-rose-500/10'
    };
  }
  if (status === 'skipped') {
    return {
      node: 'w-[235px] border-citrus/50 bg-citrus/10 shadow-citrus/5',
      badge: 'border border-citrus text-citrus bg-citrus/10'
    };
  }
  return {
    node: 'w-[235px] border-white/10 bg-white/5 opacity-60',
    badge: 'border border-white/20 text-slate-400 bg-white/5'
  };
}

export function WorkflowGraph({ plan, results }: WorkflowGraphProps) {
  const levelById = new Map<string, number>();
  const rowByLevel = new Map<number, number>();

  for (const step of plan?.steps ?? []) {
    const dependencyLevels = step.depends_on
      .map((dependencyId) => levelById.get(dependencyId))
      .filter((value): value is number => value !== undefined);
    const level = dependencyLevels.length > 0 ? Math.max(...dependencyLevels) + 1 : 0;
    levelById.set(step.id, level);
  }

  const nodes: Node[] =
    plan?.steps.map((step) => {
      const result = results.find((item) => item.id === step.id);
      const classes = statusClasses(result?.status);
      const level = levelById.get(step.id) ?? 0;
      const row = rowByLevel.get(level) ?? 0;
      rowByLevel.set(level, row + 1);

      return {
        id: step.id,
        position: { x: level * 320 + 50, y: row * 170 + 50 },
        className: `${classes.node} !rounded-2xl shadow-2xl transition-all duration-500`,
        data: {
          label: (
            <div className="min-w-[210px] p-2">
              <div className="mb-2 flex items-center justify-between gap-3 px-1">
                <span className={`rounded-md px-2 py-0.5 text-[9px] font-bold uppercase tracking-widest ${classes.badge}`}>
                  {step.service}
                </span>
                <span className={`text-[9px] font-mono font-bold ${
                  result?.status === 'success' ? 'text-emerald-400' : 
                  result?.status === 'failed' ? 'text-rose-400' : 
                  'text-slate-500'
                }`}>
                  {result?.status?.toUpperCase() ?? 'QUEUE'}
                </span>
              </div>
              <div className="text-sm font-bold text-white tracking-tight px-1">{step.action}</div>
              <div className="mt-2 text-[10px] leading-relaxed text-slate-500 border-t border-white/5 pt-2 italic line-clamp-2 px-1 font-medium">
                {step.purpose}
              </div>
            </div>
          )
        }
      };
    }) ?? [];

  const edges: Edge[] =
    plan?.steps
      .flatMap((step) =>
        step.depends_on.map(
          (dependency) => {
            const result = results.find(r => r.id === step.id);
            const isExecuted = !!result;
            const isFailed = result?.status === 'failed';
            
            return {
              id: `${dependency}-${step.id}`,
              source: dependency,
              target: step.id,
              animated: isExecuted && !isFailed,
              style: { 
                stroke: isExecuted ? (isFailed ? '#f43f5e' : '#ebff00') : 'rgba(255, 255, 255, 0.1)', 
                strokeWidth: 3 
              },
              markerEnd: {
                type: MarkerType.ArrowClosed,
                color: isExecuted ? (isFailed ? '#f43f5e' : '#ebff00') : 'rgba(255, 255, 255, 0.2)'
              }
            };
          }
        )
      ) ?? [];

  return (
    <article className="panel flex flex-col h-[600px] border-white/5 bg-white/5 relative overflow-hidden group p-0 min-h-[500px]">
      <header className="flex items-center justify-between px-6 py-4 border-b border-white/10 bg-white/5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-citrus/20 shadow-lg shadow-citrus/10 border border-citrus/20">
            <Layers className="h-4 w-4 text-citrus" />
          </div>
          <div>
            <h2 className="text-sm font-bold tracking-tight text-white leading-none">Pipeline <span className="text-citrus">Visualizer</span></h2>
            <p className="text-[9px] font-bold tracking-widest text-slate-500 uppercase mt-1">Dynamic API Execution Graph</p>
          </div>
        </div>
        <div className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-mono text-slate-400 uppercase tracking-widest">
           {nodes.length} Optimized Nodes
        </div>
      </header>

      <div className="flex-1 bg-black/40">
        <ReactFlow fitView nodes={nodes} edges={edges} colorMode="dark">
          <Controls className="bg-white/5 border-white/10" />
          <Background gap={22} size={1} color="rgba(255, 255, 255, 0.05)" />
        </ReactFlow>
      </div>
    </article>
  );
}
