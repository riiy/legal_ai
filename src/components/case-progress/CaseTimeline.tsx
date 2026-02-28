import {
  Calendar,
  CheckCircle,
  Clock,
  FileText,
  MessageSquare,
  Users,
  AlertCircle,
} from 'lucide-react';

interface Milestone {
  id: string;
  title: string;
  description?: string | null;
  milestone_type:
    | 'deadline'
    | 'hearing'
    | 'meeting'
    | 'document'
    | 'communication'
    | 'status_change'
    | 'other';
  due_date?: string | null;
  completed_at?: string | null;
  is_completed: boolean;
  created_by: 'user' | 'lawyer' | 'system';
}

interface CaseTimelineProps {
  milestones: Milestone[];
  onComplete?: (milestoneId: string) => void;
}

const typeConfig = {
  deadline: {
    icon: AlertCircle,
    color: 'text-red-600',
    bgColor: 'bg-red-50',
    label: '截止日期',
  },
  hearing: {
    icon: Calendar,
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
    label: '开庭',
  },
  meeting: {
    icon: Users,
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    label: '会议',
  },
  document: {
    icon: FileText,
    color: 'text-green-600',
    bgColor: 'bg-green-50',
    label: '文档',
  },
  communication: {
    icon: MessageSquare,
    color: 'text-indigo-600',
    bgColor: 'bg-indigo-50',
    label: '沟通',
  },
  status_change: {
    icon: CheckCircle,
    color: 'text-amber-600',
    bgColor: 'bg-amber-50',
    label: '状态变更',
  },
  other: {
    icon: Clock,
    color: 'text-gray-600',
    bgColor: 'bg-gray-50',
    label: '其他',
  },
};

function formatDate(dateString: string | null | undefined): string {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function CaseTimeline({ milestones, onComplete }: CaseTimelineProps) {
  // Sort milestones by due_date (nulls last), then by created_at
  const sortedMilestones = [...milestones].sort((a, b) => {
    const aDate = a.due_date ? new Date(a.due_date).getTime() : Infinity;
    const bDate = b.due_date ? new Date(b.due_date).getTime() : Infinity;
    return aDate - bDate;
  });

  if (milestones.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-8 text-center">
        <Clock className="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">暂无里程碑记录</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="font-semibold text-gray-900 mb-6 flex items-center gap-2">
        <Calendar className="w-5 h-5 text-blue-600" />
        案件时间轴
      </h3>

      <div className="relative">
        {/* Timeline line */}
        <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200" />

        <div className="space-y-6">
          {sortedMilestones.map(milestone => {
            const config =
              typeConfig[milestone.milestone_type] || typeConfig.other;
            const TypeIcon = config.icon;
            const isUpcoming =
              milestone.due_date &&
              new Date(milestone.due_date) > new Date() &&
              !milestone.is_completed;
            const isOverdue =
              milestone.due_date &&
              new Date(milestone.due_date) < new Date() &&
              !milestone.is_completed;

            return (
              <div key={milestone.id} className="relative flex gap-4">
                {/* Icon */}
                <div
                  className={`relative z-10 w-8 h-8 rounded-full ${config.bgColor} border-2 ${isOverdue ? 'border-red-400' : 'border-white'} flex items-center justify-center flex-shrink-0`}
                >
                  <TypeIcon className={`w-4 h-4 ${config.color}`} />
                </div>

                {/* Content */}
                <div className="flex-1 pb-4 border-b border-gray-100 last:border-0">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="font-medium text-gray-900">
                        {milestone.title}
                      </h4>
                      {milestone.description && (
                        <p className="text-sm text-gray-500 mt-1">
                          {milestone.description}
                        </p>
                      )}
                    </div>
                    {milestone.is_completed && (
                      <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                    )}
                  </div>

                  <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                    {milestone.due_date && (
                      <span
                        className={`flex items-center gap-1 ${isOverdue ? 'text-red-600 font-medium' : ''}`}
                      >
                        <Calendar className="w-3.5 h-3.5" />
                        {formatDate(milestone.due_date)}
                        {isOverdue && ' (已逾期)'}
                        {isUpcoming && ' (即将到来)'}
                      </span>
                    )}
                    {milestone.completed_at && (
                      <span className="flex items-center gap-1 text-green-600">
                        <CheckCircle className="w-3.5 h-3.5" />
                        完成于 {formatDate(milestone.completed_at)}
                      </span>
                    )}
                    <span className="text-xs bg-gray-100 px-2 py-0.5 rounded">
                      {config.label}
                    </span>
                    <span className="text-xs text-gray-400">
                      {milestone.created_by === 'user'
                        ? '用户创建'
                        : milestone.created_by === 'lawyer'
                          ? '律师创建'
                          : '系统生成'}
                    </span>
                  </div>

                  {!milestone.is_completed &&
                    milestone.due_date &&
                    onComplete && (
                      <button
                        onClick={() => onComplete(milestone.id)}
                        className="mt-2 text-sm text-blue-600 hover:text-blue-700 font-medium"
                      >
                        标记为已完成
                      </button>
                    )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
