import { useState } from 'react';
import { Radio, Route as RouteIcon } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import DeliveryOperationsTable from '../components/dashboard/DeliveryOperationsTable';

const DELIVERY_STATUSES = ['ALL', 'IN_TRANSIT', 'LOADING', 'DELIVERED'];

export default function DeliveriesPage() {
  const { overview, deliveries, loading, error, searchQuery, refreshAll } = useOperations();
  const [statusFilter, setStatusFilter] = useState('ALL');

  if (loading && deliveries.length === 0) return <LoadingState />;
  if (error && deliveries.length === 0) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  const q = searchQuery.trim().toLowerCase();
  const filtered = deliveries.filter((d) => {
    const matchStatus = statusFilter === 'ALL' || d.status === statusFilter;
    const matchQuery =
      !q ||
      d.order_id.toLowerCase().includes(q) ||
      d.destination.toLowerCase().includes(q) ||
      d.vehicle_name.toLowerCase().includes(q);
    return matchStatus && matchQuery;
  });

  const routes = overview?.routes || [];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <Radio className="h-5 w-5 text-cyan-400" />
            Delivery Operations &amp; Active Corridors
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Track relief dispatches, detour routes, and estimated arrival times
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          {DELIVERY_STATUSES.map((st) => (
            <button
              key={st}
              type="button"
              onClick={() => setStatusFilter(st)}
              className={`rounded-lg border px-3 py-1.5 text-[11px] font-medium transition-colors cursor-pointer ${
                statusFilter === st
                  ? 'border-cyan-500/40 bg-cyan-500/15 text-cyan-300'
                  : 'border-slate-800 bg-slate-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {st.replace(/_/g, ' ')}
            </button>
          ))}
        </div>
      </div>

      <DeliveryOperationsTable deliveries={filtered} />

      {/* Active Routes */}
      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 flex items-center gap-2">
          <RouteIcon className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-white">Computed Safe Detour Corridors</h2>
        </div>
        <div className="p-4 grid grid-cols-1 md:grid-cols-3 gap-3.5">
          {routes.map((rte) => (
            <div
              key={rte.id}
              className="rounded-lg border border-slate-800 bg-[#080f1d] p-3.5 space-y-2"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-mono text-cyan-400">{rte.vehicle_id}</span>
                <StatusBadge status={rte.status} />
              </div>
              <h3 className="text-xs font-semibold text-white">{rte.name}</h3>
              <div className="text-[11px] font-mono text-slate-400">
                {rte.distance_km} km • ETA {rte.eta_minutes} mins
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
