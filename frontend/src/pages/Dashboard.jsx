import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import {
  AlertTriangle, Search, Shield, Eye, Clock, Activity,
  TrendingUp, ArrowRight, Play
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line, CartesianGrid
} from 'recharts'

const COLORS = { LOW: '#10b981', MEDIUM: '#f59e0b', HIGH: '#f97316', CRITICAL: '#ef4444' }
const STATUS_COLORS = { COMPLETED: '#10b981', RUNNING: '#3b82f6', QUEUED: '#a855f7', FAILED: '#ef4444' }

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-slate-800 border border-slate-700/60 rounded-lg px-3 py-2 text-xs shadow-lg">
      <div className="text-slate-400 mb-1">{label}</div>
      {payload.map((p, i) => (
        <div key={i} className="text-slate-200 font-medium">{p.name}: {p.value}</div>
      ))}
    </div>
  )
}

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getDashboardStats().then(res => {
      if (res.success) setStats(res.data)
      setLoading(false)
    })
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-6 h-6 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (!stats) return <div className="text-slate-500 text-sm">Failed to load dashboard data</div>

  const statCards = [
    { label: 'Total Incidents', value: stats.total_incidents, icon: AlertTriangle, color: 'text-argus-400' },
    { label: 'Active Investigations', value: stats.active_investigations, icon: Search, color: 'text-blue-400' },
    { label: 'Critical Incidents', value: stats.critical_incidents, icon: Shield, color: 'text-red-400' },
    { label: 'Awaiting Review', value: stats.awaiting_review, icon: Eye, color: 'text-amber-400' },
    { label: 'Evidence Processed', value: stats.evidence_processed, icon: Activity, color: 'text-emerald-400' },
    { label: 'High Risk', value: stats.high_risk_incidents, icon: TrendingUp, color: 'text-orange-400' },
  ]

  return (
    <div className="space-y-6 animate-slide-in">
      {/* Page header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Operations Dashboard</h1>
          <p className="page-subtitle">Real-time security operations overview</p>
        </div>
        <Link to="/live-investigation" className="btn-primary">
          <Play className="w-4 h-4" /> Start Live Investigation
        </Link>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {statCards.map(card => (
          <div key={card.label} className="stat-card group hover:border-slate-700/60 transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="section-title">{card.label}</span>
              <card.icon className={`w-4 h-4 ${card.color} opacity-60`} />
            </div>
            <span className="text-2xl font-semibold text-slate-100">{card.value}</span>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Incidents over time */}
        <div className="card p-4 lg:col-span-2">
          <h3 className="text-xs font-semibold text-slate-400 mb-4">INCIDENTS OVER TIME</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={stats.incidents_over_time || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} stroke="#1e293b" tickLine={false} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} stroke="#1e293b" tickLine={false} axisLine={false} width={30} />
              <Tooltip content={<CustomTooltip />} />
              <Line type="monotone" dataKey="count" stroke="#3366ff" strokeWidth={2} dot={false} name="Incidents" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Severity distribution */}
        <div className="card p-4">
          <h3 className="text-xs font-semibold text-slate-400 mb-4">SEVERITY DISTRIBUTION</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={stats.severity_distribution || []}
                dataKey="count"
                nameKey="severity"
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={75}
                strokeWidth={0}
              >
                {(stats.severity_distribution || []).map((entry) => (
                  <Cell key={entry.severity} fill={COLORS[entry.severity] || '#64748b'} />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex flex-wrap gap-3 mt-2">
            {(stats.severity_distribution || []).map(s => (
              <div key={s.severity} className="flex items-center gap-1.5 text-xs text-slate-400">
                <div className="w-2 h-2 rounded-full" style={{ backgroundColor: COLORS[s.severity] }} />
                {s.severity}: {s.count}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Investigation status */}
        <div className="card p-4">
          <h3 className="text-xs font-semibold text-slate-400 mb-4">INVESTIGATION STATUS</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={stats.investigation_status_distribution || []} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
              <XAxis type="number" tick={{ fontSize: 10, fill: '#64748b' }} stroke="#1e293b" tickLine={false} />
              <YAxis type="category" dataKey="status" tick={{ fontSize: 10, fill: '#64748b' }} stroke="#1e293b" tickLine={false} axisLine={false} width={100} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="count" radius={[0, 4, 4, 0]} name="Count">
                {(stats.investigation_status_distribution || []).map((entry) => (
                  <Cell key={entry.status} fill={STATUS_COLORS[entry.status] || '#64748b'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Recent investigations */}
        <div className="card p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xs font-semibold text-slate-400">RECENT INVESTIGATIONS</h3>
            <Link to="/investigations" className="text-xs text-argus-400 hover:text-argus-300 flex items-center gap-1">
              View all <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
          <div className="space-y-2">
            {(stats.recent_investigations || []).map(inv => (
              <Link
                key={inv.id}
                to={`/investigations/${inv.id}`}
                className="flex items-center justify-between p-2.5 rounded-lg bg-slate-800/20 hover:bg-slate-800/40 transition-colors"
              >
                <div className="min-w-0">
                  <div className="text-sm text-slate-200 truncate">{inv.incident_title || `Investigation #${inv.id}`}</div>
                  <div className="text-xs text-slate-500 mt-0.5">{inv.created_at ? new Date(inv.created_at).toLocaleDateString() : '—'}</div>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  {inv.incident_severity && (
                    <span className={`badge-${inv.incident_severity.toLowerCase()}`}>{inv.incident_severity}</span>
                  )}
                  <span className={`badge ${
                    inv.status === 'COMPLETED' ? 'badge-success' :
                    inv.status === 'RUNNING' ? 'badge-info' :
                    inv.status === 'FAILED' ? 'badge-critical' : 'badge-warning'
                  }`}>{inv.status}</span>
                </div>
              </Link>
            ))}
            {(!stats.recent_investigations || stats.recent_investigations.length === 0) && (
              <div className="text-center py-6 text-sm text-slate-500">No investigations yet</div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
