import { useState, useRef } from 'react'
import { Shield, Eye, EyeOff, Sun, Moon, ArrowRight, AlertTriangle, Lock, X } from 'lucide-react'
import { useStore } from '../store'
import { login as apiLogin, resetPassword } from '../services/api'
import toast from 'react-hot-toast'

export default function LoginPage() {
  const { theme, toggleTheme, login, setPage, incrementCase } = useStore()
  const [badge, setBadge] = useState(''); const [pw, setPw] = useState('')
  const [showPw, setShowPw] = useState(false); const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const [fgOpen, setFgOpen] = useState(false); const [fgStep, setFgStep] = useState(1)
  const [fgBadge, setFgBadge] = useState(''); const [fgAns, setFgAns] = useState('')
  const [fgPw, setFgPw] = useState(''); const [fgPw2, setFgPw2] = useState('')
  const [fgErr, setFgErr] = useState(''); const [fgOk, setFgOk] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  const shake = () => { ref.current?.classList.add('shake'); setTimeout(() => ref.current?.classList.remove('shake'), 450) }

  const doLogin = async () => {
    setErr('')
    if (!badge.trim() || !pw.trim()) { setErr('Fill in all fields'); shake(); return }
    setLoading(true)
    try {
      const res = await apiLogin(badge, pw)
      login(res.officer); incrementCase()
      toast.success(`Welcome, ${res.officer.full_name}!`)
      setPage('upload')
    } catch (e: any) {
      setErr(e?.response?.data?.detail || 'Invalid Badge ID or password')
      shake()
    } finally { setLoading(false) }
  }

  const doReset = async () => {
    setFgErr('')
    if (fgStep === 1) { if (!fgBadge) { setFgErr('Enter Badge ID'); return } setFgStep(2); return }
    if (!fgAns) { setFgErr('Enter security answer'); return }
    if (fgPw !== fgPw2) { setFgErr('Passwords do not match'); return }
    if (fgPw.length < 8) { setFgErr('Min 8 characters'); return }
    try {
      await resetPassword(fgBadge, fgAns, fgPw)
      setFgOk(true)
    } catch (e: any) { setFgErr(e?.response?.data?.detail || 'Reset failed') }
  }

  const closeReset = () => { setFgOpen(false); setFgStep(1); setFgOk(false); setFgErr(''); setFgBadge(''); setFgAns(''); setFgPw(''); setFgPw2('') }

  return (
    <div style={{ display: 'flex', minHeight: '100vh', fontFamily: 'var(--font-body)' }}>
      {/* LEFT */}
      <div style={{ width: 400, flexShrink: 0, background: '#060C1A', display: 'flex', flexDirection: 'column', padding: '40px 36px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', inset: 0, opacity: .04, backgroundImage: 'linear-gradient(rgba(59,130,246,.5) 1px,transparent 1px),linear-gradient(90deg,rgba(59,130,246,.5) 1px,transparent 1px)', backgroundSize: '40px 40px' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 50, position: 'relative' }}>
          <div style={{ width: 38, height: 38, borderRadius: 10, background: 'linear-gradient(135deg,#3B82F6,#22D3EE)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Shield size={20} color="#fff" />
          </div>
          <div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: 19, fontWeight: 700, color: '#E2E8F0' }}>ChainMind AI</div>
            <div style={{ fontSize: 10, color: '#334155', letterSpacing: '.5px' }}>AGENTIC LOGISTICS CONTROL TOWER</div>
          </div>
        </div>
        <div style={{ flex: 1, position: 'relative' }}>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 26, fontWeight: 700, color: '#E2E8F0', lineHeight: 1.25, marginBottom: 12, letterSpacing: '-.5px' }}>
            Predict Disruptions.<br /><span style={{ color: '#3B82F6' }}>Optimize Operations.</span>
          </h1>
          <p style={{ fontSize: 12.5, color: '#475569', lineHeight: 1.7, marginBottom: 32 }}>AI-powered supply chain resilience — detecting weather anomalies, anticipating port congestion, and autonomously optimizing routes.</p>
          {[
            { icon: '🤖', label: 'Multi-Agent Orchestration', sub: 'Retrieval, reasoning, and routing agents' },
            { icon: '🌍', label: 'Global Disruption Analysis', sub: 'Weather, strikes, congestion, fuel' },
            { icon: '📉', label: 'Predictive Delay Models', sub: 'RandomForest + XGBoost predictions' },
            { icon: '✨', label: 'Automated Rerouting', sub: 'Cost/time optimization' },
          ].map(({ icon, label, sub }) => (
            <div key={label} style={{ display: 'flex', gap: 12, marginBottom: 16, alignItems: 'flex-start' }}>
              <div style={{ width: 30, height: 30, borderRadius: 8, flexShrink: 0, background: 'rgba(59,130,246,.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 14 }}>{icon}</div>
              <div><div style={{ fontSize: 12.5, fontWeight: 500, color: '#CBD5E1' }}>{label}</div><div style={{ fontSize: 11, color: '#475569', marginTop: 1 }}>{sub}</div></div>
            </div>
          ))}
        </div>
        <div style={{ borderTop: '1px solid rgba(255,255,255,.06)', paddingTop: 16, position: 'relative' }}>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {['Maersk', 'MSC', 'FedEx', 'DHL'].map(n => (
              <div key={n} style={{ padding: '3px 9px', borderRadius: 5, background: 'rgba(255,255,255,.04)', border: '1px solid rgba(255,255,255,.06)', fontSize: 10, color: '#475569' }}>{n}</div>
            ))}
          </div>
        </div>
      </div>

      {/* RIGHT */}
      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-primary)', padding: 40, position: 'relative' }}>
        <button onClick={toggleTheme} style={{ position: 'absolute', top: 20, right: 20, width: 36, height: 36, borderRadius: 8, border: '1px solid var(--border)', background: 'var(--surface)', cursor: 'pointer', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {theme === 'dark' ? <Sun size={15} /> : <Moon size={15} />}
        </button>
        <div ref={ref} style={{ width: '100%', maxWidth: 380 }}>
          <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, letterSpacing: '-.4px', marginBottom: 4 }}>Welcome back, Logistics Planner</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 13, marginBottom: 28 }}>Sign in to ChainMind AI</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div>
              <label style={{ display: 'block', fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.5px' }}>Manager ID</label>
              <input className="vt-input font-mono" placeholder="MGR-2026-GLB-047" value={badge}
                onChange={e => { setBadge(e.target.value.toUpperCase()); setErr('') }}
                onKeyDown={e => e.key === 'Enter' && doLogin()}
                style={{ borderColor: err ? 'var(--red)' : undefined }} />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.5px' }}>Password</label>
              <div style={{ position: 'relative' }}>
                <input className="vt-input" type={showPw ? 'text' : 'password'} placeholder="Enter password"
                  value={pw} onChange={e => { setPw(e.target.value); setErr('') }}
                  onKeyDown={e => e.key === 'Enter' && doLogin()}
                  style={{ paddingRight: 42, borderColor: err ? 'var(--red)' : undefined }} />
                <button onClick={() => setShowPw(!showPw)} style={{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}>
                  {showPw ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>
            <div style={{ textAlign: 'right' }}>
              <button onClick={() => setFgOpen(true)} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: 13, color: 'var(--blue)' }}>Forgot Password?</button>
            </div>
            {err && <div style={{ background: 'rgba(239,68,68,.08)', border: '1px solid rgba(239,68,68,.25)', borderRadius: 8, padding: '10px 14px', fontSize: 13, color: '#F87171', display: 'flex', alignItems: 'center', gap: 8 }}><AlertTriangle size={14} />{err}</div>}
            <button className="btn btn-primary" onClick={doLogin} disabled={loading} style={{ width: '100%' }}>
              {loading ? 'Signing in...' : 'Sign In'}{!loading && <ArrowRight size={14} />}
            </button>
            <div style={{ background: 'var(--surface2)', border: '1px solid var(--border)', borderRadius: 10, padding: '12px 16px' }}>
              <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.5px', marginBottom: 8 }}>Demo Credentials</div>
              <div style={{ fontSize: 12.5, marginBottom: 3 }}><span style={{ color: 'var(--text-muted)', display: 'inline-block', width: 70 }}>Manager ID:</span><span style={{ fontFamily: 'var(--font-mono)' }}>MGR-2026-GLB-047</span></div>
              <div style={{ fontSize: 12.5, marginBottom: 10 }}><span style={{ color: 'var(--text-muted)', display: 'inline-block', width: 70 }}>Password:</span><span style={{ fontFamily: 'var(--font-mono)' }}>demo1234</span></div>
              <button className="btn btn-ghost" onClick={() => { setBadge('MGR-2026-GLB-047'); setPw('demo1234'); setErr('') }} style={{ width: '100%', fontSize: 12.5, padding: '7px' }}>Autofill →</button>
            </div>
            <div style={{ textAlign: 'center', fontSize: 13.5, color: 'var(--text-secondary)' }}>
              No account? <button onClick={() => setPage('register')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--blue)', fontWeight: 500, fontSize: 13.5 }}>Create Account →</button>
            </div>
          </div>
        </div>
      </div>

      {/* Forgot Password Modal */}
      {fgOpen && (
        <div className="modal-overlay" onClick={closeReset}>
          <div className="modal-card" onClick={e => e.stopPropagation()} style={{ maxWidth: 400 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 18 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}><Lock size={17} color="var(--blue)" /><span style={{ fontSize: 16, fontWeight: 700 }}>Reset Password</span></div>
              <button onClick={closeReset} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}><X size={17} /></button>
            </div>
            {fgOk ? (
              <div style={{ textAlign: 'center', padding: '16px 0' }}>
                <div style={{ fontSize: 40, marginBottom: 10 }}>✅</div>
                <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Password Reset!</div>
                <button className="btn btn-primary" onClick={closeReset} style={{ width: '100%' }}>Go to Login</button>
              </div>
            ) : (
              <>
                <div style={{ display: 'flex', gap: 6, marginBottom: 18 }}>
                  {[1, 2].map(n => <div key={n} style={{ flex: 1, height: 3, borderRadius: 2, background: fgStep >= n ? 'var(--blue)' : 'var(--border)', transition: 'background .3s' }} />)}
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {fgStep === 1 ? (
                    <div>
                      <label style={{ display: 'block', fontSize: 11, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.4px' }}>Badge ID</label>
                      <input className="vt-input font-mono" placeholder="OFF-2024-IND-047" value={fgBadge} onChange={e => setFgBadge(e.target.value.toUpperCase())} />
                    </div>
                  ) : (
                    <>
                      <div>
                        <label style={{ display: 'block', fontSize: 11, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.4px' }}>Security Answer</label>
                        <input className="vt-input" placeholder="Your answer" value={fgAns} onChange={e => setFgAns(e.target.value)} />
                      </div>
                      <div>
                        <label style={{ display: 'block', fontSize: 11, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.4px' }}>New Password</label>
                        <input className="vt-input" type="password" placeholder="Min 8 characters" value={fgPw} onChange={e => setFgPw(e.target.value)} />
                      </div>
                      <div>
                        <label style={{ display: 'block', fontSize: 11, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.4px' }}>Confirm Password</label>
                        <input className="vt-input" type="password" placeholder="Confirm" value={fgPw2} onChange={e => setFgPw2(e.target.value)} />
                      </div>
                    </>
                  )}
                  {fgErr && <div style={{ background: 'rgba(239,68,68,.08)', border: '1px solid rgba(239,68,68,.2)', borderRadius: 7, padding: '8px 12px', fontSize: 12.5, color: '#F87171' }}>{fgErr}</div>}
                  <div style={{ display: 'flex', gap: 8 }}>
                    {fgStep > 1 && <button className="btn btn-ghost" onClick={() => setFgStep(1)} style={{ flex: 1 }}>Back</button>}
                    <button className="btn btn-primary" onClick={doReset} style={{ flex: 2 }}>{fgStep === 1 ? 'Continue →' : 'Reset Password'}</button>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
