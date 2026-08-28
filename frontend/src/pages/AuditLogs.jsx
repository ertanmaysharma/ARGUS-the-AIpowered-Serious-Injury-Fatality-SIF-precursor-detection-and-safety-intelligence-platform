import { useState, useEffect } from 'react'
import api from '../services/api'
import { ClipboardList } from 'lucide-react'

export default function AuditLogs() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [actionFilter, setActionFilter] = useState('')

  useEffect(() => {
    const params = { per_page: 100 }
    if (actionFilter) params.action = actionFilter
    api.getAuditLogs(params).then(res => {
      if (res.success) setLogs(res.data.logs)
      setLoading(false)
    })
  }, [actionFilter])

  const actionColor = (action) => {
    if (action.includes('LOGIN') || action.includes('REGISTER')) return 'text-blue-400'
    if (action.includes('CREATE') || action.includes('UPLOAD')) return 'text-emerald-400'
    if (action.includes('DELETE') || action.includes('REJECT')) return 'text-red-400'
    if (action.includes('APPROVE')) return 'text-emerald-400'
    return 'text-slate-400'
  }

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Audit Logs</h1>
          <p className="page-subtitle">System activity audit trail</p>
        </div>
      </div>

      <div className="card p-3 flex gap-2">
        {['', 'LOGIN', 'LOGOUT', 'INCIDENT_CREATED', 'INVESTIGATION_STARTED', 'EVIDENCE_UPLOADED', 'APPROVED', 'REJECTED'].map(a => (
          <button key={a} onClick={() => setActionFilter(a)} className={`btn-ghost text-xs ${actionFilter === a ? 'bg-slate-800 text-slate-200' : ''}`}>
            {a || 'All'}
          </button>
        ))}
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-800/60">
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Timestamp</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">User</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Action</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden md:table-cell">Resource</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden lg:table-cell">IP</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="5" className="px-4 py-12 text-center"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin mx-auto" /></td></tr>
            ) : logs.length === 0 ? (
              <tr><td colSpan="5" className="px-4 py-12 text-center text-sm text-slate-500">No audit logs found</td></tr>
            ) : logs.map(log => (
              <tr key={log.id} className="table-row">
                <td className="px-4 py-3 text-xs font-mono text-slate-400">{log.created_at ? new Date(log.created_at).toLocaleString() : '—'}</td>
                <td className="px-4 py-3 text-sm text-slate-300">{log.user_email || '—'}</td>
                <td className="px-4 py-3"><span className={`text-sm font-mono ${actionColor(log.action)}`}>{log.action}</span></td>
                <td className="px-4 py-3 text-xs text-slate-500 hidden md:table-cell">{log.resource_type}{log.resource_id ? ` #${log.resource_id}` : ''}</td>
                <td className="px-4 py-3 text-xs text-slate-600 font-mono hidden lg:table-cell">{log.ip_address || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
