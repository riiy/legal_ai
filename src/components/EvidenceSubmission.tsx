import { useState } from 'react';
import {
  Upload,
  FileText,
  Image,
  Video,
  File,
  X,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';

interface Evidence {
  id: string;
  name: string;
  type: string;
  file?: File;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface EvidenceSubmissionProps {
  evidence: Evidence[];
  conversation: Message[];
  onUpdateEvidence: (evidence: Evidence[]) => void;
  onNext: () => void;
  onPrev: () => void;
}

export function EvidenceSubmission({
  evidence,
  conversation,
  onUpdateEvidence,
  onNext,
  onPrev,
}: EvidenceSubmissionProps) {
  const [dragActive, setDragActive] = useState(false);

  // Generate suggested evidence based on conversation
  const getSuggestedEvidence = (): string[] => {
    const conversationText = conversation
      .map((m) => m.content)
      .join(' ')
      .toLowerCase();

    const suggestions: string[] = [];

    if (conversationText.includes('健身房') || conversationText.includes('摔伤')) {
      suggestions.push(
        '事故现场照片',
        '医疗记录和诊断证明',
        '医疗费用发票',
        '健身房会员合同',
        '事故发生时的监控视频（如有）',
        '证人证言或联系方式'
      );
    } else if (conversationText.includes('房东') || conversationText.includes('押金')) {
      suggestions.push(
        '租赁合同',
        '入住时房屋状况照片',
        '退租时房屋状况照片',
        '押金支付凭证',
        '与房东的聊天记录',
        '物业验收单据'
      );
    } else if (conversationText.includes('工伤')) {
      suggestions.push(
        '劳动合同',
        '工伤事故报告',
        '医疗记录',
        '工资条或银行流水',
        '社保缴纳记录',
        '证人证言'
      );
    } else {
      suggestions.push(
        '相关合同或协议',
        '聊天记录截图',
        '照片或视频证据',
        '支付凭证',
        '其他相关文件'
      );
    }

    return suggestions;
  };

  const suggestedEvidence = getSuggestedEvidence();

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
      {/* Suggested Evidence Checklist */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-start gap-3 mb-4">
          <AlertCircle className="w-6 h-6 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <h2 className="font-semibold text-gray-900">建议准备的证据清单</h2>
            <p className="text-sm text-gray-600 mt-1">
              根据您的案情，以下证据将有助于案件分析
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {suggestedEvidence.map((item, index) => {
            const hasEvidence = evidence.some((e) =>
              e.name.toLowerCase().includes(item.substring(0, 3).toLowerCase())
            );
            return (
              <div
                key={index}
                className={`flex items-center gap-3 p-3 rounded-lg border ${
                  hasEvidence
                    ? 'bg-green-50 border-green-200'
                    : 'bg-gray-50 border-gray-200'
                }`}
              >
                <CheckCircle2
                  className={`w-5 h-5 flex-shrink-0 ${
                    hasEvidence ? 'text-green-600' : 'text-gray-300'
                  }`}
                />
                <span
                  className={`text-sm ${
                    hasEvidence ? 'text-green-900' : 'text-gray-700'
                  }`}
                >
                  {item}
                </span>
              </div>
            );
          })}
        </div>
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
