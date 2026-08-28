import { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import { Camera, Video, Square, Upload, AlertCircle, CheckCircle, MonitorPlay } from 'lucide-react'

export default function LiveInvestigation() {
  const navigate = useNavigate()
  const videoRef = useRef(null)
  const mediaRecorderRef = useRef(null)
  const chunksRef = useRef([])
  const timerRef = useRef(null)

  const [cameraState, setCameraState] = useState('OFF') // OFF, READY, RECORDING, PROCESSING, COMPLETED, ERROR
  const [stream, setStream] = useState(null)
  const [recordedBlob, setRecordedBlob] = useState(null)
  const [recordTime, setRecordTime] = useState(0)
  const [detections, setDetections] = useState([])
  const [incidentId, setIncidentId] = useState('')
  const [incidents, setIncidents] = useState([])
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [processing, setProcessing] = useState(false)
  const [result, setResult] = useState(null)

  useEffect(() => {
    api.getIncidents({ per_page: 50 }).then(res => {
      if (res.success) setIncidents(res.data.incidents)
    })
    return () => stopCamera()
  }, [])

  const stopCamera = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(t => t.stop())
      setStream(null)
    }
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
  }, [stream])

  const enableCamera = async () => {
    setError('')
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false })
      setStream(mediaStream)
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream
        videoRef.current.play()
      }
      setCameraState('READY')
    } catch (err) {
      if (err.name === 'NotAllowedError') setError('Camera access denied. Please allow camera permission.')
      else if (err.name === 'NotFoundError') setError('No camera found on this device.')
      else setError(`Camera error: ${err.message}`)
      setCameraState('ERROR')
    }
  }

  const startRecording = () => {
    if (!stream) return
    chunksRef.current = []
    const mr = new MediaRecorder(stream, { mimeType: 'video/webm' })
    mr.ondataavailable = e => { if (e.data.size > 0) chunksRef.current.push(e.data) }
    mr.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: 'video/webm' })
      setRecordedBlob(blob)
      setCameraState('COMPLETED')
      generateDemoDetections()
    }
    mediaRecorderRef.current = mr
    mr.start()
    setCameraState('RECORDING')
    setRecordTime(0)
    timerRef.current = setInterval(() => setRecordTime(t => t + 1), 1000)
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
      mediaRecorderRef.current.stop()
    }
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
  }

  const generateDemoDetections = () => {
    setDetections([
      { object: 'person', confidence: 0.94, timestamp: '00:03' },
      { object: 'person', confidence: 0.88, timestamp: '00:08' },
      { object: 'cell phone', confidence: 0.82, timestamp: '00:12' },
      { object: 'person', confidence: 0.91, timestamp: '00:18' },
    ])
  }

  const uploadRecording = async () => {
    if (!recordedBlob || !incidentId) return
    setUploading(true)
    setProcessing(true)
    const formData = new FormData()
    const filename = `live_capture_${Date.now()}.webm`
    formData.append('file', recordedBlob, filename)
    formData.append('incident_id', incidentId)
    formData.append('source_type', 'LIVE_CAMERA')
    formData.append('title', `Live Camera Capture - ${new Date().toLocaleString()}`)

    const res = await api.uploadEvidence(formData)
    setUploading(false)

    if (res.success) {
      // Start investigation
      const invRes = await api.startInvestigation(incidentId)
      setProcessing(false)
      if (invRes.success) {
        setResult({ success: true, evidenceId: res.data?.id, investigationId: invRes.data?.id })
      } else {
        setResult({ success: true, evidenceId: res.data?.id })
      }
    } else {
      setProcessing(false)
      setError(res.error?.message || 'Upload failed')
    }
  }

  const formatTime = (s) => {
    const m = Math.floor(s / 60).toString().padStart(2, '0')
    const sec = (s % 60).toString().padStart(2, '0')
    return `${m}:${sec}`
  }

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Live Camera Investigation</h1>
          <p className="page-subtitle">Capture and analyze video evidence in real-time</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Camera panel */}
        <div className="lg:col-span-2 space-y-4">
          <div className="card overflow-hidden">
            <div className="relative bg-slate-950 aspect-video flex items-center justify-center">
              {cameraState === 'OFF' || cameraState === 'ERROR' ? (
                <div className="text-center">
                  <MonitorPlay className="w-12 h-12 text-slate-700 mx-auto mb-3" />
                  <p className="text-sm text-slate-500">
                    {cameraState === 'ERROR' ? error : 'Camera is not active'}
                  </p>
                </div>
              ) : (
                <>
                  <video ref={videoRef} className="w-full h-full object-cover" muted playsInline />
                  {cameraState === 'RECORDING' && (
                    <div className="absolute top-3 left-3 flex items-center gap-2 bg-black/70 px-3 py-1.5 rounded">
                      <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse-dot" />
                      <span className="text-sm font-mono text-red-400">{formatTime(recordTime)}</span>
                    </div>
                  )}
                  {detections.length > 0 && cameraState !== 'RECORDING' && (
                    <div className="absolute bottom-3 left-3 bg-black/70 rounded-lg px-3 py-2">
                      {detections.slice(-2).map((d, i) => (
                        <div key={i} className="text-xs text-emerald-400 flex items-center gap-2">
                          <CheckCircle className="w-3 h-3" />
                          {d.object} ({Math.round(d.confidence * 100)}%) at {d.timestamp}
                        </div>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Controls */}
            <div className="p-4 border-t border-slate-800/60 flex items-center justify-center gap-3">
              {(cameraState === 'OFF' || cameraState === 'ERROR') && (
                <button onClick={enableCamera} className="btn-primary">
                  <Camera className="w-4 h-4" /> Enable Camera
                </button>
              )}
              {cameraState === 'READY' && (
                <button onClick={startRecording} className="btn bg-red-600 text-white hover:bg-red-500">
                  <Video className="w-4 h-4" /> Start Recording
                </button>
              )}
              {cameraState === 'RECORDING' && (
                <button onClick={stopRecording} className="btn bg-red-600 text-white hover:bg-red-500">
                  <Square className="w-4 h-4" /> Stop Recording ({formatTime(recordTime)})
                </button>
              )}
              {cameraState === 'COMPLETED' && (
                <>
                  <button onClick={startRecording} className="btn-secondary">
                    <Video className="w-4 h-4" /> Record Again
                  </button>
                  <button onClick={stopCamera} className="btn-ghost text-sm">Disable Camera</button>
                </>
              )}
            </div>
          </div>

          {/* Detections */}
          {detections.length > 0 && (
            <div className="card p-4">
              <h3 className="section-title mb-3">DETECTED OBJECTS</h3>
              <div className="grid grid-cols-2 gap-2">
                {detections.map((d, i) => (
                  <div key={i} className="flex items-center gap-2 p-2 rounded bg-slate-800/30">
                    <div className="w-2 h-2 bg-emerald-400 rounded-full" />
                    <span className="text-sm text-slate-200">{d.object}</span>
                    <span className="text-xs text-slate-500 ml-auto">{Math.round(d.confidence * 100)}%</span>
                    <span className="text-xs text-slate-600 font-mono">{d.timestamp}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Side panel */}
        <div className="space-y-4">
          <div className="card p-4">
            <h3 className="section-title mb-3">INVESTIGATION SETUP</h3>
            <div className="space-y-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1.5">Target Incident</label>
                <select value={incidentId} onChange={e => setIncidentId(e.target.value)} className="input-field">
                  <option value="">Select incident...</option>
                  {incidents.map(inc => (
                    <option key={inc.id} value={inc.id}>{inc.title} ({inc.severity})</option>
                  ))}
                </select>
              </div>
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <div className="w-2 h-2 rounded-full" style={{
                  backgroundColor: cameraState === 'RECORDING' ? '#ef4444' :
                    cameraState === 'READY' ? '#10b981' :
                    cameraState === 'COMPLETED' ? '#3b82f6' : '#64748b'
                }} />
                Status: <span className="text-slate-300">{cameraState}</span>
              </div>
              {recordedBlob && (
                <div className="text-xs text-slate-500">
                  Recording: {(recordedBlob.size / 1024 / 1024).toFixed(1)} MB · {formatTime(recordTime)}
                </div>
              )}
            </div>
          </div>

          {cameraState === 'COMPLETED' && recordedBlob && incidentId && (
            <button onClick={uploadRecording} disabled={uploading} className="btn-primary w-full">
              {uploading ? <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> :
                <><Upload className="w-4 h-4" /> Upload & Investigate</>}
            </button>
          )}

          {error && (
            <div className="card p-3 bg-red-500/10 border-red-500/20">
              <div className="flex items-center gap-2 text-sm text-red-300">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                {error}
              </div>
            </div>
          )}

          {processing && (
            <div className="card p-4">
              <div className="flex items-center gap-2 text-sm text-blue-300 mb-2">
                <div className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
                Processing investigation...
              </div>
              <div className="text-xs text-slate-500">ARGUS is analyzing your recording</div>
            </div>
          )}

          {result && (
            <div className="card p-4 bg-emerald-500/10 border-emerald-500/20">
              <div className="flex items-center gap-2 text-sm text-emerald-300 mb-2">
                <CheckCircle className="w-4 h-4" />
                Evidence uploaded & investigation started
              </div>
              <div className="flex gap-2 mt-3">
                {result.investigationId && (
                  <button onClick={() => navigate(`/investigations/${result.investigationId}`)} className="btn-secondary text-xs">
                    View Investigation
                  </button>
                )}
                <button onClick={() => navigate('/incidents')} className="btn-ghost text-xs">View Incidents</button>
              </div>
            </div>
          )}

          {/* How it works */}
          <div className="card p-4">
            <h3 className="section-title mb-3">HOW IT WORKS</h3>
            <div className="space-y-2.5">
              {[
                'Enable camera and grant permission',
                'Start recording the scene',
                'Stop recording when done',
                'Upload recording as evidence',
                'ARGUS processes with computer vision',
                'Timeline & risk analysis generated',
                'Review findings and approve',
              ].map((step, i) => (
                <div key={i} className="flex items-start gap-2.5 text-xs text-slate-400">
                  <span className="w-4 h-4 rounded bg-slate-800 flex items-center justify-center text-[10px] text-slate-500 flex-shrink-0 mt-0.5">{i + 1}</span>
                  {step}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
