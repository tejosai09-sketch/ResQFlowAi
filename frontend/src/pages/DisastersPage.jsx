import { useState } from 'react';
import { AlertOctagon, Ban, Plus, Waves } from 'lucide-react';
import { useOperations } from '../context/OperationsContext';
import { api } from '../services/api';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import EmergencyAlertPanel from '../components/alerts/EmergencyAlertPanel';

export default function DisastersPage() {
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');
  const [createdMessage, setCreatedMessage] = useState('');
  const {
    overview,
    emergencies,
    loading,
    error,
    searchQuery,
    refreshAll,
    handleAcknowledgeAlert,
  } = useOperations();

  if (loading && !overview) return <LoadingState />;
  if (error && !overview) return <ErrorState message={error} onRetry={() => refreshAll(false)} />;

  const q = searchQuery.trim().toLowerCase();
  const filteredZones = emergencies.filter(
    (z) =>
      !q ||
      z.name.toLowerCase().includes(q) ||
      z.type.toLowerCase().includes(q) ||
      z.severity.toLowerCase().includes(q)
  );
  const roadClosures = overview?.road_closures || [];

  const createIncident = async (event) => {
    event.preventDefault();
    if (saving) return;
    const form = event.currentTarget;
    const values = new FormData(form);
    setSaving(true);
    setFormError('');
    setCreatedMessage('');
    try {
      const result = await api.createIncident({
        name: values.get('name'),
        incident_type: values.get('incident_type'),
        severity: values.get('severity'),
        lat: Number(values.get('lat')),
        lng: Number(values.get('lng')),
        radius_meters: Number(values.get('radius_meters')),
        affected_population: Number(values.get('affected_population')),
        water_level_m: Number(values.get('water_level_m')),
        description: values.get('description'),
      });
      await refreshAll(true);
      setCreatedMessage(`Incident ${result.id} saved to the operations database.`);
      form.reset();
      setShowForm(false);
    } catch (error) {
      setFormError(error.message || 'Unable to create incident');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <AlertOctagon className="h-5 w-5 text-red-400" />
            Disaster Monitoring — Hyderabad Sector
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Simulated flood impact zones, water gauge readings, and road network closures
          </p>
        </div>
        <button type="button" onClick={() => setShowForm((open) => !open)} className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3 py-2 text-xs font-semibold text-cyan-200 hover:bg-cyan-500/20 focus:outline-none focus:ring-2 focus:ring-cyan-400">
          <Plus className="h-4 w-4" /> Create incident
        </button>
      </div>

      {createdMessage && <p className="text-sm text-emerald-200" role="status">{createdMessage}</p>}
      {showForm && <form onSubmit={createIncident} className="rounded-xl border border-slate-800 bg-[#0b1322] p-4 space-y-3" aria-label="Create flood incident">
        <h2 className="text-sm font-semibold text-white">Register Hyderabad flood incident <span className="text-xs font-normal text-amber-200">(simulation record)</span></h2>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          <label className="space-y-1 text-xs text-slate-300">Incident name<input name="name" required minLength={3} maxLength={160} className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">Incident type<input name="incident_type" required defaultValue="Urban Flood" maxLength={64} className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">Severity<select name="severity" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500"><option>CRITICAL</option><option>HIGH</option><option>MEDIUM</option><option>LOW</option></select></label>
          <label className="space-y-1 text-xs text-slate-300">Latitude<input name="lat" type="number" required min={-90} max={90} step="any" defaultValue="17.385" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">Longitude<input name="lng" type="number" required min={-180} max={180} step="any" defaultValue="78.487" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">Water level (m)<input name="water_level_m" type="number" min={0} step="0.1" defaultValue="1.2" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">Impact radius (m)<input name="radius_meters" type="number" min={50} max={50000} defaultValue="1000" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300">People affected<input name="affected_population" type="number" min={0} defaultValue="500" className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
          <label className="space-y-1 text-xs text-slate-300 md:col-span-3">Situation notes<textarea name="description" rows={2} className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-cyan-500" /></label>
        </div>
        {formError && <p className="text-sm text-rose-200" role="alert">{formError}</p>}
        <button type="submit" disabled={saving} className="rounded-lg bg-cyan-700 px-3 py-2 text-xs font-semibold text-white hover:bg-cyan-600 focus:outline-none focus:ring-2 focus:ring-cyan-400 disabled:opacity-50">{saving ? 'Saving incident…' : 'Save incident'}</button>
      </form>}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8 space-y-5">
          {/* Affected Flood Zones */}
          <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Waves className="h-4 w-4 text-cyan-400" />
                <h2 className="text-sm font-semibold text-white">Active Disaster Zones</h2>
              </div>
              <span className="text-[11px] text-slate-400">{filteredZones.length} Zones</span>
            </div>

            {filteredZones.length === 0 ? (
              <div className="p-4">
                <EmptyState title="No matching disaster zones" />
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-800/80 bg-slate-900/50 text-[11px] uppercase tracking-wider text-slate-400">
                      <th className="py-2.5 px-4">Zone</th>
                      <th className="py-2.5 px-4">Type</th>
                      <th className="py-2.5 px-4">Severity</th>
                      <th className="py-2.5 px-4">Water Level</th>
                      <th className="py-2.5 px-4">Affected Pop.</th>
                      <th className="py-2.5 px-4">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 text-xs">
                    {filteredZones.map((zone) => (
                      <tr key={zone.id} className="hover:bg-slate-900/40">
                        <td className="py-3 px-4">
                          <div className="font-medium text-white">{zone.name}</div>
                          <div className="text-[10px] font-mono text-slate-500">
                            {zone.id} • {zone.lat.toFixed(4)}, {zone.lng.toFixed(4)}
                          </div>
                        </td>
                        <td className="py-3 px-4 text-slate-300">{zone.type}</td>
                        <td className="py-3 px-4">
                          <StatusBadge status={zone.severity} />
                        </td>
                        <td className="py-3 px-4 font-mono text-cyan-300">
                          +{zone.water_level_m} m
                        </td>
                        <td className="py-3 px-4 font-mono text-amber-300">
                          {zone.affected_population.toLocaleString()}
                        </td>
                        <td className="py-3 px-4">
                          <StatusBadge status={zone.status} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Road Closures */}
          <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-800/80 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Ban className="h-4 w-4 text-rose-400" />
                <h2 className="text-sm font-semibold text-white">Simulated Road Closures</h2>
              </div>
              <span className="text-[11px] text-slate-400">{roadClosures.length} Segments</span>
            </div>
            <div className="p-4 grid grid-cols-1 md:grid-cols-3 gap-3">
              {roadClosures.map((rc) => (
                <div
                  key={rc.id}
                  className="rounded-lg border border-rose-500/25 bg-rose-950/15 p-3.5"
                >
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="text-[10px] font-mono text-slate-400">{rc.id}</span>
                    <StatusBadge status={rc.severity} />
                  </div>
                  <h3 className="text-xs font-semibold text-white">{rc.name}</h3>
                  <p className="text-[11px] text-slate-400 mt-1">{rc.reason}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="xl:col-span-4">
          <EmergencyAlertPanel
            alerts={overview?.alerts || []}
            onAcknowledge={handleAcknowledgeAlert}
          />
        </div>
      </div>
    </div>
  );
}
