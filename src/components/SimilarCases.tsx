import { useEffect, useState } from 'react';
import { useSimilarCases, SimilarCase } from '../hooks/useSimilarCases';
import {
    BookOpen,
    ChevronDown,
    ChevronUp,
    Scale,
    Search,
    Book,
    Gavel,
    Calendar,
    Building2,
    Tag
} from 'lucide-react';
import { cn } from '../utils/cn'; // Assuming utils/cn exists or I'll implement inline helper

interface SimilarCasesProps {
    query: string;
    caseType?: string;
}

export function SimilarCases({ query, caseType }: SimilarCasesProps) {
    const { searchSimilarCases, loading, error } = useSimilarCases();
    const [cases, setCases] = useState<SimilarCase[]>([]);
    const [expandedId, setExpandedId] = useState<string | null>(null);

    useEffect(() => {
        if (query) {
            searchSimilarCases(query, { caseType }).then(setCases);
        }
    }, [query, caseType, searchSimilarCases]);

    const toggleExpand = (id: string) => {
        setExpandedId(expandedId === id ? null : id);
    };

    if (loading) {
        return (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 animate-pulse">
                <div className="flex items-center gap-2 mb-4">
                    <BookOpen className="w-6 h-6 text-gray-300" />
                    <div className="h-6 w-32 bg-gray-200 rounded"></div>
                </div>
                <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="h-24 bg-gray-100 rounded-lg"></div>
                    ))}
                </div>
            </div>
        );
    }

    if (error) {
        return null; // Fail silently or show error? For now silent as it's an auxiliary feature
    }

    if (cases.length === 0) {
        return null;
    }

    return (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <div className="flex items-center gap-2 mb-6">
                <BookOpen className="w-6 h-6 text-blue-600" />
                <h2 className="font-semibold text-gray-900 text-lg">相似案例参考</h2>
                <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded-full">
                    AI智能匹配
                </span>
            </div>

            <div className="space-y-4">
                {cases.map((item) => (
                    <div
                        key={item.id}
                        className={cn(
                            "border rounded-lg transition-all duration-200 overflow-hidden",
                            expandedId === item.id ? "border-blue-200 shadow-md ring-1 ring-blue-100" : "border-gray-200 hover:border-blue-200 hover:bg-blue-50/10"
                        )}
                    >
                        {/* Header / Summary Card */}
                        <div
                            className="p-4 cursor-pointer"
                            onClick={() => toggleExpand(item.id)}
                        >
                            <div className="flex justify-between items-start gap-4">
                                <div className="flex-1">
                                    <h3 className="font-medium text-gray-900 mb-2 leading-snug">
                                        {item.title}
                                    </h3>
                                    <div className="flex flex-wrap items-center gap-3 text-xs text-gray-500 mb-2">
                                        <div className="flex items-center gap-1">
                                            <Scale className="w-3.5 h-3.5" />
                                            <span>{item.caseNumber}</span>
                                        </div>
                                        {item.courtName && (
                                            <div className="flex items-center gap-1">
                                                <Building2 className="w-3.5 h-3.5" />
                                                <span>{item.courtName}</span>
                                            </div>
                                        )}
                                        {item.judgmentDate && (
                                            <div className="flex items-center gap-1">
                                                <Calendar className="w-3.5 h-3.5" />
                                                <span>{item.judgmentDate}</span>
                                            </div>
                                        )}
                                        <span className="px-1.5 py-0.5 bg-blue-50 text-blue-600 rounded">
                                            相似度 {Math.round(item.similarityScore * 100)}%
                                        </span>
                                    </div>

                                    {/* Tags */}
                                    <div className="flex flex-wrap gap-1.5">
                                        {item.keywords.slice(0, 4).map((keyword, idx) => (
                                            <span key={idx} className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-600">
                                                <Tag className="w-3 h-3 mr-1" />
                                                {keyword}
                                            </span>
                                        ))}
                                    </div>
                                </div>

                                <button
                                    className="text-gray-400 hover:text-blue-600 transition-colors mt-1"
                                >
                                    {expandedId === item.id ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
                                </button>
                            </div>
                        </div>

                        {/* Expanded Details */}
                        {expandedId === item.id && (
                            <div className="border-t border-gray-100 bg-gray-50/50 p-5 space-y-4 animate-in slide-in-from-top-2 duration-200">
                                {/* Facts Summary */}
                                {item.factsSummary && (
                                    <div>
                                        <h4 className="text-sm font-semibold text-gray-900 mb-2 flex items-center gap-2">
                                            <Book className="w-4 h-4 text-blue-600" />
                                            案情摘要
                                        </h4>
                                        <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap">
                                            {item.factsSummary}
                                        </p>
                                    </div>
                                )}

                                {/* Court Opinion */}
                                {item.courtOpinion && (
                                    <div>
                                        <h4 className="text-sm font-semibold text-gray-900 mb-2 flex items-center gap-2">
                                            <Gavel className="w-4 h-4 text-blue-600" />
                                            法院观点
                                        </h4>
                                        <div className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap bg-white p-3 rounded border border-gray-200">
                                            {item.courtOpinion}
                                        </div>
                                    </div>
                                )}

                                {/* Judgment Result */}
                                {item.judgmentResult && (
                                    <div>
                                        <h4 className="text-sm font-semibold text-gray-900 mb-2">裁判结果</h4>
                                        <p className="text-sm font-medium text-gray-800 bg-blue-50/50 p-3 rounded border border-blue-100">
                                            {item.judgmentResult}
                                        </p>
                                    </div>
                                )}

                                {/* Referenced Laws */}
                                {item.legalProvisions && item.legalProvisions.length > 0 && (
                                    <div>
                                        <h4 className="text-sm font-semibold text-gray-900 mb-2">引用法条</h4>
                                        <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                                            {item.legalProvisions.map((law, idx) => (
                                                <li key={idx} className="text-xs text-gray-600 flex items-start gap-1.5 p-2 bg-white rounded border border-gray-200">
                                                    <Scale className="w-3.5 h-3.5 mt-0.5 text-blue-500 flex-shrink-0" />
                                                    <span>
                                                        <span className="font-medium text-gray-800">{law.fgmc}</span>
                                                        <span className="ml-1">{law.tkx}</span>
                                                    </span>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}

// Simple fallback for classnames util if it doesn't exist
// User should check if they have a proper cn utility
function cn(...classes: (string | undefined | null | false)[]) {
    return classes.filter(Boolean).join(' ');
}
