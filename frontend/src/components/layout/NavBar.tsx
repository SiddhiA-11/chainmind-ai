import { Moon, Sun, Shield, Upload, Activity, CheckSquare, BarChart2, LogOut, ChevronDown, Package } from 'lucide-react'
import { useState } from 'react'
import { useStore } from '../../store'

const TABS = [
  { id: 'upload', label: 'Shipment Intake', Icon: Package },
  { id: 'pipeline', label: 'Agent Orchestration', Icon: Activity },
  { id: 'decision', label: 'Logistics Action', Icon: CheckSquare },
  { id: 'analytics', label: 'Control Tower', Icon: BarChart2 },
] as const

export default function NavBar() {
  const { theme, toggleTheme, currentPage, setPage, officer, caseId, logout } = useStore()
  const [drop, setDrop] = useState(false)
  return (
    <nav style={{ position: 'fixed', top: 0, left: 0, right: 0, height: 52, zIndex: 100, background: 'var(--surface)', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', paddingInline: 16, gap: 0 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginRight: 24, flexShrink: 0 }}>
        <div style={{ width: 28, height: 28, borderRadius: 7, background: 'linear-gradient(135deg,#3B82F6,#22D3EE)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Shield size={14} color="#fff" />
        </div>
        <span style={{ fontFamily: 'var(--font-display)', fontSize: 15, fontWeight: 700 }}>ChainMind AI</span>
        <span className="badge badge-blue" style={{ fontSize: 9 }}>v1.0</span>
      </div>
      <div style={{ display: 'flex', gap: 3, flex: 1 }}>
        {TABS.map(({ id, label, Icon }) => (
          <button key={id} className={`nav-tab${currentPage === id ? ' active' : ''}`} onClick={() => setPage(id as any)}>
            <Icon size={12} />{label}
          </button>
        ))}
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginLeft: 'auto' }}>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10.5, color: 'var(--text-muted)', background: 'var(--surface2)', border: '1px solid var(--border)', padding: '2px 7px', borderRadius: 5 }}>{caseId}</span>
        <button onClick={toggleTheme} style={{ width: 32, height: 32, borderRadius: 7, border: '1px solid var(--border)', background: 'var(--surface2)', cursor: 'pointer', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {theme === 'dark' ? <Sun size={13} /> : <Moon size={13} />}
        </button>
        <div style={{ position: 'relative' }}>
          <button onClick={() => setDrop(!drop)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '5px 10px', borderRadius: 7, border: '1px solid var(--border)', background: 'var(--surface2)', cursor: 'pointer', fontSize: 12.5, color: 'var(--text-primary)' }}>
            <div style={{ width: 22, height: 22, borderRadius: 6, background: 'linear-gradient(135deg,#3B82F6,#8B5CF6)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 10, color: '#fff', fontWeight: 700 }}>
              {(officer?.full_name || 'M').charAt(0)}
            </div>
            <span style={{ maxWidth: 90, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{officer?.full_name || 'Manager'}</span>
            <ChevronDown size={11} />
          </button>
          {drop && (
            <div style={{ position: 'absolute', right: 0, top: 'calc(100% + 6px)', background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 10, padding: 6, minWidth: 200, boxShadow: '0 8px 24px rgba(0,0,0,.15)', zIndex: 200 }}>
              <div style={{ padding: '8px 10px', borderBottom: '1px solid var(--border)', marginBottom: 4 }}>
                <div style={{ fontSize: 13, fontWeight: 600 }}>{officer?.full_name}</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>{officer?.badge_id} · {officer?.rank}</div>
              </div>
              <button onClick={() => { setDrop(false); logout() }} style={{ width: '100%', display: 'flex', alignItems: 'center', gap: 8, padding: '8px 10px', borderRadius: 7, border: 'none', background: 'transparent', color: 'var(--red)', cursor: 'pointer', fontSize: 13 }}>
                <LogOut size={13} /> Sign Out
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}
