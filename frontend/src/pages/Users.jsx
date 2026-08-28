import { useState, useEffect } from 'react'
import api from '../services/api'
import { Users as UsersIcon, Shield } from 'lucide-react'

const roleColors = {
  ADMIN: 'badge-critical',
  INVESTIGATOR: 'badge-info',
  ANALYST: 'badge-success',
  VIEWER: 'badge-warning',
}

export default function Users() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getUsers().then(res => {
      if (res.success) setUsers(res.data)
      setLoading(false)
    })
  }, [])

  const toggleActive = async (userId, current) => {
    await api.updateUser(userId, { is_active: !current })
    const res = await api.getUsers()
    if (res.success) setUsers(res.data)
  }

  return (
    <div className="space-y-5 animate-slide-in">
      <div className="page-header">
        <div>
          <h1 className="page-title">User Management</h1>
          <p className="page-subtitle">{users.length} registered users</p>
        </div>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-800/60">
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">User</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden md:table-cell">Role</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider hidden lg:table-cell">Created</th>
              <th className="text-left px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Status</th>
              <th className="text-right px-4 py-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="5" className="px-4 py-12 text-center"><div className="w-5 h-5 border-2 border-argus-500 border-t-transparent rounded-full animate-spin mx-auto" /></td></tr>
            ) : users.map(user => (
              <tr key={user.id} className="table-row">
                <td className="px-4 py-3">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded bg-slate-800 flex items-center justify-center text-xs font-medium text-slate-300">
                      {user.first_name?.[0] || user.email[0].toUpperCase()}
                    </div>
                    <div>
                      <div className="text-sm text-slate-200">{user.first_name} {user.last_name}</div>
                      <div className="text-xs text-slate-500">{user.email}</div>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3 hidden md:table-cell"><span className={roleColors[user.role?.name] || 'badge-info'}>{user.role?.name}</span></td>
                <td className="px-4 py-3 text-xs text-slate-500 hidden lg:table-cell">{user.created_at ? new Date(user.created_at).toLocaleDateString() : '—'}</td>
                <td className="px-4 py-3">
                  <span className={`badge ${user.is_active ? 'badge-success' : 'badge-critical'}`}>
                    {user.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <button onClick={() => toggleActive(user.id, user.is_active)} className="btn-ghost text-xs py-1 px-2">
                    {user.is_active ? 'Deactivate' : 'Activate'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
