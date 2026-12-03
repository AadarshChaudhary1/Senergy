import React, { useState } from 'react'
import axios from 'axios'
import GridEditor from './components/GridEditor.jsx'
import PathGrid from './components/PathGrid.jsx'
import MetricsPanel from './components/MetricsPanel.jsx'
import ControlPanel from './components/ControlPanel.jsx'

export default function App() {
  const rows = 15
  const cols = 25
  const [grid, setGrid] = useState(Array.from({ length: rows }, () => Array.from({ length: cols }, () => 0)))
  const [start, setStart] = useState(null)
  const [goal, setGoal] = useState(null)
  const [mode, setMode] = useState('obstacle')
  const [episodes, setEpisodes] = useState(3000)
  const [aapfPath, setAapfPath] = useState([])
  const [rlPath, setRlPath] = useState([])
  const [aapfMetrics, setAapfMetrics] = useState(null)
  const [rlMetrics, setRlMetrics] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const onToggleCell = (r, c) => {
    setGrid(g => {
      const copy = g.map(row => row.slice())
      copy[r][c] = copy[r][c] === 1 ? 0 : 1
      return copy
    })
  }

  const onSetStart = (r, c) => setStart({ row: r, col: c })
  const onSetGoal = (r, c) => setGoal({ row: r, col: c })

  const onRunPlanning = async () => {
    setError('')
    if (!start || !goal) {
      setError('Please set start and goal.')
      return
    }
    setLoading(true)
    try {
      const res = await axios.post('/api/plan', {
        grid,
        start: [start.row, start.col],
        goal: [goal.row, goal.col],
        episodes,
        safetyMargin: 0,
      })
      setAapfPath(res.data.aapf.path || [])
      setRlPath(res.data.rl.path || [])
      setAapfMetrics(res.data.aapf.metrics || null)
      setRlMetrics(res.data.rl.metrics || null)
    } catch (e) {
      console.error('Planning error:', e)
      setError(`Failed to plan: ${e.response?.data?.error || e.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="text-white min-h-screen">
      <div className="bg-slate-800 shadow-lg p-4">
        <h1 className="text-xl font-semibold">AAPF* vs RL Path Planner</h1>
      </div>
      <div className="p-4 grid lg:grid-cols-2 gap-4">
        <div className="space-y-4">
          <GridEditor
            rows={rows}
            cols={cols}
            grid={grid}
            start={start}
            goal={goal}
            mode={mode}
            onToggleCell={onToggleCell}
            onSetStart={onSetStart}
            onSetGoal={onSetGoal}
          />
          <ControlPanel
            mode={mode}
            onModeChange={setMode}
            onRunPlanning={onRunPlanning}
            episodes={episodes}
            onEpisodesChange={setEpisodes}
          />
          {error && <div className="bg-red-600 rounded p-2">{error}</div>}
          {loading && <div className="text-slate-300">Planning…</div>}
        </div>
        <div className="space-y-4 min-w-0">
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <h2 className="mb-2 text-slate-300">AAPF* (A*)</h2>
              <PathGrid rows={rows} cols={cols} grid={grid} start={start} goal={goal} path={aapfPath} color="aapf" />
            </div>
            <div>
              <h2 className="mb-2 text-slate-300">RL (Q-learning)</h2>
              <PathGrid rows={rows} cols={cols} grid={grid} start={start} goal={goal} path={rlPath} color="rl" />
            </div>
          </div>
          <MetricsPanel aapfMetrics={aapfMetrics} rlMetrics={rlMetrics} />
        </div>
      </div>
    </div>
  )
}
