import { startTransition, useEffect, useState } from 'react';

import { ExecutionLogPanel } from '../components/logs_panel/ExecutionLogPanel';
import { PromptComposer } from '../components/dashboard/PromptComposer';
import { ReasoningPanel } from '../components/dashboard/ReasoningPanel';
import { ServiceRegistryPanel } from '../components/dashboard/ServiceRegistryPanel';
import { StatusCards } from '../components/dashboard/StatusCards';
import { WorkflowGraph } from '../components/workflow_graph/WorkflowGraph';
import { executeWorkflow, fetchHealth, fetchHistory, fetchRegistry } from '../lib/api';
import type {
  HistoricalExecution,
  RegistryResponse,
  WorkflowExecutionResponse
} from '../types/workflow';

export function DashboardPage() {
  const [workflow, setWorkflow] = useState<WorkflowExecutionResponse | null>(null);
  const [history, setHistory] = useState<HistoricalExecution[]>([]);
  const [registry, setRegistry] = useState<RegistryResponse>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [backendHealthy, setBackendHealthy] = useState<boolean | null>(null);
  const [backendEnvironment, setBackendEnvironment] = useState<string>('unknown');

  useEffect(() => {
    void refreshPanels();

    const interval = setInterval(() => {
      void refreshHealth();
    }, 15000);

    return () => clearInterval(interval);
  }, []);

  async function refreshPanels() {
    setError(null);
    try {
      const [registryResponse, historyResponse] = await Promise.all([fetchRegistry(), fetchHistory()]);
      setRegistry(registryResponse);
      setHistory(historyResponse);
      await refreshHealth();
    } catch (caughtError) {
      setBackendHealthy(false);
      setError(caughtError instanceof Error ? caughtError.message : 'Failed to load dashboard data.');
    }
  }

  async function refreshHealth() {
    try {
      const response = await fetchHealth();
      setBackendHealthy(response.status.toLowerCase() === 'ok');
      setBackendEnvironment(response.environment ?? 'unknown');
    } catch {
      setBackendHealthy(false);
      setBackendEnvironment('unreachable');
    }
  }

  async function handleSubmit(prompt: string, context: Record<string, unknown>) {
    setLoading(true);
    setError(null);

    try {
      const response = await executeWorkflow(prompt, context);
      startTransition(() => {
        setWorkflow(response);
      });
      const updatedHistory = await fetchHistory();
      setHistory(updatedHistory);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Workflow execution failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative overflow-hidden px-4 py-6 text-white md:px-8 xl:px-12">
      <div className="pointer-events-none absolute inset-0 bg-grid bg-[size:22px_22px] opacity-10" />

      <div className="relative mx-auto flex max-w-[1600px] flex-col gap-6">
        <header className="grid gap-5 lg:grid-cols-[1.3fr_0.7fr] lg:items-end">
          <div>
            <div className="mb-3 inline-flex rounded-full border border-white/10 bg-white/5 px-4 py-2 text-xs uppercase tracking-[0.34em] text-citrus">
              Agentic AI Orchestrator
            </div>
            <h1 className="max-w-4xl text-4xl font-semibold tracking-tight text-white md:text-6xl">
              Natural language in. Multi-API workflow out.
            </h1>
            <p className="mt-4 max-w-3xl text-base leading-8 text-mist/72 md:text-lg">
              The system discovers APIs from OpenAPI specs, uses Groq-backed planning to build an execution graph, runs each step, remembers successful workflows, and explains the reasoning behind every selection.
            </p>
          </div>

          <aside className="panel p-5">
            <p className="text-xs uppercase tracking-[0.28em] text-mist/50">System Status</p>
            <div className="mt-4 flex items-center gap-3">
              <span
                className={`rounded-full border px-3 py-1 text-xs uppercase tracking-[0.24em] ${
                  backendHealthy === true
                    ? 'border-emerald-400/30 bg-emerald-400/10 text-emerald-200'
                    : backendHealthy === false
                      ? 'border-rose-400/30 bg-rose-400/10 text-rose-200'
                      : 'border-white/20 bg-white/10 text-mist/80'
                }`}
              >
                {backendHealthy === true ? 'Backend online' : backendHealthy === false ? 'Backend offline' : 'Health unknown'}
              </span>
              <span className="mono text-xs text-mist/55">env: {backendEnvironment}</span>
            </div>
            <button
              className="mt-4 rounded-full border border-white/15 px-4 py-2 text-sm text-mist/80 transition hover:border-citrus/70 hover:text-citrus"
              type="button"
              onClick={() => void refreshPanels()}
              disabled={loading}
            >
              Refresh registry and history
            </button>
            {error ? (
              <div className="mt-4 rounded-2xl border border-rose-400/25 bg-rose-400/10 px-4 py-3 text-sm text-rose-100">
                {error}
              </div>
            ) : null}
          </aside>
        </header>

        <StatusCards workflow={workflow} registryCount={Object.keys(registry).length} />
        <PromptComposer loading={loading} onSubmit={handleSubmit} />

        <div className="grid gap-6 2xl:grid-cols-[1.5fr_0.8fr]">
          <div className="space-y-6">
            <WorkflowGraph plan={workflow?.plan ?? null} results={workflow?.results ?? []} />
            <ExecutionLogPanel results={workflow?.results ?? []} history={history} />
          </div>
          <div className="space-y-6">
            <ReasoningPanel reasoning={workflow?.reasoning ?? []} />
            <ServiceRegistryPanel registry={registry} />
          </div>
        </div>
      </div>
    </main>
  );
}
