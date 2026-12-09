import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Package } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { EmptyState } from '../common/StateFeedback';

const CORE_ITEMS = ['Drinking Water', 'Food Packets', 'Medical Kits', 'Blankets'];

export default function ResourceOverviewPanel({ inventory = [] }) {
  const coreResources = inventory.filter((item) =>
    CORE_ITEMS.includes(item.item)
  );
  const displayItems = coreResources.length > 0 ? coreResources : inventory.slice(0, 4);

  const chartData = displayItems.map((item) => ({
    name: item.item.replace('Drinking ', ''),
    pct: Math.min(100, Math.round((item.available / (item.target || 1)) * 100)),
    available: item.available,
    target: item.target,
    unit: item.unit,
  }));

  return (
    <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] flex flex-col">
      <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Package className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-white">Resource Overview</h2>
        </div>
        <span className="text-[11px] text-slate-400">Stock vs Target</span>
      </div>

      {displayItems.length === 0 ? (
        <div className="p-4">
          <EmptyState title="No inventory data" subtitle="Supplier stock feed unavailable." />
        </div>
      ) : (
        <div className="p-4 space-y-4">
          {/* Progress Indicators */}
          <div className="space-y-3">
            {displayItems.map((res) => {
              const pct = Math.min(
                100,
                Math.round((res.available / (res.target || 1)) * 100)
              );
              const barColor =
                res.status === 'LOW'
                  ? 'bg-red-500'
                  : res.status === 'MODERATE'
                  ? 'bg-amber-400'
                  : 'bg-cyan-400';

              return (
                <div key={res.id} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-slate-200">{res.item}</span>
                      <StatusBadge status={res.status} />
                    </div>
                    <span className="font-mono text-slate-300">
                      {res.available.toLocaleString()} / {res.target.toLocaleString()} {res.unit}
                    </span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-300 ${barColor}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {/* Recharts Bar Chart */}
          <div className="h-44 pt-2 border-t border-slate-800/80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis
                  dataKey="name"
                  tick={{ fill: '#94a3b8', fontSize: 11 }}
                  axisLine={{ stroke: '#1e293b' }}
                  tickLine={false}
                />
                <YAxis
                  domain={[0, 100]}
                  tick={{ fill: '#94a3b8', fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  unit="%"
                />
                <Tooltip
                  cursor={{ fill: 'rgba(56, 189, 248, 0.08)' }}
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#1e293b',
                    borderRadius: '8px',
                    fontSize: '12px',
                    color: '#e2e8f0',
                  }}
                  formatter={(value, _name, props) => [
                    `${value}% (${props.payload.available.toLocaleString()} ${props.payload.unit})`,
                    'Readiness',
                  ]}
                />
                <Bar dataKey="pct" fill="#22d3ee" radius={[4, 4, 0, 0]} maxBarSize={38} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
