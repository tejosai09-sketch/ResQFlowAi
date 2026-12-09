import { useEffect, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { OperationsProvider } from './context/OperationsContext';
import { api } from './services/api';
import CommandLayout from './layouts/CommandLayout';
import OverviewPage from './pages/OverviewPage';
import DisastersPage from './pages/DisastersPage';
import LiveMapPage from './pages/LiveMapPage';
import InventoryPage from './pages/InventoryPage';
import FleetPage from './pages/FleetPage';
import RequestsPage from './pages/RequestsPage';
import AgentsPage from './pages/AgentsPage';
import DeliveriesPage from './pages/DeliveriesPage';
import AnalyticsPage from './pages/AnalyticsPage';
import SettingsPage from './pages/SettingsPage';
import ApprovalsPage from './pages/ApprovalsPage';

export default function App() {
  const [user, setUser] = useState(null);
  const [checkingSession, setCheckingSession] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [loggingIn, setLoggingIn] = useState(false);

  useEffect(() => {
    const token = sessionStorage.getItem('resqflow_access_token');
    const expired = () => setUser(null);
    window.addEventListener('resqflow:session-expired', expired);
    if (!token) {
      setCheckingSession(false);
    } else {
      api.getCurrentUser().then(setUser).catch(() => api.logout()).finally(() => setCheckingSession(false));
    }
    return () => window.removeEventListener('resqflow:session-expired', expired);
  }, []);

  const handleLogin = async (event) => {
    event.preventDefault();
    setLoggingIn(true);
    setLoginError('');
    try {
      setUser(await api.login(email, password));
    } catch (error) {
      setLoginError(error.message || 'Sign in failed. Check your credentials and try again.');
    } finally {
      setLoggingIn(false);
    }
  };

  if (checkingSession) {
    return <main className="min-h-screen bg-[#060b14] text-slate-200 grid place-items-center" role="status">Checking secure session…</main>;
  }

  if (!user) {
    return (
      <main className="min-h-screen bg-[#060b14] text-slate-100 grid place-items-center p-4">
        <form onSubmit={handleLogin} className="w-full max-w-sm rounded-xl border border-slate-800 bg-[#0b1322] p-6 space-y-4" aria-labelledby="login-title">
          <div>
            <h1 id="login-title" className="text-xl font-bold">ResQFlow AI</h1>
            <p className="mt-1 text-sm text-slate-400">Sign in to the Hyderabad Command Centre.</p>
          </div>
          <div className="space-y-1.5">
            <label htmlFor="login-email" className="text-sm text-slate-300">Email</label>
            <input id="login-email" name="email" type="email" autoComplete="username" required value={email} onChange={(event) => setEmail(event.target.value)} className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" />
          </div>
          <div className="space-y-1.5">
            <label htmlFor="login-password" className="text-sm text-slate-300">Password</label>
            <input id="login-password" name="password" type="password" autoComplete="current-password" required value={password} onChange={(event) => setPassword(event.target.value)} className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" />
          </div>
          {loginError && <p className="text-sm text-red-300" role="alert">{loginError}</p>}
          <button type="submit" disabled={loggingIn} className="w-full rounded-lg bg-cyan-600 px-3 py-2 text-sm font-semibold text-white hover:bg-cyan-500 disabled:opacity-60 focus:outline-none focus:ring-2 focus:ring-cyan-300">
            {loggingIn ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
      </main>
    );
  }

  const logout = () => { api.logout(); setUser(null); };
  return (
    <OperationsProvider>
      <Routes>
        <Route element={<CommandLayout user={user} onLogout={logout} />}>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/disasters" element={<DisastersPage />} />
          <Route path="/map" element={<LiveMapPage />} />
          <Route path="/inventory" element={<InventoryPage />} />
          <Route path="/fleet" element={<FleetPage />} />
          <Route path="/requests" element={<RequestsPage />} />
          <Route path="/agents" element={<AgentsPage />} />
          <Route path="/deliveries" element={<DeliveriesPage />} />
          <Route path="/approvals" element={<ApprovalsPage user={user} />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </OperationsProvider>
  );
}
