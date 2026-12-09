import { Activity, RefreshCw, Settings as SettingsIcon, ShieldCheck } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';

export default function SettingsPage() {
  const {
    overview,
    connectivity,
    autoSimulate,
    isSimulating,
    handleSelectScenario,
    handleRunSimulationStep,
    toggleAutoSimulate,
    refreshAll,
  } = useOperations();

  const scenarios = overview?.scenarios || [];
  const activeId = overview?.scenario?.id;

  return (
    <div className="space-y-5 max-w-4xl">
      <div>
        <h1 className="text-lg font-bold text-white flex items-center gap-2">
          <SettingsIcon className="h-5 w-5 text-cyan-400" />
          Command Centre Settings &amp; Simulation Controls
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Configure active Hyderabad disaster scenario, telemetry polling, and API diagnostics
        </p>
      </div>

      {/* Scenario Selector */}
      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4 space-y-3">
        <h2 className="text-sm font-semibold text-white">Active Simulation Scenario</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {scenarios.map((sc) => {
            const isSelected = sc.id === activeId;
            return (
              <button
                key={sc.id}
                type="button"
                onClick={() => handleSelectScenario(sc.id)}
                className={`text-left rounded-lg border p-3.5 transition-colors cursor-pointer ${
                  isSelected
                    ? 'border-cyan-500/50 bg-cyan-500/10'
                    : 'border-slate-800 bg-[#080f1d] hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <StatusBadge status={sc.severity} />
                  {isSelected && <StatusBadge status="ACTIVE" />}
                </div>
                <div className="text-xs font-semibold text-white">{sc.name}</div>
                <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">
                  {sc.description}
                </p>
              </button>
            );
          })}
        </div>
      </div>

      {/* Simulation & Connectivity Controls */}
      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4 space-y-4">
        <h2 className="text-sm font-semibold text-white">Telemetry &amp; Backend Diagnostics</h2>
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
          <div>
            <p className="text-xs font-medium text-slate-200">Continuous Simulation Loop</p>
            <p className="text-[11px] text-slate-400">
              Automatically advances vehicle positions and agent logs every 6 seconds
            </p>
          </div>
          <button
            type="button"
            onClick={toggleAutoSimulate}
            className={`rounded-lg border px-3.5 py-1.5 text-xs font-semibold cursor-pointer ${
              autoSimulate
                ? 'border-amber-500/40 bg-amber-500/15 text-amber-300'
                : 'border-cyan-500/40 bg-cyan-500/15 text-cyan-300'
            }`}
          >
            {autoSimulate ? 'Auto-Sim: ON' : 'Auto-Sim: OFF'}
          </button>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-xs">
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
            <span className="text-slate-300">FastAPI Backend Status:</span>
            <StatusBadge status={connectivity === 'CONNECTED' ? 'OPERATIONAL' : 'ERROR'} label={connectivity} />
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleRunSimulationStep}
              disabled={isSimulating}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-200 hover:border-slate-600 cursor-pointer"
            >
              <Activity className="h-3.5 w-3.5 text-cyan-400" />
              Step Simulation
            </button>
            <button
              type="button"
              onClick={() => refreshAll(false)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-200 hover:border-slate-600 cursor-pointer"
            >
              <RefreshCw className="h-3.5 w-3.5 text-cyan-400" />
              Sync All Endpoints
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
