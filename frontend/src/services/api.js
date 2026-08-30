const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function getRiskZones() {
  const res = await fetch(`${API_BASE}/risk-zones`)
  if (!res.ok) throw new Error(`Failed to fetch risk zones: ${res.status}`)
  return res.json()
}

export async function getRiskZoneDetail(zoneId) {
  const res = await fetch(`${API_BASE}/risk-zones/${zoneId}`)
  if (!res.ok) throw new Error(`Failed to fetch zone detail: ${res.status}`)
  return res.json()
}

export async function getFieldReports() {
  const res = await fetch(`${API_BASE}/field-reports`)
  if (!res.ok) throw new Error(`Failed to fetch field reports: ${res.status}`)
  return res.json()
}

export async function submitFieldReport(report) {
  const res = await fetch(`${API_BASE}/field-reports`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(report),
  })
  if (!res.ok) throw new Error(`Failed to submit report: ${res.status}`)
  return res.json()
}

export async function triggerAlert(zoneId) {
  const res = await fetch(`${API_BASE}/alerts/trigger`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ zone_id: zoneId }),
  })
  if (!res.ok) throw new Error(`Failed to trigger alert: ${res.status}`)
  return res.json()
}

export async function getBacktest() {
  const res = await fetch(`${API_BASE}/backtest`)
  if (!res.ok) throw new Error(`Failed to fetch backtest: ${res.status}`)
  return res.json()
}
