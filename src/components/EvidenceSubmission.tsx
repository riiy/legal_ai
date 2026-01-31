import { useState, useEffect } from 'react';
import {
  Upload,
  FileText,
  Image,
  Video,
  File,
  X,
  AlertCircle,
  Loader2,
} from 'lucide-react';
import { EvidenceChecklist } from './EvidenceChecklist';
import { useAuth } from '../contexts/AuthContext';
import { toast } from 'sonner';
import { Skeleton } from './ui/skeleton';

interface Evidence {
  id: string;
  name: string;
  type: string;
  file?: File;
}

interface EvidenceItem {
  item: string;
  status: 'available' | 'missing';
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface EvidenceSubmissionProps {
  caseId?: string;
  evidence: Evidence[];
  evidenceChecklist: EvidenceItem[];
  conversation: Message[];
  onUpdateEvidence: (evidence: Evidence[]) => void;
  onUpdateChecklist: (checklist: EvidenceItem[]) => void;
  onNext: () => void;
  onPrev: () => void;
}

export function EvidenceSubmission({
  caseId,
  evidence,
  evidenceChecklist,
  conversation,
  onUpdateEvidence,
  onUpdateChecklist,
  onNext,
  onPrev,
}: EvidenceSubmissionProps) {
  const { session } = useAuth();
  const [dragActive, setDragActive] = useState(false);
  const [isLoadingChecklist, setIsLoadingChecklist] = useState(false);

  const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

  useEffect(() => {
    if (caseId && evidenceChecklist.length === 0 && !isLoadingChecklist) {
      fetchChecklist();
    }
  }, [caseId]);

  const fetchChecklist = async () => {
    if (!caseId || !session?.access_token) return;

    setIsLoadingChecklist(true);
    try {
      const response = await fetch(`${API_BASE}/api/cases/${caseId}/evidence/analyze`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${session.access_token}`,
        },
      });

      if (!response.ok) throw new Error('Failed to fetch suggestions');
      
      const data = await response.json();
      if (data.suggestions) {
        onUpdateChecklist(data.suggestions);
      }
    } catch (error) {
      console.error('Error fetching checklist:', error);
      toast.error('获取建议证据清单失败');
    } finally {
      setIsLoadingChecklist(false);
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files);
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      handleFiles(e.target.files);
    }
  };

  const handleFiles = (files: FileList) => {
    const newEvidence: Evidence[] = [];
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      newEvidence.push({
        id: Math.random().toString(36).substr(2, 9),
        name: file.name,
        type: file.type,
        file: file,
      });
    }
    onUpdateEvidence([...evidence, ...newEvidence]);
  };

  const removeEvidence = (id: string) => {
    onUpdateEvidence(evidence.filter((e) => e.id !== id));
  };

  const getFileIcon = (type: string) => {
    if (type.startsWith('image/')) return <Image className="w-5 h-5" />;
    if (type.startsWith('video/')) return <Video className="w-5 h-5" />;
    if (type.includes('pdf')) return <FileText className="w-5 h-5" />;
    return <File className="w-5 h-5" />;
  };

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return '未知大小';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <div className="space-y-6">
      {/* Evidence Checklist Section */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-start gap-3 mb-6">
          <AlertCircle className="w-6 h-6 text-blue-600 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold text-gray-900">核对证据状态</h2>
              {isLoadingChecklist && (
                <div className="flex items-center gap-2 text-sm text-blue-600">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  AI 正在生成建议清单...
                </div>
              )}
            </div>
            <p className="text-sm text-gray-600 mt-1">
              通过拖拽来标记您目前已有的证据，这有助于我们更准确地分析案情。
            </p>
          </div>
        </div>

        {evidenceChecklist.length > 0 ? (
          <EvidenceChecklist 
            items={evidenceChecklist} 
            onUpdate={onUpdateChecklist} 
          />
        ) : isLoadingChecklist ? (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Skeleton className="h-6 w-24 mb-4" />
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
              </div>
              <div className="space-y-2">
                <Skeleton className="h-6 w-24 mb-4" />
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
                <Skeleton className="h-12 w-full" />
              </div>
            </div>
          </div>
        ) : (
          <div className="text-center py-8 bg-gray-50 rounded-lg border border-dashed border-gray-300">
            <p className="text-sm text-gray-500">正在等待案情描述以生成建议证据清单</p>
          </div>
        )}
      </div>

      {/* Upload Area */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h2 className="font-semibold text-gray-900 mb-4">上传证据文件</h2>

        <div
          className={`border-2 border-dashed rounded-xl p-12 text-center transition-colors ${
            dragActive
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-300 bg-gray-50'
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <Upload
            className={`w-12 h-12 mx-auto mb-4 ${
              dragActive ? 'text-blue-600' : 'text-gray-400'
            }`}
          />
          <p className="text-gray-700 mb-2">拖拽文件到此处，或点击选择文件</p>
          <p className="text-sm text-gray-500 mb-4">
            支持图片、PDF、视频等格式
          </p>
          <input
            type="file"
            multiple
            onChange={handleFileInput}
            className="hidden"
            id="file-upload"
          />
          <label
            htmlFor="file-upload"
            className="inline-block px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 cursor-pointer transition-colors"
          >
            选择文件
          </label>
        </div>

        {/* Uploaded Files List */}
        {evidence.length > 0 && (
          <div className="mt-6">
            <h3 className="text-sm font-medium text-gray-700 mb-3">
              已上传文件 ({evidence.length})
            </h3>
            <div className="space-y-2">
              {evidence.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200"
                >
                  <div className="text-gray-600">{getFileIcon(item.type)}</div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {item.name}
                    </p>
                    <p className="text-xs text-gray-500">
                      {formatFileSize(item.file?.size)}
                    </p>
                  </div>
                  <button
                    onClick={() => removeEvidence(item.id)}
                    className="p-1 text-gray-400 hover:text-red-600 transition-colors"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Navigation Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onPrev}
          className="px-6 py-3 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
        >
          ← 上一步
        </button>
        <button
          onClick={onNext}
          className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
        >
          继续分析案情 →
        </button>
      </div>
    </div>
  );
}
