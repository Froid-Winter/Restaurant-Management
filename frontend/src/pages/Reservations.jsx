import { useState, useEffect } from 'react'
import api from '../api/axios'

export default function Reservations() {
  const [reservations, setReservations] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({
    customer_name: '', phone: '', email: '',
    table: '', reservation_time: '', guests: 1,
  })

  const fetch = () => {
    setLoading(true)
    api.get('/reservations/').then((r) => {
      setReservations(r.data)
      setLoading(false)
    }).catch(() => setLoading(false))
  }

  useEffect(() => { fetch() }, [])

  const handleCheckIn = async (id) => {
    try {
      await api.post(`/reservations/${id}/checkin/`)
      fetch()
    } catch { /* ignore */ }
  }

  const handleCancel = async (id) => {
    try {
      await api.post(`/reservations/${id}/cancel/`)
      fetch()
    } catch { /* ignore */ }
  }

  const handleCreate = async (e) => {
    e.preventDefault()
    try {
      await api.post('/reservations/', form)
      setShowForm(false)
      setForm({ customer_name: '', phone: '', email: '', table: '', reservation_time: '', guests: 1 })
      fetch()
    } catch { /* ignore */ }
  }

  const statusBadge = (s) => {
    const colors = {
      reserved: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
      checked_in: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300',
      cancelled: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300',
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
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100">Reservations</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-700 transition"
        >
          {showForm ? 'Cancel' : '+ New Reservation'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleCreate} className="bg-white dark:bg-gray-800 rounded-xl shadow p-5 mb-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <input placeholder="Customer Name" value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
          <input placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
          <input placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" />
          <input placeholder="Table ID" type="number" value={form.table} onChange={(e) => setForm({ ...form, table: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
          <input type="datetime-local" value={form.reservation_time} onChange={(e) => setForm({ ...form, reservation_time: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
          <input placeholder="Guests" type="number" min="1" value={form.guests} onChange={(e) => setForm({ ...form, guests: e.target.value })} className="border dark:border-gray-600 rounded-lg px-3 py-2 text-sm dark:bg-gray-700 dark:text-gray-100" required />
          <div className="md:col-span-3">
            <button type="submit" className="bg-green-600 text-white px-6 py-2 rounded-lg text-sm hover:bg-green-700 transition">
              Create Reservation
            </button>
          </div>
        </form>
      )}

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Customer</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Table</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Date/Time</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Guests</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Status</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y dark:divide-gray-600">
            {reservations.map((r) => (
              <tr key={r.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
                <td className="px-4 py-3">{r.customer}</td>
                <td className="px-4 py-3">#{r.table}</td>
                <td className="px-4 py-3">{new Date(r.reservation_time).toLocaleString()}</td>
                <td className="px-4 py-3">{r.guests}</td>
                <td className="px-4 py-3">{statusBadge(r.status)}</td>
                <td className="px-4 py-3 flex gap-2">
                  {r.status === 'reserved' && (
                    <>
                      <button onClick={() => handleCheckIn(r.id)} className="text-green-600 dark:text-green-400 hover:underline text-xs">Check In</button>
                      <button onClick={() => handleCancel(r.id)} className="text-red-600 dark:text-red-400 hover:underline text-xs">Cancel</button>
                    </>
                  )}
                </td>
              </tr>
            ))}
            {!reservations.length && (
              <tr>
                <td colSpan="6" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No reservations found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
