import { Map as MapIcon } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import HyderabadCommandMap from '../components/maps/HyderabadCommandMap';

export default function LiveMapPage() {
  const {
    overview,
    emergencies,
    suppliers,
    vehicles,
    requests,
    loading,
    error,
    refreshAll,
  } = useOperations();

  if (loading && !overview) return <LoadingState />;
  if (error && !overview) return <ErrorState message={error} onRetry={() => refreshAll(false)} />;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <MapIcon className="h-5 w-5 text-cyan-400" />
            Live Geospatial Command Map
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Full-screen Hyderabad flood emergency situational awareness (Simulated Telemetry)
          </p>
        </div>
        <div className="flex items-center gap-4 text-xs text-slate-300">
          <span>
            Zones: <strong className="text-red-400 font-mono">{emergencies.length}</strong>
          </span>
          <span>
            Relief Hubs:{' '}
            <strong className="text-emerald-400 font-mono">
              {(overview?.relief_centres || []).length}
            </strong>
          </span>
          <span>
            Vehicles: <strong className="text-cyan-400 font-mono">{vehicles.length}</strong>
          </span>
        </div>
      </div>

      <HyderabadCommandMap
        emergencies={emergencies}
        reliefCentres={overview?.relief_centres || []}
        suppliers={suppliers}
        vehicles={vehicles}
        roadClosures={overview?.road_closures || []}
        routes={overview?.routes || []}
        requests={requests}
        heightClass="h-[calc(100vh-230px)] min-h-[480px]"
      />
    </div>
  );
}
