import React, { useEffect, useState } from 'react'
import { getRiskZoneDetail, triggerAlert } from '../services/api'

export default function ZonePanel({ zoneId, onClose }) {
  const [zone, setZone] = useState(null)
  const [alertResult, setAlertResult] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    getRiskZoneDetail(zoneId)
      .then(setZone)
      .catch((e) => console.warn('Zone detail fetch failed:', e.message))
      .finally(() => setLoading(false))
  }, [zoneId])

  async function handleTriggerAlert() {
    try {
      const result = await triggerAlert(zoneId)
      setAlertResult(result)
    } catch (e) {
      setAlertResult({ triggered: false, reason: e.message })
    }
  }

  return (
    <div style={{
      width: 320, background: '#fff', borderLeft: '1px solid #ddd',
      padding: 16, overflowY: 'auto', fontSize: 14,
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <h3 style={{ margin: 0 }}>Zone Detail</h3>
        <button onClick={onClose} style={{ border: 'none', background: 'none', cursor: 'pointer' }}>✕</button>
      </div>

      {loading && <p>Loading...</p>}

      {zone && (
        <>
          <p><strong>{zone.name}</strong></p>
          <p>Score: <strong>{zone.current_score ?? 'N/A'}</strong> / 100</p>
          <p>Severity: <strong style={{ textTransform: 'capitalize' }}>{zone.severity_bucket}</strong></p>

          <h4>Contributing Factors</h4>
          <ul style={{ paddingLeft: 18 }}>
            <li>Rainfall (3-day): {zone.rainfall_3day ?? 'no data'} mm</li>
            <li>Rainfall (7-day): {zone.rainfall_7day ?? 'no data'} mm</li>
            <li>Soil moisture: {zone.soil_moisture ?? 'no data'}</li>
            <li>Slope: {zone.slope_deg ?? 'no data'}°</li>
            <li>Distance to nearest historical event: {zone.dist_to_nearest_event_km ?? 'no data'} km</li>
          </ul>

          <p style={{ fontSize: 12, color: '#666' }}>
            Last updated: {zone.last_updated ? new Date(zone.last_updated).toLocaleString() : 'never'}
          </p>

          <button
            onClick={handleTriggerAlert}
            style={{
              width: '100%', padding: 10, background: '#c0392b', color: 'white',
              border: 'none', borderRadius: 4, cursor: 'pointer', marginTop: 8,
            }}
          >
            Trigger Alert (Demo)
          </button>

          {alertResult && (
            <div style={{
              marginTop: 10, padding: 8, borderRadius: 4,
              background: alertResult.triggered ? '#fdecea' : '#eee', fontSize: 12,
            }}>
              {alertResult.triggered ? (
                <>
                  <strong>[{alertResult.mode?.toUpperCase()}] Alert sent:</strong>
                  <p>{alertResult.message}</p>
                </>
              ) : (
                <p>Not triggered: {alertResult.reason}</p>
              )}
            </div>
          )}
        </>
      )}
    </div>
  )
}
