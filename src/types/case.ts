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

export interface LogicChainItem {
  point: string;
  rule: string;
  analysis: string;
}

export interface EvidenceEvaluation {
  strengths: string[];
  weaknesses: string[];
  successJustification: string[];
}

export interface Analysis {
  title?: string;
  winRate: number;
  summary: string;
  verdict: string;
  detailedVerdict?: string;
  legalField?: string;
  disputeFocus?: string[];
  logicChain?: LogicChainItem[];
  evidenceEvaluation?: EvidenceEvaluation;
  nextSteps?: string[];
  disclaimer?: string;

  // Legacy
  successJustification?: string[];
  analysis?: string;
  verdictPrediction?: string;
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
