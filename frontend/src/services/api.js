/**
 * API service layer for ResQFlow AI Command Centre.
 * Communicates with the FastAPI backend via Vite's /api proxy.
 */

const API_BASE = '/api';

async function request(path, options = {}) {
  const token = sessionStorage.getItem('resqflow_access_token');
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });

  if (!response.ok) {
    if (response.status === 401 && token) {
      sessionStorage.removeItem('resqflow_access_token');
      window.dispatchEvent(new Event('resqflow:session-expired'));
    }
    let detail = `Request failed (${response.status})`;
    try {
      const errBody = await response.json();
      if (errBody?.detail) detail = errBody.detail;
    } catch {
      // Ignore JSON parse errors on non-JSON error responses
    }
    throw new Error(detail);
  }

  return response.json();
}

export const api = {
  login: async (email, password) => {
    const result = await request('/auth/token', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    sessionStorage.setItem('resqflow_access_token', result.access_token);
    return result.user;
  },
  getCurrentUser: () => request('/auth/me'),
  logout: () => sessionStorage.removeItem('resqflow_access_token'),
  getOverview: () => request('/dashboard/overview'),
  getEmergencies: () => request('/emergencies'),
  getSuppliers: () => request('/suppliers'),
  getInventory: () => request('/inventory'),
  getVehicles: () => request('/vehicles'),
  getRequests: () => request('/requests'),
  getDeliveries: () => request('/deliveries'),
  getAgentsStatus: () => request('/agents/status'),
  getAgentsLogs: () => request('/agents/logs'),
  getApprovals: (status = 'PENDING') => request(`/approvals?status=${encodeURIComponent(status)}`),
  getDecisions: () => request('/decisions'),
  createIncident: (payload) => request('/incidents', { method: 'POST', body: JSON.stringify(payload) }),
  approveRequest: (id, note = '') => request(`/approvals/${encodeURIComponent(id)}/approve`, {
    method: 'POST', body: JSON.stringify({ note }),
  }),
  rejectRequest: (id, note = '') => request(`/approvals/${encodeURIComponent(id)}/reject`, {
    method: 'POST', body: JSON.stringify({ note }),
  }),
  acknowledgeAlert: (alertId) =>
    request(`/alerts/${encodeURIComponent(alertId)}/acknowledge`, {
      method: 'POST',
    }),
  selectScenario: (scenarioId) =>
    request(`/scenarios/${encodeURIComponent(scenarioId)}/select`, {
      method: 'POST',
    }),
  runSimulationStep: () =>
    request('/simulation/step', {
      method: 'POST',
    }),
};
