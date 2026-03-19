import { FormEvent, useMemo, useState } from 'react';

import { executeWorkflow } from '../lib/api';
import type { StepExecutionResult, WorkflowExecutionResponse } from '../types/workflow';

type Role = 'user' | 'assistant';

interface ChatMessage {
  id: string;
  role: Role;
  text: string;
  meta?: string;
}

const INITIAL_ASSISTANT_MESSAGE: ChatMessage = {
  id: 'assistant-welcome',
  role: 'assistant',
  text: 'I can help orchestrate workflows from your prompts. Ask for weather checks, route optimization, shipment updates, or any multi-step API task.',
  meta: 'Connected to API Orchestrator'
};

const SUGGESTIONS = [
  'Check weather in New York and reroute shipment SHIP-1001 if rain is detected.',
  'Find a safer route from Chicago to Boston and summarize risks.',
  'Plan a shipment update flow if storm conditions are expected near Denver.'
];

function buildAssistantMessage(response: WorkflowExecutionResponse): string {
  const successCount = response.results.filter((item) => item.status === 'success').length;
  const failed = response.results.filter((item) => item.status === 'failed');
  const skippedCount = response.results.filter((item) => item.status === 'skipped').length;
  const directAnswer = buildDirectAnswer(response);

  const lines = [
    directAnswer,
    '',
    `Workflow summary: ${response.plan.summary}`,
    `Workflow confidence: ${(response.plan.confidence * 100).toFixed(0)}%`,
    `Execution: ${successCount}/${response.results.length} steps succeeded`
  ];

  if (failed.length > 0) {
    lines.push('', 'Failures:');
    for (const item of failed) {
      lines.push(`- ${item.service}.${item.action}: ${extractError(item)}`);
    }
  }

  if (skippedCount > 0) {
    lines.push('', `${skippedCount} step(s) were skipped because conditions were not met.`);
  }

  const topReasoning = response.reasoning.slice(0, 3).map((item) => `- ${item.message}`);
  if (topReasoning.length > 0) {
    lines.push('', 'Reasoning highlights:', ...topReasoning);
  }

  return lines.join('\n');
}

function buildDirectAnswer(response: WorkflowExecutionResponse): string {
  const prompt = response.plan.prompt.toLowerCase();
  const weatherStep = response.results.find((item) => item.service === 'weather' && item.status === 'success');
  const routeStep = response.results.find((item) => item.service === 'routing' && item.status === 'success');
  const logisticsStep = response.results.find((item) => item.service === 'logistics' && item.status === 'success');

  if (prompt.includes('climate') || prompt.includes('weather')) {
    if (weatherStep) {
      const condition = valueAsText(weatherStep.response_data.condition, 'unknown');
      const description = valueAsText(weatherStep.response_data.description, 'no description');
      const temperature = valueAsText(weatherStep.response_data.temperature_c, 'n/a');
      const wind = valueAsText(weatherStep.response_data.wind_speed, 'n/a');
      const location =
        valueAsText(weatherStep.response_data.location, '') ||
        valueAsText(weatherStep.request_payload.location, 'the requested location');
      return `Answer: Current weather in ${location} is ${description} (${condition}), temperature ${temperature} C, wind ${wind}.`;
    }
    return 'Answer: I could not retrieve weather data for that location right now.';
  }

  if (prompt.includes('route') || prompt.includes('reroute')) {
    if (routeStep) {
      const origin = prettifyLocation(valueAsText(routeStep.request_payload.origin, 'origin'));
      const destination = prettifyLocation(valueAsText(routeStep.request_payload.destination, 'destination'));
      const distance = valueAsText(routeStep.response_data.distance_km, 'n/a');
      const duration = valueAsText(routeStep.response_data.duration_min, 'n/a');
      const avoids = valueAsText(routeStep.response_data.avoids, 'active risk factors');
      return `Answer: A safer route from ${origin} to ${destination} is available, about ${distance} km and ${duration} minutes; key risk focus is ${avoids}.`;
    }
    return 'Answer: I could not compute a safe route from the provided origin and destination.';
  }

  if (prompt.includes('shipment') || prompt.includes('delivery')) {
    if (logisticsStep) {
      const shipmentId = valueAsText(logisticsStep.response_data.shipment_id, valueAsText(logisticsStep.request_payload.shipment_id, 'shipment'));
      const status = valueAsText(logisticsStep.response_data.status, 'updated');
      return `Answer: Shipment ${shipmentId} route update completed with status ${status}.`;
    }
    return 'Answer: Shipment workflow planned, but no shipment update step completed.';
  }

  return `Answer: ${response.plan.summary}`;
}

function valueAsText(value: unknown, fallback: string): string {
  if (value === null || value === undefined) {
    return fallback;
  }
  if (typeof value === 'string' && value.trim().length > 0) {
    return value;
  }
  if (typeof value === 'number' || typeof value === 'boolean') {
    return String(value);
  }
  return fallback;
}

function prettifyLocation(value: string): string {
  const normalized = value.trim();
  const known: Record<string, string> = {
    '-87.6298,41.8781': 'Chicago',
    '-71.0589,42.3601': 'Boston',
    '-74.0060,40.7128': 'New York',
    '-104.9903,39.7392': 'Denver',
    '-118.2437,34.0522': 'Los Angeles'
  };

  return known[normalized] ?? normalized;
}

