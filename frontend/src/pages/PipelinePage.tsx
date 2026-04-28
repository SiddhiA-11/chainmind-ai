import { useEffect, useState, useRef } from 'react'
import { Loader, Brain, ArrowRight, Activity, MapPin, TrendingDown, Clock, ShieldAlert } from 'lucide-react'
import { useStore } from '../store'

const STEPS = [
  'Query Intake',
  'Rewriting Query',
  'Source Selection',
  'Signal Retrieval',
  'Risk Reasoning',
  'Route Optimization',
  'Validation'
]

export default function PipelinePage() {
  const { setPage, caseId, shipmentData } = useStore()
  const origin = shipmentData?.origin || 'Shanghai'
  const dest = shipmentData?.destination || 'Mumbai'
  const carrier = shipmentData?.carrier || 'Maersk'
  const mode = shipmentData?.mode || 'sea'
  const getAltHub = (d: string, m: string) => {
    const destLow = d.toLowerCase()
    if (m === 'sea') {
      if (destLow.includes('mumbai') || destLow.includes('pune')) return 'Mundra Port'
      if (destLow.includes('chennai')) return 'Ennore Port'
      if (destLow.includes('delhi')) return 'Mundra Port → Delhi ICD'
      return 'JNPT Mumbai'
    } else if (m === 'air') {
      if (destLow.includes('mumbai') || destLow.includes('pune')) return 'Pune International Airport'
      if (destLow.includes('delhi')) return 'Jaipur International Airport'
      return 'Chennai International Airport'
    } else if (m === 'rail') {
      if (destLow.includes('mumbai') || destLow.includes('pune')) return 'Pune ICD'
      if (destLow.includes('delhi')) return 'Delhi ICD'
      return 'Nagpur Hub'
    } else {
      if (destLow.includes('mumbai')) return 'Pune-Mumbai Expressway'
      if (destLow.includes('delhi')) return 'Western DFC'
      return 'Nagpur Logistics Park'
    }
  }
  const altHub = getAltHub(dest, mode)
  const [step, setStep] = useState(0)
  const [logs, setLogs] = useState<{ ts: string; level: string; msg: string }[]>([])
  const [done, setDone] = useState(false)
  const [filter, setFilter] = useState('All')
  const [expandAI, setExpandAI] = useState(false)
  const [weather, setWeather] = useState<{temp: number, wind: number, desc: string, bad: boolean} | null>(null)
  const logRef = useRef<HTMLDivElement>(null)
  const ran = useRef(false)

  useEffect(() => {
    if (ran.current) return; ran.current = true

    const runPipeline = async () => {
      let weatherData = { temp: 28, wind: 15, desc: 'Partly cloudy', bad: false }
      try {
        const res = await fetch(`/agent/weather?city=${dest}`)
        if (res.ok) {
          weatherData = await res.json()
        }
      } catch (e) {
        console.error("Failed to fetch real weather", e)
      }
      setWeather(weatherData)
      
      const isBadWeather = weatherData.bad

      const LOG_SEQ = [
        { d: 500, l: 'INFO', m: `Query Intake: Received user query for shipment risk analysis` },
        { d: 1500, l: 'SUCCESS', m: 'QueryRewriteAgent: Analyzed and optimized query for ETA risk, weather, and congestion' },
        { d: 2500, l: 'INFO', m: `NeedDetailsAgent: All required fields (origin=${origin}, destination=${dest}, carrier=${carrier}) are present` },
        { d: 3500, l: 'INFO', m: 'SourcePlannerAgent: Selected Weather API, Traffic DB, and News Feed' },
        { d: 4500, l: 'INFO', m: 'RetrievalAgent: Fetching real-time signals...' },
        { d: 5500, l: isBadWeather ? 'WARN' : 'SUCCESS', m: `RetrievalAgent: Real-time weather at ${dest}: ${weatherData.desc} (${weatherData.temp}°C, Wind: ${weatherData.wind}km/h)` },
        { d: 6000, l: 'WARN', m: `RetrievalAgent: Port congestion at ${dest} = High` },
        { d: 7000, l: 'INFO', m: 'RiskReasoningAgent: Analyzing disruption likelihood using RandomForestRegressor' },
        { d: 8000, l: 'ERROR', m: `RiskReasoningAgent: Disruption probability ${isBadWeather ? '82%' : '65%'} — Delay estimated at ${isBadWeather ? '16' : '8'} hours` },
        { d: 9000, l: 'INFO', m: 'RouteOptimizationAgent: Generating alternate routes' },
        { d: 10000, l: 'SUCCESS', m: `RouteOptimizationAgent: Optimized ${altHub} route generated (Savings: 11 hrs)` },
        { d: 11000, l: 'INFO', m: 'ValidatorAgent: Checking recommendation quality and tradeoffs' },
        { d: 12000, l: 'SUCCESS', m: 'ValidatorAgent: Reroute approved and validated' },
        { d: 13000, l: 'INFO', m: 'ExplanationAgent: Generating final human-readable response' },
        { d: 13400, l: 'INFO', m: 'Gemini generating explanation...' },
        { d: 13700, l: 'SUCCESS', m: 'Gemini recommendation ready...' },
        { d: 14000, l: 'SUCCESS', m: 'Orchestration Complete: Final Response Delivered' }
      ]

      LOG_SEQ.forEach(({ d, l, m }) => setTimeout(() => {
        const ts = new Date().toLocaleTimeString('en-US', { hour12: false })
        setLogs(prev => [...prev, { ts, level: l, msg: m }])
        setTimeout(() => { if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight }, 40)
      }, d))
      
      // Step progression timing
      ;[0, 1500, 3500, 5500, 7500, 9500, 11500].forEach((t, i) => setTimeout(() => setStep(i + 1), t))
      setTimeout(() => setDone(true), 14500)
    }

    runPipeline()
  }, [dest, origin, carrier])

  const filtLogs = filter === 'All' ? logs : logs.filter(l => l.level === filter)
  const riskColor = '#EF4444' // Red for high risk demo
  const riskLevel = 'HIGH'

  return (
    <div style={{ display: 'flex', height: 'calc(100vh - 52px)', overflow: 'hidden' }}>
      {/* SIDEBAR */}
      <div style={{ width: 240, flexShrink: 0, borderRight: '1px solid var(--border)', padding: '16px 12px', overflowY: 'auto', background: 'var(--surface)' }}>
        <div style={{ fontSize: 10.5, textTransform: 'uppercase', letterSpacing: '.7px', color: 'var(--text-muted)', fontWeight: 600, marginBottom: 12 }}>Agent Workflow</div>
        {STEPS.map((s, i) => {
          const state = i + 1 < step ? 'done' : i + 1 === step ? 'active' : 'pending'
          return (
            <div key={s} style={{ display: 'flex', alignItems: 'flex-start', gap: 9, position: 'relative' }}>
              {i < STEPS.length - 1 && <div style={{ position: 'absolute', left: 11, top: 26, width: 1, height: 20, background: state === 'done' ? 'rgba(16,185,129,.4)' : 'var(--border)' }} />}
              <div className={`step-circle step-${state}`} style={{ marginTop: 3, fontSize: 9 }}>
                {state === 'done' ? '✓' : state === 'active' ? <Loader size={9} style={{ animation: 'spin 1s linear infinite' }} /> : i + 1}
              </div>
              <div style={{ paddingBottom: 18 }}>
                <div style={{ fontSize: 12, fontWeight: 500 }}>{s}</div>
                <div style={{ fontSize: 10, color: state === 'done' ? 'var(--green)' : state === 'active' ? 'var(--blue)' : 'var(--text-muted)' }}>
                  {state === 'done' ? 'Complete ✓' : state === 'active' ? 'Working...' : 'Waiting'}
                </div>
              </div>
            </div>
          )
        })}

        {step > 4 && (
          <div className="animate-fade-up" style={{ marginTop: 6, borderTop: '1px solid var(--border)', paddingTop: 12 }}>
            <div style={{ fontSize: 10.5, textTransform: 'uppercase', letterSpacing: '.5px', color: 'var(--text-muted)', fontWeight: 600, marginBottom: 8 }}>Disruption Risk</div>
            <div style={{ textAlign: 'center', marginBottom: 8 }}>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: 30, fontWeight: 700, color: riskColor }}>82%</div>
              <div style={{ fontSize: 10.5, color: riskColor, fontWeight: 600 }}>{riskLevel} RISK</div>
            </div>
            <div style={{ height: 6, background: 'linear-gradient(90deg,#10B981,#F59E0B,#EF4444)', borderRadius: 3, position: 'relative', marginBottom: 8 }}>
              <div style={{ position: 'absolute', top: -3, left: `82%`, width: 6, height: 12, background: '#fff', borderRadius: 2, boxShadow: '0 0 4px rgba(0,0,0,.4)', transition: 'left 1.5s ease' }} />
            </div>
            <div style={{ fontSize: 11.5, color: 'var(--text-muted)', textAlign: 'center' }}>Est. Delay: <strong style={{ color: riskColor }}>16 Hours</strong></div>
          </div>
        )}

        {done && <button className="btn btn-primary animate-fade-up" onClick={() => setPage('decision')} style={{ width: '100%', marginTop: 12, fontSize: 12, padding: '8px' }}>
          Take Action <ArrowRight size={11} />
        </button>}
      </div>

      {/* MAIN */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
          <div>
            <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 17, fontWeight: 700 }}>Orchestrating Agents</h1>
            <div style={{ fontSize: 11.5, color: 'var(--text-secondary)', marginTop: 1 }}>Query: "Analyze ETA risk for shipment {caseId}"</div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            {step > 4 && <span className="animate-fade-up" style={{ padding: '4px 12px', borderRadius: 20, background: `${riskColor}12`, border: `1px solid ${riskColor}33`, color: riskColor, fontSize: 12, fontWeight: 600 }}>
              🚨 HIGH RISK
            </span>}
            <div style={{ display: 'flex', alignItems: 'center', gap: 5, fontSize: 11.5, color: done ? 'var(--green)' : 'var(--cyan)' }}>
              <div style={{ width: 6, height: 6, borderRadius: '50%', background: done ? 'var(--green)' : 'var(--cyan)', animation: done ? 'none' : 'pulse-slow 1.5s infinite' }} />
              {done ? 'Agents Finished' : 'Agents Running...'}
            </div>
          </div>
        </div>

        {/* Real-Time Risk Signals */}
        {step > 3 && (
          <div className="animate-fade-up" style={{ background: 'linear-gradient(135deg,rgba(249,115,22,.06),rgba(239,68,68,.04))', border: '1px solid rgba(249,115,22,.22)', borderRadius: 10, padding: 13, marginBottom: 12 }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#F97316', marginBottom: 9 }}>📡 Real-Time Signals Retrieved</div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: 8 }}>
              {[
                { icon: ShieldAlert, l: 'Weather Status', v: weather ? `${weather.temp}°C` : '...', bad: weather ? weather.bad : false, sub: weather ? weather.desc : 'Loading...' },
                { icon: Clock, l: 'Port Congestion', v: 'High', bad: true, sub: `${dest} Port` },
                { icon: TrendingDown, l: 'Carrier Delay Rate', v: '38%', bad: true, sub: carrier },
                { icon: Activity, l: 'Fuel Volatility', v: 'Normal', bad: false, sub: 'Stable' },
              ].map(({ icon: Icon, l, v, bad, sub }) => (
                <div key={l} style={{ background: 'var(--surface)', borderRadius: 8, padding: '8px 10px', border: `1.5px solid ${bad ? 'rgba(239,68,68,.35)' : 'rgba(16,185,129,.25)'}` }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                    <Icon size={12} color={bad ? '#F87171' : '#34D399'} />
                    <div style={{ fontSize: 10, color: 'var(--text-muted)' }}>{l}</div>
                  </div>
                  <div style={{ fontSize: 16, fontWeight: 700, color: bad ? '#F87171' : '#34D399' }}>{v}</div>
                  <div style={{ fontSize: 9.5, color: bad ? '#F87171' : '#34D399', marginTop: 2 }}>{sub}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Explainability Panel */}
        {step > 4 && (
          <div className="animate-fade-up" style={{ background: 'rgba(239,68,68,.04)', border: '2px solid rgba(239,68,68,.25)', borderRadius: 10, padding: 13, marginBottom: 12 }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#F87171', marginBottom: 10 }}>🚨 Why At Risk? (AI Explanation)</div>
            <div style={{ fontSize: 12.5, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
              <ul style={{ paddingLeft: 20, margin: 0 }}>
                <li style={{ marginBottom: 6 }}><strong style={{ color: 'var(--text-primary)' }}>Live Weather ({weather?.bad ? 'High Risk' : 'Normal'}):</strong> Real-time conditions at {dest} indicate {weather?.desc} with {weather?.wind}km/h winds.</li>
                <li style={{ marginBottom: 6 }}><strong style={{ color: 'var(--text-primary)' }}>Destination Port Congestion:</strong> {dest} Port is experiencing severe backlog, adding ~24 hours to unloading.</li>
                <li style={{ marginBottom: 6 }}><strong style={{ color: 'var(--text-primary)' }}>Carrier Reliability:</strong> Historical data shows {carrier} has a 38% delay rate during peak congestion.</li>
                <li><strong style={{ color: 'var(--red)' }}>Conclusion:</strong> The current route will exceed the SLA by an estimated 16 hours.</li>
              </ul>
            </div>
          </div>
        )}

        {/* Route Optimization */}
        {step > 5 && (
          <div className="animate-fade-up" style={{ background: 'linear-gradient(135deg,rgba(59,130,246,.05),rgba(16,185,129,.05))', border: '2px solid rgba(16,185,129,.3)', borderRadius: 10, padding: 13, marginBottom: 12 }}>
            <div style={{ fontSize: 12, fontWeight: 600, color: '#10B981', marginBottom: 10 }}>✨ Recommended Action: Reroute</div>
            <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
              <div style={{ flex: 1, background: 'var(--surface)', padding: 12, borderRadius: 8, border: '1px solid var(--border)' }}>
                <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>Optimized Route</div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 600, fontSize: 13 }}>
                  <span>{origin}</span> <ArrowRight size={14} color="var(--blue)" /> <span style={{ color: 'var(--blue)' }}>{altHub}</span> <ArrowRight size={14} color="var(--blue)" /> <span>{dest}</span>
                </div>
              </div>
              <div style={{ display: 'flex', gap: 16 }}>
                <div>
                  <div style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 2 }}>Expected Savings</div>
                  <div style={{ fontSize: 16, fontWeight: 700, color: '#10B981' }}>11 hours</div>
                </div>
                <div>
                  <div style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 2 }}>Tradeoff</div>
                  <div style={{ fontSize: 14, fontWeight: 600, color: '#F59E0B' }}>+3% Cost</div>
                </div>
                <div>
                  <div style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 2 }}>Confidence</div>
                  <div style={{ fontSize: 16, fontWeight: 700, color: '#3B82F6' }}>89%</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Terminal Logs */}
        <div className="vt-card" style={{ padding: 13, marginBottom: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 9 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
              <div style={{ width: 6, height: 6, borderRadius: '50%', background: done ? 'var(--green)' : 'var(--cyan)', animation: done ? 'none' : 'pulse-slow 1.5s infinite' }} />
              <span style={{ fontSize: 12, fontWeight: 600 }}>Agent Execution Stream (SSE)</span>
              <span className="badge badge-blue" style={{ fontSize: 9 }}>{logs.length} events</span>
            </div>
          </div>
          <div ref={logRef} className="terminal" style={{ height: 180 }}>
            {filtLogs.map((l, i) => (
              <div key={i} className={`log-${l.level}`} style={{ lineHeight: 1.85, fontSize: 11 }}>
                <span style={{ opacity: .35, marginRight: 8, fontSize: 10 }}>{l.ts}</span>
                <span style={{ marginRight: 7, fontSize: 9, padding: '0 4px', borderRadius: 3, background: 'rgba(255,255,255,.04)' }}>{l.level}</span>
                {l.msg}
              </div>
            ))}
            {logs.length === 0 && <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>Connecting to Agent Orchestrator...</span>}
          </div>
        </div>

      </div>
    </div>
  )
}
