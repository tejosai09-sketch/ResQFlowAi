import { useMemo, useState } from 'react';
import L from 'leaflet';
import {
  Circle,
  MapContainer,
  Marker,
  Polyline,
  Popup,
  TileLayer,
} from 'react-leaflet';
import { Layers } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';

const HYDERABAD_CENTER = [17.385, 78.4867];

function createDivIcon(html, size = [26, 26]) {
  return L.divIcon({
    html,
    className: '',
    iconSize: size,
    iconAnchor: [size[0] / 2, size[1] / 2],
    popupAnchor: [0, -size[1] / 2],
  });
}

const ICONS = {
  reliefCentre: createDivIcon(
    `<div style="width:24px;height:24px;border-radius:6px;background:#064e3b;border:2px solid #34d399;color:#6ee7b7;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;box-shadow:0 0 10px rgba(52,211,153,0.45);">H</div>`,
    [24, 24]
  ),
  supplier: createDivIcon(
    `<div style="width:22px;height:22px;border-radius:4px;background:#1e3a8a;border:2px solid #60a5fa;color:#bfdbfe;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:11px;box-shadow:0 0 10px rgba(96,165,250,0.45);">S</div>`,
    [22, 22]
  ),
  vehicleActive: createDivIcon(
    `<div style="width:24px;height:24px;border-radius:9999px;background:#083344;border:2px solid #22d3ee;color:#67e8f9;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:10px;box-shadow:0 0 12px rgba(34,211,238,0.65);">V</div>`,
    [24, 24]
  ),
  vehicleStandby: createDivIcon(
    `<div style="width:22px;height:22px;border-radius:9999px;background:#1e293b;border:2px solid #94a3b8;color:#e2e8f0;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:10px;">V</div>`,
    [22, 22]
  ),
  destination: createDivIcon(
    `<div style="width:18px;height:18px;border-radius:9999px;background:#78350f;border:2px solid #fbbf24;box-shadow:0 0 8px rgba(251,191,36,0.5);"></div>`,
    [18, 18]
  ),
};

const FLOOD_COLORS = {
  CRITICAL: { color: '#ef4444', fillColor: '#ef4444', fillOpacity: 0.24 },
  HIGH: { color: '#f97316', fillColor: '#f97316', fillOpacity: 0.2 },
  MODERATE: { color: '#38bdf8', fillColor: '#38bdf8', fillOpacity: 0.16 },
};

const LAYER_OPTIONS = [
  { key: 'floodZones', label: 'Flood Zones', dot: 'bg-red-500' },
  { key: 'reliefCentres', label: 'Relief Centres', dot: 'bg-emerald-400' },
  { key: 'suppliers', label: 'Suppliers', dot: 'bg-blue-400' },
  { key: 'vehicles', label: 'Vehicles', dot: 'bg-cyan-400' },
  { key: 'destinations', label: 'Destinations', dot: 'bg-amber-400' },
  { key: 'roadClosures', label: 'Road Closures', dot: 'bg-rose-500' },
  { key: 'routes', label: 'Delivery Routes', dot: 'bg-sky-400' },
];

