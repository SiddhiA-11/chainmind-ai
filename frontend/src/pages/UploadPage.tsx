import { useState, useRef } from 'react'
import { Upload, FileText, X, CheckCircle, AlertTriangle, Play, RefreshCw, Info } from 'lucide-react'
import { useStore } from '../store'
import toast from 'react-hot-toast'

const CATS = [
  { id: 'footwear', emoji: '👟', label: 'Footwear', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin'] },
  { id: 'electronics', emoji: '💻', label: 'Electronics', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin'] },
  { id: 'pharma', emoji: '💊', label: 'Pharma', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'Drug Certificate', 'Import License'] },
  { id: 'food', emoji: '🥦', label: 'Food', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'Phytosanitary Certificate'] },
  { id: 'machinery', emoji: '⚙️', label: 'Machinery', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'Pre-Shipment Inspection Report'] },
  { id: 'luxury', emoji: '👜', label: 'Luxury', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'Trademark Authorization'] },
  { id: 'chemicals', emoji: '⚗️', label: 'Chemicals', docs: ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'MSDS'] },
]

const SCENARIOS = [
  { key: 'forged_footwear', label: '🔴 FORGED — Nike Air Max (XYZ Traders)', type: 'forged', cat: 'footwear', trust: 28, fraud: '95.8%', desc: 'Price $5 vs $130–180 · 240 unit discrepancy · Transshipment via LA' },
  { key: 'legitimate_electronics', label: '🟢 LEGIT — Brightlink Electronics', type: 'legit', cat: 'electronics', trust: 91, fraud: '6.2%', desc: 'BT Earbuds $28.50 · All quantities match · Verified exporter' },
  { key: 'forged_pharma', label: '🔴 FORGED — Pharma (Counterfeit Cipla)', type: 'forged', cat: 'pharma', trust: 12, fraud: '97.2%', desc: '$0.04/tab vs $0.35–0.65 · 70,000 units concealed · China port' },
  { key: 'legitimate_garments', label: '🟢 LEGIT — Tiruppur Garments', type: 'legit', cat: 'footwear', trust: 89, fraud: '5.8%', desc: 'Cotton T-Shirts · Verified exporter · All docs consistent' },
  { key: 'forged_machinery', label: '🔴 FORGED — Heavy Machinery (Under-declared)', type: 'forged', cat: 'machinery', trust: 52, fraud: '64.1%', desc: 'CAT Excavator $45k vs $185k market · 3 extra units in B/L' },
]

const DOC_COL: Record<string, string> = { 'Commercial Invoice': '#3B82F6', 'Packing List': '#10B981', 'Bill of Lading': '#F59E0B', 'Certificate of Origin': '#8B5CF6', default: '#64748B' }

function detectType(name: string): string {
  const n = name.toLowerCase()
  if (n.includes('invoice') || n.includes('inv')) return 'Commercial Invoice'
  if (n.includes('packing') || n.includes('pack')) return 'Packing List'
  if (n.includes('lading') || n.includes('bl') || n.includes('bol')) return 'Bill of Lading'
  if (n.includes('origin') || n.includes('coo') || n.includes('cert')) return 'Certificate of Origin'
  if (n.includes('drug')) return 'Drug Certificate'
  if (n.includes('license') || n.includes('licence')) return 'Import License'
  if (n.includes('phyto')) return 'Phytosanitary Certificate'
  if (n.includes('msds')) return 'MSDS'
  if (n.includes('trademark')) return 'Trademark Authorization'
  if (n.includes('inspection')) return 'Pre-Shipment Inspection Report'
  return 'Unknown Document'
}

