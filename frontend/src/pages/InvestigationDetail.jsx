import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import { ArrowLeft, CheckCircle, Circle, XCircle, Clock, AlertTriangle, Shield, FileText, Play, RotateCcw, StopCircle } from 'lucide-react'

export default function InvestigationDetail() {
  const { id } = useParams()
  const { hasRole } = useAuth()
  const [inv, setInv] = useState(null)
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState('steps')
  const [approving, setApproving] = useState(false)

  const fetchInv = async () => {
    const res = await api.getInvestigation(id)
    if (res.success) setInv(res.data)
    setLoading(false)
  }

  useEffect(() => { fetchInv() }, [id])

  const handleApprove = async () => {
    setApproving(true)
    await api.approveInvestigation(id, { comments: 'Approved by investigator' })
    setApproving(false)
    fetchInv()
  }

  const handleReject = async () => {
    setApproving(true)
    await api.rejectInvestigation(id, { comments: 'Rejected - needs more evidence' })
    setApproving(false)
    fetchInv()
  }

  const handleRerun = async () => {
    await api.rerunInvestigation(id)
    fetchInv()
  }

  const handleStop = async () => {
    await api.stopInvestigation(id)
    fetchInv()
  }

  if (loading) return <div className="flex items-center justify-center h-64"><div className="w-6 h-6 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" /></div>
  if (!inv) return <div className="text-slate-500 text-sm">Investigation not found</div>

  const risk = inv.risk_score
  const steps = inv.steps || []
  const findings = inv.findings || []
  const timeline = inv.timeline || []
  const report = inv.report

  const tabs = [
    { id: 'steps', label: 'Steps' },
    { id: 'findings', label: `Findings (${findings.length})` },
    { id: 'timeline', label: 'Timeline' },
    { id: 'risk', label: 'Risk' },
    { id: 'report', label: 'Report' },
  ]

  const stepIcon = (status) => {
    switch(status) {
      case 'COMPLETED': return <CheckCircle className="w-4 h-4 text-emerald-400" />
      case 'RUNNING': return <Clock className="w-4 h-4 text-blue-400 animate-pulse" />
      case 'FAILED': return <XCircle className="w-4 h-4 text-red-400" />
      default: return <Circle className="w-4 h-4 text-slate-600" />
    }
  }

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="flex items-center gap-3">
        <Link to="/investigations" className="btn-ghost p-1.5"><ArrowLeft className="w-4 h-4" /></Link>
        <div className="flex-1">
          <h1 className="page-title">
            Investigation #{inv.id}
            {inv.incident && <span className="text-slate-500 font-normal ml-2">— {inv.incident.title}</span>}
          </h1>
          <div className="flex items-center gap-2 mt-1">
            <span className={`badge ${
              inv.status === 'COMPLETED' ? 'badge-success' :
              inv.status === 'RUNNING' ? 'badge-info' :
              inv.status === 'FAILED' ? 'badge-critical' : 'badge-warning'
            }`}>{inv.status}</span>
            {inv.incident?.severity && <span className={`badge-${inv.incident.severity.toLowerCase()}`}>{inv.incident.severity}</span>}
          </div>
        </div>
        <div className="flex gap-2">
          {inv.status === 'RUNNING' && hasRole('ADMIN', 'INVESTIGATOR') && (
            <button onClick={handleStop} className="btn-danger"><StopCircle className="w-4 h-4" /> Stop</button>
          )}
          {inv.status === 'FAILED' && hasRole('ADMIN', 'INVESTIGATOR') && (
            <button onClick={handleRerun} className="btn-secondary"><RotateCcw className="w-4 h-4" /> Rerun</button>
          )}
          {inv.status === 'COMPLETED' && hasRole('ADMIN', 'INVESTIGATOR') && (
            <>
              <button onClick={handleApprove} disabled={approving} className="btn-primary"><CheckCircle className="w-4 h-4" /> Approve</button>
              <button onClick={handleReject} disabled={approving} className="btn-danger"><XCircle className="w-4 h-4" /> Reject</button>
            </>
          )}
        </div>
      </div>

      {/* Progress bar */}
      <div className="card p-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-slate-400">{inv.current_step || 'Not started'}</span>
          <span className="text-xs font-medium text-slate-300">{inv.progress || 0}%</span>
        </div>
        <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
          <div className="h-full bg-argus-500 rounded-full transition-all duration-500" style={{ width: `${inv.progress || 0}%` }} />
        </div>
        {inv.reasoning_summary && (
          <p className="text-xs text-slate-500 mt-2 leading-relaxed">{inv.reasoning_summary}</p>
        )}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-slate-800/60">
        {tabs.map(t => (
          <button key={t.id} onClick={() => setTab(t.id)} className={`px-4 py-2.5 text-sm transition-colors border-b-2 -mb-px ${tab === t.id ? 'text-argus-400 border-argus-500' : 'text-slate-500 border-transparent hover:text-slate-300'}`}>
            {t.label}
          </button>
        ))}
      </div>

      {/* Steps tab */}
      {tab === 'steps' && (
        <div className="card p-5">
          <div className="space-y-0">
            {steps.map((step, i) => (
              <div key={step.id} className="flex items-start gap-3 pb-4 relative">
                <div className="flex-shrink-0 mt-0.5">{stepIcon(step.status)}</div>
                <div className="flex-1 min-w-0">
                  <div className="text-sm text-slate-200">{step.step_name}</div>
                  <div className="text-xs text-slate-500 mt-0.5">
                    {step.tool_name && <span className="font-mono">{step.tool_name}</span>}
                    {step.result_summary && <span className="ml-2">— {step.result_summary.substring(0, 80)}</span>}
                  </div>
                </div>
                {step.status === 'RUNNING' && <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Findings tab */}
      {tab === 'findings' && (
        <div className="space-y-3">
          {findings.length === 0 ? (
            <div className="card p-8 text-center text-sm text-slate-500">No findings yet</div>
          ) : findings.map(f => (
            <div key={f.id} className="card p-5">
              <div className="flex items-start justify-between mb-2">
                <h3 className="text-sm font-medium text-slate-200">{f.title}</h3>
                <span className={`badge ${
                  f.status === 'CONFIRMED' ? 'badge-success' :
                  f.status === 'LIKELY' ? 'badge-info' :
                  f.status === 'POSSIBLE' ? 'badge-warning' : 'badge-critical'
                }`}>{f.status}</span>
              </div>
              <p className="text-sm text-slate-400 mb-3">{f.description}</p>
              <div className="flex items-center gap-4 text-xs text-slate-500">
                <span>Confidence: <span className="text-slate-300">{Math.round(f.confidence * 100)}%</span></span>
                {f.reasoning && <span className="truncate max-w-sm">{f.reasoning}</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Timeline tab */}
      {tab === 'timeline' && (
        <div className="card p-5">
          {timeline.length === 0 ? (
            <div className="text-center text-sm text-slate-500 py-8">No timeline events</div>
          ) : (
            <div className="relative pl-6">
              {timeline.map((event, i) => (
                <div key={event.id} className="relative pb-6 last:pb-0">
                  <div className="absolute left-0 top-1 w-2.5 h-2.5 rounded-full border-2 border-slate-900" style={{
                    backgroundColor: event.severity === 'CRITICAL' ? '#ef4444' : event.severity === 'HIGH' ? '#f97316' : event.severity === 'MEDIUM' ? '#f59e0b' : '#3b82f6'
                  }} />
                  {i < timeline.length - 1 && <div className="absolute left-1 top-3.5 w-px h-full bg-slate-800" />}
                  <div className="text-sm text-slate-200">{event.title}</div>
                  <div className="text-xs text-slate-500 mt-0.5">{event.description}</div>
                  <div className="text-[10px] text-slate-600 mt-1 font-mono">{event.event_time ? new Date(event.event_time).toLocaleString() : '—'} · {event.source}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Risk tab */}
      {tab === 'risk' && (
        <div className="space-y-4">
          {risk ? (
            <>
              <div className="card p-6 text-center">
                <div className="text-xs uppercase tracking-wider text-slate-500 mb-2">Risk Score</div>
                <div className="text-5xl font-bold mb-2" style={{
                  color: risk.severity === 'CRITICAL' ? '#ef4444' : risk.severity === 'HIGH' ? '#f97316' : risk.severity === 'MEDIUM' ? '#f59e0b' : '#10b981'
                }}>
                  {risk.score}
                </div>
                <span className={`badge-${risk.severity.toLowerCase()}`}>{risk.severity}</span>
                {risk.explanation && <p className="text-xs text-slate-500 mt-3 max-w-lg mx-auto">{risk.explanation}</p>}
              </div>
              {risk.factors && (
                <div className="card p-5">
                  <h3 className="section-title mb-3">Risk Factors</h3>
                  <div className="space-y-2">
                    {(typeof risk.factors === 'string' ? JSON.parse(risk.factors) : risk.factors).map((f, i) => (
                      <div key={i} className="flex items-center justify-between p-2.5 rounded bg-slate-800/30">
                        <div>
                          <div className="text-sm text-slate-200">{f.factor}</div>
                          <div className="text-xs text-slate-500">{f.details}</div>
                        </div>
                        <span className="text-sm font-mono font-medium text-slate-300">+{f.impact}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : <div className="card p-8 text-center text-sm text-slate-500">Risk score not calculated yet</div>}
        </div>
      )}

      {/* Report tab */}
      {tab === 'report' && (
        <div className="space-y-4">
          {report ? (
            <>
              <div className="card p-5">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg font-semibold text-slate-100">{report.title}</h2>
                  <span className={`badge ${report.human_review_status === 'APPROVED' ? 'badge-success' : report.human_review_status === 'REJECTED' ? 'badge-critical' : 'badge-warning'}`}>
                    {report.human_review_status}
                  </span>
                </div>
                {[
                  ['Executive Summary', report.executive_summary],
                  ['Incident Overview', report.incident_overview],
                  ['Timeline', report.timeline_section],
                  ['Evidence Collected', report.evidence_collected],
                  ['Evidence Correlation', report.evidence_correlation],
                  ['Entities Involved', report.entities_involved],
                  ['Key Findings', report.key_findings],
                  ['Risk Assessment', report.risk_assessment],
                  ['Confidence Level', report.confidence_level],
                  ['Recommended Actions', report.recommended_actions],
                ].filter(([,v]) => v).map(([label, value]) => (
                  <div key={label} className="mb-4 last:mb-0">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">{label}</h4>
                    <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">{value}</p>
                  </div>
                ))}
              </div>
            </>
          ) : <div className="card p-8 text-center text-sm text-slate-500">Report not generated yet</div>}
        </div>
      )}
    </div>
  )
}
