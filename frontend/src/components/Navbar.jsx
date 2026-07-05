import React from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { LogOut, LayoutDashboard, User, TrendingUp, MessageCircle } from 'lucide-react'

export default function Navbar() {
  const { logout, user } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const handleLogout = () => { logout(); navigate('/login') }

  const navLink = (to, icon, label) => {
    const active = location.pathname === to
    return (
      <Link to={to}
        className={`flex items-center gap-1 text-sm font-medium px-3 py-1.5 rounded-lg transition ${
          active ? 'bg-blue-50 text-blue-600' : 'text-slate-600 hover:text-blue-600 hover:bg-slate-50'
        }`}>
        {icon} {label}
      </Link>
    )
  }

  return (
    <nav className="bg-white shadow-sm border-b border-slate-200 sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/dashboard" className="flex items-center gap-2 font-bold text-xl text-blue-600">
          <TrendingUp className="w-6 h-6" />
          <span>BudgetAI</span>
        </Link>

        <div className="flex items-center gap-1">
          {navLink('/dashboard', <LayoutDashboard className="w-4 h-4" />, 'Dashboard')}
          {navLink('/profile',   <User className="w-4 h-4" />,            'Profile')}
          {navLink('/chat',      <MessageCircle className="w-4 h-4" />,   'AI Chat')}
        </div>

        <div className="flex items-center gap-3">
          <span className="text-slate-400 text-sm hidden sm:block">{user?.email}</span>
          <button onClick={handleLogout}
            className="flex items-center gap-1 text-red-500 hover:text-red-600 hover:bg-red-50 text-sm font-medium px-3 py-1.5 rounded-lg transition">
            <LogOut className="w-4 h-4" /> Logout
          </button>
        </div>
      </div>
    </nav>
  )
}
