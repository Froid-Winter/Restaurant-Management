import { useState, useEffect } from 'react'
import api from '../api/axios'

export default function KitchenDashboard() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)

  const fetch = () => {
    setLoading(true)
    api.get('/kitchen/orders/').then((r) => {
      setOrders(r.data)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  useEffect(() => { fetch() }, [])

  const updateStatus = async (id, status) => {
    try {
      await api.patch(`/kitchen/orders/${id}/status/`, { status })
      fetch()
    } catch { /* ignore */ }
  }

  const statusBadge = (s) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300',
      preparing: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
    }
    return <span className={`px-2 py-1 rounded text-xs font-medium ${colors[s] || ''}`}>{s}</span>
  }

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
      </div>
    )
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Kitchen Dashboard</h1>

      {!orders.length && (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-8 text-center text-gray-400 dark:text-gray-500">
          No pending orders
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {orders.map((o) => (
          <div key={o.id} className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-bold text-lg dark:text-gray-100">Order #{o.id}</h3>
              {statusBadge(o.status)}
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">Table #{o.table}</p>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
              {new Date(o.created_at).toLocaleString()}
            </p>
            <div className="flex gap-2">
              {o.status === 'pending' && (
                <button
                  onClick={() => updateStatus(o.id, 'preparing')}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-700 transition"
                >
                  Start Preparing
                </button>
              )}
              {o.status === 'preparing' && (
                <button
                  onClick={() => updateStatus(o.id, 'served')}
                  className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-green-700 transition"
                >
                  Mark Served
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
