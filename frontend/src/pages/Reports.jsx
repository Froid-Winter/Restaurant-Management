import { useState } from 'react'
import api from '../api/axios'

export default function Reports() {
  const [daily, setDaily] = useState(null)
  const [weekly, setWeekly] = useState(null)
  const [monthly, setMonthly] = useState(null)
  const [yearly, setYearly] = useState(null)
  const [topItems, setTopItems] = useState(null)
  const [peakHours, setPeakHours] = useState(null)
  const [topTables, setTopTables] = useState(null)
  const [loading, setLoading] = useState({})

  const fetch = async (key, url) => {
    setLoading((p) => ({ ...p, [key]: true }))
    try {
      const { data } = await api.get(url)
      if (key === 'daily') setDaily(data)
      if (key === 'weekly') setWeekly(data)
      if (key === 'monthly') setMonthly(data)
      if (key === 'yearly') setYearly(data)
      if (key === 'topItems') setTopItems(data)
      if (key === 'peakHours') setPeakHours(data)
      if (key === 'topTables') setTopTables(data)
    } catch { /* ignore */ }
    setLoading((p) => ({ ...p, [key]: false }))
  }

  const ReportCard = ({ title, data, onLoad, loadingKey }) => (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
      <div className="flex items-center justify-between mb-3">
        <h2 className="font-semibold text-gray-800 dark:text-gray-100">{title}</h2>
        <button
          onClick={onLoad}
          disabled={loading[loadingKey]}
          className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700 disabled:opacity-50 transition"
        >
          {loading[loadingKey] ? 'Loading...' : 'Load'}
        </button>
      </div>
      {data ? (
        <div className="space-y-2 text-sm">
          <p><span className="text-gray-500 dark:text-gray-400">Date:</span> <span className="font-medium dark:text-gray-100">{data.date || data.start}</span></p>
          <p><span className="text-gray-500 dark:text-gray-400">Orders:</span> <span className="font-medium dark:text-gray-100">{data.orders}</span></p>
          <p><span className="text-gray-500 dark:text-gray-400">Reservations:</span> <span className="font-medium dark:text-gray-100">{data.reservations}</span></p>
          <p><span className="text-gray-500 dark:text-gray-400">Revenue:</span> <span className="font-medium dark:text-gray-100">${data.revenue}</span></p>
          {data.avg_order_value !== undefined && (
            <p><span className="text-gray-500 dark:text-gray-400">Avg Order:</span> <span className="font-medium dark:text-gray-100">${data.avg_order_value}</span></p>
          )}
          {data.payment_methods && Object.keys(data.payment_methods).length > 0 && (
            <div>
              <p className="text-gray-500 dark:text-gray-400 mt-2 mb-1">Payment Methods:</p>
              {Object.entries(data.payment_methods).map(([m, v]) => (
                <p key={m} className="ml-2 text-xs dark:text-gray-300">{m}: ${v}</p>
              ))}
            </div>
          )}
        </div>
      ) : (
        <p className="text-sm text-gray-400 dark:text-gray-500">Click Load to fetch</p>
      )}
    </div>
  )

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Reports</h1>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-8">
        <ReportCard title="Daily Report" data={daily} onLoad={() => fetch('daily', '/reports/daily/')} loadingKey="daily" />
        <ReportCard title="Weekly Report" data={weekly} onLoad={() => fetch('weekly', '/reports/weekly/')} loadingKey="weekly" />
        <ReportCard title="Monthly Report" data={monthly} onLoad={() => fetch('monthly', '/reports/monthly/')} loadingKey="monthly" />
        <ReportCard title="Yearly Report" data={yearly} onLoad={() => fetch('yearly', '/reports/yearly/')} loadingKey="yearly" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-gray-800 dark:text-gray-100">Top Selling Items</h2>
            <button
              onClick={() => fetch('topItems', '/reports/top-items/')}
              disabled={loading.topItems}
              className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700 disabled:opacity-50 transition"
            >
              {loading.topItems ? 'Loading...' : 'Load'}
            </button>
          </div>
          {topItems?.items?.length ? (
            <ul className="space-y-2">
              {topItems.items.map((item) => (
                <li key={item.item_id} className="flex justify-between text-sm border-b dark:border-gray-600 pb-1 last:border-0 dark:text-gray-200">
                  <span>{item.name} <span className="text-gray-400 dark:text-gray-500 text-xs">({item.section})</span></span>
                  <span className="font-medium">{item.quantity} x ${item.revenue}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">{topItems ? 'No data' : 'Click Load to fetch'}</p>
          )}
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-gray-800 dark:text-gray-100">Peak Hours</h2>
            <button
              onClick={() => fetch('peakHours', '/reports/peak-hours/')}
              disabled={loading.peakHours}
              className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700 disabled:opacity-50 transition"
            >
              {loading.peakHours ? 'Loading...' : 'Load'}
            </button>
          </div>
          {peakHours?.peak_hours?.length ? (
            <ul className="space-y-2">
              {peakHours.peak_hours.map((ph) => (
                <li key={ph.hour} className="flex justify-between text-sm border-b dark:border-gray-600 pb-1 last:border-0 dark:text-gray-200">
                  <span>{ph.hour}:00</span>
                  <span className="font-medium">{ph.orders} orders</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">{peakHours ? 'No data' : 'Click Load to fetch'}</p>
          )}
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-gray-800 dark:text-gray-100">Most Reserved Tables</h2>
            <button
              onClick={() => fetch('topTables', '/reports/most-reserved-tables/')}
              disabled={loading.topTables}
              className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700 disabled:opacity-50 transition"
            >
              {loading.topTables ? 'Loading...' : 'Load'}
            </button>
          </div>
          {topTables?.tables?.length ? (
            <ul className="space-y-2">
              {topTables.tables.map((t) => (
                <li key={t.table_id} className="flex justify-between text-sm border-b dark:border-gray-600 pb-1 last:border-0 dark:text-gray-200">
                  <span>Table #{t.table_number}</span>
                  <span className="font-medium">{t.reservations} reservations</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-gray-400 dark:text-gray-500">{topTables ? 'No data' : 'Click Load to fetch'}</p>
          )}
        </div>
      </div>
    </div>
  )
}
