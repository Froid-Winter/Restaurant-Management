import { useState, useEffect } from 'react'
import api from '../api/axios'

function Tab({ label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`px-4 py-2 text-sm font-medium rounded-t-lg transition ${
        active ? 'bg-white dark:bg-gray-800 text-blue-600 border-t border-x border-gray-200 dark:border-gray-600' : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
      }`}
    >
      {label}
    </button>
  )
}

function InventoryTab() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/inventory/items/').then((r) => { setItems(r.data); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-sm text-gray-400 dark:text-gray-500 py-4">Loading...</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
          <tr>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Name</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Unit</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">On Hand</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Threshold</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y dark:divide-gray-600">
          {items.map((item) => (
            <tr key={item.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
              <td className="px-4 py-3 font-medium">{item.name}</td>
              <td className="px-4 py-3">{item.unit}</td>
              <td className="px-4 py-3">{item.quantity_on_hand}</td>
              <td className="px-4 py-3">{item.low_stock_threshold}</td>
              <td className="px-4 py-3">
                {item.is_low_stock ? (
                  <span className="text-red-600 dark:text-red-400 font-medium text-xs">Low Stock</span>
                ) : (
                  <span className="text-green-600 dark:text-green-400 font-medium text-xs">OK</span>
                )}
              </td>
            </tr>
          ))}
          {!items.length && (
            <tr><td colSpan="5" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No inventory items</td></tr>
          )}
        </tbody>
      </table>
    </div>
  )
}

function SuppliersTab() {
  const [suppliers, setSuppliers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/inventory/suppliers/').then((r) => { setSuppliers(r.data); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-sm text-gray-400 dark:text-gray-500 py-4">Loading...</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
          <tr>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Name</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Contact</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Phone</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Email</th>
          </tr>
        </thead>
        <tbody className="divide-y dark:divide-gray-600">
          {suppliers.map((s) => (
            <tr key={s.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
              <td className="px-4 py-3 font-medium">{s.name}</td>
              <td className="px-4 py-3">{s.contact_person}</td>
              <td className="px-4 py-3">{s.phone}</td>
              <td className="px-4 py-3">{s.email}</td>
            </tr>
          ))}
          {!suppliers.length && (
            <tr><td colSpan="4" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No suppliers</td></tr>
          )}
        </tbody>
      </table>
    </div>
  )
}

function AuditLogsTab() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/audit-logs/').then((r) => { setLogs(r.data); setLoading(false) }).catch(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-sm text-gray-400 dark:text-gray-500 py-4">Loading...</p>

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 dark:bg-gray-700 border-b dark:border-gray-600">
          <tr>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Time</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Actor</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Action</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Resource</th>
            <th className="text-left px-4 py-3 font-medium text-gray-600 dark:text-gray-300">Description</th>
          </tr>
        </thead>
        <tbody className="divide-y dark:divide-gray-600">
          {logs.map((log) => (
            <tr key={log.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 dark:text-gray-200">
              <td className="px-4 py-3 text-xs">{new Date(log.created_at).toLocaleString()}</td>
              <td className="px-4 py-3">{log.actor_name || '-'}</td>
              <td className="px-4 py-3">
                <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                  log.action === 'CREATE' ? 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300' :
                  log.action === 'UPDATE' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300' :
                  'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300'
                }`}>{log.action}</span>
              </td>
              <td className="px-4 py-3">{log.resource_type} #{log.resource_id}</td>
              <td className="px-4 py-3 text-gray-600 dark:text-gray-400 max-w-xs truncate">{log.description}</td>
            </tr>
          ))}
          {!logs.length && (
            <tr><td colSpan="5" className="px-4 py-8 text-center text-gray-400 dark:text-gray-500">No audit logs</td></tr>
          )}
        </tbody>
      </table>
    </div>
  )
}

export default function AdminPanel() {
  const [tab, setTab] = useState('inventory')

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 dark:text-gray-100 mb-6">Admin Panel</h1>

      <div className="flex gap-1 mb-4">
        <Tab label="Inventory" active={tab === 'inventory'} onClick={() => setTab('inventory')} />
        <Tab label="Suppliers" active={tab === 'suppliers'} onClick={() => setTab('suppliers')} />
        <Tab label="Audit Logs" active={tab === 'audit'} onClick={() => setTab('audit')} />
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow">
        {tab === 'inventory' && <InventoryTab />}
        {tab === 'suppliers' && <SuppliersTab />}
        {tab === 'audit' && <AuditLogsTab />}
      </div>
    </div>
  )
}
