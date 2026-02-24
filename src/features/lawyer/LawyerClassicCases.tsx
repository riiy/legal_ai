import { useState, useEffect } from 'react';
import { useLawyerAuth } from '../../contexts/LawyerAuthContext';
import {
    Award,
    Plus,
    Edit2,
    Trash2,
    X,
    Save,
    Briefcase,
} from 'lucide-react';
import { toast } from 'sonner';
import { API_BASE } from '../../utils/api';

interface ClassicCase {
    id: string;
    lawyerId: string;
    title: string;
    summary: string;
    caseType: string;
    clientDemand: string;
    finalResult: string;
    created_at: string;
    updated_at: string;
}

interface ClassicCaseFormData {
    title: string;
    summary: string;
    caseType: string;
    clientDemand: string;
    finalResult: string;
}

const emptyForm: ClassicCaseFormData = {
    title: '',
    summary: '',
    caseType: '',
    clientDemand: '',
    finalResult: '',
};

export function LawyerClassicCases() {
    const { lawyer, session } = useLawyerAuth();
    const [cases, setCases] = useState<ClassicCase[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editingCase, setEditingCase] = useState<ClassicCase | null>(null);
    const [formData, setFormData] = useState<ClassicCaseFormData>(emptyForm);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const specialties = lawyer?.specialties || [];

    const getHeaders = () => ({
        'Authorization': `Bearer ${session?.access_token}`,
        'Content-Type': 'application/json',
    });

    // Fetch classic cases
    const fetchCases = async () => {
        if (!session) return;
        try {
            setIsLoading(true);
            const response = await fetch(`${API_BASE}/api/lawyer/classic-cases`, {
                headers: getHeaders(),
            });
            if (!response.ok) throw new Error('获取经典案例失败');
            const data = await response.json();
            setCases(data);
        } catch (error) {
            console.error('Failed to fetch classic cases:', error);
            toast.error('获取经典案例失败');
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        if (session) {
            fetchCases();
        }
    }, [session]);

    const handleOpenCreate = () => {
        setEditingCase(null);
        setFormData(emptyForm);
        setShowModal(true);
    };

    const handleOpenEdit = (caseItem: ClassicCase) => {
        setEditingCase(caseItem);
        setFormData({
            title: caseItem.title,
            summary: caseItem.summary,
            caseType: caseItem.caseType,
            clientDemand: caseItem.clientDemand,
            finalResult: caseItem.finalResult,
        });
        setShowModal(true);
    };

    const handleClose = () => {
        setShowModal(false);
        setEditingCase(null);
        setFormData(emptyForm);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!formData.title || !formData.summary || !formData.caseType || !formData.clientDemand || !formData.finalResult) {
            toast.error('请填写所有必填字段');
            return;
        }

        try {
            setIsSubmitting(true);
            const url = editingCase
                ? `${API_BASE}/api/lawyer/classic-cases/${editingCase.id}`
                : `${API_BASE}/api/lawyer/classic-cases`;
            const method = editingCase ? 'PUT' : 'POST';

            const response = await fetch(url, {
                method,
                headers: getHeaders(),
                body: JSON.stringify(formData),
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || '操作失败');
            }

            toast.success(editingCase ? '案例更新成功' : '案例创建成功');
            handleClose();
            fetchCases();
        } catch (error: any) {
            const message = error.message || '操作失败';
            toast.error(message);
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleDelete = async (caseId: string) => {
        if (!confirm('确定要删除这个经典案例吗？')) return;

        try {
            const response = await fetch(`${API_BASE}/api/lawyer/classic-cases/${caseId}`, {
                method: 'DELETE',
                headers: getHeaders(),
            });
            if (!response.ok) throw new Error('删除失败');
            toast.success('案例已删除');
            fetchCases();
        } catch (error) {
            toast.error('删除失败');
        }
    };

    if (isLoading) {
        return (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <div className="animate-pulse space-y-4">
                    <div className="h-6 bg-gray-200 rounded w-1/3"></div>
                    <div className="h-32 bg-gray-200 rounded"></div>
                </div>
            </div>
        );
    }

    return (
        <>
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <div className="p-6 border-b border-gray-200 flex items-center justify-between">
                    <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                        <Award className="w-5 h-5 text-indigo-600" />
                        经典案例
                    </h3>
                    <button
                        onClick={handleOpenCreate}
                        className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm font-medium"
                    >
                        <Plus className="w-4 h-4" />
                        添加案例
                    </button>
                </div>

                {cases.length === 0 ? (
                    <div className="p-12 text-center">
                        <Briefcase className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                        <p className="text-gray-500 mb-4">暂无经典案例</p>
                        <button
                            onClick={handleOpenCreate}
                            className="text-indigo-600 hover:text-indigo-700 text-sm font-medium"
                        >
                            添加您的第一个经典案例
                        </button>
                    </div>
                ) : (
                    <div className="divide-y divide-gray-200">
                        {cases.map((caseItem) => (
                            <div key={caseItem.id} className="p-6 hover:bg-gray-50 transition-colors">
                                <div className="flex items-start justify-between mb-3">
                                    <div className="flex-1">
                                        <div className="flex items-center gap-3 mb-2">
                                            <h4 className="font-medium text-gray-900">{caseItem.title}</h4>
                                            <span className="text-xs bg-indigo-100 text-indigo-700 px-2 py-1 rounded">
                                                {caseItem.caseType}
                                            </span>
                                        </div>
                                        <p className="text-sm text-gray-600 mb-3 line-clamp-2">{caseItem.summary}</p>
                                        <div className="space-y-2">
                                            <div className="flex items-start gap-2">
                                                <span className="text-xs text-gray-500 font-medium min-w-[60px]">客户诉求:</span>
                                                <span className="text-sm text-gray-700 line-clamp-2">{caseItem.clientDemand}</span>
                                            </div>
                                            <div className="flex items-start gap-2">
                                                <span className="text-xs text-gray-500 font-medium min-w-[60px]">最终结果:</span>
                                                <span className="text-sm text-green-700 font-medium line-clamp-2">{caseItem.finalResult}</span>
                                            </div>
                                        </div>
                                    </div>
                                    <div className="flex items-center gap-2 ml-4">
                                        <button
                                            onClick={() => handleOpenEdit(caseItem)}
                                            className="p-2 text-gray-500 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors"
                                            title="编辑"
                                        >
                                            <Edit2 className="w-4 h-4" />
                                        </button>
                                        <button
                                            onClick={() => handleDelete(caseItem.id)}
                                            className="p-2 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                                            title="删除"
                                        >
                                            <Trash2 className="w-4 h-4" />
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Modal for Create/Edit */}
            {showModal && (
                <div
                    className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-6"
                    onClick={handleClose}
                >
                    <div
                        className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="p-6 border-b border-gray-200 flex items-center justify-between">
                            <h3 className="text-xl font-semibold text-gray-900">
                                {editingCase ? '编辑经典案例' : '添加经典案例'}
                            </h3>
                            <button
                                onClick={handleClose}
                                className="text-gray-500 hover:text-gray-700"
                            >
                                <X className="w-6 h-6" />
                            </button>
                        </div>
                        <form onSubmit={handleSubmit} className="p-6 space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    案例标题 <span className="text-red-500">*</span>
                                </label>
                                <input
                                    type="text"
                                    value={formData.title}
                                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    placeholder="例如：离婚财产分割纠纷案"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    案例类型 <span className="text-red-500">*</span>
                                </label>
                                <select
                                    value={formData.caseType}
                                    onChange={(e) => setFormData({ ...formData, caseType: e.target.value })}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                >
                                    <option value="">请选择案例类型</option>
                                    {specialties.map((specialty) => (
                                        <option key={specialty} value={specialty}>
                                            {specialty}
                                        </option>
                                    ))}
                                </select>
                                {specialties.length === 0 && (
                                    <p className="text-xs text-yellow-600 mt-1">
                                        请先在个人资料中设置您的专业领域
                                    </p>
                                )}
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    案例简介 <span className="text-red-500">*</span>
                                </label>
                                <textarea
                                    value={formData.summary}
                                    onChange={(e) => setFormData({ ...formData, summary: e.target.value })}
                                    rows={3}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    placeholder="简要描述案例背景和处理过程..."
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    客户诉求 <span className="text-red-500">*</span>
                                </label>
                                <textarea
                                    value={formData.clientDemand}
                                    onChange={(e) => setFormData({ ...formData, clientDemand: e.target.value })}
                                    rows={2}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    placeholder="客户希望达成的目标..."
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    最终结果 <span className="text-red-500">*</span>
                                </label>
                                <textarea
                                    value={formData.finalResult}
                                    onChange={(e) => setFormData({ ...formData, finalResult: e.target.value })}
                                    rows={2}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    placeholder="案件的处理结果..."
                                />
                            </div>

                            <div className="flex justify-end gap-3 pt-4">
                                <button
                                    type="button"
                                    onClick={handleClose}
                                    className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                                >
                                    取消
                                </button>
                                <button
                                    type="submit"
                                    disabled={isSubmitting}
                                    className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors disabled:opacity-50"
                                >
                                    <Save className="w-4 h-4" />
                                    {isSubmitting ? '保存中...' : '保存'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </>
    );
}