export default function HyderabadCommandMap({
  emergencies = [],
  reliefCentres = [],
  suppliers = [],
  vehicles = [],
  roadClosures = [],
  routes = [],
  requests = [],
  heightClass = 'h-[460px]',
}) {
  const [layers, setLayers] = useState({
    floodZones: true,
    reliefCentres: true,
    suppliers: true,
    vehicles: true,
    destinations: true,
    roadClosures: true,
    routes: true,
  });

  const toggleLayer = (key) => {
    setLayers((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  // Derive delivery destination coordinates from relief centres & emergencies referenced by requests
  const deliveryDestinations = useMemo(() => {
    const locationLookup = new Map();
    reliefCentres.forEach((rc) => locationLookup.set(rc.id, rc));
    emergencies.forEach((em) => locationLookup.set(em.id, em));

    return requests
      .map((req) => {
        const target = locationLookup.get(req.destination_id);
        if (!target) return null;
        return {
          ...req,
          lat: target.lat + 0.0018,
          lng: target.lng + 0.0018,
        };
      })
      .filter(Boolean);
  }, [requests, reliefCentres, emergencies]);

  return (
    <div className="rounded-xl border border-slate-800/90 bg-[#0b1322] overflow-hidden flex flex-col">
      {/* Map Header & Layer Toggles */}
      <div className="px-4 py-3 border-b border-slate-800/80 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-semibold text-white">
              Hyderabad Tactical Operations Map
            </h2>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/25">
              DEMO SIMULATION
            </span>
          </div>
          <p className="text-[11px] text-slate-400 mt-0.5">
            Simulated Musi River flood zones, relief hubs, suppliers, fleet telemetry &amp; OSRM detours
          </p>
        </div>

        <div className="flex items-center gap-1.5 flex-wrap">
          <span className="inline-flex items-center gap-1 text-[11px] text-slate-400 mr-1">
            <Layers className="h-3.5 w-3.5 text-cyan-400" />
            Layers:
          </span>
          {LAYER_OPTIONS.map((opt) => {
            const active = layers[opt.key];
            return (
              <button
                key={opt.key}
                type="button"
                onClick={() => toggleLayer(opt.key)}
                className={`inline-flex items-center gap-1.5 rounded-md border px-2 py-1 text-[11px] font-medium transition-colors cursor-pointer ${
                  active
                    ? 'border-slate-600 bg-slate-800/90 text-slate-100'
                    : 'border-slate-800 bg-slate-900/50 text-slate-500 hover:text-slate-300'
                }`}
              >
                <span className={`h-2 w-2 rounded-full ${active ? opt.dot : 'bg-slate-600'}`} />
                {opt.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Leaflet Map */}
      <div className={`relative w-full ${heightClass}`}>
        <MapContainer
          center={HYDERABAD_CENTER}
          zoom={12}
          scrollWheelZoom
          className="h-full w-full z-10"
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {/* Simulated Flood Zones */}
          {layers.floodZones &&
            emergencies.map((zone) => {
              const style = FLOOD_COLORS[zone.severity] || FLOOD_COLORS.MODERATE;
              return (
                <Circle
                  key={zone.id}
                  center={[zone.lat, zone.lng]}
                  radius={zone.radius_meters}
                  pathOptions={{ ...style, weight: 2 }}
                >
                  <Popup>
                    <div className="space-y-1.5 min-w-[200px]">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold text-white">{zone.name}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <StatusBadge status={zone.severity} />
                        <span className="text-[11px] text-slate-400">{zone.type}</span>
                      </div>
                      <div className="text-[11px] text-slate-300 pt-1 border-t border-slate-800">
                        <div>Water Level: <span className="font-mono text-cyan-300">+{zone.water_level_m}m</span></div>
                        <div>Affected Pop: <span className="font-mono text-amber-300">{zone.affected_population.toLocaleString()}</span></div>
                        <div className="text-[10px] text-slate-500 mt-1">Simulated Disaster Zone ({zone.id})</div>
                      </div>
                    </div>
                  </Popup>
                </Circle>
              );
            })}

          {/* Road Closures */}
          {layers.roadClosures &&
            roadClosures.map((closure) => (
              <Polyline
                key={closure.id}
                positions={closure.coordinates}
                pathOptions={{
                  color: '#f43f5e',
                  weight: 5,
                  dashArray: '8, 6',
                  opacity: 0.9,
                }}
              >
                <Popup>
                  <div className="space-y-1 min-w-[180px]">
                    <div className="font-semibold text-rose-300">Road Closure: {closure.name}</div>
                    <StatusBadge status={closure.severity} />
                    <p className="text-[11px] text-slate-300 pt-1">{closure.reason}</p>
                    <p className="text-[10px] text-slate-500">Simulated Closure ({closure.id})</p>
                  </div>
                </Popup>
              </Polyline>
            ))}

          {/* Delivery Routes */}
          {layers.routes &&
            routes.map((route) => (
              <Polyline
                key={route.id}
                positions={route.coordinates}
                pathOptions={{
                  color: route.status === 'REROUTED' ? '#f59e0b' : '#22d3ee',
                  weight: 3.5,
                  opacity: 0.85,
                }}
              >
                <Popup>
                  <div className="space-y-1 min-w-[200px]">
                    <div className="font-semibold text-cyan-300">{route.name}</div>
                    <div className="flex items-center gap-2">
                      <StatusBadge status={route.status} />
                      <span className="text-[11px] font-mono text-slate-300">
                        {route.distance_km} km • ETA {route.eta_minutes}m
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400">Assigned Vehicle: {route.vehicle_id}</p>
                  </div>
                </Popup>
              </Polyline>
            ))}

          {/* Relief Centres */}
          {layers.reliefCentres &&
            reliefCentres.map((rc) => (
              <Marker
                key={rc.id}
                position={[rc.lat, rc.lng]}
                icon={ICONS.reliefCentre}
              >
                <Popup>
                  <div className="space-y-1 min-w-[190px]">
                    <div className="font-semibold text-emerald-300">{rc.name}</div>
                    <StatusBadge status={rc.status} />
                    <div className="text-[11px] text-slate-300 pt-1">
                      Occupancy: <span className="font-mono">{rc.occupancy} / {rc.capacity}</span>
                    </div>
                    <div className="text-[10px] text-slate-500">Relief Centre ({rc.id})</div>
                  </div>
                </Popup>
              </Marker>
            ))}

          {/* Regional Suppliers */}
          {layers.suppliers &&
            suppliers.map((sup) => (
              <Marker
                key={sup.id}
                position={[sup.lat, sup.lng]}
                icon={ICONS.supplier}
              >
                <Popup>
                  <div className="space-y-1 min-w-[190px]">
                    <div className="font-semibold text-blue-300">{sup.name}</div>
                    <div className="text-[11px] text-slate-300">{sup.category}</div>
                    <div className="text-[11px] text-slate-300">
                      Reliability: <span className="font-mono text-emerald-400">{sup.reliability_score}%</span>
                    </div>
                    <div className="text-[10px] text-slate-400">{sup.contact}</div>
                  </div>
                </Popup>
              </Marker>
            ))}

          {/* Delivery Destinations */}
          {layers.destinations &&
            deliveryDestinations.map((dest) => (
              <Marker
                key={`dest-${dest.id}`}
                position={[dest.lat, dest.lng]}
                icon={ICONS.destination}
              >
                <Popup>
                  <div className="space-y-1 min-w-[200px]">
                    <div className="font-semibold text-amber-300">Destination: {dest.location}</div>
                    <div className="flex items-center gap-2">
                      <StatusBadge status={dest.priority} />
                      <StatusBadge status={dest.status} />
                    </div>
                    <div className="text-[11px] text-slate-300 pt-1">{dest.items}</div>
                    <div className="text-[10px] text-slate-500">Request {dest.id}</div>
                  </div>
                </Popup>
              </Marker>
            ))}

          {/* Vehicles */}
          {layers.vehicles &&
            vehicles.map((veh) => (
              <Marker
                key={veh.id}
                position={[veh.lat, veh.lng]}
                icon={
                  veh.status === 'EN_ROUTE'
                    ? ICONS.vehicleActive
                    : ICONS.vehicleStandby
                }
              >
                <Popup>
                  <div className="space-y-1 min-w-[200px]">
                    <div className="font-semibold text-cyan-300">
                      {veh.id} — {veh.name}
                    </div>
                    <StatusBadge status={veh.status} />
                    <div className="text-[11px] text-slate-300 pt-1">
                      <div>Type: {veh.type}</div>
                      <div>Load: <span className="font-mono">{veh.load_kg} / {veh.capacity_kg} kg</span></div>
                      <div>Speed: <span className="font-mono">{veh.speed_kmh} km/h</span></div>
                      {veh.assigned_delivery && (
                        <div>Order: <span className="font-mono text-cyan-300">{veh.assigned_delivery}</span></div>
                      )}
                    </div>
                  </div>
                </Popup>
              </Marker>
            ))}
        </MapContainer>
      </div>

      {/* Map Legend */}
      <div className="px-4 py-2.5 border-t border-slate-800/80 bg-[#080f1d] flex flex-wrap items-center gap-x-5 gap-y-1.5 text-[11px] text-slate-400">
        <span className="font-semibold text-slate-300">Legend:</span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-red-500/70 border border-red-400" />
          Flood Zone
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-3.5 w-3.5 rounded bg-emerald-900 border border-emerald-400 text-[9px] text-emerald-300 flex items-center justify-center font-bold">H</span>
          Relief Centre
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-3.5 w-3.5 rounded bg-blue-900 border border-blue-400 text-[9px] text-blue-200 flex items-center justify-center font-bold">S</span>
          Supplier
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-3.5 w-3.5 rounded-full bg-cyan-950 border border-cyan-400 text-[9px] text-cyan-300 flex items-center justify-center font-bold">V</span>
          Vehicle
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-amber-900 border border-amber-400" />
          Delivery Destination
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-4 border-t-2 border-dashed border-rose-500" />
          Road Closure
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-4 border-t-2 border-cyan-400" />
          Active Route
        </span>
      </div>
    </div>
  );
}
