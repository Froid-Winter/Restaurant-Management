import { useState, useEffect } from 'react'
import api from '../api/axios'

export default function Billing() {
  const [bills, setBills] = useState([])
  const [loading, setLoading] = useState(true)
  const [paying, setPaying] = useState(null)
  const [payForm, setPayForm] = useState({ bill: '', amount: '', method: 'cash' })

  const fetch = () => {
    setLoading(true)
    api.get('/bills/').then((r) => {
      setBills(r.data)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  useEffect(() => { fetch() }, [])

  const handlePay = async (e) => {
    e.preventDefault()
    try {
      await api.post('/payments/', { bill: paying, amount: payForm.amount, method: payForm.method })
      setPaying(null)
      setPayForm({ bill: '', amount: '', method: 'cash' })
      fetch()
    } catch { /* ignore */ }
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
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Billing</h1>

      {paying && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <form onSubmit={handlePay} className="bg-white dark:bg-gray-800 rounded-xl shadow-xl p-6 w-full max-w-sm">
            <h2 className="text-lg font-bold mb-4 dark:text-gray-100">Process Payment</h2>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">Bill #{paying}</p>
            <div className="mb-3">
              <label className="block text-sm font-medium mb-1 dark:text-gray-300">Amount</label>
              <input type="number" step="0.01" value={payForm.amount} onChange={(e) => setPayForm({ ...payForm, amount: e.target.value })} className="w-full border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium mb-1 dark:text-gray-300">Method</label>
              <select value={payForm.method} onChange={(e) => setPayForm({ ...payForm, method: e.target.value })} className="w-full border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100">
                <option value="cash">Cash</option>
                <option value="card">Card</option>
                <option value="check">Check</option>
              </select>
            </div>
            <div className="flex gap-2">
              <button type="submit" className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-green-700 transition">Confirm</button>
              <button type="button" onClick={() => setPaying(null)} className="bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-200 px-4 py-2 rounded-lg text-sm hover:bg-gray-300 dark:hover:bg-gray-500 transition">Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">#</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Order</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Total</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Paid</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y dark:divide-gray-600">
            {bills.map((b) => (
              <tr key={b.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
                <td className="px-4 py-3 font-medium">{b.id}</td>
                <td className="px-4 py-3">#{b.order}</td>
                <td className="px-4 py-3">${b.total_amount}</td>
                <td className="px-4 py-3">
                  {b.paid ? (
                    <span className="text-green-600 dark:text-green-400 font-medium">Paid</span>
                  ) : (
                    <span className="text-red-600 dark:text-red-400 font-medium">Unpaid</span>
                  )}
                </td>
                <td className="px-4 py-3">
                  {!b.paid && (
                    <button
                      onClick={() => { setPaying(b.id); setPayForm({ ...payForm, bill: b.id, amount: b.total_amount }) }}
                      className="bg-blue-600 text-white px-3 py-1 rounded text-xs hover:bg-blue-700 transition"
                    >
                      Pay
                    </button>
                  )}
                </td>
              </tr>
            ))}
            {!bills.length && (
              <tr>
                <td colSpan="5" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No bills found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
