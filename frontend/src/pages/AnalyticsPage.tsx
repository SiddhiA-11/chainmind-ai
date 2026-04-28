import { useState } from 'react'
import { useStore } from '../store'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, CartesianGrid, Legend } from 'recharts'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

const CT = ({ active, payload, label }: any) => active && payload?.length ? (
  <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, padding: '8px 12px', fontSize: 12 }}>
    <div style={{ color: 'var(--text-muted)', marginBottom: 4 }}>{label}</div>
    {payload.map((p: any) => <div key={p.name} style={{ color: p.color || 'var(--text-primary)' }}>{p.name}: <strong>{p.value}</strong></div>)}
  </div>
) : null

const FALLBACK_RISK = [{ name: 'On Time', value: 78, color: '#10B981' }, { name: 'At Risk', value: 14, color: '#F59E0B' }, { name: 'Delayed', value: 8, color: '#EF4444' }]
const FALLBACK_ROUTES = [
  { rank: 1, name: 'Shanghai → Los Angeles', risk_score: 85, cases: 14, main_factor: 'Port Congestion' },
  { rank: 2, name: 'Rotterdam → New York', risk_score: 72, cases: 9, main_factor: 'Weather' },
  { rank: 3, name: 'Shenzhen → Mumbai', risk_score: 68, cases: 7, main_factor: 'Customs Queue' },
  { rank: 4, name: 'Dubai → London', risk_score: 54, cases: 6, main_factor: 'Fuel Volatility' },
]
const FALLBACK_CARRIERS = [
  { name: 'Maersk', reliability: 96, avg_delay_hrs: 2.1 },
  { name: 'MSC', reliability: 92, avg_delay_hrs: 4.5 },
  { name: 'CMA CGM', reliability: 89, avg_delay_hrs: 6.2 },
  { name: 'Hapag-Lloyd', reliability: 85, avg_delay_hrs: 8.0 },
]

