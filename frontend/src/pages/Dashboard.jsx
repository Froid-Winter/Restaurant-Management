import { useState, useEffect } from 'react'
import api from '../api/axios'

export default function Dashboard() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/dashboard/').then((r) => setData(r.data)).catch(() => {})
  }, [])

  if (!data) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
      </div>
    )
  }

  const cards = [
    { label: 'Total Revenue', value: `$${data.revenue}`, color: 'bg-blue-500' },
    { label: 'Daily Revenue', value: `$${data.daily_revenue}`, color: 'bg-green-500' },
    { label: 'Weekly Revenue', value: `$${data.weekly_revenue}`, color: 'bg-indigo-500' },
    { label: 'Monthly Revenue', value: `$${data.monthly_revenue}`, color: 'bg-purple-500' },
    { label: 'Today Orders', value: data.daily_orders, color: 'bg-yellow-500' },
    { label: 'Total Orders', value: data.total_orders, color: 'bg-orange-500' },
    { label: 'Total Reservations', value: data.total_reservations, color: 'bg-teal-500' },
    { label: 'Available Tables', value: data.available_tables, color: 'bg-pink-500' },
  ]

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Dashboard</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {cards.map((c) => (
          <div
            key={c.label}
            className="bg-white dark:bg-gray-800 rounded-xl shadow p-5 flex items-center gap-4"
          >
            <div className={`w-12 h-12 rounded-lg ${c.color} flex items-center justify-center text-white text-lg font-bold`}>
              {typeof c.value === 'string' ? c.value[0] : c.value}
            </div>
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-400">{c.label}</p>
              <p className="text-xl font-bold text-gray-800 dark:text-gray-100">{c.value}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <section className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-800 dark:text-gray-100 mb-3">Top Selling Items</h2>
          {data.top_items?.length ? (
            <ul className="space-y-2">
              {data.top_items.map((item) => (
                <li key={item.item_id} className="flex justify-between text-sm">
                  <span className="text-gray-700 dark:text-gray-300">{item.name}</span>
                  <span className="font-medium dark:text-gray-100">{item.quantity} sold</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">No sales today</p>
          )}
        </section>

        <section className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-800 dark:text-gray-100 mb-3">Peak Hours</h2>
          {data.peak_hours?.length ? (
            <ul className="space-y-2">
              {data.peak_hours.map((ph) => (
                <li key={ph.hour} className="flex justify-between text-sm">
                  <span className="text-gray-700 dark:text-gray-300">{ph.hour}:00</span>
                  <span className="font-medium dark:text-gray-100">{ph.orders} orders</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">No orders today</p>
          )}
        </section>

        <section className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-800 dark:text-gray-100 mb-3">Most Reserved Tables</h2>
          {data.most_reserved_tables?.length ? (
            <ul className="space-y-2">
              {data.most_reserved_tables.map((t) => (
                <li key={t.table_id} className="flex justify-between text-sm">
                  <span className="text-gray-700 dark:text-gray-300">Table #{t.table_number}</span>
                  <span className="font-medium dark:text-gray-100">{t.reservations} reservations</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">No reservations today</p>
          )}
        </section>
      </div>
    </div>
  )
}
