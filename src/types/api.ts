// User
export interface User {
  id: string;
  email: string;
  name: string;
  isEmailVerified: boolean;
  created_at: string;
}

// Lawyer
export interface Lawyer {
  id: string;
  email: string;
  name: string;
  lawFirm: string;
  licenseNumber: string;
  phone: string;
  specialties: string[];
  experience: number;
  win_rate: number;
  location: string | null;
  introduction: string | null;
  tags: string[];
  verified: boolean;
  isEmailVerified: boolean;
  rating: number;
  review_count: number;
  case_count: number;
  created_at: string;
}

// Case
export interface CaseEvidence {
  id: string;
  name: string;
  type: string;
  url?: string;
}

export interface EvidenceChecklistItem {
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
  success_justification: string[];
}

export interface CaseAnalysis {
  title?: string;
  summary: string;
  win_rate: number;
  legal_field: string;
  dispute_focus: string[];
  logic_chain: LogicChainItem[];
  evidence_evaluation: EvidenceEvaluation;
  verdict_forecast: string;
  next_steps: string[];
  disclaimer?: string;

  // Legacy support
  analysis?: string;
  verdict_prediction?: string;
  success_justification?: string[];
}

export interface Case {
  id: string;
  user_id: string;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: CaseEvidence[];
  evidence_checklist: EvidenceChecklistItem[];
  analysis: CaseAnalysis | null;
  win_rate: number | null;
  total_points_cost: number;
  has_comments: boolean;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface CaseListResponse {
  cases: Case[];
}

// Lawyer Case Management
export interface CaseSummaryForLawyer {
  id: string;
  status: string;
  win_rate: number | null;
  total_points_cost: number;
  created_at: string;
  title: string | null;
  summary: string | null;
  detail_unlocked: boolean;
  contact_unlocked: boolean;
}

export interface CaseDetailForLawyer {
  id: string;
  status: string;
  win_rate: number | null;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: CaseEvidence[];
  analysis: CaseAnalysis | null;
  total_points_cost: number;
  created_at: string;
  updated_at: string;
  user_contact: {
    name: string;
    email: string;
  } | null;
}

export interface CaseAccessStatus {
  case_id: string;
  detail_unlocked: boolean;
  contact_unlocked: boolean;
  detail_points_cost: number;
  contact_points_cost: number;
}

export interface UnlockCaseResponse {
  success: boolean;
  points_spent: number;
  new_balance: number;
  message: string;
}

// Points
export interface PointAccount {
  balance: number;
  total_earned: number;
  total_spent: number;
}

export interface Transaction {
  id: string;
  amount: number;
  balance_after: number;
  transaction_type: string;
  reference_id?: string;
  description: string;
  created_at: string;
}

export interface InvitationCode {
  code: string;
  invitee_type: string;
  status: string;
  points_awarded: number;
  created_at: string;
}

export interface CheckinResponse {
  success: boolean;
  points_awarded: number;
  message: string;
  today_checked: boolean;
}

export interface LawyerLead {
  id: string;
  case_id: string;
  lawyer_id: string;
  user_id: string;
  status: 'new' | 'viewed' | 'unlocked';
  created_at: string;
  updated_at: string;
  case?: Case;
}

// Common Responses
export interface Session {
  access_token: string;
  token_type: string;
}

export interface AuthResponse {
  user?: User;
  lawyer?: Lawyer;
  session: Session;
}
