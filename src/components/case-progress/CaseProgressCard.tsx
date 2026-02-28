import { useState, useEffect } from 'react';
import {
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle,
  User,
  Building,
  Phone,
  MessageSquare,
} from 'lucide-react';

interface LawyerBriefInfo {
  id: string;
  name: string;
  law_firm: string;
  phone?: string | null;
  specialties?: string[] | null;
}

interface CaseProgressStatus {
  status:
    | 'pending'
    | 'accepted'
    | 'rejected'
    | 'cancelled'
    | 'completed'
    | 'in_progress';
  status_label: string;
  status_description: string;
  current_lawyer?: LawyerBriefInfo | null;
  contacted_lawyers_count: number;
  accepted_lawyers_count: number;
  milestones_count: number;
  upcoming_milestones_count: number;
  unread_notifications_count: number;
}

interface CaseProgressCardProps {
  progressStatus: CaseProgressStatus;
  onContactLawyer?: () => void;
  onViewNotifications?: () => void;
}

const statusConfig = {
  pending: {
    icon: Clock,
    color: 'text-amber-600',
    bgColor: 'bg-amber-50',
    borderColor: 'border-amber-200',
  },
  accepted: {
    icon: CheckCircle,
    color: 'text-green-600',
    bgColor: 'bg-green-50',
    borderColor: 'border-green-200',
  },
  rejected: {
    icon: XCircle,
    color: 'text-red-600',
    bgColor: 'bg-red-50',
    borderColor: 'border-red-200',
  },
  cancelled: {
    icon: AlertCircle,
    color: 'text-gray-600',
    bgColor: 'bg-gray-50',
    borderColor: 'border-gray-200',
  },
  completed: {
    icon: CheckCircle,
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    borderColor: 'border-blue-200',
  },
  in_progress: {
    icon: Clock,
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    borderColor: 'border-blue-200',
  },
};

export function CaseProgressCard({
  progressStatus,
  onContactLawyer,
  onViewNotifications,
}: CaseProgressCardProps) {
  const config = statusConfig[progressStatus.status] || statusConfig.pending;
  const StatusIcon = config.icon;

  return (
    <div
      className={`rounded-xl border ${config.borderColor} ${config.bgColor} p-6`}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className={`p-2 rounded-lg bg-white`}>
            <StatusIcon className={`w-6 h-6 ${config.color}`} />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">案件进度</h3>
            <p className="text-sm text-gray-500">
              {progressStatus.status_description}
            </p>
          </div>
        </div>
        <span
          className={`px-3 py-1 rounded-full text-sm font-medium ${config.bgColor} ${config.color} border ${config.borderColor}`}
        >
          {progressStatus.status_label}
        </span>
      </div>

      {/* Current Lawyer Info */}
      {progressStatus.current_lawyer && (
        <div className="bg-white rounded-lg p-4 mb-4 border border-gray-100">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center text-white font-semibold">
              {progressStatus.current_lawyer.name.charAt(0)}
            </div>
            <div className="flex-1">
              <h4 className="font-medium text-gray-900">
                {progressStatus.current_lawyer.name} 律师
              </h4>
              <p className="text-sm text-gray-500 flex items-center gap-1 mt-1">
                <Building className="w-3.5 h-3.5" />
                {progressStatus.current_lawyer.law_firm}
              </p>
              {progressStatus.current_lawyer.specialties &&
                progressStatus.current_lawyer.specialties.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {progressStatus.current_lawyer.specialties
                      .slice(0, 3)
                      .map((spec, idx) => (
                        <span
                          key={idx}
                          className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded"
                        >
                          {spec}
                        </span>
                      ))}
                  </div>
                )}
              {progressStatus.current_lawyer.phone && (
                <div className="flex items-center gap-1 mt-2 text-sm text-gray-600">
                  <Phone className="w-3.5 h-3.5" />
                  {progressStatus.current_lawyer.phone}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-3 gap-3 mb-4">
        <div className="bg-white rounded-lg p-3 text-center border border-gray-100">
          <div className="text-lg font-semibold text-gray-900">
            {progressStatus.contacted_lawyers_count}
          </div>
          <div className="text-xs text-gray-500">已联系律师</div>
        </div>
        <div className="bg-white rounded-lg p-3 text-center border border-gray-100">
          <div className="text-lg font-semibold text-green-600">
            {progressStatus.accepted_lawyers_count}
          </div>
          <div className="text-xs text-gray-500">已受理</div>
        </div>
        <div className="bg-white rounded-lg p-3 text-center border border-gray-100 relative">
          <div className="text-lg font-semibold text-gray-900">
            {progressStatus.milestones_count}
          </div>
          <div className="text-xs text-gray-500">里程碑</div>
          {progressStatus.upcoming_milestones_count > 0 && (
            <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
              {progressStatus.upcoming_milestones_count}
            </span>
          )}
        </div>
      </div>

      {/* Notifications */}
      {progressStatus.unread_notifications_count > 0 && (
        <button
          onClick={onViewNotifications}
          className="w-full flex items-center justify-center gap-2 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 hover:bg-red-100 transition-colors"
        >
          <AlertCircle className="w-4 h-4" />
          <span className="font-medium">
            您有 {progressStatus.unread_notifications_count} 条未读通知
          </span>
        </button>
      )}

      {/* Action Button */}
      {progressStatus.status === 'pending' && onContactLawyer && (
        <button
          onClick={onContactLawyer}
          className="w-full mt-3 flex items-center justify-center gap-2 px-4 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
        >
          <MessageSquare className="w-4 h-4" />
          继续联系其他律师
        </button>
      )}
    </div>
  );
}
