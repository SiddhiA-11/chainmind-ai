import { useState } from 'react'
import { Shield, Eye, EyeOff, CheckCircle, ArrowLeft, ArrowRight, Sun, Moon } from 'lucide-react'
import { useStore } from '../store'
import { register as apiRegister } from '../services/api'
import toast from 'react-hot-toast'

const RANKS = ['Customs Officer', 'Senior Officer', 'Inspector', 'Superintendent', 'Assistant Commissioner', 'Deputy Commissioner']
const COUNTRIES = ['India', 'USA', 'UAE', 'UK', 'Germany', 'China', 'Australia', 'Canada', 'Singapore', 'Japan', 'France', 'Netherlands', 'Bangladesh', 'Indonesia', 'Vietnam', 'Thailand', 'Kenya', 'Brazil', 'South Africa', 'Mexico']
const SECURITY_QS = ['What was the name of your first posting station?', "What is your supervisor's last name?", 'What city were you born in?', 'What is your department code?']

function Fld({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <div>
      <label style={{ display: 'block', fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 5, textTransform: 'uppercase', letterSpacing: '.4px' }}>{label}</label>
      {children}
      {error && <p style={{ fontSize: 11, color: 'var(--red)', marginTop: 3 }}>{error}</p>}
    </div>
  )
}

function PwStrength({ pw }: { pw: string }) {
  const c = [pw.length >= 8, /[A-Z]/.test(pw), /[0-9]/.test(pw), /[^A-Za-z0-9]/.test(pw)]
  const s = c.filter(Boolean).length
  const cols = ['', '#EF4444', '#F59E0B', '#10B981', '#3B82F6']
  const labs = ['', 'Weak', 'Fair', 'Strong', 'Very Strong']
  return (
    <div style={{ marginTop: 7 }}>
      <div style={{ display: 'flex', gap: 4, marginBottom: 4 }}>
        {[1, 2, 3, 4].map(i => <div key={i} style={{ flex: 1, height: 3, borderRadius: 2, background: i <= s ? cols[s] : 'var(--border)', transition: 'background .3s' }} />)}
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <span style={{ fontSize: 10.5, color: s > 0 ? cols[s] : 'var(--text-muted)' }}>{labs[s]}</span>
        <div style={{ display: 'flex', gap: 8 }}>
          {[['8+', c[0]], ['A-Z', c[1]], ['0-9', c[2]], ['!#', c[3]]].map(([l, ok]) => (
            <span key={l as string} style={{ fontSize: 10, color: ok ? '#34D399' : 'var(--text-muted)' }}>{ok ? '✓' : '○'} {l}</span>
          ))}
        </div>
      </div>
    </div>
  )
}

