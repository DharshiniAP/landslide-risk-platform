import React, { useEffect, useState } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import { getRiskZones } from '../services/api'
import { cacheRiskZones, getCachedRiskZones } from '../services/offlineDb'
import ZonePanel from './ZonePanel'

const AIZAWL_CENTER = [23.7271, 92.7176]

const SEVERITY_COLORS = {
  critical: '#c0392b',
  high: '#e67e22',
  medium: '#f1c40f',
  low: '#27ae60',
  insufficient_data: '#95a5a6',
  unknown: '#95a5a6',
}

function severityRadius(bucket) {
  if (bucket === 'critical') return 14
  if (bucket === 'high') return 11
  if (bucket === 'medium') return 9
  return 7
}

export default function Dashboard() {
  const [zones, setZones] = useState([])
  const [selectedZoneId, setSelectedZoneId] = useState(null)
  const [dataSource, setDataSource] = useState('loading')

  useEffect(() => {
    async function load() {
      try {
        const live = await getRiskZones()
        setZones(live)
        setDataSource('live')
        await cacheRiskZones(live)
      } catch (err) {
        console.warn('Live fetch failed, falling back to cached data:', err.message)
        const cached = await getCachedRiskZones()
        setZones(cached)
        setDataSource(cached.length ? 'cached' : 'unavailable')
      }
    }
    load()
  }, [])

  return (
    <div style={{ display: 'flex', height: '100vh', width: '100%' }}>
      <div style={{ flex: 1, position: 'relative' }}>
        <div style={{
          position: 'absolute', top: 10, left: 10, zIndex: 1000,
          background: 'white', padding: '8px 12px', borderRadius: 6,
          boxShadow: '0 1px 4px rgba(0,0,0,0.3)', fontSize: 13,
        }}>
          <strong>Landslide Risk Dashboard — Aizawl, Mizoram</strong>
          <div style={{ marginTop: 4, color: dataSource === 'live' ? '#27ae60' : '#e67e22' }}>
            {dataSource === 'live' && '● Live data'}
            {dataSource === 'cached' && '● Showing cached data (offline)'}
            {dataSource === 'loading' && '● Loading...'}
            {dataSource === 'unavailable' && '● No data available'}
          </div>
        </div>

        <div style={{
          position: 'absolute', bottom: 20, left: 10, zIndex: 1000,
          background: 'white', padding: '10px 14px', borderRadius: 6,
          boxShadow: '0 1px 4px rgba(0,0,0,0.3)', fontSize: 12,
        }}>
          <strong>Risk Legend</strong>
          {Object.entries(SEVERITY_COLORS).filter(([k]) => k !== 'unknown').map(([k, c]) => (
            <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 3 }}>
              <span style={{ width: 12, height: 12, borderRadius: '50%', background: c, display: 'inline-block' }} />
              <span style={{ textTransform: 'capitalize' }}>{k.replace('_', ' ')}</span>
            </div>
          ))}
        </div>

        <MapContainer center={AIZAWL_CENTER} zoom={13} style={{ height: '100%', width: '100%' }}>
          <TileLayer
            attribution='&copy; OpenStreetMap contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {zones.map((z) => (
            <CircleMarker
              key={z.id}
              center={[z.lat, z.lng]}
              radius={severityRadius(z.severity_bucket)}
              pathOptions={{
                color: SEVERITY_COLORS[z.severity_bucket] || SEVERITY_COLORS.unknown,
                fillColor: SEVERITY_COLORS[z.severity_bucket] || SEVERITY_COLORS.unknown,
                fillOpacity: 0.7,
              }}
              eventHandlers={{ click: () => setSelectedZoneId(z.id) }}
            >
              <Popup>
                <strong>{z.name}</strong><br />
                Score: {z.current_score ?? 'N/A'}<br />
                Severity: {z.severity_bucket}
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>
      </div>

      {selectedZoneId && (
        <ZonePanel zoneId={selectedZoneId} onClose={() => setSelectedZoneId(null)} />
      )}
    </div>
  )
}
