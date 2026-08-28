import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { ChevronRight, Clock, CheckCircle, AlertCircle } from 'lucide-react'

export default function Investigations() {
  const [investigations, setInvestigations] = useState([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('')

  useEffect(() => {
    const params = { per_page: 50 }
    if (statusFilter) params.status = statusFilter
    api.getInvestigations(params).then(res => {
      if (res.success) setInvestigations(res.data.investigations)
      setLoading(false)
    })
  }, [statusFilter])

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Investigations</h1>
          <p className="page-subtitle">{investigations.length} investigations</p>
        </div>
      </div>

      <div className="card p-3 flex gap-2">
        {['', 'QUEUED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED'].map(s => (
          <button key={s} onClick={() => setStatusFilter(s)} className={`btn-ghost text-xs ${statusFilter === s ? 'bg-slate-800 text-slate-200' : ''}`}>
            {s || 'All'}
          </button>
        ))}
      </div>

      <div className="space-y-2">
        {loading ? (
          <div className="flex items-center justify-center h-32"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" /></div>
        ) : investigations.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">No investigations found</div>
        ) : investigations.map(inv => (
          <Link key={inv.id} to={`/investigations/${inv.id}`} className="card-hover p-4 flex items-center gap-4">
            <div className="flex-shrink-0">
              {inv.status === 'COMPLETED' ? <CheckCircle className="w-5 h-5 text-emerald-400" /> :
               inv.status === 'FAILED' ? <AlertCircle className="w-5 h-5 text-red-400" /> :
               inv.status === 'RUNNING' ? <Clock className="w-5 h-5 text-blue-400 animate-pulse" /> :
               <Clock className="w-5 h-5 text-slate-500" />}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-slate-200 truncate">{inv.incident_title || `Investigation #${inv.id}`}</div>
              <div className="text-xs text-slate-500 mt-0.5">
                {inv.created_at ? new Date(inv.created_at).toLocaleString() : '—'}
                {inv.current_step && <span className="ml-2">· {inv.current_step}</span>}
              </div>
            </div>
            <div className="flex items-center gap-3 flex-shrink-0">
              <div className="w-20">
                <div className="flex justify-between text-[10px] text-slate-500 mb-1">
                  <span>{inv.progress || 0}%</span>
                </div>
                <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-argus-500 rounded-full transition-all duration-300" style={{ width: `${inv.progress || 0}%` }} />
                </div>
              </div>
              {inv.incident_severity && (
                <span className={`badge-${inv.incident_severity.toLowerCase()}`}>{inv.incident_severity}</span>
              )}
              <span className={`badge ${
                inv.status === 'COMPLETED' ? 'badge-success' :
                inv.status === 'RUNNING' ? 'badge-info' :
                inv.status === 'FAILED' ? 'badge-critical' : 'badge-warning'
              }`}>{inv.status}</span>
              <ChevronRight className="w-4 h-4 text-slate-600" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
