export type ExecutionStatus = 'pending' | 'success' | 'failed' | 'skipped';

export interface ReasoningEntry {
  message: string;
  category: string;
  confidence?: number | null;
}

export interface WorkflowStep {
  id: string;
  service: string;
  action: string;
  endpoint: string;
  purpose: string;
  reason: string;
  depends_on: string[];
  input_mapping: Record<string, unknown>;
  condition?: Record<string, unknown> | null;
  output_key?: string | null;
}

export interface WorkflowPlan {
  prompt: string;
  summary: string;
  reused_from_memory: boolean;
  confidence: number;
  reasoning: ReasoningEntry[];
  steps: WorkflowStep[];
}

export interface StepExecutionResult {
  id: string;
  service: string;
  action: string;
  status: ExecutionStatus;
  reason: string;
  request_payload: Record<string, unknown>;
  response_data: Record<string, unknown>;
  duration_ms: number;
}

export interface WorkflowExecutionResponse {
  execution_id: string;
  plan: WorkflowPlan;
  results: StepExecutionResult[];
  reasoning: ReasoningEntry[];
  reused_from_memory: boolean;
  started_at: string;
  completed_at: string;
}

export interface HistoricalExecution {
  execution_id: string;
  prompt: string;
  status: string;
  created_at: string;
  summary: string;
}

export interface RegistryEndpoint {
  service: string;
  operation_id: string;
  method: string;
  path: string;
  summary: string;
  tags: string[];
  parameters: string[];
}

export type RegistryResponse = Record<string, RegistryEndpoint[]>;
