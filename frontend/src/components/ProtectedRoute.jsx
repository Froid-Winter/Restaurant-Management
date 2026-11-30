import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function ProtectedRoute({ children }) {
  const { user, loading, logout } = useAuth()

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600" />
      </div>
    )
  }

  if (!user) return <Navigate to="/login" replace />

  // The JWT contains the employee claim at login time. Accounts without an
  // Employee record cannot use branch-scoped endpoints, so explain it clearly
  // instead of showing pages that fail with 403s.
  if (!user.employee) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-100 dark:bg-gray-900 p-4">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-xl p-8 max-w-md w-full text-center">
          <h1 className="text-xl font-bold text-gray-800 dark:text-gray-100 mb-3">
            Account not linked to a branch
          </h1>
          <p className="text-sm text-gray-600 dark:text-gray-300 mb-2">
            Your login works, but it has no Employee profile. Ask a manager to
            assign you to a branch and role.
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-400 mb-6">
            If your profile was just created, sign out and sign in again to
            refresh your session.
          </p>
          <button
            onClick={logout}
            className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition font-medium"
          >
            Sign out
          </button>
        </div>
      </div>
    )
  }

  return children
}
