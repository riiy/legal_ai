
import { useCasesContext } from '../contexts/CasesContext';

// Re-export types so we don't break existing imports
export type { CaseData } from '../contexts/CasesContext';

// Redirect useCases to useCasesContext
export function useCases() {
  return useCasesContext();
}
