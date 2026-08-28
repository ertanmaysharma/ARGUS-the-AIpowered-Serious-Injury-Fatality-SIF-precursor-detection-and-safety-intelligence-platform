import { useState } from 'react'
import { Outlet, NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useNotifications } from '../context/NotificationContext'
import {
  LayoutDashboard, AlertTriangle, Search, FileText, Shield, Camera,
  Users, ClipboardList, Settings, Bell, ChevronLeft, ChevronRight,
  LogOut, ChevronDown, Eye
} from 'lucide-react'

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/incidents', label: 'Incidents', icon: AlertTriangle },
  { path: '/investigations', label: 'Investigations', icon: Search },
  { path: '/live-investigation', label: 'Live Investigation', icon: Camera, roles: ['ADMIN', 'INVESTIGATOR'] },
  { path: '/evidence', label: 'Evidence', icon: Shield },
  { path: '/reports', label: 'Reports', icon: FileText },
]

const adminItems = [
  { path: '/admin/users', label: 'Users', icon: Users },
  { path: '/admin/audit-logs', label: 'Audit Logs', icon: ClipboardList },
  { path: '/settings', label: 'Settings', icon: Settings },
]

export default function Layout() {
  const [collapsed, setCollapsed] = useState(false)
  const [showNotifs, setShowNotifs] = useState(false)
  const [showUserMenu, setShowUserMenu] = useState(false)
  const { user, logout } = useAuth()
  const { unreadCount, notifications, markRead } = useNotifications()
  const location = useLocation()

  const filteredNav = navItems.filter(item => !item.roles || item.roles.includes(user?.role?.name))
  const filteredAdmin = adminItems.filter(item => {
    if (item.path === '/admin/users' || item.path === '/admin/audit-logs') return user?.role?.name === 'ADMIN'
    return true
  })

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      {/* Sidebar */}
      <aside className={`${collapsed ? 'w-[60px]' : 'w-[220px]'} flex-shrink-0 bg-slate-900 border-r border-slate-800/60 flex flex-col transition-all duration-200`}>
        {/* Logo */}
        <div className="h-14 flex items-center px-4 border-b border-slate-800/60">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-7 h-7 rounded bg-argus-600 flex items-center justify-center flex-shrink-0">
              <Eye className="w-4 h-4 text-white" />
            </div>
            {!collapsed && <span className="text-sm font-semibold text-slate-100 tracking-wide">ARGUS</span>}
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 py-3 px-2 space-y-0.5 overflow-y-auto">
          <div className="px-2 mb-2">
            {!collapsed && <span className="section-title">Main</span>}
          </div>
          {filteredNav.map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm transition-colors ${
                  isActive
                    ? 'bg-argus-600/10 text-argus-400 font-medium'
                    : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
                } ${collapsed ? 'justify-center' : ''}`
              }
            >
              <item.icon className="w-4 h-4 flex-shrink-0" />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
          ))}

          {filteredAdmin.length > 0 && (
            <>
              <div className="px-2 mt-4 mb-2">
                {!collapsed && <span className="section-title">Administration</span>}
              </div>
              {filteredAdmin.map(item => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  className={({ isActive }) =>
                    `flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm transition-colors ${
                      isActive
                        ? 'bg-argus-600/10 text-argus-400 font-medium'
                        : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
                    } ${collapsed ? 'justify-center' : ''}`
                  }
                >
                  <item.icon className="w-4 h-4 flex-shrink-0" />
                  {!collapsed && <span>{item.label}</span>}
                </NavLink>
              ))}
            </>
          )}
        </nav>

        {/* Collapse toggle */}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="h-10 border-t border-slate-800/60 flex items-center justify-center text-slate-500 hover:text-slate-300 transition-colors"
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top bar */}
        <header className="h-14 flex items-center justify-between px-6 border-b border-slate-800/60 bg-slate-900/50 flex-shrink-0">
          <div className="flex items-center gap-3">
            <h2 className="text-sm font-medium text-slate-300">
              {navItems.find(n => location.pathname.startsWith(n.path))?.label || 'ARGUS'}
            </h2>
          </div>

          <div className="flex items-center gap-2">
            {/* Notifications */}
            <div className="relative">
              <button
                onClick={() => { setShowNotifs(!showNotifs); setShowUserMenu(false); }}
                className="relative p-2 rounded-lg text-slate-400 hover:bg-slate-800/50 hover:text-slate-200 transition-colors"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" />
                )}
              </button>
              {showNotifs && (
                <div className="absolute right-0 top-full mt-2 w-80 card border-slate-800 shadow-xl z-50 animate-slide-in">
                  <div className="p-3 border-b border-slate-800/60 flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-300">Notifications</span>
                    {unreadCount > 0 && (
                      <button onClick={markRead} className="text-xs text-argus-400 hover:text-argus-300">Mark all read</button>
                    )}
                  </div>
                  <div className="max-h-64 overflow-y-auto">
                    {notifications.length === 0 ? (
                      <div className="p-4 text-center text-sm text-slate-500">No notifications</div>
                    ) : notifications.slice(0, 10).map(n => (
                      <div key={n.id} className={`px-3 py-2.5 border-b border-slate-800/30 ${!n.is_read ? 'bg-slate-800/20' : ''}`}>
                        <div className="text-sm text-slate-200">{n.title}</div>
                        <div className="text-xs text-slate-500 mt-0.5">{n.message}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* User menu */}
            <div className="relative">
              <button
                onClick={() => { setShowUserMenu(!showUserMenu); setShowNotifs(false); }}
                className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-slate-800/50 transition-colors"
              >
                <div className="w-7 h-7 rounded bg-slate-700 flex items-center justify-center text-xs font-medium text-slate-300">
                  {user?.first_name?.[0] || user?.email?.[0]?.toUpperCase()}
                </div>
                <div className="hidden sm:block text-left">
                  <div className="text-xs font-medium text-slate-200">{user?.first_name || user?.username}</div>
                  <div className="text-[10px] text-slate-500">{user?.role?.name}</div>
                </div>
                <ChevronDown className="w-3 h-3 text-slate-500" />
              </button>
              {showUserMenu && (
                <div className="absolute right-0 top-full mt-2 w-48 card border-slate-800 shadow-xl z-50 animate-slide-in py-1">
                  <div className="px-3 py-2 border-b border-slate-800/60">
                    <div className="text-sm font-medium text-slate-200">{user?.email}</div>
                  </div>
                  <button onClick={logout} className="w-full flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:bg-slate-800/50 hover:text-slate-200 transition-colors">
                    <LogOut className="w-4 h-4" /> Sign out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
