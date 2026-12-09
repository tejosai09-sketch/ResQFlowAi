import { useMemo } from 'react';
import { useOperations } from '../context/OperationsContext';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import KpiGrid from '../components/dashboard/KpiGrid';
import HyderabadCommandMap from '../components/maps/HyderabadCommandMap';
import EmergencyAlertPanel from '../components/alerts/EmergencyAlertPanel';
import AgentActivityPanel from '../components/agents/AgentActivityPanel';
import ResourceOverviewPanel from '../components/inventory/ResourceOverviewPanel';
import DeliveryOperationsTable from '../components/dashboard/DeliveryOperationsTable';

export default function OverviewPage() {
  const {
    overview,
    emergencies,
    suppliers,
    inventory,
    vehicles,
    requests,
    deliveries,
    agents,
    loading,
    error,
    searchQuery,
    refreshAll,
    handleAcknowledgeAlert,
  } = useOperations();

  const q = searchQuery.trim().toLowerCase();

  const filteredAlerts = useMemo(() => {
    const list = overview?.alerts || [];
    if (!q) return list;
    return list.filter(
      (a) =>
        a.location.toLowerCase().includes(q) ||
        a.description.toLowerCase().includes(q) ||
        a.severity.toLowerCase().includes(q)
    );
  }, [overview, q]);

  const filteredDeliveries = useMemo(() => {
    if (!q) return deliveries;
    return deliveries.filter(
      (d) =>
        d.order_id.toLowerCase().includes(q) ||
        d.destination.toLowerCase().includes(q) ||
        d.vehicle_name.toLowerCase().includes(q) ||
        d.supplies.toLowerCase().includes(q)
    );
  }, [deliveries, q]);

  if (loading && !overview) {
    return <LoadingState />;
  }

  if (error && !overview) {
    return <ErrorState message={error} onRetry={() => refreshAll(false)} />;
  }

  return (
    <div className="space-y-5">
      {/* A. KPI Cards */}
      <KpiGrid kpis={overview?.kpis} />

      {/* B. Main Interactive Map + C. Emergency Alert Panel */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8">
          <HyderabadCommandMap
            emergencies={emergencies}
            reliefCentres={overview?.relief_centres || []}
            suppliers={suppliers}
            vehicles={vehicles}
            roadClosures={overview?.road_closures || []}
            routes={overview?.routes || []}
            requests={requests}
            heightClass="h-[440px]"
          />
        </div>
        <div className="xl:col-span-4">
          <EmergencyAlertPanel
            alerts={filteredAlerts}
            onAcknowledge={handleAcknowledgeAlert}
          />
        </div>
      </div>

      {/* D. AI Agent Activity Panel */}
      <AgentActivityPanel agents={agents} />

      {/* E. Resource Overview + F. Delivery Operations */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-5">
          <ResourceOverviewPanel inventory={inventory} />
        </div>
        <div className="xl:col-span-7">
          <DeliveryOperationsTable deliveries={filteredDeliveries} />
        </div>
      </div>
    </div>
  );
}
