import React from 'react'

export default function ControlPanel({ mode, onModeChange, onRunPlanning, episodes, onEpisodesChange }) {
  return (
    <div className="bg-slate-800 rounded-2xl shadow-lg p-4 text-white space-y-3">
      <div className="flex gap-2">
        <button className={`px-3 py-2 rounded ${mode === 'start' ? 'bg-green-600' : 'bg-slate-700'}`} onClick={() => onModeChange('start')}>Set Start</button>
        <button className={`px-3 py-2 rounded ${mode === 'goal' ? 'bg-red-600' : 'bg-slate-700'}`} onClick={() => onModeChange('goal')}>Set Goal</button>
        <button className={`px-3 py-2 rounded ${mode === 'obstacle' ? 'bg-indigo-600' : 'bg-slate-700'}`} onClick={() => onModeChange('obstacle')}>Toggle Obstacles</button>
      </div>
      <div className="flex items-center gap-2">
        <label className="text-sm">Episodes:</label>
        <input type="number" className="bg-slate-700 rounded px-2 py-1 w-24" value={episodes} onChange={e => onEpisodesChange(Number(e.target.value))} />
      </div>
      <button className="w-full px-3 py-2 rounded bg-blue-600 hover:bg-blue-700" onClick={onRunPlanning}>Run Planning</button>
    </div>
  )
}
