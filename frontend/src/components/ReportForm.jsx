import React, { useEffect, useState } from 'react'
import { queueFieldReport, getPendingCount, db } from '../services/offlineDb'

export default function ReportForm() {
  const [coords, setCoords] = useState(null)
  const [description, setDescription] = useState('')
  const [role, setRole] = useState('citizen')
  const [status, setStatus] = useState('')
  const [pendingCount, setPendingCount] = useState(0)
  const [recentReports, setRecentReports] = useState([])

  useEffect(() => {
    refreshPending()
    refreshRecent()
  }, [])

  async function refreshPending() {
    setPendingCount(await getPendingCount())
  }

  async function refreshRecent() {
    const all = await db.reports.orderBy('localId').reverse().limit(5).toArray()
    setRecentReports(all)
  }

  function captureLocation() {
    if (!navigator.geolocation) {
      setStatus('Geolocation not supported on this device.')
      return
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lng: pos.coords.longitude })
        setStatus('Location captured.')
      },
      (err) => setStatus(`Location error: ${err.message}. You can still submit without exact GPS for this demo.`),
      { enableHighAccuracy: true, timeout: 8000 }
    )
  }

  async function handleSubmit(e) {
    e.preventDefault()
    const reportCoords = coords || { lat: 23.7271, lng: 92.7176 } // Aizawl center fallback for demo

    await queueFieldReport({
      lat: reportCoords.lat,
      lng: reportCoords.lng,
      photo_url: null, // photo upload wiring left for a later pass -- text+geo works end-to-end now
      description,
      reporter_role: role,
    })

    setStatus(navigator.onLine ? 'Report submitted and synced.' : 'Offline — report queued, will sync automatically when back online.')
    setDescription('')
    await refreshPending()
    await refreshRecent()
  }

  return (
    <div style={{ maxWidth: 480, margin: '20px auto', padding: 16, fontFamily: 'sans-serif' }}>
      <h2>Field Report — Aizawl</h2>
      <p style={{ fontSize: 13, color: navigator.onLine ? '#27ae60' : '#e67e22' }}>
        {navigator.onLine ? '● Online' : '● Offline — reports will queue locally'}
        {pendingCount > 0 && ` — ${pendingCount} pending sync`}
      </p>

      <form onSubmit={handleSubmit}>
        <button type="button" onClick={captureLocation} style={{ marginBottom: 10 }}>
          📍 Capture Current Location
        </button>
        {coords && <p style={{ fontSize: 12 }}>Lat: {coords.lat.toFixed(5)}, Lng: {coords.lng.toFixed(5)}</p>}

        <div style={{ marginBottom: 10 }}>
          <label>Reporter type: </label>
          <select value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="citizen">Citizen</option>
            <option value="field_officer">Field Officer</option>
          </select>
        </div>

        <textarea
          placeholder="Describe what you observed (e.g. crack in slope, minor slide, blocked road)..."
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={4}
          style={{ width: '100%', marginBottom: 10 }}
          required
        />

        <button type="submit" style={{ width: '100%', padding: 10, background: '#1e3a5f', color: 'white', border: 'none' }}>
          Submit Report
        </button>
      </form>

      {status && <p style={{ marginTop: 10, fontSize: 13 }}>{status}</p>}

      <h4 style={{ marginTop: 24 }}>Recent Reports (this device)</h4>
      <ul style={{ fontSize: 12, paddingLeft: 18 }}>
        {recentReports.map((r) => (
          <li key={r.localId}>
            {r.pendingSync ? '⏳ pending' : '✅ synced'} — {r.description?.slice(0, 40)}
            {r.description?.length > 40 ? '...' : ''}
          </li>
        ))}
      </ul>
    </div>
  )
}
