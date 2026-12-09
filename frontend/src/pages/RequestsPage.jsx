import { useState } from 'react';
import { ClipboardList, Users } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';

const PRIORITIES = ['ALL', 'CRITICAL', 'HIGH', 'MEDIUM'];

export default function RequestsPage() {
  const { requests, loading, error, searchQuery, refreshAll } = useOperations();
  const [priority, setPriority] = useState('ALL');

  if (loading && requests.length === 0) return <LoadingState />;
  if (error && requests.length === 0) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  const q = searchQuery.trim().toLowerCase();
  const filtered = requests.filter((r) => {
    const matchPriority = priority === 'ALL' || r.priority === priority;
    const matchQuery =
      !q ||
      r.id.toLowerCase().includes(q) ||
      r.location.toLowerCase().includes(q) ||
      r.items.toLowerCase().includes(q);
    return matchPriority && matchQuery;
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <ClipboardList className="h-5 w-5 text-amber-400" />
            Emergency Relief Requests
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Prioritized shelter and ward supply requisitions scored by Allocation Agent
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          {PRIORITIES.map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => setPriority(p)}
              className={`rounded-lg border px-3 py-1.5 text-[11px] font-medium transition-colors cursor-pointer ${
                priority === p
                  ? 'border-cyan-500/40 bg-cyan-500/15 text-cyan-300'
                  : 'border-slate-800 bg-slate-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
        {filtered.length === 0 ? (
          <div className="p-4">
            <EmptyState title="No relief requests match filter" />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800/80 bg-slate-900/50 text-[11px] uppercase tracking-wider text-slate-400">
                  <th className="py-2.5 px-4">Request ID</th>
                  <th className="py-2.5 px-4">Location / Camp</th>
                  <th className="py-2.5 px-4">Priority</th>
                  <th className="py-2.5 px-4">Requested Supplies</th>
                  <th className="py-2.5 px-4">Affected</th>
                  <th className="py-2.5 px-4">Status</th>
                  <th className="py-2.5 px-4 text-right">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-xs">
                {filtered.map((req) => (
                  <tr key={req.id} className="hover:bg-slate-900/40">
                    <td className="py-3 px-4 font-mono font-semibold text-cyan-300">
                      {req.id}
                    </td>
                    <td className="py-3 px-4 font-medium text-white">{req.location}</td>
                    <td className="py-3 px-4">
                      <StatusBadge status={req.priority} />
                    </td>
                    <td className="py-3 px-4 text-slate-300">{req.items}</td>
                    <td className="py-3 px-4 font-mono text-amber-300">
                      <span className="inline-flex items-center gap-1">
                        <Users className="h-3 w-3" />
                        {req.people_affected.toLocaleString()}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <StatusBadge status={req.status} />
                    </td>
                    <td className="py-3 px-4 text-right font-mono text-slate-400">
                      {req.requested_at}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
