import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Profile from './pages/Profile'
import BudgetResult from './pages/BudgetResult'
import Chat from './pages/Chat'
import Navbar from './components/Navbar'

function PrivateRoute({ children }) {
  const { token } = useAuth()
  return token ? children : <Navigate to="/login" replace />
}

function AppRoutes() {
  const { token } = useAuth()
  return (
    <>
      {token && <Navbar />}
      <Routes>
        <Route path="/login"      element={!token ? <Login />    : <Navigate to="/dashboard" />} />
        <Route path="/register"   element={!token ? <Register /> : <Navigate to="/dashboard" />} />
        <Route path="/dashboard"  element={<PrivateRoute><Dashboard /></PrivateRoute>} />
        <Route path="/profile"    element={<PrivateRoute><Profile /></PrivateRoute>} />
        <Route path="/budget/:id" element={<PrivateRoute><BudgetResult /></PrivateRoute>} />
        <Route path="/chat"       element={<PrivateRoute><Chat /></PrivateRoute>} />
        <Route path="*"           element={<Navigate to={token ? '/dashboard' : '/login'} />} />
      </Routes>
    </>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
