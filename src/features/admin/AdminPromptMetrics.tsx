import { useState } from 'react';
import {
  Activity,
  AlertTriangle,
  Clock,
  Coins,
  CheckCircle,
  RefreshCw,
  Zap,
  TrendingUp,
  BarChart3,
  FlaskConical,
  FileWarning,
} from 'lucide-react';
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import {
  useMetricsOverview,
  useMetricsTrend,
  useVersionComparison,
  useQualityReport,
  useExperiments,
  type TrendBucket,
  type VersionComparison,
} from '../../hooks/usePromptMetrics';

// ── KPI Card ────────────────────────────────────────────────────────────

function KpiCard({
  icon,
  title,
  value,
  subtitle,
  color,
}: {
  icon: React.ReactNode;
  title: string;
  value: string | number;
  subtitle?: string;
  color: string;
}) {
  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-xl p-5 border border-white/10 hover:border-white/20 transition-colors">
      <div className="flex items-center gap-3">
        <div
          className={`w-10 h-10 ${color} rounded-lg flex items-center justify-center`}
        >
          {icon}
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-2xl font-bold text-white truncate">{value}</p>
          <p className="text-xs text-gray-400">{title}</p>
        </div>
      </div>
      {subtitle && (
        <p className="text-xs text-gray-500 mt-2 truncate">{subtitle}</p>
      )}
    </div>
  );
}

// ── Trend Chart ─────────────────────────────────────────────────────────

function TrendChart({ data }: { data: TrendBucket[] }) {
  const chartData = data.map(d => ({
    ...d,
    time: d.bucket
      ? new Date(d.bucket).toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit',
        })
      : '',
    cost_cents: +(d.total_cost_usd * 100).toFixed(2),
  }));

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
      <div className="flex items-center gap-3 mb-4">
        <TrendingUp className="w-5 h-5 text-purple-400" />
        <h3 className="text-lg font-semibold text-white">请求量趋势</h3>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="successGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#22c55e" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="failedGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="rgba(255,255,255,0.06)"
            />
            <XAxis
              dataKey="time"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(15,23,42,0.95)',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '8px',
                color: '#fff',
                fontSize: 12,
              }}
            />
            <Area
              type="monotone"
              dataKey="success"
              stroke="#22c55e"
              fill="url(#successGrad)"
              name="成功"
            />
            <Area
              type="monotone"
              dataKey="failed"
              stroke="#ef4444"
              fill="url(#failedGrad)"
              name="失败"
            />
            <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 12 }} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

// ── Cost & Token Chart ──────────────────────────────────────────────────

function CostChart({ data }: { data: TrendBucket[] }) {
  const chartData = data.map(d => ({
    time: d.bucket
      ? new Date(d.bucket).toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit',
        })
      : '',
    tokens: d.total_tokens,
    cost: +(d.total_cost_usd * 100).toFixed(2),
  }));

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
      <div className="flex items-center gap-3 mb-4">
        <Coins className="w-5 h-5 text-amber-400" />
        <h3 className="text-lg font-semibold text-white">Token 消耗 & 成本</h3>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData}>
            <CartesianGrid
              strokeDasharray="3 3"
              stroke="rgba(255,255,255,0.06)"
            />
            <XAxis
              dataKey="time"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              yAxisId="left"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              yAxisId="right"
              orientation="right"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(15,23,42,0.95)',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '8px',
                color: '#fff',
                fontSize: 12,
              }}
              formatter={(value: number, name: string) =>
                name === 'cost'
                  ? [`${value.toFixed(2)}¢`, '成本(美分)']
                  : [value.toLocaleString(), 'Tokens']
              }
            />
            <Bar
              yAxisId="left"
              dataKey="tokens"
              fill="#8b5cf6"
              radius={[4, 4, 0, 0]}
              name="tokens"
              opacity={0.8}
            />
            <Bar
              yAxisId="right"
              dataKey="cost"
              fill="#f59e0b"
              radius={[4, 4, 0, 0]}
              name="cost"
              opacity={0.8}
            />
            <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 12 }} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

// ── Version Comparison Radar ────────────────────────────────────────────

