export interface User {
  id: string;
  email: string;
  name: string;
  createdAt: string;
  points?: number;
}

export interface Lawyer {
  id: string;
  email: string;
  name: string;
  lawFirm: string;
  licenseNumber: string;
  specialties: string[];
  phone: string;
  verified: boolean;
  location?: string;
  introduction?: string;
  createdAt: string;
  rating?: number;
  caseCount?: number;
  reviewCount?: number;
}

export interface Admin {
  id: string;
  email: string;
  name: string;
}

export interface AuthSession {
  access_token: string;
  token_type: string;
}
