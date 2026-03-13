import { useQuery } from '@tanstack/react-query';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';

// ── Types ────────────────────────────────────────────────────────────────

export interface MetricsGroup {
  prompt_type: string;
  prompt_version: string;
  total_requests: number;
  success_rate: number;
  avg_latency_ms: number;
  total_tokens: number;
  total_cost_usd: number;
  avg_schema_score: number;
  avg_completeness: number;
}

export interface FlusherStats {
  total_flushed: number;
  flush_errors: number;
  buffer_size: number;
  buffer_overflow_count: number;
}

export interface MetricsOverview {
  hours_back: number;
  groups: MetricsGroup[];
  flusher_stats: FlusherStats;
}

export interface TrendBucket {
  bucket: string | null;
  total: number;
  success: number;
  failed: number;
  avg_latency_ms: number;
  total_tokens: number;
  total_cost_usd: number;
}

export interface VersionComparison {
  prompt_version: string;
  sample_count: number;
  avg_latency_ms: number;
  json_success_rate: number;
  avg_schema_score: number;
  avg_completeness: number;
  avg_cost_usd: number;
  avg_tokens: number;
}

export interface ParseStats {
  prompt_type: string;
  prompt_version: string;
  total: number;
  parse_ok: number;
  repair_used: number;
  parse_failed: number;
}

export interface RecentError {
  id: string;
  prompt_type: string;
  prompt_version: string;
  error_type: string | null;
  error_message: string | null;
  latency_ms: number;
  created_at: string | null;
}

export interface QualityReport {
  hours_back: number;
  parse_stats: ParseStats[];
  recent_errors: RecentError[];
}

export interface Experiment {
  id: string;
  name: string;
  prompt_type: string;
  control_version: string;
  treatment_version: string;
  traffic_split: number;
  status: string;
  min_sample_size: number;
  start_time: string | null;
  end_time: string | null;
  conclusion: Record<string, unknown> | null;
  created_at: string | null;
}

// ── Helper ───────────────────────────────────────────────────────────────

function useAdminFetch<T>(path: string, queryKey: string[], enabled = true) {
  const { session } = useAdminAuth();
  return useQuery<T>({
    queryKey,
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/api/admin/prompt-metrics${path}`, {
        headers: { Authorization: `Bearer ${session?.access_token}` },
      });
      if (!res.ok) {
        if (res.status === 401) throw new Error('Unauthorized');
        throw new Error(`Failed to fetch ${path}`);
      }
      return res.json();
    },
    enabled: enabled && !!session?.access_token,
  });
}

// ── Hooks ────────────────────────────────────────────────────────────────

export function useMetricsOverview(hoursBack = 24) {
  return useAdminFetch<MetricsOverview>(`/overview?hours_back=${hoursBack}`, [
    'promptMetrics',
    'overview',
    String(hoursBack),
  ]);
}

export function useMetricsTrend(hoursBack = 24, promptType?: string) {
  const path = promptType
    ? `/trend?hours_back=${hoursBack}&prompt_type=${promptType}`
    : `/trend?hours_back=${hoursBack}`;

  return useAdminFetch<TrendBucket[]>(path, [
    'promptMetrics',
    'trend',
    String(hoursBack),
    promptType || 'all',
  ]);
}

export function useVersionComparison(promptType: string, daysBack = 7) {
  return useAdminFetch<VersionComparison[]>(
    `/compare?prompt_type=${promptType}&days_back=${daysBack}`,
    ['promptMetrics', 'compare', promptType, String(daysBack)],
    !!promptType,
  );
}

export function useQualityReport(hoursBack = 24, promptType?: string) {
  const path = promptType
    ? `/quality?hours_back=${hoursBack}&prompt_type=${promptType}`
    : `/quality?hours_back=${hoursBack}`;

  return useAdminFetch<QualityReport>(path, [
    'promptMetrics',
    'quality',
    String(hoursBack),
    promptType || 'all',
  ]);
}

export function useExperiments(status?: string) {
  const path = status ? `/experiments?status=${status}` : '/experiments';
  return useAdminFetch<Experiment[]>(path, [
    'promptMetrics',
    'experiments',
    status || 'all',
  ]);
}
