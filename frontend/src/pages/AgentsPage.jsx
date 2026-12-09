import { Activity, Bot, Terminal } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import AgentActivityPanel from '../components/agents/AgentActivityPanel';

export default function AgentsPage() {
  const {
    agents,
    agentLogs,
    loading,
    error,
    isSimulating,
    refreshAll,
    handleRunSimulationStep,
  } = useOperations();

  if (loading && agents.length === 0) return <LoadingState />;
  if (error && agents.length === 0) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <Bot className="h-5 w-5 text-cyan-400" />
            AI Agent Network &amp; Coordinator Logs
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Multi-agent orchestration across weather, inventory, fleet, routing, and allocation
          </p>
        </div>

        <button
          type="button"
          onClick={handleRunSimulationStep}
          disabled={isSimulating}
          className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/15 px-3.5 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/25 disabled:opacity-50 cursor-pointer"
        >
          <Activity className={`h-4 w-4 ${isSimulating ? 'animate-spin' : ''}`} />
          Run Coordinator Cycle
        </button>
      </div>

      <AgentActivityPanel agents={agents} />

      {/* Agent Execution Logs */}
      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Terminal className="h-4 w-4 text-cyan-400" />
            <h2 className="text-sm font-semibold text-white">Live Agent Execution Logs</h2>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            {agentLogs.length} Entries
          </span>
        </div>

        {agentLogs.length === 0 ? (
          <div className="p-4">
            <EmptyState title="No execution logs yet" />
          </div>
        ) : (
          <div className="divide-y divide-slate-800/60 max-h-[380px] overflow-y-auto">
            {agentLogs.map((log) => (
              <div
                key={log.id}
                className="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2 hover:bg-slate-900/40 text-xs"
              >
                <div className="flex items-start sm:items-center gap-2.5 min-w-0">
                  <StatusBadge status={log.level} />
                  <span className="font-semibold text-cyan-300 shrink-0">
                    {log.agent}
                  </span>
                  <span className="text-slate-300 truncate sm:whitespace-normal">
                    {log.message}
                  </span>
                </div>
                <span className="text-[11px] font-mono text-slate-500 shrink-0">
                  {log.timestamp}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
