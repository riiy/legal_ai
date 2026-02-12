export interface CaseMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface Evidence {
  id: string;
  name: string;
  type: string;
  file?: File;
}

export interface EvidenceItem {
  item: string;
  status: 'available' | 'missing';
}

export interface Analysis {
  winRate: number;
  summary: string;
  verdict: string;
  detailedVerdict?: string;
  verdictPrediction?: string;
  legalField?: string;
  successJustification?: string[];
  nextSteps?: string[];
  analysis?: string;
}

export interface CaseData {
  id?: string;
  title?: string;
  conversation: CaseMessage[];
  evidence: Evidence[];
  evidenceChecklist?: EvidenceItem[];
  winRate?: number | null;
  analysis?: Analysis;
  createdAt?: string;
  updatedAt?: string;
  status?: 'draft' | 'analyzed' | 'completed';
  totalPointsCost?: number;
  hasComments?: boolean;
}