export default function AnalyticsPage() {
  const { shipmentData } = useStore()
  const [tab, setTab] = useState<'overview' | 'model'>('overview')

  const origin = shipmentData?.origin || 'Shanghai'
  const dest = shipmentData?.destination || 'Los Angeles'
  
  const dynamicRoutes = [
    { rank: 1, name: `${origin} → ${dest}`, risk_score: 85, cases: 14, main_factor: 'Port Congestion' },
    { rank: 2, name: 'Rotterdam → New York', risk_score: 72, cases: 9, main_factor: 'Weather' },
    { rank: 3, name: 'Shenzhen → Mumbai', risk_score: 68, cases: 7, main_factor: 'Customs Queue' },
    { rank: 4, name: 'Dubai → London', risk_score: 54, cases: 6, main_factor: 'Fuel Volatility' },
  ]

  const METRICS = [
    { key: 'total_shipments', label: 'Active Shipments', color: 'var(--blue)', icon: '🚢', disp: '2,450', delta: '+12%', up: true },
    { key: 'delays_prevented', label: 'Delays Prevented', color: 'var(--green)', icon: '🛡️', disp: '312', delta: '+8%', up: true },
    { key: 'on_time_pct', label: 'On-Time Rate', color: 'var(--yellow)', icon: '⏱️', disp: '94.2%', delta: '-1.2%', up: false },
    { key: 'total_savings_usd', label: 'Savings (USD)', color: 'var(--cyan)', icon: '💰', disp: '$1.25M', delta: '+15%', up: true },
  ]

  const trendData = Array.from({length: 30}).map((_, i) => ({
    date: `Day ${i+1}`,
    delayed: Math.floor(Math.random() * 20) + 5,
    prevented: Math.floor(Math.random() * 30) + 15
  }))

  const riskFactors = [
    { name: 'Weather/Storms', value: 45, color: '#3B82F6' },
    { name: 'Port Congestion', value: 30, color: '#F59E0B' },
    { name: 'Customs Delay', value: 15, color: '#EF4444' },
    { name: 'Carrier Reliability', value: 10, color: '#8B5CF6' }
  ]

  return (
    <div className="animate-fade-up" style={{ maxWidth: 1100, margin: '0 auto', padding: '20px 16px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 18 }}>
        <div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700, letterSpacing: '-.3px' }}>Control Tower Analytics</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: 12.5, marginTop: 2 }}>Global supply chain performance and disruption insights</p>
        </div>
      </div>

      <div style={{ display: 'flex', gap: 0, marginBottom: 16, borderBottom: '1px solid var(--border)' }}>
        {(['overview', 'model'] as const).map(t => (
          <button key={t} onClick={() => setTab(t)} style={{ padding: '8px 16px', border: 'none', borderBottom: `2px solid ${tab === t ? 'var(--blue)' : 'transparent'}`, background: 'transparent', color: tab === t ? 'var(--blue)' : 'var(--text-muted)', cursor: 'pointer', fontSize: 13, fontWeight: tab === t ? 600 : 400, marginBottom: -1 }}>
            {t === 'overview' ? '📊 Logistics KPIs' : '🧠 Model Info'}
          </button>
        ))}
      </div>

      {tab === 'overview' && <>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: 9, marginBottom: 14 }}>
          {METRICS.map(({ key, label, color, icon, disp, delta, up }) => (
            <div key={key} className="metric-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                <div className="metric-label">{label}</div>
                <span style={{ fontSize: 16 }}>{icon}</span>
              </div>
              <div className="metric-value" style={{ color, fontSize: 24 }}>{disp}</div>
              {delta && <div className="metric-delta" style={{ color: up ? 'var(--green)' : 'var(--red)', display: 'flex', alignItems: 'center', gap: 3 }}>
                {up ? <TrendingUp size={10} /> : <TrendingDown size={10} />}{delta}
              </div>}
            </div>
          ))}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: 12, marginBottom: 12 }}>
          <div className="vt-card" style={{ padding: 14 }}>
            <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>Disruption Factors</div>
            <ResponsiveContainer width="100%" height={185}>
              <BarChart data={riskFactors} layout="vertical" margin={{ left: 8, right: 18 }}>
                <XAxis type="number" tick={{ fontSize: 10, fill: 'var(--text-muted)' }} axisLine={false} tickLine={false} />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 10.5, fill: 'var(--text-secondary)' }} axisLine={false} tickLine={false} width={130} />
                <Tooltip content={<CT />} />
                <Bar dataKey="value" radius={[0, 4, 4, 0]}>{riskFactors.map((d, i) => <Cell key={i} fill={d.color} />)}</Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="vt-card" style={{ padding: 14 }}>
            <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>Shipment Status</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <ResponsiveContainer width={120} height={120}>
                <PieChart><Pie data={FALLBACK_RISK} innerRadius={35} outerRadius={55} paddingAngle={3} dataKey="value">
                  {FALLBACK_RISK.map((d, i) => <Cell key={i} fill={d.color} />)}
                </Pie></PieChart>
              </ResponsiveContainer>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                {FALLBACK_RISK.map((d: any) => (
                  <div key={d.name} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <div style={{ width: 9, height: 9, borderRadius: '50%', background: d.color, flexShrink: 0 }} />
                    <div><div style={{ fontSize: 14, fontWeight: 700 }}>{d.value}%</div><div style={{ fontSize: 10.5, color: 'var(--text-muted)' }}>{d.name}</div></div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        <div className="vt-card" style={{ padding: 14, marginBottom: 12 }}>
          <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>Delays Prevented Over Time</div>
          <ResponsiveContainer width="100%" height={160}>
            <LineChart data={trendData} margin={{ right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="date" tick={{ fontSize: 9.5, fill: 'var(--text-muted)' }} axisLine={false} tickLine={false} interval={4} />
              <YAxis tick={{ fontSize: 9.5, fill: 'var(--text-muted)' }} axisLine={false} tickLine={false} />
              <Tooltip content={<CT />} /><Legend wrapperStyle={{ fontSize: 11 }} />
              <Line type="monotone" dataKey="delayed" stroke="#EF4444" strokeWidth={2} dot={false} name="Delays Occurred" />
              <Line type="monotone" dataKey="prevented" stroke="#10B981" strokeWidth={2} dot={false} name="Delays Prevented (Agent Reroute)" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          <div className="vt-card" style={{ padding: 14 }}>
            <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>🎯 Top Risky Routes</div>
            {dynamicRoutes.map((e: any) => (
              <div key={e.rank} style={{ display: 'flex', alignItems: 'center', gap: 9, padding: '7px 0', borderBottom: '1px solid var(--border)' }}>
                <span style={{ fontSize: 10.5, color: 'var(--text-muted)', width: 16, fontFamily: 'var(--font-mono)' }}>#{e.rank}</span>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 12, fontWeight: 500 }}>{e.name}</div>
                  <div style={{ fontSize: 10.5, color: 'var(--text-muted)' }}>Factor: {e.main_factor}</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: 13.5, fontWeight: 700, color: e.risk_score > 70 ? 'var(--red)' : e.risk_score > 50 ? 'var(--yellow)' : 'var(--green)' }}>{e.risk_score}</div>
                  <div style={{ width: 40, height: 3, borderRadius: 2, background: 'var(--border)', overflow: 'hidden', marginTop: 3 }}>
                    <div style={{ width: `${e.risk_score}%`, height: '100%', background: e.risk_score > 70 ? 'var(--red)' : 'var(--yellow)' }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="vt-card" style={{ padding: 14 }}>
            <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>🚢 Carrier Performance</div>
            {FALLBACK_CARRIERS.map((c: any) => (
              <div key={c.name} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 12, fontWeight: 500 }}>{c.name}</div>
                  <div style={{ fontSize: 10.5, color: 'var(--text-muted)' }}>Avg Delay: {c.avg_delay_hrs} hrs</div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 4, flexShrink: 0 }}>
                  <span style={{ fontSize: 11.5, fontWeight: 600, color: 'var(--blue)' }}>{c.reliability}% Reliable</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </>}

      {tab === 'model' && (
        <div className="animate-fade-up" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          <div className="vt-card" style={{ padding: 16 }}>
            <div style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 13 }}>🧠 AI Model Stack</div>
            {[
              { l: 'Orchestration', v: 'Antigravity Multi-Agent' }, 
              { l: 'Reasoning Agent', v: 'Gemini 3.1 Pro' },
              { l: 'Delay Prediction', v: 'RandomForestRegressor' }, 
              { l: 'Disruption Risk', v: 'XGBoost Classifier' },
              { l: 'Anomaly Detection', v: 'IsolationForest' }, 
              { l: 'Vector DB', v: 'Historical Route Data' },
            ].map(({ l, v }) => (
              <div key={l} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border)', fontSize: 12 }}>
                <span style={{ color: 'var(--text-secondary)' }}>{l}</span>
                <span style={{ fontWeight: 500, color: 'var(--blue)', fontFamily: 'var(--font-mono)', fontSize: 11.5 }}>{v}</span>
              </div>
            ))}
          </div>
          <div className="vt-card" style={{ padding: 16 }}>
            <div style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 13 }}>📊 Disruption Features</div>
            {[
              { f: 'weather_score', d: 'Global storm index' }, 
              { f: 'port_congestion', d: 'Live port waiting time' },
              { f: 'traffic_index', d: 'Ground route delays' }, 
              { f: 'fuel_volatility', d: 'Cost spike indicator' },
              { f: 'carrier_reliability', d: 'Historical on-time %' }, 
              { f: 'customs_queue', d: 'Border processing time' },
            ].map(({ f, d }) => (
              <div key={f} style={{ display: 'flex', gap: 10, padding: '5px 0', borderBottom: '1px solid var(--border)' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10.5, color: 'var(--cyan)', minWidth: 130, flexShrink: 0 }}>{f}</span>
                <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{d}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
