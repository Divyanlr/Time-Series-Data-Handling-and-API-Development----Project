import React from 'react'
import {
  ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ZAxis
} from 'recharts'

export default function PowerCurveChart({ data }) {
  const points = data?.map(d => ({
    x: d.wind_speed,
    y: d.power,
    z: 1,
  })) || []

  return (
    <div style={{ width: '100%', height: 460, marginTop: 8 }} className="card">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 10, right: 20, bottom: 10, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" dataKey="x" name="Wind speed" unit=" m/s" />
          <YAxis type="number" dataKey="y" name="Power" unit=" kW" />
          <ZAxis type="number" dataKey="z" range={[60, 60]} />
          <Tooltip cursor={{ strokeDasharray: '3 3' }} />
          <Scatter data={points} />
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  )
}
