import Dexie from 'dexie'
import { submitFieldReport } from './api'

/**
 * Local-first storage for the offline-capable field reporting flow.
 *
 * Design (matches the agreed architecture):
 * - A submitted report is ALWAYS written to IndexedDB first (pendingSync: true)
 * - If the browser is online, we immediately attempt to POST it to the backend
 * - A 'online' event listener retries any still-pending reports whenever
 *   connectivity returns (this is our Background Sync equivalent -- using
 *   the online event as a portable fallback, since native Background Sync
 *   API support varies by browser)
 */
export const db = new Dexie('LandslideEWS')
db.version(1).stores({
  reports: '++localId, serverId, lat, lng, timestamp, pendingSync',
  cachedRiskZones: 'id, lat, lng, current_score, severity_bucket, last_updated',
})

export async function queueFieldReport(report) {
  const localId = await db.reports.add({
    ...report,
    timestamp: new Date().toISOString(),
    pendingSync: true,
    serverId: null,
  })

  if (navigator.onLine) {
    await trySyncReport(localId)
  }
  return localId
}

export async function trySyncReport(localId) {
  const record = await db.reports.get(localId)
  if (!record || !record.pendingSync) return

  try {
    const result = await submitFieldReport({
      lat: record.lat,
      lng: record.lng,
      photo_url: record.photo_url,
      description: record.description,
      reporter_role: record.reporter_role,
      synced_status: 'synced',
    })
    await db.reports.update(localId, { pendingSync: false, serverId: result.id })
  } catch (err) {
    // Still offline or backend unreachable -- stays queued, will retry
    console.warn('Sync failed, will retry when online:', err.message)
  }
}

export async function syncAllPending() {
  const pending = await db.reports.where('pendingSync').equals(1).toArray()
  for (const record of pending) {
    await trySyncReport(record.localId)
  }
}

export async function getPendingCount() {
  return db.reports.where('pendingSync').equals(1).count()
}

export async function cacheRiskZones(zones) {
  await db.cachedRiskZones.clear()
  await db.cachedRiskZones.bulkPut(zones)
}

export async function getCachedRiskZones() {
  return db.cachedRiskZones.toArray()
}

// Auto-retry whenever the browser regains connectivity
window.addEventListener('online', () => {
  syncAllPending().catch((e) => console.warn('syncAllPending error:', e))
})
