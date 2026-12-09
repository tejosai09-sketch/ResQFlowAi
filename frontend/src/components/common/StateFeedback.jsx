import { AlertTriangle, Inbox, Loader2, RefreshCw } from 'lucide-react';

export function LoadingState({ message = 'Synchronizing telemetry with ResQFlow AI backend...' }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-slate-800/80 bg-slate-900/50 p-10 text-center">
      <Loader2 className="h-7 w-7 animate-spin text-cyan-400 mb-3" />
      <p className="text-sm font-medium text-slate-200">{message}</p>
      <p className="text-xs text-slate-500 mt-1">Connecting to FastAPI command endpoints</p>
    </div>
  );
}

export function ErrorState({ message = 'Failed to load operational data', onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-red-500/30 bg-red-950/20 p-8 text-center">
      <AlertTriangle className="h-7 w-7 text-red-400 mb-3" />
      <p className="text-sm font-semibold text-red-300">Telemetry Connection Issue</p>
      <p className="text-xs text-slate-400 mt-1 max-w-md">{message}</p>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="mt-4 inline-flex items-center gap-2 rounded-lg border border-red-500/40 bg-red-500/15 px-3.5 py-1.5 text-xs font-medium text-red-200 hover:bg-red-500/25 transition-colors cursor-pointer"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          Retry Connection
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title = 'No records found', subtitle = 'Try adjusting your search or filter criteria.' }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-slate-800/80 bg-slate-900/40 p-8 text-center">
      <Inbox className="h-7 w-7 text-slate-500 mb-2.5" />
      <p className="text-sm font-medium text-slate-300">{title}</p>
      <p className="text-xs text-slate-500 mt-1">{subtitle}</p>
    </div>
  );
}
