import type {
  HistoricalExecution,
  RegistryResponse,
  WorkflowExecutionResponse
} from '../types/workflow';

const API_BASE = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '');
const API_TARGET_LABEL = API_BASE || 'the current frontend origin (/api and /health proxy)';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;

  try {
    response = await fetch(`${API_BASE}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(init?.headers ?? {})
      },
      ...init
    });
  } catch (caughtError) {
    const message = caughtError instanceof Error ? caughtError.message : 'Unknown network error';
    throw new Error(
      `Cannot reach backend via ${API_TARGET_LABEL}. Ensure FastAPI is running on port 8000. Original error: ${message}`
    );
  }

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function executeWorkflow(prompt: string, context: Record<string, unknown>) {
  return request<WorkflowExecutionResponse>('/api/workflows/execute', {
    method: 'POST',
    body: JSON.stringify({ prompt, context })
  });
}

export function fetchHistory() {
  return request<HistoricalExecution[]>('/api/workflows/history');
}

export function fetchRegistry() {
  return request<RegistryResponse>('/api/registry');
}

export interface HealthResponse {
  status: string;
  environment?: string;
}

export function fetchHealth() {
  return request<HealthResponse>('/health');
}
