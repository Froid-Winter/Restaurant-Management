import { useState, useEffect } from 'react'
import api from '../api/axios'

const statusOptions = ['pending', 'preparing', 'served', 'completed']

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)

  const fetch = () => {
    setLoading(true)
    api.get('/orders/').then((r) => {
      setOrders(r.data)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  useEffect(() => { fetch() }, [])

  const updateStatus = async (id, status) => {
    try {
      await api.patch(`/orders/${id}/status/`, { status })
      fetch()
    } catch { /* ignore */ }
  }

  const statusBadge = (s) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300',
      preparing: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
      served: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300',
      completed: 'bg-gray-200 text-gray-600 dark:bg-gray-600 dark:text-gray-300',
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
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Orders</h1>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">#</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Table</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Waiter</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Created</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Status</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y dark:divide-gray-600">
            {orders.map((o) => (
              <tr key={o.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
                <td className="px-4 py-3 font-medium">{o.id}</td>
                <td className="px-4 py-3">#{o.table}</td>
                <td className="px-4 py-3">{o.waiter}</td>
                <td className="px-4 py-3">{new Date(o.created_at).toLocaleString()}</td>
                <td className="px-4 py-3">{statusBadge(o.status)}</td>
                <td className="px-4 py-3">
                  <select
                    value={o.status}
                    onChange={(e) => updateStatus(o.id, e.target.value)}
                    className="border dark:border-gray-600 rounded px-2 py-1 text-xs dark:bg-gray-700 dark:text-gray-100"
                  >
                    {statusOptions.map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </td>
              </tr>
            ))}
            {!orders.length && (
              <tr>
                <td colSpan="6" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No orders found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
