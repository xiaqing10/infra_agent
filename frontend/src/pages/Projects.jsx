import React, { useState, useEffect } from 'react'
import { apiUrl } from '../api'
import { FolderOpen, Server, RefreshCw, AlertCircle, ChevronDown, ChevronRight, Wifi, WifiOff, Monitor, Cpu, HardDrive } from 'lucide-react'
import toast from 'react-hot-toast'

const INPUT_CLS = 'w-full text-sm px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-600 bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 outline-none focus:ring-1 focus:ring-indigo-500'

function ProjectCard({ project, machines, expanded, onToggle }) {
  const healthyCount = machines.filter(m => m.is_healthy).length
  return (
    <div className="rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 overflow-hidden shadow-sm">
      <button onClick={onToggle} className="w-full flex items-center gap-3 px-5 py-4 hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors text-left">
        {expanded ? <ChevronDown size={18} className="text-gray-400 shrink-0" /> : <ChevronRight size={18} className="text-gray-400 shrink-0" />}
        <FolderOpen size={20} className="text-indigo-500 shrink-0" />
        <span className="font-semibold text-gray-900 dark:text-gray-100">{project}</span>
        <span className="ml-auto text-xs text-gray-500 dark:text-gray-400 bg-gray-100 dark:bg-gray-700 px-2.5 py-0.5 rounded-full">{machines.length} machines</span>
        <span className={`text-xs px-2.5 py-0.5 rounded-full ${healthyCount === machines.length ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400'}`}>
          {healthyCount}/{machines.length} healthy
        </span>
      </button>
      {expanded && (
        <div className="border-t border-gray-100 dark:border-gray-700 divide-y divide-gray-100 dark:divide-gray-700">
          {machines.map(m => (
            <div key={m.id} className="px-5 py-3 flex items-center gap-4 text-sm">
              <Monitor size={16} className="text-gray-400 shrink-0" />
              <div className="flex-1 min-w-0">
                <div className="font-medium text-gray-900 dark:text-gray-100 truncate">{m.name}</div>
                <div className="text-xs text-gray-500 dark:text-gray-400 truncate">{m.host}:{m.port}</div>
              </div>
              <div className="hidden sm:flex items-center gap-3 text-xs text-gray-500 dark:text-gray-400">
                {m.cpu_cores != null && <span className="flex items-center gap-1"><Cpu size={12} />{m.cpu_cores} cores</span>}
                {m.memory_total_gb != null && <span className="flex items-center gap-1"><HardDrive size={12} />{m.memory_total_gb}GB</span>}
              </div>
              {m.is_healthy ? (
                <span className="flex items-center gap-1 text-xs text-green-600 dark:text-green-400"><Wifi size={14} />Healthy</span>
              ) : (
                <span className="flex items-center gap-1 text-xs text-red-500"><WifiOff size={14} />Unhealthy</span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function Projects() {
  const [projects, setProjects] = useState([])
  const [machines, setMachines] = useState({})
  const [expanded, setExpanded] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchData = async () => {
    setLoading(true)
    setError(null)
    try {
      const token = localStorage.getItem('auth_token')
      const headers = token ? { Authorization: `Bearer ${token}` } : {}

      const projRes = await fetch(apiUrl('/api/projects'), { headers })
      const projData = await projRes.json()
      if (!projData.success) throw new Error(projData.message || 'Failed to load projects')
      setProjects(projData.projects)

      const machRes = await fetch(apiUrl('/api/devices/physical-machines'), { headers })
      const machData = await machRes.json()
      if (!machData.success) throw new Error(machData.message || 'Failed to load machines')

      const byProject = {}
      for (const m of machData.devices) {
        const p = m.project || 'Unknown'
        if (!byProject[p]) byProject[p] = []
        byProject[p].push(m)
      }
      setMachines(byProject)
    } catch (e) {
      setError(e.message)
      toast.error(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  const toggleProject = (project) => {
    setExpanded(prev => ({ ...prev, [project]: !prev[project] }))
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-bold text-gray-900 dark:text-gray-100 flex items-center gap-2">
            <FolderOpen size={22} className="text-indigo-500" /> Projects
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">MEC projects and physical machines from MySQL</p>
        </div>
        <button onClick={fetchData} disabled={loading}
          className="flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors disabled:opacity-50">
          <RefreshCw size={14} className={loading ? 'animate-spin' : ''} /> Refresh
        </button>
      </div>

      {loading && (
        <div className="flex items-center justify-center py-20 text-gray-400">
          <RefreshCw size={24} className="animate-spin mr-2" /> Loading projects...
        </div>
      )}

      {error && !loading && (
        <div className="flex items-center gap-2 p-4 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 text-sm">
          <AlertCircle size={16} /> {error}
        </div>
      )}

      {!loading && !error && (
        <div className="space-y-3">
          {projects.map(project => (
            <ProjectCard
              key={project}
              project={project}
              machines={machines[project] || []}
              expanded={!!expanded[project]}
              onToggle={() => toggleProject(project)}
            />
          ))}
        </div>
      )}
    </div>
  )
}