function fmtSz(b: number) { return b > 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${(b / 1024).toFixed(0)} KB` }

export default function UploadPage() {
  const { goodsCategory, setGoodsCategory, uploadedFiles, addFile, removeFile, clearFiles, officerNotes, setOfficerNotes, setPage, caseId, setPipelineResult, selectedScenario, setSelectedScenario, incrementCase } = useStore()
  const [running, setRunning] = useState(false)
  const [fmErrs, setFmErrs] = useState<string[]>([])
  const [drag, setDrag] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const cat = CATS.find(c => c.id === goodsCategory)
  const reqDocs = cat?.docs || []
  const upTypes = uploadedFiles.map(f => f.doc_type)
  const missingDocs = reqDocs.filter(d => !upTypes.includes(d))

  const processFiles = (files: FileList | File[]) => {
    Array.from(files).forEach(file => {
      if (file.size > 50 * 1024 * 1024) { toast.error(`${file.name} exceeds 50MB`); return }
      const dt = detectType(file.name)
      addFile({ id: Math.random().toString(36).slice(2), filename: file.name, size: file.size, doc_type: dt, status: 'ready', uploadedAt: new Date().toISOString() })
      toast.success(`✅ ${dt} added`)
    })
  }

  const loadScenario = (sk: string) => {
    clearFiles(); setFmErrs([])
    setSelectedScenario(sk)
    const sc = SCENARIOS.find(s => s.key === sk)
    if (sc) setGoodsCategory(sc.cat)
    const sfx = sc?.type === 'forged' ? '_FORGED' : '_LEGIT'
    const base = ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin']
    base.forEach((dt, i) => addFile({ id: `d${i}`, filename: `${dt.toLowerCase().replace(/\s/g, '_')}${sfx}.pdf`, size: Math.floor(Math.random() * 2000000 + 800000), doc_type: dt, status: 'ready', uploadedAt: new Date().toISOString() }))
    toast.success(`Loaded: ${sc?.label.replace(/🔴 |🟢 /, '')}`)
  }

  const validate = () => {
    const e: string[] = []
    if (!goodsCategory) e.push('Select a goods category')
    if (uploadedFiles.length === 0) e.push('Upload at least one document')
    if (missingDocs.length > reqDocs.length / 2) e.push(`Missing: ${missingDocs.slice(0, 3).join(', ')}`)
    setFmErrs(e); return !e.length
  }

  const run = async () => {
    if (!validate()) return
    setRunning(true)
    try {
      const BASE = (import.meta as any).env?.VITE_API_URL || ''
      const res = await fetch(`${BASE}/pipeline/demo/${selectedScenario}`)
      if (res.ok) { const d = await res.json(); setPipelineResult(d) }
    } catch { }
    setTimeout(() => { setRunning(false); setPage('pipeline') }, 400)
  }

  return (
    <div style={{ maxWidth: 860, margin: '0 auto', padding: '20px 16px' }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 18 }}>
        <div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700, letterSpacing: '-.3px', marginBottom: 2 }}>Document Intake</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: 12.5 }}>Upload shipment documents for AI forgery detection</p>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 5 }}>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10.5, color: 'var(--text-muted)', background: 'var(--surface)', border: '1px solid var(--border)', padding: '3px 8px', borderRadius: 5 }}>{caseId}</span>
          <button className="btn btn-ghost" onClick={incrementCase} style={{ fontSize: 11, padding: '4px 9px', display: 'flex', alignItems: 'center', gap: 4 }}><RefreshCw size={10} /> New Case</button>
        </div>
      </div>

      {/* Scenario Selector */}
      <div className="vt-card" style={{ padding: 14, marginBottom: 12 }}>
        <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.5px', marginBottom: 10, display: 'flex', alignItems: 'center', gap: 6 }}>
          <Info size={12} /> Select Scenario — Real vs Forged (auto-loads demo documents)
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 7 }}>
          {SCENARIOS.map(sc => {
            const sel = selectedScenario === sc.key
            const col = sc.type === 'forged' ? 'rgba(239,68,68,.5)' : 'rgba(16,185,129,.5)'
            return (
              <button key={sc.key} onClick={() => loadScenario(sc.key)} style={{ padding: '10px 12px', borderRadius: 9, border: `1.5px solid ${sel ? col : 'var(--border)'}`, background: sel ? (sc.type === 'forged' ? 'rgba(239,68,68,.05)' : 'rgba(16,185,129,.05)') : 'var(--surface2)', cursor: 'pointer', textAlign: 'left', transition: 'all .15s' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 3 }}>
                  <span className={`badge ${sc.type === 'forged' ? 'badge-red' : 'badge-green'}`} style={{ fontSize: 9 }}>{sc.type === 'forged' ? 'FRAUD' : 'SAFE'}</span>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: 9.5, color: 'var(--text-muted)' }}>Trust:{sc.trust} · {sc.fraud}</span>
                  {sel && <span className="badge badge-blue" style={{ fontSize: 9, marginLeft: 'auto' }}>SELECTED</span>}
                </div>
                <div style={{ fontSize: 12.5, fontWeight: 500, marginBottom: 2 }}>{sc.label.replace(/🔴 |🟢 /, '')}</div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{sc.desc}</div>
              </button>
            )
          })}
        </div>
      </div>

      {/* Goods Category */}
      <div className="vt-card" style={{ padding: 14, marginBottom: 12 }}>
        <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.5px', marginBottom: 10 }}>Goods Category *</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7,1fr)', gap: 7 }}>
          {CATS.map(c => (
            <button key={c.id} onClick={() => { setGoodsCategory(c.id); setFmErrs([]) }} style={{ padding: '8px 6px', borderRadius: 9, border: `1.5px solid ${goodsCategory === c.id ? 'var(--blue)' : 'var(--border)'}`, background: goodsCategory === c.id ? 'rgba(59,130,246,.07)' : 'var(--surface2)', cursor: 'pointer', textAlign: 'center', transition: 'all .15s' }}>
              <div style={{ fontSize: 18, marginBottom: 3 }}>{c.emoji}</div>
              <div style={{ fontSize: 10.5, fontWeight: 500, color: goodsCategory === c.id ? '#60A5FA' : 'var(--text-secondary)' }}>{c.label}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Document Checklist */}
      {goodsCategory && (
        <div className="vt-card" style={{ padding: 13, marginBottom: 12 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.5px', marginBottom: 9 }}>
            Required Documents — {upTypes.filter(t => reqDocs.includes(t)).length}/{reqDocs.length} uploaded
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2,1fr)', gap: 6 }}>
            {reqDocs.map(doc => {
              const up = upTypes.includes(doc); const miss = missingDocs.includes(doc)
              return (
                <div key={doc} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '7px 10px', borderRadius: 8, background: 'var(--surface2)', border: `1px solid ${up ? 'rgba(16,185,129,.3)' : miss ? 'rgba(239,68,68,.3)' : 'var(--border)'}` }}>
                  {up ? <CheckCircle size={13} color="var(--green)" /> : <div style={{ width: 13, height: 13, borderRadius: '50%', border: `1.5px solid ${miss ? '#EF4444' : 'var(--border)'}`, flexShrink: 0 }} />}
                  <span style={{ fontSize: 12, flex: 1, color: up ? 'var(--text-primary)' : 'var(--text-secondary)' }}>{doc}</span>
                  <span className={`badge ${up ? 'badge-green' : miss ? 'badge-red' : 'badge-yellow'}`} style={{ fontSize: 9 }}>{up ? '✓' : miss ? 'Missing' : 'Required'}</span>
                </div>
              )
            })}
          </div>
          {missingDocs.length > 0 && <div style={{ marginTop: 9, padding: '8px 11px', background: 'rgba(239,68,68,.06)', border: '1px solid rgba(239,68,68,.2)', borderRadius: 7, fontSize: 12, color: '#F87171', display: 'flex', alignItems: 'center', gap: 6 }}>
            <AlertTriangle size={12} /> Missing: <strong>{missingDocs.join(' · ')}</strong>
          </div>}
        </div>
      )}

      {/* Drop Zone */}
      <div
        style={{ border: `2px dashed ${drag ? 'var(--blue)' : 'var(--border-strong)'}`, borderRadius: 14, padding: '28px 20px', textAlign: 'center', marginBottom: 12, cursor: 'pointer', background: drag ? 'rgba(59,130,246,.04)' : 'transparent', transition: 'all .2s' }}
        onDragOver={e => { e.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={e => { e.preventDefault(); setDrag(false); processFiles(e.dataTransfer.files) }}
        onClick={() => inputRef.current?.click()}
      >
        <input ref={inputRef} type="file" multiple accept=".pdf,.jpg,.jpeg,.png" style={{ display: 'none' }} onChange={e => { if (e.target.files?.length) processFiles(e.target.files) }} />
        <Upload size={28} color="var(--text-muted)" style={{ margin: '0 auto 10px' }} />
        <div style={{ fontSize: 14, fontWeight: 500, marginBottom: 5 }}>{drag ? 'Drop here...' : 'Drop documents or click to browse'}</div>
        <div style={{ fontSize: 11.5, color: 'var(--text-muted)' }}>PDF, JPG, PNG · max 50MB</div>
      </div>

      {/* File Cards */}
      {uploadedFiles.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 9, marginBottom: 12 }}>
          {uploadedFiles.map(f => {
            const col = DOC_COL[f.doc_type] || DOC_COL.default
            return (
              <div key={f.id} className="vt-card" style={{ padding: '11px 13px', display: 'flex', alignItems: 'center', gap: 10, border: `1px solid ${col}22` }}>
                <div style={{ width: 34, height: 34, borderRadius: 8, background: `${col}18`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <FileText size={16} color={col} />
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: 12, fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{f.filename}</div>
                  <div style={{ display: 'flex', gap: 5, marginTop: 4, alignItems: 'center' }}>
                    <span className="badge" style={{ fontSize: 9.5, background: `${col}15`, color: col, borderColor: `${col}30` }}>{f.doc_type}</span>
                    <span style={{ fontSize: 10.5, color: 'var(--text-muted)' }}>{fmtSz(f.size)}</span>
                  </div>
                </div>
                <button onClick={() => { removeFile(f.id); toast(`⚠ ${f.doc_type} removed`, { duration: 2000 }) }} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', padding: 2 }}>
                  <X size={13} />
                </button>
              </div>
            )
          })}
        </div>
      )}

      {/* Notes */}
      <div className="vt-card" style={{ padding: 12, marginBottom: 12 }}>
        <label style={{ display: 'block', fontSize: 11, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '.5px', marginBottom: 7 }}>Officer Notes (Optional)</label>
        <textarea className="vt-input" rows={2} placeholder="e.g. Flagged by port scanner..." value={officerNotes} onChange={e => setOfficerNotes(e.target.value)} style={{ resize: 'none' }} maxLength={500} />
      </div>

      {/* Errors */}
      {fmErrs.length > 0 && (
        <div style={{ background: 'rgba(239,68,68,.07)', border: '1px solid rgba(239,68,68,.25)', borderRadius: 9, padding: '11px 14px', marginBottom: 12 }}>
          {fmErrs.map((e, i) => <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 7, fontSize: 12.5, color: '#F87171', marginBottom: i < fmErrs.length - 1 ? 5 : 0 }}><AlertTriangle size={12} />{e}</div>)}
        </div>
      )}

      <button className="btn btn-primary" onClick={run} disabled={running} style={{ width: '100%', fontSize: 13.5, padding: '13px 20px' }}>
        {running
          ? <><RefreshCw size={13} style={{ animation: 'spin 1s linear infinite' }} /> Initializing AI Pipeline...</>
          : <><Play size={13} /> Run Verification — {uploadedFiles.length} Doc{uploadedFiles.length !== 1 ? 's' : ''}</>}
      </button>
    </div>
  )
}
