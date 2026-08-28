import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { FileText, ArrowRight } from 'lucide-react'

export default function Reports() {
  const [investigations, setInvestigations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getInvestigations({ per_page: 50 }).then(res => {
      if (res.success) {
        const withReports = res.data.investigations.filter(i => i.status === 'COMPLETED')
        setInvestigations(withReports)
      }
      setLoading(false)
    })
  }, [])

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Investigation Reports</h1>
          <p className="page-subtitle">Generated investigation reports</p>
        </div>
      </div>

      <div className="space-y-2">
        {loading ? (
          <div className="flex items-center justify-center h-32"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" /></div>
        ) : investigations.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">No completed investigations with reports</div>
        ) : investigations.map(inv => (
          <Link key={inv.id} to={`/investigations/${inv.id}`} className="card-hover p-4 flex items-center gap-4">
            <div className="w-10 h-10 rounded-lg bg-argus-600/10 flex items-center justify-center flex-shrink-0">
              <FileText className="w-5 h-5 text-argus-400" />
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-slate-200">{inv.incident_title || `Investigation #${inv.id}`}</div>
              <div className="text-xs text-slate-500 mt-0.5">
                Completed {inv.completed_at ? new Date(inv.completed_at).toLocaleString() : '—'}
              </div>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <span className="badge badge-success">Report Ready</span>
              <ArrowRight className="w-4 h-4 text-slate-600" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
