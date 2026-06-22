import React, { useState, useEffect } from 'react'
import { apiUrl } from '../api'
import { Server, RefreshCw, AlertCircle, Wifi, WifiOff, Monitor, Smartphone, Cpu, HardDrive, Database, Download } from 'lucide-react'
import toast from 'react-hot-toast'

export default function Devices() {
  const [physicalMachines, setPhysicalMachines] = useState([])
  const [mecDevices, setMecDevices] = useState([])
  const [projects, setProjects] = useState([])
  const [selectedProject, setSelectedProject] = useState('')
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [error, setError] = useState(null)
  const [tab, setTab] = useState('physical') // physical | mec

  const fetchData = async (project) => {
    setLoading(true)
    setError(null)
    try {
      const token = localStorage.getItem('auth_token')
      const headers = token ? { Authorization: `Bearer ${token}` } : {}

      const projRes = await fetch(apiUrl('/api/projects'), { headers })
      const projData = await projRes.json()
      if (projData.success) setProjects(projData.projects)

      const params = project ? `?project=${encodeURIComponent(project)}` : ''
      const [pmRes, mecRes] = await Promise.all([
        fetch(apiUrl(`/api/devices/physical-machines${params}`), { headers }),
        fetch(apiUrl(`/api/devices/mec-devices${params}`), { headers }),
      ])
      const pmData = await pmRes.json()
      const mecData = await mecRes.json()
      if (pmData.success) setPhysicalMachines(pmData.devices)
      if (mecData.success) setMecDevices(mecData.devices)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData(selectedProject) }, [selectedProject])

  const handleSync = async () => {
    setSyncing(true)
    try {
      const token = localStorage.getItem('auth_token')
      const res = await fetch(apiUrl('/api/devices/sync-to-local'), {
        method: 'POST',
        headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), 'Content-Type': 'application/json' },
      })
      const data = await res.json()
      if (data.success) {
        toast.success(data.message)
      } else {
        toast.error(data.detail || 'Sync failed')
      }
    } catch (e) {
      toast.error(e.message)
    } finally {
      setSyncing(false)
    }
  }

  const DeviceRow = ({ device, isPhysical }) => (
    <tr className="border-b border-gray-100 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-750 text-sm">
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          {isPhysical ? <Monitor size={14} className="text-indigo-500 shrink-0" /> : <Smartphone size={14} className="text-cyan-500 shrink-0" />}
          <span className="font-medium text-gray-900 dark:text-gray-100">{device.name}</span>
        </div>
      </td>
      <td className="px-4 py-3 text-gray-600 dark:text-gray-400 font-mono text-xs">{device.host}:{device.port}</td>
      <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs">{device.project}</td>
      {isPhysical ? (
        <>
          <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs hidden md:table-cell">
            {device.cpu_cores != null && <span className="flex items-center gap-1"><Cpu size={11} />{device.cpu_cores}c</span>}
          </td>
          <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs hidden md:table-cell">
            {device.memory_total_gb != null && <span className="flex items-center gap-1"><HardDrive size={11} />{device.memory_total_gb}GB</span>}
          </td>
          <td className="px-4 py-3">
            {device.is_healthy ? (
              <span className="flex items-center gap-1 text-xs text-green-600 dark:text-green-400"><Wifi size={12} />Healthy</span>
            ) : (
              <span className="flex items-center gap-1 text-xs text-red-500"><WifiOff size={12} />Unhealthy</span>
            )}
          </td>
        </>
      ) : (
        <>
          <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs hidden md:table-cell">{device.device_type || '-'}</td>
          <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs hidden md:table-cell">
            {device.cpu_usage != null && <span className="flex items-center gap-1"><Cpu size={11} />{device.cpu_usage.toFixed(1)}%</span>}
          </td>
          <td className="px-4 py-3 text-gray-500 dark:text-gray-400 text-xs hidden md:table-cell">
            {device.mem_usage != null && <span className="flex items-center gap-1"><HardDrive size={11} />{device.mem_usage.toFixed(1)}%</span>}
          </td>
          <td className="px-4 py-3">
            {device.ssh_status ? (
              <span className="flex items-center gap-1 text-xs text-green-600 dark:text-green-400"><Wifi size={12} />Online</span>
            ) : (
              <span className="flex items-center gap-1 text-xs text-gray-400"><WifiOff size={12} />Offline</span>
            )}
          </td>
        </>
      )}
    </tr>
  )

  return (
    <div className="max-w-6xl mx-auto px-4 py-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-bold text-gray-900 dark:text-gray-100 flex items-center gap-2">
            <Server size={22} className="text-indigo-500" /> Devices
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Physical machines and MEC devices from MySQL</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={handleSync} disabled={syncing}
            className="flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white transition-colors disabled:opacity-50">
            <Download size={14} className={syncing ? 'animate-pulse' : ''} /> Sync to SSH
          </button>
          <button onClick={() => fetchData(selectedProject)} disabled={loading}
            className="flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors disabled:opacity-50">
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} /> Refresh
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 mb-4">
        <select value={selectedProject} onChange={e => setSelectedProject(e.target.value)}
          className="text-sm px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 outline-none focus:ring-1 focus:ring-indigo-500">
          <option value="">All Projects</option>
          {projects.map(p => <option key={p} value={p}>{p}</option>)}
        </select>
        <div className="flex bg-gray-100 dark:bg-gray-800 rounded-lg p-0.5">
          {[
            { key: 'physical', label: 'Physical Machines', count: physicalMachines.length },
            { key: 'mec', label: 'MEC Devices', count: mecDevices.length },
          ].map(t => (
            <button key={t.key} onClick={() => setTab(t.key)}
              className={`text-xs px-3 py-1.5 rounded-md transition-colors ${tab === t.key ? 'bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 shadow-sm' : 'text-gray-500 hover:text-gray-700 dark:hover:text-gray-300'}`}>
              {t.label} <span className="ml-1 text-gray-400">({t.count})</span>
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="flex items-center justify-center py-20 text-gray-400">
          <RefreshCw size={24} className="animate-spin mr-2" /> Loading devices...
        </div>
      )}

      {error && !loading && (
        <div className="flex items-center gap-2 p-4 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 text-sm">
          <AlertCircle size={16} /> {error}
        </div>
      )}

      {!loading && !error && (
        <div className="rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 overflow-hidden shadow-sm">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-xs text-gray-500 dark:text-gray-400 border-b border-gray-100 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/50">
                  <th className="px-4 py-2.5 text-left font-medium">Name</th>
                  <th className="px-4 py-2.5 text-left font-medium">Host</th>
                  <th className="px-4 py-2.5 text-left font-medium">Project</th>
                  {tab === 'physical' ? (
                    <>
                      <th className="px-4 py-2.5 text-left font-medium hidden md:table-cell">CPU</th>
                      <th className="px-4 py-2.5 text-left font-medium hidden md:table-cell">Memory</th>
                      <th className="px-4 py-2.5 text-left font-medium">Status</th>
                    </>
                  ) : (
                    <>
                      <th className="px-4 py-2.5 text-left font-medium hidden md:table-cell">Type</th>
                      <th className="px-4 py-2.5 text-left font-medium hidden md:table-cell">CPU%</th>
                      <th className="px-4 py-2.5 text-left font-medium hidden md:table-cell">Mem%</th>
                      <th className="px-4 py-2.5 text-left font-medium">SSH</th>
                    </>
                  )}
                </tr>
              </thead>
              <tbody>
                {(tab === 'physical' ? physicalMachines : mecDevices).length === 0 ? (
                  <tr><td colSpan={6} className="px-4 py-12 text-center text-gray-400 text-sm">No devices found</td></tr>
                ) : (tab === 'physical' ? physicalMachines : mecDevices).map(d => (
                  <DeviceRow key={d.id} device={d} isPhysical={tab === 'physical'} />
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
