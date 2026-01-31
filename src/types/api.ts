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

export interface CaseAnalysis {
  summary: string;
  analysis: string;
  win_rate: string;
  verdict_prediction: string;
  next_steps: string[];
  legal_field: string;
  success_justification: string[];
}

export interface Case {
  id: string;
  user_id: string;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: CaseEvidence[];
  evidence_checklist: EvidenceChecklistItem[];
  analysis: CaseAnalysis | null;
  win_rate: number | null;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface CaseListResponse {
    cases: Case[];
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
