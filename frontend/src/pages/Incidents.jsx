import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import { Plus, Search, Filter, AlertTriangle, ChevronRight } from 'lucide-react'

const severityColors = {
  LOW: 'badge-low',
  MEDIUM: 'badge-medium',
  HIGH: 'badge-high',
  CRITICAL: 'badge-critical',
}

const statusColors = {
  NEW: 'badge-info',
  INVESTIGATING: 'badge-warning',
  AWAITING_REVIEW: 'badge-medium',
  APPROVED: 'badge-success',
  REJECTED: 'badge-critical',
  RESOLVED: 'badge-success',
  ARCHIVED: 'badge-info',
}

export default function Incidents() {
  const { user, hasRole } = useAuth()
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [filters, setFilters] = useState({ severity: '', status: '' })
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ title: '', description: '', severity: 'MEDIUM', location: '', source: '' })
  const [creating, setCreating] = useState(false)

  const fetchIncidents = async () => {
    const params = { per_page: 50 }
    if (search) params.search = search
    if (filters.severity) params.severity = filters.severity
    if (filters.status) params.status = filters.status
    const res = await api.getIncidents(params)
    if (res.success) setIncidents(res.data.incidents)
    setLoading(false)
  }

  useEffect(() => { fetchIncidents() }, [search, filters])

  const handleCreate = async (e) => {
    e.preventDefault()
    setCreating(true)
    const res = await api.createIncident(form)
    setCreating(false)
    if (res.success) {
      setShowCreate(false)
      setForm({ title: '', description: '', severity: 'MEDIUM', location: '', source: '' })
      fetchIncidents()
    }
  }

  const handleInvestigate = async (incidentId) => {
    await api.startInvestigation(incidentId)
    fetchIncidents()
  }

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Incidents</h1>
          <p className="page-subtitle">{incidents.length} total incidents</p>
        </div>
        {hasRole('ADMIN', 'INVESTIGATOR', 'ANALYST') && (
          <button onClick={() => setShowCreate(true)} className="btn-primary">
            <Plus className="w-4 h-4" /> New Incident
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="card p-3 flex flex-wrap gap-3 items-center">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search incidents..."
            className="input-field pl-9"
          />
        </div>
        <select value={filters.severity} onChange={e => setFilters({ ...filters, severity: e.target.value })} className="input-field w-auto">
          <option value="">All Severity</option>
          <option value="LOW">Low</option>
          <option value="MEDIUM">Medium</option>
          <option value="HIGH">High</option>
          <option value="CRITICAL">Critical</option>
        </select>
        <select value={filters.status} onChange={e => setFilters({ ...filters, status: e.target.value })} className="input-field w-auto">
          <option value="">All Status</option>
          <option value="NEW">New</option>
          <option value="INVESTIGATING">Investigating</option>
          <option value="AWAITING_REVIEW">Awaiting Review</option>
          <option value="APPROVED">Approved</option>
          <option value="RESOLVED">Resolved</option>
        </select>
      </div>

      {/* Table */}
      <div className="card overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-800/60">
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Incident</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden md:table-cell">Severity</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden lg:table-cell">Status</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden lg:table-cell">Location</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden xl:table-cell">Created</th>
              <th className="text-right px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="6" className="px-4 py-12 text-center"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin mx-auto" /></td></tr>
            ) : incidents.length === 0 ? (
              <tr><td colSpan="6" className="px-4 py-12 text-center text-sm text-slate-500">No incidents found</td></tr>
            ) : incidents.map(inc => (
              <tr key={inc.id} className="table-row">
                <td className="px-4 py-3">
                  <Link to={`/incidents/${inc.id}`} className="group">
                    <div className="text-sm font-medium text-slate-200 group-hover:text-argus-400 transition-colors flex items-center gap-2">
                      {inc.severity === 'CRITICAL' && <AlertTriangle className="w-3.5 h-3.5 text-red-400 flex-shrink-0" />}
                      {inc.title}
                    </div>
                    <div className="text-xs text-slate-500 mt-0.5 truncate max-w-md">{inc.description}</div>
                  </Link>
                </td>
                <td className="px-4 py-3 hidden md:table-cell"><span className={severityColors[inc.severity]}>{inc.severity}</span></td>
                <td className="px-4 py-3 hidden lg:table-cell"><span className={statusColors[inc.status]}>{inc.status?.replace(/_/g, ' ')}</span></td>
                <td className="px-4 py-3 text-xs text-slate-400 hidden lg:table-cell">{inc.location || '—'}</td>
                <td className="px-4 py-3 text-xs text-slate-500 hidden xl:table-cell">{inc.created_at ? new Date(inc.created_at).toLocaleDateString() : '—'}</td>
                <td className="px-4 py-3 text-right">
                  <div className="flex items-center justify-end gap-1">
                    {inc.status === 'NEW' && hasRole('ADMIN', 'INVESTIGATOR') && (
                      <button onClick={() => handleInvestigate(inc.id)} className="btn-ghost text-xs py-1 px-2 text-argus-400">
                        Investigate
                      </button>
                    )}
                    <Link to={`/incidents/${inc.id}`} className="btn-ghost text-xs py-1 px-2">
                      <ChevronRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Create modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4" onClick={() => setShowCreate(false)}>
          <div className="card w-full max-w-lg p-6 animate-slide-in" onClick={e => e.stopPropagation()}>
            <h2 className="text-lg font-semibold text-slate-100 mb-4">Create Incident</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-slate-400 mb-1">Title</label>
                <input value={form.title} onChange={e => setForm({ ...form, title: e.target.value })} className="input-field" required />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-400 mb-1">Description</label>
                <textarea value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} className="input-field h-20 resize-none" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-400 mb-1">Severity</label>
                  <select value={form.severity} onChange={e => setForm({ ...form, severity: e.target.value })} className="input-field">
                    <option value="LOW">Low</option>
                    <option value="MEDIUM">Medium</option>
                    <option value="HIGH">High</option>
                    <option value="CRITICAL">Critical</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-400 mb-1">Source</label>
                  <input value={form.source} onChange={e => setForm({ ...form, source: e.target.value })} className="input-field" placeholder="e.g. CCTV, SIEM" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-400 mb-1">Location</label>
                <input value={form.location} onChange={e => setForm({ ...form, location: e.target.value })} className="input-field" placeholder="e.g. Building A, Zone B" />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
                <button type="submit" disabled={creating} className="btn-primary">
                  {creating ? <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