function VersionRadar({
  data,
  promptType,
}: {
  data: VersionComparison[];
  promptType: string;
}) {
  if (data.length < 2) {
    return (
      <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
        <div className="flex items-center gap-3 mb-4">
          <BarChart3 className="w-5 h-5 text-cyan-400" />
          <h3 className="text-lg font-semibold text-white">版本对比</h3>
        </div>
        <p className="text-gray-400 text-sm text-center py-8">
          需要至少 2 个版本的数据才能进行对比
        </p>
      </div>
    );
  }

  // Normalize metrics to 0-100 scale for radar
  const maxLatency = Math.max(...data.map(d => d.avg_latency_ms)) || 1;
  const maxTokens = Math.max(...data.map(d => d.avg_tokens)) || 1;

  const radarData = [
    {
      metric: 'JSON成功率',
      ...Object.fromEntries(
        data.map(d => [d.prompt_version, d.json_success_rate * 100]),
      ),
    },
    {
      metric: 'Schema得分',
      ...Object.fromEntries(
        data.map(d => [d.prompt_version, d.avg_schema_score]),
      ),
    },
    {
      metric: '完整度',
      ...Object.fromEntries(
        data.map(d => [d.prompt_version, d.avg_completeness * 100]),
      ),
    },
    {
      metric: '速度',
      ...Object.fromEntries(
        data.map(d => [
          d.prompt_version,
          (1 - d.avg_latency_ms / maxLatency) * 100,
        ]),
      ),
    },
    {
      metric: 'Token效率',
      ...Object.fromEntries(
        data.map(d => [d.prompt_version, (1 - d.avg_tokens / maxTokens) * 100]),
      ),
    },
  ];

  const colors = ['#8b5cf6', '#22c55e', '#f59e0b', '#3b82f6', '#ec4899'];

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
      <div className="flex items-center gap-3 mb-4">
        <BarChart3 className="w-5 h-5 text-cyan-400" />
        <h3 className="text-lg font-semibold text-white">
          版本对比 — {promptType}
        </h3>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={radarData}>
            <PolarGrid stroke="rgba(255,255,255,0.1)" />
            <PolarAngleAxis
              dataKey="metric"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
            />
            <PolarRadiusAxis tick={false} domain={[0, 100]} axisLine={false} />
            {data.map((d, i) => (
              <Radar
                key={d.prompt_version}
                name={d.prompt_version}
                dataKey={d.prompt_version}
                stroke={colors[i % colors.length]}
                fill={colors[i % colors.length]}
                fillOpacity={0.15}
              />
            ))}
            <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 12 }} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(15,23,42,0.95)',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '8px',
                color: '#fff',
                fontSize: 12,
              }}
            />
          </RadarChart>
        </ResponsiveContainer>
      </div>
      {/* Version stats table */}
      <div className="mt-4 overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="text-gray-400 border-b border-white/10">
              <th className="text-left py-2 px-2">版本</th>
              <th className="text-right py-2 px-2">样本</th>
              <th className="text-right py-2 px-2">延迟(ms)</th>
              <th className="text-right py-2 px-2">成功率</th>
              <th className="text-right py-2 px-2">成本(¢)</th>
            </tr>
          </thead>
          <tbody>
            {data.map(d => (
              <tr
                key={d.prompt_version}
                className="text-gray-300 border-b border-white/5"
              >
                <td className="py-2 px-2 font-mono text-purple-300">
                  {d.prompt_version}
                </td>
                <td className="text-right py-2 px-2">{d.sample_count}</td>
                <td className="text-right py-2 px-2">
                  {d.avg_latency_ms.toFixed(0)}
                </td>
                <td className="text-right py-2 px-2">
                  {(d.json_success_rate * 100).toFixed(1)}%
                </td>
                <td className="text-right py-2 px-2">
                  {(d.avg_cost_usd * 100).toFixed(3)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ── Quality Report ──────────────────────────────────────────────────────

function QualityPanel({
  hoursBack,
  promptType,
}: {
  hoursBack: number;
  promptType?: string;
}) {
  const { data: quality, isLoading } = useQualityReport(hoursBack, promptType);

  if (isLoading || !quality) {
    return (
      <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
        <div className="flex items-center justify-center py-8">
          <RefreshCw className="w-5 h-5 text-purple-400 animate-spin" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Parse Stats */}
      {quality.parse_stats.length > 0 && (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
          <div className="flex items-center gap-3 mb-4">
            <CheckCircle className="w-5 h-5 text-green-400" />
            <h3 className="text-lg font-semibold text-white">JSON 解析统计</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-400 border-b border-white/10">
                  <th className="text-left py-2 px-3">类型</th>
                  <th className="text-left py-2 px-3">版本</th>
                  <th className="text-right py-2 px-3">总数</th>
                  <th className="text-right py-2 px-3">成功</th>
                  <th className="text-right py-2 px-3">修复</th>
                  <th className="text-right py-2 px-3">失败</th>
                  <th className="text-right py-2 px-3">成功率</th>
                </tr>
              </thead>
              <tbody>
                {quality.parse_stats.map((s, i) => {
                  const rate =
                    s.total > 0
                      ? ((s.parse_ok / s.total) * 100).toFixed(1)
                      : '0.0';
                  return (
                    <tr
                      key={i}
                      className="text-gray-300 border-b border-white/5 hover:bg-white/5"
                    >
                      <td className="py-2 px-3 font-mono text-purple-300">
                        {s.prompt_type}
                      </td>
                      <td className="py-2 px-3 font-mono">
                        {s.prompt_version}
                      </td>
                      <td className="text-right py-2 px-3">{s.total}</td>
                      <td className="text-right py-2 px-3 text-green-400">
                        {s.parse_ok}
                      </td>
                      <td className="text-right py-2 px-3 text-yellow-400">
                        {s.repair_used}
                      </td>
                      <td className="text-right py-2 px-3 text-red-400">
                        {s.parse_failed}
                      </td>
                      <td className="text-right py-2 px-3">
                        <span
                          className={`font-medium ${Number(rate) >= 95 ? 'text-green-400' : Number(rate) >= 80 ? 'text-yellow-400' : 'text-red-400'}`}
                        >
                          {rate}%
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Recent Errors */}
      {quality.recent_errors.length > 0 && (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
          <div className="flex items-center gap-3 mb-4">
            <FileWarning className="w-5 h-5 text-red-400" />
            <h3 className="text-lg font-semibold text-white">最近错误</h3>
            <span className="text-xs bg-red-500/20 text-red-300 px-2 py-0.5 rounded-full">
              {quality.recent_errors.length}
            </span>
          </div>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {quality.recent_errors.map(err => (
              <div
                key={err.id}
                className="p-3 bg-red-500/5 border border-red-500/10 rounded-lg"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-mono text-purple-300">
                    {err.prompt_type}/{err.prompt_version}
                  </span>
                  <span className="text-xs text-gray-500">
                    {err.created_at
                      ? new Date(err.created_at).toLocaleString('zh-CN')
                      : ''}
                  </span>
                </div>
                <p className="text-xs text-red-300">
                  <span className="font-medium">{err.error_type}:</span>{' '}
                  {err.error_message?.slice(0, 200)}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Experiments Panel ───────────────────────────────────────────────────

function ExperimentsPanel() {
  const { data: experiments, isLoading } = useExperiments();

  if (isLoading) {
    return (
      <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
        <div className="flex items-center justify-center py-8">
          <RefreshCw className="w-5 h-5 text-purple-400 animate-spin" />
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
      <div className="flex items-center gap-3 mb-4">
        <FlaskConical className="w-5 h-5 text-pink-400" />
        <h3 className="text-lg font-semibold text-white">A/B 实验</h3>
      </div>
      {!experiments || experiments.length === 0 ? (
        <p className="text-gray-400 text-sm text-center py-8">暂无实验数据</p>
      ) : (
        <div className="space-y-3">
          {experiments.map(exp => (
            <div
              key={exp.id}
              className="p-4 bg-white/5 rounded-lg border border-white/5 hover:border-white/10 transition-colors"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium text-white">{exp.name}</span>
                <span
                  className={`text-xs px-2 py-0.5 rounded-full ${
                    exp.status === 'running'
                      ? 'bg-green-500/20 text-green-300'
                      : exp.status === 'completed'
                        ? 'bg-blue-500/20 text-blue-300'
                        : exp.status === 'stopped'
                          ? 'bg-gray-500/20 text-gray-300'
                          : 'bg-yellow-500/20 text-yellow-300'
                  }`}
                >
                  {exp.status}
                </span>
              </div>
              <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-400">
                <span>
                  类型:{' '}
                  <span className="text-purple-300 font-mono">
                    {exp.prompt_type}
                  </span>
                </span>
                <span>
                  对照:{' '}
                  <span className="text-cyan-300 font-mono">
                    {exp.control_version}
                  </span>
                </span>
                <span>
                  实验:{' '}
                  <span className="text-pink-300 font-mono">
                    {exp.treatment_version}
                  </span>
                </span>
                <span>流量: {(exp.traffic_split * 100).toFixed(0)}%</span>
                <span>最小样本: {exp.min_sample_size}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ── Main Dashboard ──────────────────────────────────────────────────────

export function AdminPromptMetrics() {
  const [hoursBack, setHoursBack] = useState(24);
  const [selectedType, setSelectedType] = useState<string>('');

  const { data: overview, isLoading, refetch } = useMetricsOverview(hoursBack);
  const { data: trend } = useMetricsTrend(hoursBack, selectedType || undefined);
  const { data: comparison } = useVersionComparison(
    selectedType || 'case_analysis',
    7,
  );

  // Compute totals from groups
  const totals = overview?.groups.reduce(
    (acc, g) => ({
      requests: acc.requests + g.total_requests,
      tokens: acc.tokens + g.total_tokens,
      cost: acc.cost + g.total_cost_usd,
      successSum: acc.successSum + g.success_rate * g.total_requests,
      latencySum: acc.latencySum + g.avg_latency_ms * g.total_requests,
    }),
    { requests: 0, tokens: 0, cost: 0, successSum: 0, latencySum: 0 },
  );

  const avgSuccess =
    totals && totals.requests > 0 ? totals.successSum / totals.requests : 0;
  const avgLatency =
    totals && totals.requests > 0 ? totals.latencySum / totals.requests : 0;

  // Unique prompt types for filter
  const promptTypes = [
    ...new Set(overview?.groups.map(g => g.prompt_type) || []),
  ];

  if (isLoading && !overview) {
    return (
      <div className="flex items-center justify-center py-20">
        <RefreshCw className="w-8 h-8 text-purple-400 animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Prompt 指标</h2>
          <p className="text-gray-400 text-sm">
            AI 提示词质量、性能、成本实时监控
          </p>
        </div>
        <div className="flex items-center gap-3">
          {/* Time range */}
          <select
            value={hoursBack}
            onChange={e => setHoursBack(Number(e.target.value))}
            className="bg-white/5 border border-white/10 text-gray-300 text-sm rounded-lg px-3 py-2 focus:ring-purple-500 focus:border-purple-500"
          >
            <option value={6}>6 小时</option>
            <option value={24}>24 小时</option>
            <option value={72}>3 天</option>
            <option value={168}>7 天</option>
          </select>
          {/* Prompt type filter */}
          <select
            value={selectedType}
            onChange={e => setSelectedType(e.target.value)}
            className="bg-white/5 border border-white/10 text-gray-300 text-sm rounded-lg px-3 py-2 focus:ring-purple-500 focus:border-purple-500"
          >
            <option value="">全部类型</option>
            {promptTypes.map(t => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>
          <button
            onClick={() => refetch()}
            disabled={isLoading}
            className="p-2.5 bg-white/5 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
          >
            <RefreshCw
              className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`}
            />
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          icon={<Activity className="w-5 h-5 text-blue-400" />}
          title="请求总量"
          value={totals?.requests.toLocaleString() || '0'}
          subtitle={`过去 ${hoursBack} 小时`}
          color="bg-blue-500/20"
        />
        <KpiCard
          icon={<CheckCircle className="w-5 h-5 text-green-400" />}
          title="成功率"
          value={`${(avgSuccess * 100).toFixed(1)}%`}
          subtitle={avgSuccess >= 0.95 ? '状态良好' : '需要关注'}
          color="bg-green-500/20"
        />
        <KpiCard
          icon={<Clock className="w-5 h-5 text-cyan-400" />}
          title="平均延迟"
          value={`${avgLatency.toFixed(0)}ms`}
          subtitle={avgLatency < 3000 ? '正常范围' : '偏高'}
          color="bg-cyan-500/20"
        />
        <KpiCard
          icon={<Coins className="w-5 h-5 text-amber-400" />}
          title="总成本"
          value={`$${totals?.cost.toFixed(4) || '0.0000'}`}
          subtitle={`${totals?.tokens.toLocaleString() || 0} tokens`}
          color="bg-amber-500/20"
        />
      </div>

      {/* Flusher Status */}
      {overview?.flusher_stats && (
        <div className="flex flex-wrap gap-4 text-xs text-gray-500">
          <span className="flex items-center gap-1">
            <Zap className="w-3 h-3" />
            缓冲区: {overview.flusher_stats.buffer_size} 条
          </span>
          <span>
            已刷写: {overview.flusher_stats.total_flushed.toLocaleString()}
          </span>
          {overview.flusher_stats.flush_errors > 0 && (
            <span className="text-red-400 flex items-center gap-1">
              <AlertTriangle className="w-3 h-3" />
              刷写错误: {overview.flusher_stats.flush_errors}
            </span>
          )}
        </div>
      )}

      {/* Per-type metrics table */}
      {overview && overview.groups.length > 0 && (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
          <h3 className="text-lg font-semibold text-white mb-4">
            各类型指标明细
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-400 border-b border-white/10">
                  <th className="text-left py-2 px-3">类型</th>
                  <th className="text-left py-2 px-3">版本</th>
                  <th className="text-right py-2 px-3">请求</th>
                  <th className="text-right py-2 px-3">成功率</th>
                  <th className="text-right py-2 px-3">延迟(ms)</th>
                  <th className="text-right py-2 px-3">Tokens</th>
                  <th className="text-right py-2 px-3">成本($)</th>
                  <th className="text-right py-2 px-3">Schema</th>
                </tr>
              </thead>
              <tbody>
                {overview.groups.map((g, i) => (
                  <tr
                    key={i}
                    className="text-gray-300 border-b border-white/5 hover:bg-white/5 cursor-pointer"
                    onClick={() => setSelectedType(g.prompt_type)}
                  >
                    <td className="py-2 px-3 font-mono text-purple-300">
                      {g.prompt_type}
                    </td>
                    <td className="py-2 px-3 font-mono">{g.prompt_version}</td>
                    <td className="text-right py-2 px-3">{g.total_requests}</td>
                    <td className="text-right py-2 px-3">
                      <span
                        className={
                          g.success_rate >= 0.95
                            ? 'text-green-400'
                            : g.success_rate >= 0.8
                              ? 'text-yellow-400'
                              : 'text-red-400'
                        }
                      >
                        {(g.success_rate * 100).toFixed(1)}%
                      </span>
                    </td>
                    <td className="text-right py-2 px-3">
                      {g.avg_latency_ms.toFixed(0)}
                    </td>
                    <td className="text-right py-2 px-3">
                      {g.total_tokens.toLocaleString()}
                    </td>
                    <td className="text-right py-2 px-3">
                      {g.total_cost_usd.toFixed(4)}
                    </td>
                    <td className="text-right py-2 px-3">
                      {g.avg_schema_score.toFixed(0)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Charts Row */}
      {trend && trend.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <TrendChart data={trend} />
          <CostChart data={trend} />
        </div>
      )}

      {/* Version Comparison */}
      {comparison && comparison.length > 0 && (
        <VersionRadar
          data={comparison}
          promptType={selectedType || 'case_analysis'}
        />
      )}

      {/* Quality + Experiments */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <QualityPanel
          hoursBack={hoursBack}
          promptType={selectedType || undefined}
        />
        <ExperimentsPanel />
      </div>
    </div>
  );
}
