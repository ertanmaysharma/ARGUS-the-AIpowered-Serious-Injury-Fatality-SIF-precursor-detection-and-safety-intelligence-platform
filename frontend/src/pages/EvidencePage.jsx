import { useState, useEffect } from 'react'
import api from '../services/api'
import { Shield, Filter, Eye } from 'lucide-react'

const typeIcons = { video: '🎬', image: '🖼️', log: '📋', pdf: '📄', csv: '📊', json: '{ }', text: '📝' }

export default function EvidencePage() {
  const [evidence, setEvidence] = useState([])
  const [loading, setLoading] = useState(true)
  const [sourceFilter, setSourceFilter] = useState('')
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    const params = { per_page: 50 }
    if (sourceFilter) params.source_type = sourceFilter
    api.getEvidence(params).then(res => {
      if (res.success) setEvidence(res.data.evidence)
      setLoading(false)
    })
  }, [sourceFilter])

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Evidence</h1>
          <p className="page-subtitle">{evidence.length} evidence items collected</p>
        </div>
      </div>

      <div className="card p-3 flex gap-2">
        {['', 'UPLOAD', 'LIVE_CAMERA', 'CCTV', 'LOG', 'DOCUMENT'].map(s => (
          <button key={s} onClick={() => setSourceFilter(s)} className={`btn-ghost text-xs ${sourceFilter === s ? 'bg-slate-800 text-slate-200' : ''}`}>
            {s || 'All'}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {loading ? (
          <div className="col-span-3 flex items-center justify-center h-32"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin" /></div>
        ) : evidence.length === 0 ? (
          <div className="col-span-3 card p-8 text-center text-sm text-slate-500">No evidence found</div>
        ) : evidence.map(ev => (
          <div key={ev.id} className="card-hover p-4 cursor-pointer" onClick={() => setSelected(ev)}>
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center text-lg flex-shrink-0">
                {typeIcons[ev.evidence_type] || '📎'}
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-sm font-medium text-slate-200 truncate">{ev.title || ev.filename || 'Evidence'}</div>
                <div className="text-xs text-slate-500 mt-0.5">{ev.source_type} · {ev.evidence_type}</div>
              </div>
            </div>
            <div className="flex items-center justify-between mt-3 pt-3 border-t border-slate-800/40">
              <span className={`badge ${
                ev.processing_status === 'COMPLETED' ? 'badge-success' :
                ev.processing_status === 'PROCESSING' ? 'badge-info' :
                ev.processing_status === 'FAILED' ? 'badge-critical' : 'badge-warning'
              }`}>{ev.processing_status}</span>
              {ev.confidence_score && (
                <span className="text-xs text-slate-500">{Math.round(ev.confidence_score * 100)}% confidence</span>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Detail modal */}
      {selected && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4" onClick={() => setSelected(null)}>
          <div className="card w-full max-w-lg p-6 animate-slide-in" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-slate-100">{selected.title || 'Evidence Detail'}</h2>
              <button onClick={() => setSelected(null)} className="btn-ghost text-xs">Close</button>
            </div>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between"><span className="text-slate-500">Type</span><span className="text-slate-300">{selected.evidence_type}</span></div>
              <div className="flex justify-between"><span className="text-slate-500">Source</span><span className="text-slate-300">{selected.source_type}</span></div>
              <div className="flex justify-between"><span className="text-slate-500">Status</span><span className={`badge ${
                selected.processing_status === 'COMPLETED' ? 'badge-success' : 'badge-warning'
              }`}>{selected.processing_status}</span></div>
              {selected.filename && <div className="flex justify-between"><span className="text-slate-500">File</span><span className="text-slate-300 font-mono text-xs">{selected.filename}</span></div>}
              {selected.file_size && <div className="flex justify-between"><span className="text-slate-500">Size</span><span className="text-slate-300">{(selected.file_size / 1024).toFixed(1)} KB</span></div>}
              {selected.checksum && <div className="flex justify-between"><span className="text-slate-500">Checksum</span><span className="text-slate-300 font-mono text-xs truncate max-w-xs">{selected.checksum}</span></div>}
              <div className="flex justify-between"><span className="text-slate-500">Created</span><span className="text-slate-300">{selected.created_at ? new Date(selected.created_at).toLocaleString() : '—'}</span></div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
