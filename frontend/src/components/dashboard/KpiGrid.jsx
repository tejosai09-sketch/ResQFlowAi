import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  Navigation,
  PackageCheck,
  Truck,
} from 'lucide-react';

export default function KpiGrid({ kpis }) {
  if (!kpis) return null;

  const cards = [
    {
      label: 'Active Emergencies',
      value: kpis.active_emergencies,
      icon: AlertTriangle,
      accent: 'text-red-400 bg-red-500/10 border-red-500/25',
      subtext: 'Hyderabad flood zones',
    },
    {
      label: 'Available Relief Supplies',
      value: Number(kpis.available_relief_supplies || 0).toLocaleString(),
      icon: PackageCheck,
      accent: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/25',
      subtext: 'Units across 4 depots',
    },
    {
      label: 'Active Vehicles',
      value: kpis.active_vehicles,
      icon: Truck,
      accent: 'text-blue-400 bg-blue-500/10 border-blue-500/25',
      subtext: 'En route, loading & ready',
    },
    {
      label: 'Pending Relief Requests',
      value: kpis.pending_relief_requests,
      icon: ClipboardList,
      accent: 'text-amber-400 bg-amber-500/10 border-amber-500/25',
      subtext: 'Awaiting dispatch',
    },
    {
      label: 'Deliveries in Progress',
      value: kpis.deliveries_in_progress,
      icon: Navigation,
      accent: 'text-cyan-300 bg-cyan-500/10 border-cyan-500/25',
      subtext: 'Active corridors',
    },
    {
      label: 'Completed Deliveries',
      value: kpis.completed_deliveries,
      icon: CheckCircle2,
      accent: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/25',
      subtext: 'Confirmed at camps',
    },
  ];

  return (
    <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3.5">
      {cards.map((card) => {
        const Icon = card.icon;
        return (
          <div
            key={card.label}
            className="rounded-xl border border-slate-800/90 bg-[#0b1322] p-4 shadow-sm hover:border-slate-700 transition-colors"
          >
            <div className="flex items-start justify-between gap-2">
              <span className="text-[11px] font-medium text-slate-400 leading-snug">
                {card.label}
              </span>
              <div className={`p-1.5 rounded-lg border ${card.accent}`}>
                <Icon className="h-4 w-4" />
              </div>
            </div>
            <div className="mt-2.5 text-2xl font-bold tracking-tight text-white">
              {card.value}
            </div>
            <p className="mt-1 text-[11px] text-slate-500">{card.subtext}</p>
          </div>
        );
      })}
    </section>
  );
}
