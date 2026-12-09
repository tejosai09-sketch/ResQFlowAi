import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { BarChart3 } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';

export default function AnalyticsPage() {
  const { overview, emergencies, inventory, vehicles, loading, error, refreshAll } =
    useOperations();

  if (loading && !overview) return <LoadingState />;
  if (error && !overview) return <ErrorState message={error} onRetry={() => refreshAll(false)} />;

  const shelterData = (overview?.relief_centres || []).map((rc) => ({
    name: rc.name.split(' ')[0],
    Occupancy: rc.occupancy,
    Capacity: rc.capacity,
  }));

  const fleetData = vehicles.map((v) => ({
    name: v.id,
    Load: v.load_kg,
    Capacity: v.capacity_kg,
  }));

  const zoneImpactData = emergencies.map((e) => ({
    name: e.id,
    Population: e.affected_population,
  }));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg font-bold text-white flex items-center gap-2">
          <BarChart3 className="h-5 w-5 text-cyan-400" />
          Operational Analytics &amp; Readiness Metrics
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Simulated shelter capacity, fleet payload utilization, and zone impact telemetry
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Relief Centre Capacity */}
        <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4">
          <h2 className="text-sm font-semibold text-white mb-3">
            Relief Centre Occupancy vs Capacity
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={shelterData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="Occupancy" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Capacity" fill="#334155" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Fleet Utilization */}
        <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4">
          <h2 className="text-sm font-semibold text-white mb-3">
            Fleet Payload Utilization (kg)
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={fleetData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Bar dataKey="Load" fill="#22d3ee" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Capacity" fill="#1e293b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Zone Population Impact */}
        <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4 lg:col-span-2">
          <h2 className="text-sm font-semibold text-white mb-3">
            Estimated Affected Population by Disaster Zone (Simulated)
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={zoneImpactData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="Population" fill="#ef4444" radius={[4, 4, 0, 0]} maxBarSize={52} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="text-[11px] text-slate-500">
        Inventory categories tracked: {inventory.length} • Active scenarios:{' '}
        {(overview?.scenarios || []).length}
      </div>
    </div>
  );
}