function extractError(result: StepExecutionResult): string {
  const rawError = result.response_data?.error;
  if (typeof rawError === 'string' && rawError.trim().length > 0) {
    return rawError;
  }
  return result.reason || 'Unknown execution error';
}

function buildContext(prompt: string): Record<string, unknown> {
  const lower = prompt.toLowerCase();
  const location = lower.includes('new york')
    ? 'New York'
    : lower.includes('chicago')
      ? 'Chicago'
      : lower.includes('denver')
        ? 'Denver'
        : 'New York';

    const weatherOverride = lower.includes('storm')
      ? 'storm'
      : lower.includes('rain')
        ? 'rain'
        : lower.includes('snow')
          ? 'snow'
          : 'clear';

  return {
    location,
    shipment_id: 'SHIP-1001',
    origin: '-74.0060,40.7128',
      destination: '-71.0589,42.3601',
      weather_override: weatherOverride
  };
}

export function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([INITIAL_ASSISTANT_MESSAGE]);
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);

  const placeholder = useMemo(
    () => 'Message Orchestrator AI... (e.g., Reroute shipment if severe weather is forecast)',
    []
  );

  async function sendPrompt(rawPrompt: string) {
    const nextPrompt = rawPrompt.trim();
    if (!nextPrompt || loading) {
      return;
    }

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      text: nextPrompt
    };

    setMessages((prev) => [...prev, userMessage]);
    setPrompt('');
    setLoading(true);

    try {
      const response = await executeWorkflow(nextPrompt, buildContext(nextPrompt));
      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        text: buildAssistantMessage(response)
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      const message = error instanceof Error ? error.message : 'I could not process that request right now.';
      const assistantMessage: ChatMessage = {
        id: `assistant-error-${Date.now()}`,
        role: 'assistant',
        text: `I could not execute that workflow.\n\nError: ${message}`
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await sendPrompt(prompt);
  }

  return (
    <main className="relative overflow-hidden px-4 py-6 md:px-8 xl:px-12">
      <div className="pointer-events-none absolute inset-0 bg-grid bg-[size:20px_20px] opacity-10" />

      <section className="relative mx-auto flex h-[calc(100vh-130px)] w-full max-w-[1400px] flex-col overflow-hidden rounded-3xl border border-white/10 bg-[#07101acc] shadow-panel backdrop-blur-xl">
        <header className="border-b border-white/10 px-5 py-4 md:px-6">
          <p className="text-xs uppercase tracking-[0.3em] text-citrus">Orchestrator Chat</p>
          <h1 className="mt-2 text-2xl font-semibold text-white md:text-3xl">Ask anything. Get executable API answers.</h1>
        </header>

        <div className="flex-1 space-y-4 overflow-y-auto px-4 py-5 md:px-6">
          {messages.map((message) => (
            <article
              key={message.id}
              className={`max-w-[92%] rounded-3xl border px-4 py-3 text-sm leading-7 md:max-w-[80%] ${
                message.role === 'user'
                  ? 'ml-auto border-citrus/35 bg-citrus/15 text-white'
                  : 'mr-auto border-white/10 bg-white/5 text-mist'
              }`}
            >
              <p className="mb-2 text-[11px] uppercase tracking-[0.24em] text-mist/55">
                {message.role === 'user' ? 'You' : 'Assistant'}
              </p>
              <pre className="whitespace-pre-wrap font-sans">{message.text}</pre>
              {message.meta ? <p className="mt-2 text-xs text-mist/55">{message.meta}</p> : null}
            </article>
          ))}

          {loading ? (
            <article className="mr-auto max-w-[80%] rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-mist">
              <p className="text-[11px] uppercase tracking-[0.24em] text-mist/55">Assistant</p>
              <p className="mt-2">Thinking through your workflow...</p>
            </article>
          ) : null}
        </div>

        <footer className="border-t border-white/10 px-4 py-4 md:px-6">
          <div className="mb-3 flex flex-wrap gap-2">
            {SUGGESTIONS.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => {
                  void sendPrompt(item);
                }}
                disabled={loading}
                className="rounded-full border border-white/15 bg-white/5 px-3 py-1 text-xs text-mist/85 transition hover:border-citrus/45 hover:text-citrus disabled:opacity-50"
              >
                {item}
              </button>
            ))}
          </div>

          <form className="flex items-end gap-3" onSubmit={handleSubmit}>
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              placeholder={placeholder}
              rows={3}
              className="w-full resize-none rounded-2xl border border-white/10 bg-night/70 px-4 py-3 text-sm text-white outline-none transition focus:border-citrus/65"
            />
            <button
              type="submit"
              disabled={loading || !prompt.trim()}
              className="rounded-2xl bg-gradient-to-r from-citrus via-ember to-tide px-5 py-3 text-sm font-semibold text-night transition hover:scale-[1.01] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? 'Sending...' : 'Send'}
            </button>
          </form>
        </footer>
      </section>
    </main>
  );
}
