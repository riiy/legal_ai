import { useState, useEffect } from 'react';
import { AuthProvider } from './contexts/AuthContext';
import { CasesProvider } from './contexts/CasesContext';
import { LawyerAuthProvider } from './contexts/LawyerAuthContext';
import { AdminAuthProvider } from './contexts/AdminAuthContext';
import { UserAppWithAuth } from './features/user/UserAppWithAuth';
import { LawyerAppWithAuth } from './features/lawyer/LawyerAppWithAuth';
import { AdminAppWithAuth } from './features/admin/AdminAppWithAuth';
import { Toaster } from './components/ui/sonner';

export default function App() {
  const [mode, setMode] = useState<'user' | 'lawyer' | 'admin'>('user');

  useEffect(() => {
    const handleHashChange = () => {
      if (window.location.hash === '#lawyer') {
        setMode('lawyer');
      } else if (window.location.hash === '#admin') {
        setMode('admin');
      } else {
        setMode('user');
      }
    };

    window.addEventListener('hashchange', handleHashChange);
    handleHashChange(); // Initial check

    return () => window.removeEventListener('hashchange', handleHashChange);
  }, []);

  const handleSwitchToLawyer = () => {
    window.location.hash = '#lawyer';
  };

  if (mode === 'admin') {
    return (
      <AdminAuthProvider>
        <AdminAppWithAuth />
        <Toaster />
      </AdminAuthProvider>
    );
  }

  if (mode === 'lawyer') {
    return (
      <LawyerAuthProvider>
        <LawyerAppWithAuth />
        <Toaster />
      </LawyerAuthProvider>
    );
  }

  return (
    <AuthProvider>
      <CasesProvider>
        <UserAppWithAuth onSwitchToLawyer={handleSwitchToLawyer} />
        <Toaster />
      </CasesProvider>
    </AuthProvider>
  );
}
