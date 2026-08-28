import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Eye, EyeOff, AlertCircle } from 'lucide-react'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    const result = await login(email, password)
    setLoading(false)
    if (result.success) navigate('/dashboard')
    else setError(result.error?.message || 'Login failed')
  }

  const quickLogin = (email) => {
    setEmail(email)
    setPassword('password123')
  }

  return (
    <div className="min-h-screen bg-slate-950 flex">
      {/* Left panel */}
      <div className="hidden lg:flex lg:w-1/2 bg-slate-900 border-r border-slate-800/60 flex-col justify-center px-16">
        <div className="max-w-md">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-10 h-10 rounded-lg bg-argus-600 flex items-center justify-center">
              <Eye className="w-5 h-5 text-white" />
            </div>
            <span className="text-xl font-semibold text-slate-100">ARGUS</span>
          </div>
          <h1 className="text-3xl font-bold text-slate-100 mb-4 leading-tight">
            Autonomous AI<br />Investigation Agent
          </h1>
          <p className="text-slate-400 text-sm leading-relaxed mb-8">
            ARGUS bridges the gap between detection and investigation. It autonomously collects evidence, 
            correlates events, reasons over findings, and generates explainable investigation reports — 
            all with human-in-the-loop approval.
          </p>
          <div className="space-y-3">
            {[
              'Multi-source evidence correlation',
              'Computer vision analysis (OpenCV + YOLO)',
              'RAG-powered historical context retrieval',
              'Explainable AI findings with confidence scores',
              'Full audit trail and compliance reporting',
            ].map((feature, i) => (
              <div key={i} className="flex items-center gap-2 text-sm text-slate-400">
                <div className="w-1.5 h-1.5 rounded-full bg-argus-500/60 flex-shrink-0" />
                {feature}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right panel - login form */}
      <div className="flex-1 flex items-center justify-center px-6">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex items-center gap-2.5 mb-8">
            <div className="w-8 h-8 rounded bg-argus-600 flex items-center justify-center">
              <Eye className="w-4 h-4 text-white" />
            </div>
            <span className="text-lg font-semibold text-slate-100">ARGUS</span>
          </div>

          <h2 className="text-xl font-semibold text-slate-100 mb-1">Sign in</h2>
          <p className="text-sm text-slate-500 mb-6">Enter your credentials to access the platform</p>

          {error && (
            <div className="flex items-center gap-2 px-3 py-2.5 rounded-lg bg-red-500/10 border border-red-500/20 mb-4 animate-slide-in">
              <AlertCircle className="w-4 h-4 text-red-400 flex-shrink-0" />
              <span className="text-sm text-red-300">{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1.5">Email</label>
              <input
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                className="input-field"
                placeholder="you@company.com"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1.5">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  className="input-field pr-10"
                  placeholder="••••••••"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full">
              {loading ? <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> : 'Sign in'}
            </button>
          </form>

          {/* Quick login buttons */}
          <div className="mt-8 pt-6 border-t border-slate-800/60">
            <p className="text-xs text-slate-500 mb-3">Quick demo access:</p>
            <div className="grid grid-cols-2 gap-2">
              {[
                { email: 'admin@example.com', label: 'Admin' },
                { email: 'investigator@example.com', label: 'Investigator' },
                { email: 'analyst@example.com', label: 'Analyst' },
                { email: 'viewer@example.com', label: 'Viewer' },
              ].map(item => (
                <button
                  key={item.email}
                  onClick={() => quickLogin(item.email)}
                  className="btn-secondary text-xs py-1.5"
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
