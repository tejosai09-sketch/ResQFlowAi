import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { api } from '../services/api';

const OperationsContext = createContext(null);

export function OperationsProvider({ children }) {
  const [overview, setOverview] = useState(null);
  const [emergencies, setEmergencies] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [requests, setRequests] = useState([]);
  const [deliveries, setDeliveries] = useState([]);
  const [agents, setAgents] = useState([]);
  const [agentLogs, setAgentLogs] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [connectivity, setConnectivity] = useState('CONNECTING'); // CONNECTED | OFFLINE | CONNECTING
  const [isSimulating, setIsSimulating] = useState(false);
  const simulationInFlight = useRef(false);
  const [autoSimulate, setAutoSimulate] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const refreshAll = useCallback(async (silent = false) => {
    if (!silent) setLoading(true);
    try {
      const [
        overviewData,
        emergenciesData,
        suppliersData,
        inventoryData,
        vehiclesData,
        requestsData,
        deliveriesData,
        agentsData,
        logsData,
      ] = await Promise.all([
        api.getOverview(),
        api.getEmergencies(),
        api.getSuppliers(),
        api.getInventory(),
        api.getVehicles(),
        api.getRequests(),
        api.getDeliveries(),
        api.getAgentsStatus(),
        api.getAgentsLogs(),
      ]);

      setOverview(overviewData);
      setEmergencies(emergenciesData);
      setSuppliers(suppliersData);
      setInventory(inventoryData);
      setVehicles(vehiclesData);
      setRequests(requestsData);
      setDeliveries(deliveriesData);
      setAgents(agentsData);
      setAgentLogs(logsData);
      setConnectivity('CONNECTED');
      setError(null);
    } catch (err) {
      setConnectivity('OFFLINE');
      setError(err?.message || 'Unable to reach ResQFlow AI backend');
    } finally {
      if (!silent) setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAll(false);
  }, [refreshAll]);

  const handleAcknowledgeAlert = useCallback(
    async (alertId) => {
      try {
        await api.acknowledgeAlert(alertId);
        await refreshAll(true);
      } catch (err) {
        setError(err?.message || 'Failed to acknowledge alert');
      }
    },
    [refreshAll]
  );

  const handleSelectScenario = useCallback(
    async (scenarioId) => {
      try {
        await api.selectScenario(scenarioId);
        await refreshAll(true);
      } catch (err) {
        setError(err?.message || 'Failed to switch scenario');
      }
    },
    [refreshAll]
  );

  const handleRunSimulationStep = useCallback(async () => {
    if (simulationInFlight.current) return;
    simulationInFlight.current = true;
    setIsSimulating(true);
    try {
      await api.runSimulationStep();
      await refreshAll(true);
    } catch (err) {
      setError(err?.message || 'Failed to run simulation step');
      setAutoSimulate(false);
    } finally {
      simulationInFlight.current = false;
      setIsSimulating(false);
    }
  }, [refreshAll]);

  useEffect(() => {
    if (!autoSimulate) return undefined;
    const timer = setInterval(() => {
      handleRunSimulationStep();
    }, 6000);
    return () => clearInterval(timer);
  }, [autoSimulate, handleRunSimulationStep]);

  const toggleAutoSimulate = useCallback(() => {
    setAutoSimulate((prev) => {
      const next = !prev;
      if (next) {
        handleRunSimulationStep();
      }
      return next;
    });
  }, [handleRunSimulationStep]);

  const value = {
    overview,
    emergencies,
    suppliers,
    inventory,
    vehicles,
    requests,
    deliveries,
    agents,
    agentLogs,
    loading,
    error,
    connectivity,
    isSimulating,
    autoSimulate,
    searchQuery,
    setSearchQuery,
    refreshAll,
    handleAcknowledgeAlert,
    handleSelectScenario,
    handleRunSimulationStep,
    toggleAutoSimulate,
  };

  return (
    <OperationsContext.Provider value={value}>
      {children}
    </OperationsContext.Provider>
  );
}

export function useOperations() {
  const ctx = useContext(OperationsContext);
  if (!ctx) {
    throw new Error('useOperations must be used within an OperationsProvider');
  }
  return ctx;
}
