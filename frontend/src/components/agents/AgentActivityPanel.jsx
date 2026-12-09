import { Bot, CheckCircle2, Clock, XCircle } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { EmptyState } from '../common/StateFeedback';

export default function AgentActivityPanel({ agents = [] }) {
  return (
    <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] flex flex-col">
      <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Bot className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-white">
            AI Agent Network Activity
          </h2>
        </div>
        <span className="text-[11px] text-slate-400">
          {agents.length} Specialized Agents
        </span>
      </div>

      {agents.length === 0 ? (
        <div className="p-4">
          <EmptyState title="No agent telemetry" subtitle="Waiting for coordinator heartbeat." />
        </div>
      ) : (
        <div className="p-4 grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {agents.map((agent) => {
            const isSuccess = agent.health === 'SUCCESS';
            return (
              <div
                key={agent.id}
                className="rounded-lg border border-slate-800/90 bg-[#080f1d] p-3.5 flex flex-col justify-between hover:border-slate-700 transition-colors"
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-xs font-semibold text-white">
                        {agent.name}
                      </h3>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {agent.role}
                      </p>
                    </div>
                    <StatusBadge status={agent.status} />
                  </div>

                  <p className="text-[11px] text-slate-300 mt-2.5 leading-relaxed">
                    <span className="text-slate-500 font-medium">Activity: </span>
                    {agent.current_activity}
                  </p>
                  <p className="text-[11px] text-cyan-300/90 mt-1.5 leading-relaxed">
                    <span className="text-slate-500 font-medium">Output: </span>
                    {agent.latest_output}
                  </p>
                </div>

                <div className="mt-3 pt-2.5 border-t border-slate-800/80 flex items-center justify-between text-[11px]">
                  <span className="inline-flex items-center gap-1 text-slate-400 font-mono">
                    <Clock className="h-3 w-3 text-slate-500" />
                    {agent.last_execution}
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 font-medium ${
                      isSuccess ? 'text-emerald-400' : 'text-red-400'
                    }`}
                  >
                    {isSuccess ? (
                      <CheckCircle2 className="h-3.5 w-3.5" />
                    ) : (
                      <XCircle className="h-3.5 w-3.5" />
                    )}
                    {agent.health}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
