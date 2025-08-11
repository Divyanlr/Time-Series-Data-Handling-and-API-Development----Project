import React, { useEffect, useMemo, useState } from 'react'
import axios from 'axios'
import { formatISO } from 'date-fns'
import PowerCurveChart from './components/PowerCurveChart'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export default function App() {
  const [turbine, setTurbine] = useState('T1')
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    // Load initial range from the last 7 days
    const now = new Date()
    const weekAgo = new Date(now.getTime() - 7 * 24 * 3600 * 1000)
    setFrom(formatISO(weekAgo).slice(0, 19))
    setTo(formatISO(now).slice(0, 19))
  }, [])

  const query = async () => {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams()
      params.set('tid', turbine)
      if (from) params.set('date_from', `${from}Z`)
      if (to) params.set('date_to', `${to}Z`)
      params.set('limit', '10000')
      const url = `${API_BASE}/turbines?${params.toString()}`
      const res = await axios.get(url)
      setData(res.data.items || [])
    } catch (e) {
      setError(e?.response?.data?.detail || e.message)
      setData([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (from && to) query()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [turbine])

  const summary = useMemo(() => {
    if (!data.length) return null
    const ws = data.map(d => d.wind_speed)
    const p = data.map(d => d.power)
    const avg = arr => arr.reduce((a,b)=>a+b,0)/arr.length
    return {
      count: data.length,
      windMin: Math.min(...ws).toFixed(2),
      windMax: Math.max(...ws).toFixed(2),
      windAvg: avg(ws).toFixed(2),
      powerMin: Math.min(...p).toFixed(2),
      powerMax: Math.max(...p).toFixed(2),
      powerAvg: avg(p).toFixed(2),
    }
  }, [data])

  return (
    <div className="container">
      <header>
        <h1>Power Curve Viewer</h1>
        <span className="badge">dev</span>
      </header>

      <div className="card">
        <div className="controls">
          <label>
            Turbine
            <select value={turbine} onChange={e => setTurbine(e.target.value)}>
              <option value="T1">T1</option>
              <option value="T2">T2</option>
            </select>
          </label>
          <label>
            From
            <input type="datetime-local" value={from} onChange={e => setFrom(e.target.value)} />
          </label>
          <label>
            To
            <input type="datetime-local" value={to} onChange={e => setTo(e.target.value)} />
          </label>
          <div>
            <button onClick={query} disabled={loading}>{loading ? 'Loading...' : 'Load data'}</button>
          </div>
        </div>

        {error && <p style={{color: 'crimson', marginTop: 8}}>{error}</p>}
        <PowerCurveChart data={data} />

        {summary && (
          <div style={{marginTop: 12, fontSize: 14}}>
            <strong>Summary</strong>
            <div className="row">
              <span>Points: {summary.count}</span>
              <span>Wind min {summary.windMin}</span>
              <span>Wind max {summary.windMax}</span>
              <span>Wind avg {summary.windAvg}</span>
              <span>Power min {summary.powerMin}</span>
              <span>Power max {summary.powerMax}</span>
              <span>Power avg {summary.powerAvg}</span>
            </div>
          </div>
        )}
      </div>

      <footer>
        API Base: {API_BASE}
      </footer>
    </div>
  )
}
