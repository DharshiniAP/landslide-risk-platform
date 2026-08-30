import React, { useState } from 'react'
import Dashboard from './components/Dashboard'
import ReportForm from './components/ReportForm'

export default function App() {
  const [view, setView] = useState('dashboard') // 'dashboard' | 'report'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      <nav style={{
        display: 'flex', gap: 8, padding: '8px 16px',
        background: '#1e3a5f', flexShrink: 0,
      }}>
        <button
          onClick={() => setView('dashboard')}
          style={navBtnStyle(view === 'dashboard')}
        >
          🗺️ Officer Dashboard
        </button>
        <button
          onClick={() => setView('report')}
          style={navBtnStyle(view === 'report')}
        >
          📝 Field Report
        </button>
      </nav>

      <div style={{ flex: 1, overflow: 'auto' }}>
        {view === 'dashboard' ? <Dashboard /> : <ReportForm />}
      </div>
    </div>
  )
}

function navBtnStyle(active) {
  return {
    padding: '8px 14px',
    background: active ? '#2c5282' : 'transparent',
    color: 'white',
    border: '1px solid #4a6fa5',
    borderRadius: 4,
    cursor: 'pointer',
  }
}
