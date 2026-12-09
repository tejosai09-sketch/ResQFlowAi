import { useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  Activity,
  AlertOctagon,
  BarChart3,
  Bell,
  Bot,
  CheckCircle2,
  ClipboardList,
  ClipboardCheck,
  LayoutDashboard,
  Map as MapIcon,
  Menu,
  Package,
  Pause,
  Play,
  Radio,
  Search,
  Settings,
  ShieldAlert,
  Truck,
  UserCircle2,
  Wifi,
  WifiOff,
  X,
} from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/disasters', label: 'Disaster Monitoring', icon: AlertOctagon },
  { to: '/map', label: 'Live Map', icon: MapIcon },
  { to: '/inventory', label: 'Inventory', icon: Package },
  { to: '/fleet', label: 'Fleet Management', icon: Truck },
  { to: '/requests', label: 'Relief Requests', icon: ClipboardList },
  { to: '/agents', label: 'AI Agent Network', icon: Bot },
  { to: '/deliveries', label: 'Delivery Operations', icon: Radio },
  { to: '/approvals', label: 'Human Approvals', icon: ClipboardCheck },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function CommandLayout({ user, onLogout }) {
  const {
    overview,
    connectivity,
    isSimulating,
    autoSimulate,
    searchQuery,
    setSearchQuery,
    handleSelectScenario,
    handleRunSimulationStep,
    toggleAutoSimulate,
    handleAcknowledgeAlert,
  } = useOperations();

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);

  const alerts = overview?.alerts || [];
  const unacknowledgedCount = alerts.filter((a) => !a.acknowledged).length;
  const scenarios = overview?.scenarios || [];
  const activeScenario = overview?.scenario;

  return (
    <div className="min-h-screen bg-[#060b14] text-slate-100 flex">
      {/* Mobile sidebar backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/70 backdrop-blur-xs lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Left Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-[#0a111f] border-r border-slate-800/80 flex flex-col transition-transform duration-200 lg:static lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {/* Brand */}
        <div className="h-16 px-4 flex items-center justify-between border-b border-slate-800/80">
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-lg bg-cyan-500/15 border border-cyan-500/30 flex items-center justify-center shadow-inner">
              <ShieldAlert className="h-5 w-5 text-cyan-400" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold tracking-tight text-white text-sm">
                  ResQFlow AI
                </span>
                <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
                  CMD
                </span>
              </div>
              <p className="text-[11px] text-slate-400">Emergency Logistics</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-1.5 rounded-md text-slate-400 hover:text-white hover:bg-slate-800"
            aria-label="Close navigation"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-lg text-xs font-medium transition-colors ${
                    isActive
                      ? 'bg-cyan-500/12 text-cyan-300 border border-cyan-500/30 shadow-xs'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/50 border border-transparent'
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Sidebar Footer */}
        <div className="p-3 border-t border-slate-800/80">
          <div className="rounded-lg bg-slate-900/80 border border-slate-800 p-3">
            <div className="flex items-center justify-between text-[11px]">
              <span className="text-slate-400 font-medium">Simulation Tick</span>
              <span className="font-mono text-cyan-400">
                #{overview?.simulation_tick ?? 1}
              </span>
            </div>
            <p className="text-[10px] text-slate-500 mt-1 leading-relaxed">
              Hyderabad Demo Simulation Data. All coordinates &amp; telemetry are simulated.
            </p>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Header */}
        <header className="h-16 bg-[#0a111f]/95 backdrop-blur-md border-b border-slate-800/80 px-4 lg:px-6 flex items-center justify-between gap-3 sticky top-0 z-30">
          {/* Left: Mobile Menu + Ops Status + Scenario Selector */}
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg border border-slate-800 bg-slate-900 text-slate-300 hover:text-white"
              aria-label="Open navigation"
            >
              <Menu className="h-4 w-4" />
            </button>

            <div className="hidden sm:flex items-center gap-2 px-2.5 py-1 rounded-md bg-red-500/10 border border-red-500/30">
              <span className="h-2 w-2 rounded-full bg-red-400 animate-pulse" />
              <span className="text-[11px] font-semibold uppercase tracking-wider text-red-300">
                Emergency Ops Active
              </span>
            </div>

            <div className="flex items-center gap-2 min-w-0">
              <label htmlFor="scenario-select" className="sr-only">
                Active Scenario
              </label>
              <select
                id="scenario-select"
                value={activeScenario?.id || ''}
                onChange={(e) => handleSelectScenario(e.target.value)}
                className="max-w-[210px] sm:max-w-[290px] truncate rounded-lg border border-slate-700/80 bg-slate-900 px-2.5 py-1.5 text-xs font-medium text-slate-200 focus:outline-hidden focus:border-cyan-500 cursor-pointer"
              >
                {scenarios.map((sc) => (
                  <option key={sc.id} value={sc.id}>
                    {sc.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Right: Search + Simulation Controls + Notifications + Connectivity + Profile */}
          <div className="flex items-center gap-2.5">
            {/* Search */}
            <div className="relative hidden md:block">
              <Search className="h-3.5 w-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search zones, vehicles, orders..."
                className="w-52 lg:w-64 rounded-lg border border-slate-800 bg-slate-900/90 pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder:text-slate-500 focus:outline-hidden focus:border-cyan-500"
              />
            </div>

            {/* Start / Step Simulation */}
            <button
              type="button"
              onClick={toggleAutoSimulate}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-semibold transition-colors cursor-pointer ${
                autoSimulate
                  ? 'border-amber-500/40 bg-amber-500/15 text-amber-300 hover:bg-amber-500/25'
                  : 'border-cyan-500/40 bg-cyan-500/15 text-cyan-300 hover:bg-cyan-500/25'
              }`}
              title="Toggle continuous emergency simulation loop"
            >
              {autoSimulate ? (
                <>
                  <Pause className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Pause Sim</span>
                </>
              ) : (
                <>
                  <Play className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Start Emergency Sim</span>
                </>
              )}
            </button>

            <button
              type="button"
              onClick={handleRunSimulationStep}
              disabled={isSimulating}
              className="hidden xl:inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs font-medium text-slate-300 hover:border-slate-600 hover:text-white disabled:opacity-50 cursor-pointer"
              title="Advance simulation by 1 cycle"
            >
              <Activity className={`h-3.5 w-3.5 text-cyan-400 ${isSimulating ? 'animate-spin' : ''}`} />
              <span>Step</span>
            </button>

            {/* Notifications */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setNotifOpen((prev) => !prev)}
                className="relative p-2 rounded-lg border border-slate-800 bg-slate-900 text-slate-300 hover:text-white hover:border-slate-700 cursor-pointer"
                aria-label="Notifications"
              >
                <Bell className="h-4 w-4" />
                {unacknowledgedCount > 0 && (
                  <span className="absolute -top-1 -right-1 h-4 min-w-4 px-1 rounded-full bg-red-500 text-[10px] font-bold text-white flex items-center justify-center">
                    {unacknowledgedCount}
                  </span>
                )}
              </button>

              {notifOpen && (
                <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl border border-slate-800 bg-[#0d1526] shadow-2xl z-50 overflow-hidden">
                  <div className="px-4 py-3 border-b border-slate-800 flex items-center justify-between">
                    <div>
                      <h3 className="text-xs font-semibold text-white">
                        Command Notifications
                      </h3>
                      <p className="text-[11px] text-slate-400">
                        {unacknowledgedCount} unacknowledged alert{unacknowledgedCount === 1 ? '' : 's'}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setNotifOpen(false)}
                      className="text-slate-400 hover:text-white p-1"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                  <div className="max-h-80 overflow-y-auto divide-y divide-slate-800/70">
                    {alerts.length === 0 ? (
                      <div className="p-4 text-xs text-slate-400 text-center">
                        No active notifications.
                      </div>
                    ) : (
                      alerts.map((alert) => (
                        <div key={alert.id} className="p-3.5 hover:bg-slate-900/60">
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <StatusBadge status={alert.severity} />
                            <span className="text-[10px] font-mono text-slate-500">
                              {alert.timestamp}
                            </span>
                          </div>
                          <p className="text-xs font-medium text-slate-200">
                            {alert.location}
                          </p>
                          <p className="text-[11px] text-slate-400 mt-0.5 leading-relaxed">
                            {alert.description}
                          </p>
                          <div className="mt-2 flex justify-end">
                            {alert.acknowledged ? (
                              <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400">
                                <CheckCircle2 className="h-3.5 w-3.5" />
                                Acknowledged
                              </span>
                            ) : (
                              <button
                                type="button"
                                onClick={() => handleAcknowledgeAlert(alert.id)}
                                className="rounded-md border border-cyan-500/40 bg-cyan-500/10 px-2.5 py-1 text-[11px] font-medium text-cyan-300 hover:bg-cyan-500/20 cursor-pointer"
                              >
                                Acknowledge
                              </button>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Connectivity Status */}
            <div
              className={`hidden sm:flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-[11px] font-medium ${
                connectivity === 'CONNECTED'
                  ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-400'
                  : 'border-red-500/30 bg-red-500/10 text-red-400'
              }`}
              title="Backend FastAPI connectivity"
            >
              {connectivity === 'CONNECTED' ? (
                <Wifi className="h-3.5 w-3.5" />
              ) : (
                <WifiOff className="h-3.5 w-3.5" />
              )}
              <span className="hidden lg:inline">
                {connectivity === 'CONNECTED' ? 'API Online' : 'API Offline'}
              </span>
            </div>

            <div className="flex items-center gap-1.5 pl-2 border-l border-slate-800">
              <UserCircle2 className="hidden sm:block h-6 w-6 text-slate-400" />
              <div className="hidden xl:block leading-tight">
                <p className="text-xs font-medium text-slate-200">{user?.full_name || user?.email}</p>
                <p className="text-[10px] text-slate-500">{user?.role || 'Operator'}</p>
              </div>
              <button type="button" onClick={onLogout} className="rounded-md px-2 py-1 text-[11px] text-slate-400 hover:text-white focus:outline-none focus:ring-2 focus:ring-cyan-500" aria-label="Sign out">Sign out</button>
            </div>
          </div>
        </header>

        {/* Page Body */}
        <main className="flex-1 p-4 lg:p-6 overflow-x-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
