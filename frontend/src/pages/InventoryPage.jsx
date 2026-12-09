import { Package, Warehouse } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import ResourceOverviewPanel from '../components/inventory/ResourceOverviewPanel';

export default function InventoryPage() {
  const { inventory, suppliers, loading, error, searchQuery, refreshAll } = useOperations();

  if (loading && inventory.length === 0) return <LoadingState />;
  if (error && inventory.length === 0) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  const q = searchQuery.trim().toLowerCase();
  const filteredInventory = inventory.filter(
    (item) =>
      !q ||
      item.item.toLowerCase().includes(q) ||
      item.category.toLowerCase().includes(q) ||
      item.supplier_name.toLowerCase().includes(q)
  );

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg font-bold text-white flex items-center gap-2">
          <Package className="h-5 w-5 text-cyan-400" />
          Relief Inventory &amp; Regional Suppliers
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Real-time simulated stock reserves and supplier readiness across Hyderabad depots
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-7 rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">Depot Stock Ledger</h2>
            <span className="text-[11px] text-slate-400">
              {filteredInventory.length} Categories
            </span>
          </div>
          {filteredInventory.length === 0 ? (
            <div className="p-4">
              <EmptyState title="No inventory items match your search" />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800/80 bg-slate-900/50 text-[11px] uppercase tracking-wider text-slate-400">
                    <th className="py-2.5 px-4">Item</th>
                    <th className="py-2.5 px-4">Category</th>
                    <th className="py-2.5 px-4">Available</th>
                    <th className="py-2.5 px-4">Allocated</th>
                    <th className="py-2.5 px-4">Primary Depot</th>
                    <th className="py-2.5 px-4">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 text-xs">
                  {filteredInventory.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-900/40">
                      <td className="py-3 px-4 font-semibold text-white">{item.item}</td>
                      <td className="py-3 px-4 text-slate-400">{item.category}</td>
                      <td className="py-3 px-4 font-mono text-cyan-300">
                        {item.available.toLocaleString()} {item.unit}
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-300">
                        {item.allocated.toLocaleString()} {item.unit}
                      </td>
                      <td className="py-3 px-4 text-slate-300">{item.supplier_name}</td>
                      <td className="py-3 px-4">
                        <StatusBadge status={item.status} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="xl:col-span-5">
          <ResourceOverviewPanel inventory={inventory} />
        </div>
      </div>

      {/* Regional Suppliers */}
      <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Warehouse className="h-4 w-4 text-blue-400" />
            <h2 className="text-sm font-semibold text-white">Regional Suppliers</h2>
          </div>
          <span className="text-[11px] text-slate-400">{suppliers.length} Active Hubs</span>
        </div>
        <div className="p-4 grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5">
          {suppliers.map((sup) => (
            <div
              key={sup.id}
              className="rounded-lg border border-slate-800 bg-[#080f1d] p-3.5 space-y-2"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[10px] font-mono text-slate-500">{sup.id}</span>
                <StatusBadge status={sup.status} />
              </div>
              <h3 className="text-xs font-semibold text-white">{sup.name}</h3>
              <p className="text-[11px] text-slate-400">{sup.category}</p>
              <div className="pt-2 border-t border-slate-800/70 flex items-center justify-between text-[11px]">
                <span className="text-slate-500">Reliability</span>
                <span className="font-mono font-semibold text-emerald-400">
                  {sup.reliability_score}%
                </span>
              </div>
              <p className="text-[10px] text-slate-500">{sup.contact}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
