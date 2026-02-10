import { ReactNode } from 'react';
import { CasesProvider } from '../contexts/CasesContext';

/**
 * Test wrapper component that provides all necessary context providers
 * for components that depend on CasesContext
 */
export function TestProviders({ children }: { children: ReactNode }) {
  return (
    <CasesProvider>
      {children}
    </CasesProvider>
  );
}

/**
 * Creates a wrapper component for use with renderHook from @testing-library/react
 *
 * @example
 * const { result } = renderHook(() => useCases(), { wrapper: createWrapper() });
 */
export function createWrapper() {
  return ({ children }: { children: ReactNode }) => (
    <TestProviders>{children}</TestProviders>
  );
}
