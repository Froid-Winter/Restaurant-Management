import { NavLink } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: '📊' },
  { to: '/reservations', label: 'Reservations', icon: '📅' },
  { to: '/orders', label: 'Orders', icon: '🍽️' },
  { to: '/kitchen', label: 'Kitchen', icon: '👨‍🍳' },
  { to: '/billing', label: 'Billing', icon: '💳' },
  { to: '/reports', label: 'Reports', icon: '📈' },
  { to: '/admin', label: 'Admin Panel', icon: '⚙️' },
]

export default function Sidebar() {
  const { user, logout } = useAuth()
  const { darkMode, toggleDarkMode } = useTheme()

  return (
    <aside className="w-64 bg-slate-900 text-white flex flex-col shrink-0">
      <div className="p-5 border-b border-slate-700">
        <h1 className="text-lg font-bold">Restaurant MS</h1>
        <p className="text-xs text-slate-400 mt-1 capitalize">
          {user?.username} ({user?.employee?.role || 'staff'})
        </p>
      </div>
      <nav className="flex-1 py-4">
        {links.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-5 py-3 text-sm transition ${
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800'
              }`
            }
          >
            <span>{l.icon}</span>
            {l.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 border-t border-slate-700 space-y-2">
        <button
          onClick={toggleDarkMode}
          className="w-full text-left text-sm text-slate-400 hover:text-white transition flex items-center gap-2"
        >
          {darkMode ? '☀️ Light Mode' : '🌙 Dark Mode'}
        </button>
        <button
          onClick={logout}
          className="w-full text-left text-sm text-slate-400 hover:text-white transition"
        >
          Logout
        </button>
      </div>
    </aside>
  )
}
