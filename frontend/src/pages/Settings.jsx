import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { Settings as SettingsIcon, User, Shield, Bell } from 'lucide-react'

export default function Settings() {
  const { user } = useAuth()
  const [tab, setTab] = useState('profile')

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings</h1>
          <p className="page-subtitle">System and account configuration</p>
        </div>
      </div>

      <div className="flex gap-1 border-b border-slate-800/60">
        {[
          { id: 'profile', label: 'Profile', icon: User },
          { id: 'ai', label: 'AI Configuration', icon: Shield },
          { id: 'notifications', label: 'Notifications', icon: Bell },
        ].map(t => (
          <button key={t.id} onClick={() => setTab(t.id)} className={`flex items-center gap-1.5 px-4 py-2.5 text-sm transition-colors border-b-2 -mb-px ${tab === t.id ? 'text-argus-400 border-argus-500' : 'text-slate-500 border-transparent hover:text-slate-300'}`}>
            <t.icon className="w-3.5 h-3.5" /> {t.label}
          </button>
        ))}
      </div>

      {tab === 'profile' && (
        <div className="card p-6 max-w-lg">
          <h3 className="section-title mb-4">Account Information</h3>
          <div className="space-y-4">
            <div className="flex items-center gap-4 mb-4">
              <div className="w-14 h-14 rounded-xl bg-slate-800 flex items-center justify-center text-lg font-medium text-slate-300">
                {user?.first_name?.[0] || user?.email?.[0]?.toUpperCase()}
              </div>
              <div>
                <div className="text-base font-medium text-slate-200">{user?.first_name} {user?.last_name}</div>
                <div className="text-sm text-slate-500">{user?.email}</div>
                <span className={`badge mt-1 ${
                  user?.role?.name === 'ADMIN' ? 'badge-critical' :
                  user?.role?.name === 'INVESTIGATOR' ? 'badge-info' :
                  user?.role?.name === 'ANALYST' ? 'badge-success' : 'badge-warning'
                }`}>{user?.role?.name}</span>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-slate-400 mb-1">First Name</label>
                <input type="text" defaultValue={user?.first_name} className="input-field" readOnly />
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Last Name</label>
                <input type="text" defaultValue={user?.last_name} className="input-field" readOnly />
              </div>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Email</label>
              <input type="email" defaultValue={user?.email} className="input-field" readOnly />
            </div>
          </div>
        </div>
      )}

      {tab === 'ai' && (
        <div className="card p-6 max-w-lg">
          <h3 className="section-title mb-4">AI Provider Configuration</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">LLM Provider</label>
              <select className="input-field" defaultValue="demo">
                <option value="demo">Demo Mode (no API required)</option>
                <option value="openai">OpenAI</option>
                <option value="anthropic">Anthropic</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">API Key</label>
              <input type="password" className="input-field" placeholder="Set via environment variable" readOnly />
              <p className="text-xs text-slate-600 mt-1">Configure via LLM_API_KEY environment variable</p>
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Embedding Provider</label>
              <select className="input-field" defaultValue="demo">
                <option value="demo">Demo Mode</option>
                <option value="openai">OpenAI Embeddings</option>
              </select>
            </div>
            <div className="p-3 rounded-lg bg-slate-800/30 border border-slate-800/60">
              <p className="text-xs text-slate-500">ARGUS is running in demo mode. AI services will use deterministic reasoning based on available evidence without external API calls.</p>
            </div>
          </div>
        </div>
      )}

      {tab === 'notifications' && (
        <div className="card p-6 max-w-lg">
          <h3 className="section-title mb-4">Notification Preferences</h3>
          <div className="space-y-4">
            {[
              { label: 'Critical incident alerts', desc: 'Immediate notification for critical incidents', default: true },
              { label: 'Investigation completion', desc: 'When an investigation finishes processing', default: true },
              { label: 'Approval requests', desc: 'When findings require human review', default: true },
              { label: 'Assignment notifications', desc: 'When incidents are assigned to you', default: true },
              { label: 'Failed analysis alerts', desc: 'When analysis or processing fails', default: false },
            ].map((pref, i) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg bg-slate-800/20">
                <div>
                  <div className="text-sm text-slate-200">{pref.label}</div>
                  <div className="text-xs text-slate-500">{pref.desc}</div>
                </div>
                <div className={`w-9 h-5 rounded-full transition-colors cursor-pointer ${pref.default ? 'bg-argus-600' : 'bg-slate-700'}`}>
                  <div className={`w-4 h-4 rounded-full bg-white transition-transform mt-0.5 ${pref.default ? 'ml-[18px]' : 'ml-0.5'}`} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
