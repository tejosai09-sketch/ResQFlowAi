import { Radio } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';
import { EmptyState } from '../common/StateFeedback';

export default function DeliveryOperationsTable({ deliveries = [] }) {
  return (
    <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] flex flex-col overflow-hidden">
      <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Radio className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-white">Delivery Operations</h2>
        </div>
        <span className="text-[11px] text-slate-400">
          {deliveries.length} Active &amp; Recent Dispatches
        </span>
      </div>

      {deliveries.length === 0 ? (
        <div className="p-4">
          <EmptyState title="No deliveries scheduled" subtitle="No active relief dispatches." />
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800/80 bg-slate-900/50 text-[11px] uppercase tracking-wider text-slate-400">
                <th className="py-2.5 px-4 font-medium">Order ID</th>
                <th className="py-2.5 px-4 font-medium">Destination</th>
                <th className="py-2.5 px-4 font-medium">Assigned Vehicle</th>
                <th className="py-2.5 px-4 font-medium">Supplies</th>
                <th className="py-2.5 px-4 font-medium">Status</th>
                <th className="py-2.5 px-4 font-medium text-right">Est. Delivery</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-xs">
              {deliveries.map((dlv) => (
                <tr key={dlv.order_id} className="hover:bg-slate-900/40 transition-colors">
                  <td className="py-3 px-4 font-mono font-semibold text-cyan-300">
                    {dlv.order_id}
                  </td>
                  <td className="py-3 px-4 text-slate-200 font-medium">
                    {dlv.destination}
                  </td>
                  <td className="py-3 px-4 text-slate-300">
                    <span className="font-mono text-[11px] text-slate-400 mr-1.5">
                      {dlv.vehicle_id}
                    </span>
                    {dlv.vehicle_name}
                  </td>
                  <td className="py-3 px-4 text-slate-300">{dlv.supplies}</td>
                  <td className="py-3 px-4">
                    <StatusBadge status={dlv.status} />
                  </td>
                  <td className="py-3 px-4 text-right font-mono text-slate-300">
                    {dlv.eta}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