export default function RegisterPage() {
  const { theme, toggleTheme, setPage } = useStore()
  const [step, setStep] = useState(1); const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false); const [showPw, setShowPw] = useState(false)
  const [errs, setErrs] = useState<Record<string, string>>({})
  const [s1, setS1] = useState({ full_name: '', date_of_birth: '', gender: '', personal_email: '', personal_phone: '' })
  const [s2, setS2] = useState({ badge_id: '', rank: '', department: '', port: '', country: 'India', work_email: '', years_exp: '', supervisor_name: '' })
  const [s3, setS3] = useState({ password: '', confirm: '', security_question: SECURITY_QS[0], security_answer: '', terms: false })

  const v1 = () => {
    const e: Record<string, string> = {}
    if (!s1.full_name.trim()) e.full_name = 'Required'
    if (!s1.date_of_birth) e.date_of_birth = 'Required'
    if (!s1.gender) e.gender = 'Required'
    if (!/\S+@\S+\.\S+/.test(s1.personal_email)) e.personal_email = 'Valid email required'
    const ph = s1.personal_phone.replace(/\D/g, '')
    if (ph.length !== 10) e.personal_phone = 'Must be exactly 10 digits'
    setErrs(e); return !Object.keys(e).length
  }
  const v2 = () => {
    const e: Record<string, string> = {}
    if (!s2.badge_id.trim()) e.badge_id = 'Required'
    if (!s2.rank) e.rank = 'Required'
    if (!s2.department.trim()) e.department = 'Required'
    if (!s2.port.trim()) e.port = 'Required'
    setErrs(e); return !Object.keys(e).length
  }
  const v3 = () => {
    const e: Record<string, string> = {}
    if (s3.password.length < 8) e.password = 'Min 8 characters'
    else if (!/[A-Z]/.test(s3.password)) e.password = 'Need uppercase letter'
    else if (!/[0-9]/.test(s3.password)) e.password = 'Need a number'
    if (s3.password !== s3.confirm) e.confirm = 'Passwords do not match'
    if (!s3.security_answer.trim()) e.security_answer = 'Required'
    if (!s3.terms) e.terms = 'Must accept terms'
    setErrs(e); return !Object.keys(e).length
  }

  const next = () => {
    setErrs({})
    if (step === 1 && !v1()) return
    if (step === 2 && !v2()) return
    setStep(step + 1)
  }

  const submit = async () => {
    if (!v3()) return
    setLoading(true)
    try {
      await apiRegister({ step1: s1, step2: s2, step3: s3 })
      setSuccess(true)
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Registration failed')
    } finally { setLoading(false) }
  }

  if (success) return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-primary)' }}>
      <div style={{ textAlign: 'center', maxWidth: 360, padding: 24 }}>
        <CheckCircle size={52} color="var(--green)" style={{ margin: '0 auto 16px' }} />
        <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 700, marginBottom: 8 }}>Account Created!</h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: 13.5, lineHeight: 1.65, marginBottom: 20 }}>Your account is pending supervisor verification. You'll receive an email once approved.</p>
        <button className="btn btn-primary" onClick={() => setPage('login')} style={{ width: '100%' }}>Go to Login →</button>
      </div>
    </div>
  )

  const STEP_LABS = ['Personal Info', 'Credentials', 'Security']

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      {/* LEFT */}
      <div style={{ width: 360, flexShrink: 0, background: '#060C1A', display: 'flex', flexDirection: 'column', padding: '36px 30px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', inset: 0, opacity: .04, backgroundImage: 'linear-gradient(rgba(59,130,246,.5) 1px,transparent 1px),linear-gradient(90deg,rgba(59,130,246,.5) 1px,transparent 1px)', backgroundSize: '36px 36px' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: 9, marginBottom: 44, position: 'relative' }}>
          <div style={{ width: 34, height: 34, borderRadius: 9, background: 'linear-gradient(135deg,#3B82F6,#22D3EE)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Shield size={17} color="#fff" />
          </div>
          <div style={{ fontFamily: 'var(--font-display)', fontSize: 16, fontWeight: 700, color: '#E2E8F0' }}>ChainMind AI</div>
        </div>
        <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 700, color: '#E2E8F0', lineHeight: 1.2, marginBottom: 10, position: 'relative' }}>Create Your<br /><span style={{ color: '#3B82F6' }}>Planner Account</span></h2>
        <p style={{ fontSize: 12, color: '#475569', lineHeight: 1.7, marginBottom: 28, position: 'relative' }}>Secure access to AI-powered logistics orchestration. All accounts verified by department manager.</p>
        <div style={{ position: 'relative', flex: 1 }}>
          {STEP_LABS.map((label, i) => {
            const n = i + 1; const done = step > n; const active = step === n
            return (
              <div key={n} style={{ display: 'flex', alignItems: 'flex-start', gap: 12, position: 'relative' }}>
                {i < STEP_LABS.length - 1 && <div style={{ position: 'absolute', left: 11, top: 26, width: 1, height: 28, background: done ? 'var(--green)' : 'rgba(255,255,255,.08)' }} />}
                <div style={{ width: 22, height: 22, borderRadius: '50%', flexShrink: 0, marginTop: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 10, fontWeight: 700, background: done ? 'var(--green)' : active ? 'rgba(59,130,246,.2)' : 'rgba(255,255,255,.05)', border: `1.5px solid ${done ? 'var(--green)' : active ? '#3B82F6' : 'rgba(255,255,255,.1)'}`, color: done ? '#fff' : active ? '#60A5FA' : '#334155', transition: 'all .3s' }}>
                  {done ? '✓' : n}
                </div>
                <div style={{ paddingBottom: 28 }}>
                  <div style={{ fontSize: 13, fontWeight: 500, color: active ? '#E2E8F0' : done ? '#94A3B8' : '#334155' }}>{label}</div>
                </div>
              </div>
            )
          })}
        </div>
        <button onClick={() => setPage('login')} style={{ display: 'flex', alignItems: 'center', gap: 6, background: 'none', border: 'none', cursor: 'pointer', color: '#475569', fontSize: 13, position: 'relative' }}>
          <ArrowLeft size={13} /> Back to Login
        </button>
      </div>

      {/* RIGHT */}
      <div style={{ flex: 1, display: 'flex', alignItems: 'flex-start', justifyContent: 'center', background: 'var(--bg-primary)', padding: '32px 24px', overflowY: 'auto' }}>
        <div style={{ width: '100%', maxWidth: 420 }}>
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 14 }}>
            <button onClick={toggleTheme} style={{ width: 34, height: 34, borderRadius: 8, border: '1px solid var(--border)', background: 'var(--surface)', cursor: 'pointer', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              {theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />}
            </button>
          </div>
          <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 18, fontWeight: 700, marginBottom: 4 }}>Step {step} of 3 — {STEP_LABS[step - 1]}</h3>
          <div style={{ display: 'flex', gap: 6, marginBottom: 20, marginTop: 12 }}>
            {[1, 2, 3].map(n => <div key={n} style={{ flex: 1, height: 3, borderRadius: 2, background: step >= n ? 'var(--blue)' : 'var(--border)', transition: 'background .3s' }} />)}
          </div>

          {step === 1 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <Fld label="Full Name *" error={errs.full_name}><input className={`vt-input${errs.full_name ? ' error' : ''}`} placeholder="As per government ID" value={s1.full_name} onChange={e => setS1(p => ({ ...p, full_name: e.target.value }))} /></Fld>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <Fld label="Date of Birth *" error={errs.date_of_birth}><input className={`vt-input${errs.date_of_birth ? ' error' : ''}`} type="date" value={s1.date_of_birth} onChange={e => setS1(p => ({ ...p, date_of_birth: e.target.value }))} /></Fld>
                <Fld label="Gender *" error={errs.gender}>
                  <select className="vt-input vt-select" value={s1.gender} onChange={e => setS1(p => ({ ...p, gender: e.target.value }))}>
                    <option value="">Select</option><option>Male</option><option>Female</option><option>Other</option>
                  </select>
                </Fld>
              </div>
              <Fld label="Personal Email *" error={errs.personal_email}><input className={`vt-input${errs.personal_email ? ' error' : ''}`} type="email" placeholder="your@email.com" value={s1.personal_email} onChange={e => setS1(p => ({ ...p, personal_email: e.target.value }))} /></Fld>
              <Fld label="Phone (10 digits) *" error={errs.personal_phone}>
                <input className={`vt-input${errs.personal_phone ? ' error' : ''}`} placeholder="9876543210" maxLength={10}
                  value={s1.personal_phone} onChange={e => setS1(p => ({ ...p, personal_phone: e.target.value.replace(/\D/g, '').slice(0, 10) }))} />
                <div style={{ fontSize: 10.5, color: s1.personal_phone.length === 10 ? 'var(--green)' : 'var(--text-muted)', marginTop: 3 }}>{s1.personal_phone.length}/10 digits{s1.personal_phone.length === 10 ? ' ✓' : ''}</div>
              </Fld>
            </div>
          )}

          {step === 2 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <Fld label="Badge ID *" error={errs.badge_id}>
                <input className={`vt-input font-mono${errs.badge_id ? ' error' : ''}`} placeholder="OFF-2024-IND-001" value={s2.badge_id} onChange={e => setS2(p => ({ ...p, badge_id: e.target.value.toUpperCase() }))} />
                <div style={{ fontSize: 10.5, color: 'var(--text-muted)', marginTop: 3 }}>Format: OFF-YYYY-IND-XXX</div>
              </Fld>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <Fld label="Rank *" error={errs.rank}>
                  <select className="vt-input vt-select" value={s2.rank} onChange={e => setS2(p => ({ ...p, rank: e.target.value }))}>
                    <option value="">Select rank</option>{RANKS.map(r => <option key={r}>{r}</option>)}
                  </select>
                </Fld>
                <Fld label="Years Exp."><input className="vt-input" type="number" min="0" max="40" placeholder="0" value={s2.years_exp} onChange={e => setS2(p => ({ ...p, years_exp: e.target.value }))} /></Fld>
              </div>
              <Fld label="Department *" error={errs.department}><input className={`vt-input${errs.department ? ' error' : ''}`} placeholder="Central Board of Indirect Taxes" value={s2.department} onChange={e => setS2(p => ({ ...p, department: e.target.value }))} /></Fld>
              <Fld label="Port / Station *" error={errs.port}><input className={`vt-input${errs.port ? ' error' : ''}`} placeholder="Nhava Sheva Port, Mumbai" value={s2.port} onChange={e => setS2(p => ({ ...p, port: e.target.value }))} /></Fld>
              <Fld label="Country *">
                <select className="vt-input vt-select" value={s2.country} onChange={e => setS2(p => ({ ...p, country: e.target.value }))}>
                  {COUNTRIES.map(c => <option key={c}>{c}</option>)}
                </select>
              </Fld>
              <Fld label="Work Email"><input className="vt-input" type="email" placeholder="officer@customs.gov.in" value={s2.work_email} onChange={e => setS2(p => ({ ...p, work_email: e.target.value }))} /></Fld>
              <Fld label="Supervisor Name"><input className="vt-input" placeholder="Direct supervisor" value={s2.supervisor_name} onChange={e => setS2(p => ({ ...p, supervisor_name: e.target.value }))} /></Fld>
            </div>
          )}

          {step === 3 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <Fld label="Password *" error={errs.password}>
                <div style={{ position: 'relative' }}>
                  <input className={`vt-input${errs.password ? ' error' : ''}`} type={showPw ? 'text' : 'password'} placeholder="Min 8 chars, 1 uppercase, 1 number" value={s3.password} onChange={e => setS3(p => ({ ...p, password: e.target.value }))} style={{ paddingRight: 42 }} />
                  <button onClick={() => setShowPw(!showPw)} style={{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}>
                    {showPw ? <EyeOff size={14} /> : <Eye size={14} />}
                  </button>
                </div>
                <PwStrength pw={s3.password} />
              </Fld>
              <Fld label="Confirm Password *" error={errs.confirm}><input className={`vt-input${errs.confirm ? ' error' : ''}`} type="password" placeholder="Re-enter password" value={s3.confirm} onChange={e => setS3(p => ({ ...p, confirm: e.target.value }))} /></Fld>
              <Fld label="Security Question">
                <select className="vt-input vt-select" value={s3.security_question} onChange={e => setS3(p => ({ ...p, security_question: e.target.value }))}>
                  {SECURITY_QS.map(q => <option key={q}>{q}</option>)}
                </select>
              </Fld>
              <Fld label="Security Answer *" error={errs.security_answer}><input className={`vt-input${errs.security_answer ? ' error' : ''}`} placeholder="Your answer" value={s3.security_answer} onChange={e => setS3(p => ({ ...p, security_answer: e.target.value }))} /></Fld>
              <label style={{ display: 'flex', alignItems: 'flex-start', gap: 9, cursor: 'pointer', fontSize: 12.5, color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                <input type="checkbox" checked={s3.terms} onChange={e => setS3(p => ({ ...p, terms: e.target.checked }))} style={{ marginTop: 2 }} />
                I agree to the Terms of Service. This account will be used exclusively for official customs verification.
              </label>
              {errs.terms && <p style={{ fontSize: 11, color: 'var(--red)' }}>{errs.terms}</p>}
            </div>
          )}

          <div style={{ display: 'flex', gap: 10, marginTop: 20 }}>
            {step > 1 && <button className="btn btn-ghost" onClick={() => { setStep(step - 1); setErrs({}) }} style={{ flex: 1 }}><ArrowLeft size={13} /> Back</button>}
            {step < 3
              ? <button className="btn btn-primary" onClick={next} style={{ flex: 2 }}>Continue <ArrowRight size={13} /></button>
              : <button className="btn btn-primary" onClick={submit} disabled={loading} style={{ flex: 2 }}>{loading ? 'Creating...' : 'Create Account'}</button>}
          </div>
          <p style={{ textAlign: 'center', fontSize: 12.5, color: 'var(--text-muted)', marginTop: 14 }}>
            Already have an account? <button onClick={() => setPage('login')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--blue)', fontSize: 12.5, fontWeight: 500 }}>Sign in</button>
          </p>
        </div>
      </div>
    </div>
  )
}
