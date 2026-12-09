const VARIANT_STYLES = {
  CRITICAL: 'bg-red-500/15 text-red-400 border-red-500/30',
  ERROR: 'bg-red-500/15 text-red-400 border-red-500/30',
  ALERT: 'bg-red-500/15 text-red-400 border-red-500/30',
  LOW: 'bg-red-500/15 text-red-400 border-red-500/30',

  HIGH: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  WARNING: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  WARN: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  PENDING: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  LOADING: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  REROUTED: 'bg-amber-500/15 text-amber-400 border-amber-500/30',

  MODERATE: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
  MEDIUM: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
  MONITORING: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
  IN_PROGRESS: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  IN_TRANSIT: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  EN_ROUTE: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  INFO: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  DRILL: 'bg-blue-500/15 text-blue-400 border-blue-500/30',

  ACTIVE: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  OPERATIONAL: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  HEALTHY: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  AVAILABLE: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  DELIVERED: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  SUCCESS: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',

  STANDBY: 'bg-slate-500/15 text-slate-300 border-slate-600/40',
  IDLE: 'bg-slate-500/15 text-slate-300 border-slate-600/40',
};

export default function StatusBadge({ status, label, className = '' }) {
  const key = String(status || '').toUpperCase();
  const style = VARIANT_STYLES[key] || 'bg-slate-800 text-slate-300 border-slate-700';
  const text = label || String(status || 'UNKNOWN').replace(/_/g, ' ');

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 text-[11px] font-semibold tracking-wide uppercase ${style} ${className}`}
    >
      {text}
    </span>
  );
}
