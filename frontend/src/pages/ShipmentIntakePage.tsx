import { useState } from 'react'
import { Package, Upload, ArrowRight, CheckCircle, Ship, Plane, Truck, Train } from 'lucide-react'
import { useStore } from '../store'
import toast from 'react-hot-toast'

export default function ShipmentIntakePage() {
  const { setPage, incrementCase } = useStore()
  const [formData, setFormData] = useState({
    origin: '', destination: '', carrier: '', mode: 'sea', priority: 'High', deadline: ''
  })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setTimeout(() => {
      setLoading(false)
      toast.success('Shipment ingested for analysis')
      useStore.getState().setShipmentData(formData)
      incrementCase()
      setPage('pipeline')
    }, 1200)
  }

  return (
    <div className="animate-fade-up" style={{ padding: '32px 40px', maxWidth: 1000, margin: '0 auto' }}>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 10 }}>
          <Package color="var(--blue)" /> Shipment Intake
        </h1>
        <p style={{ color: 'var(--text-secondary)' }}>Ingest new shipments into the control tower for AI risk analysis.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 350px', gap: 24 }}>
        <form onSubmit={handleSubmit} className="vt-card" style={{ padding: 24 }}>
          <h2 style={{ fontSize: 16, fontWeight: 600, marginBottom: 20 }}>Shipment Details</h2>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>Origin Port / City</label>
              <input required className="vt-input" placeholder="e.g. Shanghai" value={formData.origin} onChange={e => setFormData({...formData, origin: e.target.value})} />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>Destination Port / City</label>
              <input required className="vt-input" placeholder="e.g. Mumbai" value={formData.destination} onChange={e => setFormData({...formData, destination: e.target.value})} />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>Carrier</label>
              <select className="vt-input vt-select" value={formData.carrier} onChange={e => setFormData({...formData, carrier: e.target.value})}>
                <option value="">Select Carrier</option>
                <option value="Maersk">Maersk</option>
                <option value="MSC">MSC</option>
                <option value="CMA CGM">CMA CGM</option>
                <option value="Emirates SkyCargo">Emirates SkyCargo</option>
                <option value="FedEx">FedEx</option>
              </select>
            </div>
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>Priority Level</label>
              <select className="vt-input vt-select" value={formData.priority} onChange={e => setFormData({...formData, priority: e.target.value})}>
                <option value="Standard">Standard</option>
                <option value="High">High</option>
                <option value="Critical">Critical (Cold Chain/Pharma)</option>
              </select>
            </div>
          </div>

          <div style={{ marginBottom: 24 }}>
            <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 10 }}>Transport Mode</label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 10 }}>
              {[
                { id: 'sea', icon: Ship, label: 'Ocean' },
                { id: 'air', icon: Plane, label: 'Air' },
                { id: 'road', icon: Truck, label: 'Road' },
                { id: 'rail', icon: Train, label: 'Rail' }
              ].map(m => (
                <div key={m.id} onClick={() => setFormData({...formData, mode: m.id})}
                  style={{
                    padding: '12px 0', textAlign: 'center', borderRadius: 8, cursor: 'pointer',
                    border: formData.mode === m.id ? '2px solid var(--blue)' : '1px solid var(--border)',
                    background: formData.mode === m.id ? 'rgba(59,130,246,.05)' : 'var(--surface)',
                    color: formData.mode === m.id ? 'var(--blue)' : 'var(--text-secondary)'
                  }}>
                  <m.icon size={20} style={{ margin: '0 auto 6px' }} />
                  <div style={{ fontSize: 12, fontWeight: 500 }}>{m.label}</div>
                </div>
              ))}
            </div>
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%', padding: '14px' }} disabled={loading}>
            {loading ? 'Ingesting...' : 'Ingest for Agent Analysis'} {!loading && <ArrowRight size={16} />}
          </button>
        </form>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
          <div className="vt-card" style={{ padding: 24, textAlign: 'center' }}>
            <div style={{ width: 48, height: 48, borderRadius: '50%', background: 'rgba(16,185,129,.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px' }}>
              <Upload size={24} color="var(--green)" />
            </div>
            <h3 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Bulk Upload Manifests</h3>
            <p style={{ fontSize: 12.5, color: 'var(--text-secondary)', marginBottom: 16 }}>Upload CSV or Excel files containing multiple shipments for batch processing.</p>
            <button className="btn btn-ghost" style={{ width: '100%' }}>Select File</button>
          </div>

          <div className="vt-card" style={{ padding: 20 }}>
             <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12 }}>Capabilities</h3>
             {[
               "Predicts delay hours (RandomForest)",
               "Calculates disruption risk (XGBoost)",
               "Monitors weather & congestion APIs",
               "Automated multi-agent reasoning"
             ].map((text, i) => (
               <div key={i} style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 10, fontSize: 13, color: 'var(--text-secondary)' }}>
                 <CheckCircle size={14} color="var(--green)" /> {text}
               </div>
             ))}
          </div>
        </div>
      </div>
    </div>
  )
}
