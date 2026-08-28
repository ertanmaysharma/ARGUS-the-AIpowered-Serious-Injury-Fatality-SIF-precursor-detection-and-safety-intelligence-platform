import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import { ArrowLeft, Clock, Shield, FileText, Upload, Play, AlertTriangle } from 'lucide-react'

export default function IncidentDetail() {
  const { id } = useParams()
  const { hasRole } = useAuth()
  const [incident, setIncident] = useState(null)
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState('overview')
  const [uploading, setUploading] = useState(false)
  const [starting, setStarting] = useState(false)

  const fetchIncident = async () => {
    const res = await api.getIncident(id)
    if (res.success) setIncident(res.data)
    setLoading(false)
  }

  useEffect(() => { fetchIncident() }, [id])

  const handleUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)
    formData.append('incident_id', id)
    formData.append('title', file.name)
    await api.uploadEvidence(formData)
    setUploading(false)
    fetchIncident()
  }

  const handleStartInvestigation = async () => {
    setStarting(true)
    const res = await api.startInvestigation(id)
    setStarting(false)
    if (res.success) fetchIncident()
  }

  if (loading) return <div className="flex items-center justify-center h-64"><div className="w-6 h-6 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" /></div>
  if (!incident) return <div className="text-slate-500 text-sm">Incident not found</div>

  const sevClass = { LOW: 'badge-low', MEDIUM: 'badge-medium', HIGH: 'badge-high', CRITICAL: 'badge-critical' }[incident.severity]
  const statClass = { NEW: 'badge-info', INVESTIGATING: 'badge-warning', AWAITING_REVIEW: 'badge-medium', APPROVED: 'badge-success', REJECTED: 'badge-critical', RESOLVED: 'badge-success' }[incident.status]

  const tabs = ['overview', 'timeline', 'evidence', 'investigations']

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="flex items-center gap-3">
        <Link to="/incidents" className="btn-ghost p-1.5"><ArrowLeft className="w-4 h-4" /></Link>
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <h1 className="page-title">{incident.title}</h1>
            {incident.severity === 'CRITICAL' && <AlertTriangle className="w-5 h-5 text-red-400" />}
          </div>
          <div className="flex items-center gap-2 mt-1">
            <span className={sevClass}>{incident.severity}</span>
            <span className={statClass}>{incident.status?.replace(/_/g, ' ')}</span>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {incident.status === 'NEW' && hasRole('ADMIN', 'INVESTIGATOR') && (
            <button onClick={handleStartInvestigation} disabled={starting} className="btn-primary">
              <Play className="w-4 h-4" /> Start Investigation
            </button>
          )}
          {hasRole('ADMIN', 'INVESTIGATOR', 'ANALYST') && (
            <label className="btn-secondary cursor-pointer">
              <Upload className="w-4 h-4" /> {uploading ? 'Uploading...' : 'Upload Evidence'}
              <input type="file" className="hidden" onChange={handleUpload} accept=".mp4,.avi,.mov,.mkv,.webm,.png,.jpg,.jpeg,.pdf,.csv,.json,.txt,.log" />
            </label>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-slate-800/60">
        {tabs.map(t => (
          <button key={t} onClick={() => setTab(t)} className={`px-4 py-2.5 text-sm capitalize transition-colors border-b-2 -mb-px ${tab === t ? 'text-argus-400 border-argus-500' : 'text-slate-500 border-transparent hover:text-slate-300'}`}>
            {t}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="card p-5 lg:col-span-2">
            <h3 className="section-title mb-3">Description</h3>
            <p className="text-sm text-slate-300 leading-relaxed">{incident.description || 'No description provided.'}</p>
          </div>
          <div className="space-y-4">
            <div className="card p-4">
              <h3 className="section-title mb-3">Details</h3>
              <div className="space-y-2.5 text-sm">
                <div className="flex justify-between"><span className="text-slate-500">Location</span><span className="text-slate-300">{incident.location || '—'}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Source</span><span className="text-slate-300">{incident.source || '—'}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Created</span><span className="text-slate-300">{incident.created_at ? new Date(incident.created_at).toLocaleString() : '—'}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Evidence</span><span className="text-slate-300">{incident.evidence?.length || 0} items</span></div>
              </div>
            </div>
            <div className="card p-4">
              <h3 className="section-title mb-3">Quick Actions</h3>
              <div className="space-y-2">
                <Link to="/live-investigation" className="btn-secondary w-full text-sm justify-start"><Camera className="w-4 h-4" /> Live Camera Investigation</Link>
                <Link to="/evidence" className="btn-secondary w-full text-sm justify-start"><Shield className="w-4 h-4" /> View All Evidence</Link>
                <Link to="/reports" className="btn-secondary w-full text-sm justify-start"><FileText className="w-4 h-4" /> View Reports</Link>
              </div>
            </div>
          </div>
        </div>
      )}

      {tab === 'timeline' && (
        <div className="card p-5">
          <h3 className="section-title mb-4">Investigation Timeline</h3>
          {(incident.investigations?.length > 0) ? (
            <div className="space-y-0">
              {incident.investigations.map(inv => (
                <div key={inv.id} className="relative pl-6 pb-4">
                  <div className="absolute left-0 top-1 w-2.5 h-2.5 rounded-full bg-argus-500 border-2 border-slate-900" />
                  <div className="absolute left-1 top-3.5 w-px h-full bg-slate-800" />
                  <div className="text-sm text-slate-200">{inv.current_step || 'Investigation started'}</div>
                  <div className="text-xs text-slate-500 mt-0.5">{inv.created_at ? new Date(inv.created_at).toLocaleString() : '—'} · {inv.status}</div>
                </div>
              ))}
            </div>
          ) : <p className="text-sm text-slate-500">No investigation timeline yet.</p>}
        </div>
      )}

      {tab === 'evidence' && (
        <div className="space-y-3">
          {(incident.evidence || []).length > 0 ? incident.evidence.map(ev => (
            <div key={ev.id} className="card p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded bg-slate-800 flex items-center justify-center">
                  <Shield className="w-4 h-4 text-slate-400" />
                </div>
                <div>
                  <div className="text-sm text-slate-200">{ev.title || ev.filename}</div>
                  <div className="text-xs text-slate-500">{ev.source_type} · {ev.evidence_type} · {ev.processing_status}</div>
                </div>
              </div>
              <div className="text-right">
                {ev.confidence_score && <span className="badge badge-info">{Math.round(ev.confidence_score * 100)}%</span>}
              </div>
            </div>
          )) : <div className="card p-8 text-center text-sm text-slate-500">No evidence uploaded yet.</div>}
        </div>
      )}

      {tab === 'investigations' && (
        <div className="space-y-3">
          {(incident.investigations || []).map(inv => (
            <Link key={inv.id} to={`/investigations/${inv.id}`} className="card p-4 flex items-center justify-between hover:border-slate-700/60 transition-colors">
              <div>
                <div className="text-sm font-medium text-slate-200">Investigation #{inv.id}</div>
                <div className="text-xs text-slate-500 mt-0.5">{inv.created_at ? new Date(inv.created_at).toLocaleString() : '—'}</div>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-24 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-argus-500 rounded-full" style={{ width: `${inv.progress || 0}%` }} />
                </div>
                <span className="badge badge-info">{inv.status}</span>
              </div>
            </Link>
          ))}
          {(!incident.investigations || incident.investigations.length === 0) && (
            <div className="card p-8 text-center text-sm text-slate-500">No investigations started.</div>
          )}
        </div>
      )}
    </div>
  )
}

function Camera(props) {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" {...props}>
      <path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/>
      <circle cx="12" cy="13" r="3"/>
    </svg>
  )
}
