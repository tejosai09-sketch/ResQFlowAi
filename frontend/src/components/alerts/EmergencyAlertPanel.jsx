import { AlertTriangle, CheckCircle2 } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { EmptyState } from '../common/StateFeedback';

export default function EmergencyAlertPanel({ alerts = [], onAcknowledge }) {
  const unacknowledged = alerts.filter((a) => !a.acknowledged).length;

  return (
    <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] flex flex-col h-full">
      <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <AlertTriangle className="h-4 w-4 text-red-400" />
          <h2 className="text-sm font-semibold text-white">Emergency Alerts</h2>
        </div>
        <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-red-500/15 text-red-300 border border-red-500/30">
          {unacknowledged} Unacked
        </span>
      </div>

      <div className="p-3.5 space-y-2.5 overflow-y-auto max-h-[460px] flex-1">
        {alerts.length === 0 ? (
          <EmptyState title="No active alerts" subtitle="All corridors nominal." />
        ) : (
          alerts.map((alert) => (
            <div
              key={alert.id}
              className={`rounded-lg border p-3 transition-colors ${
                alert.acknowledged
                  ? 'border-slate-800/80 bg-slate-900/40 opacity-80'
                  : 'border-red-500/25 bg-red-950/15'
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1.5">
                <StatusBadge status={alert.severity} />
                <span className="text-[11px] font-mono text-slate-400">
                  {alert.timestamp}
                </span>
              </div>
              <h3 className="text-xs font-semibold text-slate-100">
                {alert.location}
              </h3>
              <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">
                {alert.description}
              </p>
              <div className="mt-2.5 pt-2 border-t border-slate-800/70 flex items-center justify-between">
                <span className="text-[10px] font-mono text-slate-500">
                  {alert.id}
                </span>
                {alert.acknowledged ? (
                  <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-400">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Acknowledged
                  </span>
                ) : (
                  <button
                    type="button"
                    onClick={() => onAcknowledge?.(alert.id)}
                    className="rounded-md border border-cyan-500/40 bg-cyan-500/10 px-2.5 py-1 text-[11px] font-medium text-cyan-300 hover:bg-cyan-500/20 transition-colors cursor-pointer"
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
  );
}
