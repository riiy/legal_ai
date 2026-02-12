import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './contexts/AuthContext';
import { CasesProvider } from './contexts/CasesContext';
import { LawyerAuthProvider } from './contexts/LawyerAuthContext';
import { AdminAuthProvider } from './contexts/AdminAuthContext';
import { UserAppWithAuth } from './features/user/UserAppWithAuth';
import { LawyerAppWithAuth } from './features/lawyer/LawyerAppWithAuth';
import { AdminAppWithAuth } from './features/admin/AdminAppWithAuth';
import { Toaster } from './components/ui/sonner';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      retry: 1,
    },
  },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          {/* Admin Routes */}
          <Route
            path="/admin/*"
            element={
              <AdminAuthProvider>
                <AdminAppWithAuth />
              </AdminAuthProvider>
            }
          />

          {/* Lawyer Routes */}
          <Route
            path="/lawyer/*"
            element={
              <LawyerAuthProvider>
                <LawyerAppWithAuth />
              </LawyerAuthProvider>
            }
          />

          {/* User/Default Routes */}
          <Route
            path="/*"
            element={
              <AuthProvider>
                <CasesProvider>
                  <UserAppWithAuth />
                </CasesProvider>
              </AuthProvider>
            }
          />
        </Routes>
        <Toaster />
      </BrowserRouter>
    </QueryClientProvider>
  );
}
