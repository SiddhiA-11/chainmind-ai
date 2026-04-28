import { useState } from 'react'
import { CheckCircle, AlertTriangle, XCircle, X, Shield, Lock, ArrowRight } from 'lucide-react'
import { useStore } from '../store'
import toast from 'react-hot-toast'

export default function DecisionPage() {
  const { setDecision, decision, officer, caseId, shipmentData } = useStore()
  const origin = shipmentData?.origin || 'Shanghai'
  const dest = shipmentData?.destination || 'Mumbai'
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
  const [confirmAction, setConfirmAction] = useState<string | null>(null)
  const [remarks, setRemarks] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleConfirm = async () => {
    if (!confirmAction) return
    setSubmitting(true)
    const payload = { action: confirmAction, remarks, decided_at: new Date().toISOString() }
    
    // Simulate API call
    setTimeout(() => {
      setDecision(payload)
      setConfirmAction(null)
      setSubmitting(false)
      toast.success(`✅ Action recorded: ${confirmAction.toUpperCase()} for ${caseId || 'SH102'}`)
    }, 800)
  }

  const AUDIT = [
    { ts: '09:38:00', label: 'Shipment Intake completed by Logistics Planner', type: 'done' },
    { ts: '09:38:05', label: 'Case created and assigned ID SH102', type: 'done' },
    { ts: '09:42:01', label: 'Antigravity multi-agent pipeline initiated', type: 'done' },
    { ts: '09:42:14', label: 'Disruption risk detected — Delay estimated 16h', type: 'done' },
    { ts: '09:42:14', label: `Route optimized — ${altHub} route proposed`, type: 'done' },
    { ts: '—', label: 'Awaiting human intervention...', type: 'pending' },
  ]

  const riskColor = '#EF4444'

  return (
    <div className="animate-fade-up" style={{ maxWidth: 960, margin: '0 auto', padding: '20px 16px' }}>
      <div style={{ marginBottom: 16 }}>
        <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 19, fontWeight: 700, letterSpacing: '-.3px' }}>Intervention Control</h1>
        <div style={{ fontSize: 11.5, color: 'var(--text-secondary)', marginTop: 2 }}>{caseId || 'SH102'} · Disruption Alert · 1.4s</div>
      </div>

      {/* Hero */}
      <div className="vt-card" style={{ padding: 20, textAlign: 'center', marginBottom: 12 }}>
        <div style={{ marginTop: 8, marginBottom: 12 }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 7, padding: '6px 16px', borderRadius: 20, background: `${riskColor}12`, border: `1px solid ${riskColor}33`, color: riskColor, fontWeight: 600, fontSize: 12.5 }}>
            🚨 HIGH RISK — Supply Chain Disruption Predicted
          </span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 20, flexWrap: 'wrap', marginBottom: 10 }}>
          {[
            { label: 'Disruption Probability', val: `82%`, color: riskColor },
            { label: 'Est. Delay', val: '16 Hrs', color: 'var(--orange)' },
            { label: 'Risk Factors', val: 3, color: 'var(--purple)' },
            { label: 'Models Used', val: 3, color: 'var(--blue)' },
          ].map(({ label, val, color }, i) => (
            <div key={i} style={{ textAlign: 'center' }}>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: 26, fontWeight: 700, color }}>{val}</div>
              <div style={{ fontSize: 10.5, color: 'var(--text-muted)' }}>{label}</div>
            </div>
          ))}
        </div>
        <p style={{ fontSize: 12.5, color: 'var(--text-secondary)', maxWidth: 560, margin: '0 auto', lineHeight: 1.7 }}>
          The current route will exceed the SLA by an estimated 16 hours due to a severe weather event forming near the route to {dest} and severe backlog at {dest} Port.
        </p>
      </div>

      {/* Recommended Action */}
      <div style={{ marginBottom: 12 }}>
        <div style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 10, display: 'flex', alignItems: 'center', gap: 7 }}>
          ✨ Recommended Reroute
        </div>
        <div style={{ background: 'linear-gradient(135deg,rgba(59,130,246,.05),rgba(16,185,129,.05))', border: '2px solid rgba(16,185,129,.3)', borderRadius: 10, padding: 16 }}>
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
      </div>

      {/* Audit Trail */}
      <div className="vt-card" style={{ padding: 14, marginBottom: 12 }}>
        <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 12 }}>📋 Orchestrator Audit Trail</div>
        {[...AUDIT, ...(decision ? [{ ts: decision.decided_at?.slice(11, 16) || '—', label: `Action: ${(decision.action || '').toUpperCase()} by ${officer?.full_name || 'Manager'} (${officer?.badge_id || ''})`, type: 'done' }] : [])].map((e, i) => (
          <div key={i} className="timeline-item">
            <div className={`timeline-dot ${e.type}`} />
            <div style={{ fontSize: 10.5, fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', marginBottom: 2 }}>{e.ts}</div>
            <div style={{ fontSize: 12.5, color: e.type === 'pending' ? 'var(--text-muted)' : 'var(--text-primary)' }}>{e.label}</div>
          </div>
        ))}
      </div>

      {/* Action Decision */}
      <div className="vt-card" style={{ padding: 16 }}>
        <div style={{ fontSize: 12.5, fontWeight: 600, marginBottom: 12, display: 'flex', alignItems: 'center', gap: 6 }}>
          <Shield size={14} /> Logistics Control
          {decision && <span className="badge badge-green" style={{ fontSize: 9, marginLeft: 'auto' }}>SUBMITTED</span>}
        </div>
        {decision ? (
          <div style={{ textAlign: 'center', padding: '18px 0' }}>
            <div style={{ fontSize: 36, marginBottom: 8 }}>{decision.action === 'reroute' ? '✅' : decision.action === 'hold' ? '⚠️' : '🚫'}</div>
            <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 6 }}>Logistics Action Triggered</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              <strong style={{ color: decision.action === 'reroute' ? 'var(--green)' : decision.action === 'hold' ? 'var(--yellow)' : 'var(--red)', textTransform: 'uppercase' }}>{decision.action}</strong>{' '}
              · {officer?.full_name || 'Manager'} · {decision.decided_at?.slice(0, 16)?.replace('T', ' ')}
            </div>
            {decision.remarks && <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 8, fontStyle: 'italic' }}>"{decision.remarks}"</div>}
          </div>
        ) : (
          <>
            <textarea className="vt-input" rows={2} placeholder="Add intervention remarks..." value={remarks} onChange={e => setRemarks(e.target.value)} style={{ marginBottom: 12, resize: 'none' }} />
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 10 }}>
              {[
                { id: 'reroute', label: 'Execute Reroute', Icon: CheckCircle, cls: 'btn-success', desc: 'Approve AI suggestion' },
                { id: 'hold', label: 'Hold Shipment', Icon: AlertTriangle, cls: 'btn-warn', desc: 'Wait for updates' },
                { id: 'ignore', label: 'Ignore Alert', Icon: XCircle, cls: 'btn-danger', desc: 'Proceed with original route' },
              ].map(({ id, label, Icon, cls, desc }) => (
                <button key={id} className={`btn ${cls}`} onClick={() => setConfirmAction(id)} style={{ flexDirection: 'column', gap: 5, padding: '12px 8px', height: 'auto' }}>
                  <Icon size={15} />
                  <span style={{ fontSize: 12.5 }}>{label}</span>
                  <span style={{ fontSize: 10.5, opacity: 0.85, fontWeight: 400 }}>{desc}</span>
                </button>
              ))}
            </div>
          </>
        )}
      </div>

      {/* Confirm Modal */}
      {confirmAction && (
        <div className="modal-overlay" onClick={() => setConfirmAction(null)}>
          <div className="modal-card" onClick={e => e.stopPropagation()}>
            <div style={{ fontSize: 16, fontWeight: 700, marginBottom: 7 }}>Confirm Logistics Action</div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 14, lineHeight: 1.65 }}>
              You are about to{' '}
              <strong style={{ color: confirmAction === 'reroute' ? 'var(--green)' : confirmAction === 'hold' ? 'var(--yellow)' : 'var(--red)' }}>{confirmAction.toUpperCase()}</strong>{' '}
              shipment <strong>{caseId || 'SH102'}</strong>.<br />This will be permanently recorded in the orchestration log.
            </div>
            <div style={{ background: 'rgba(239,68,68,.06)', border: '1px solid rgba(239,68,68,.2)', borderRadius: 8, padding: '9px 11px', fontSize: 12.5, color: '#F87171', marginBottom: 14, display: 'flex', alignItems: 'center', gap: 6 }}>
              <Lock size={12} /> This action cannot be undone.
            </div>
            <div style={{ display: 'flex', gap: 10 }}>
              <button className="btn btn-ghost" onClick={() => setConfirmAction(null)} style={{ flex: 1 }}>Cancel</button>
              <button className={`btn ${confirmAction === 'reroute' ? 'btn-success' : confirmAction === 'hold' ? 'btn-warn' : 'btn-danger'}`} onClick={handleConfirm} disabled={submitting} style={{ flex: 2 }}>
                {submitting ? 'Executing...' : 'Confirm Action'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
