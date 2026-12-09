import { useState } from 'react';
import { Gauge, Truck } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';

const STATUS_FILTERS = ['ALL', 'EN_ROUTE', 'LOADING', 'AVAILABLE'];

export default function FleetPage() {
  const { vehicles, loading, error, searchQuery, refreshAll } = useOperations();
  const [statusFilter, setStatusFilter] = useState('ALL');

  if (loading && vehicles.length === 0) return <LoadingState />;
  if (error && vehicles.length === 0) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  const q = searchQuery.trim().toLowerCase();
  const filtered = vehicles.filter((v) => {
    const matchesStatus = statusFilter === 'ALL' || v.status === statusFilter;
    const matchesQuery =
      !q ||
      v.id.toLowerCase().includes(q) ||
      v.name.toLowerCase().includes(q) ||
      v.type.toLowerCase().includes(q) ||
      v.driver.toLowerCase().includes(q);
    return matchesStatus && matchesQuery;
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <Truck className="h-5 w-5 text-cyan-400" />
            Fleet Management &amp; Vehicle Telemetry
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Simulated relief transport capacity, GPS coordinates, and dispatch assignments
          </p>
        </div>

        <div className="flex items-center gap-1.5">
          {STATUS_FILTERS.map((st) => (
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

      {filtered.length === 0 ? (
        <EmptyState title="No vehicles match filter" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filtered.map((veh) => {
            const loadPct = Math.round((veh.load_kg / (veh.capacity_kg || 1)) * 100);
            return (
              <div
                key={veh.id}
                className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4 space-y-3"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[11px] font-mono text-cyan-400">{veh.id}</span>
                    <h2 className="text-sm font-semibold text-white">{veh.name}</h2>
                    <p className="text-[11px] text-slate-400">{veh.type}</p>
                  </div>
                  <StatusBadge status={veh.status} />
                </div>

                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="text-slate-400">Payload Utilization</span>
                    <span className="font-mono text-slate-200">
                      {veh.load_kg.toLocaleString()} / {veh.capacity_kg.toLocaleString()} kg ({loadPct}%)
                    </span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-cyan-400"
                      style={{ width: `${loadPct}%` }}
                    />
                  </div>
                </div>

                <div className="pt-2 border-t border-slate-800/80 grid grid-cols-2 gap-2 text-[11px]">
                  <div>
                    <span className="text-slate-500 block">Speed</span>
                    <span className="inline-flex items-center gap-1 font-mono text-slate-200">
                      <Gauge className="h-3 w-3 text-cyan-400" />
                      {veh.speed_kmh} km/h
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Assigned Order</span>
                    <span className="font-mono text-cyan-300">
                      {veh.assigned_delivery || 'Standby'}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Driver</span>
                    <span className="text-slate-300">{veh.driver}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Position (Sim)</span>
                    <span className="font-mono text-slate-400">
                      {veh.lat.toFixed(3)}, {veh.lng.toFixed(3)}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
