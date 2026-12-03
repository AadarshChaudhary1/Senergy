import React from 'react'

function Metric({ label, aapf, rl }) {
  return (
    <div className="bg-slate-800 rounded-xl p-3 shadow">
      <div className="text-slate-300 text-sm">{label}</div>
      <div className="grid grid-cols-2 gap-2 mt-2">
        <div className="bg-slate-700 rounded p-2">AAPF*: <span className="font-mono">{aapf}</span></div>
        <div className="bg-slate-700 rounded p-2">RL: <span className="font-mono">{rl}</span></div>
      </div>
    </div>
  )
}

export default function MetricsPanel({ aapfMetrics, rlMetrics }) {
  const a = aapfMetrics || {}
  const r = rlMetrics || {}
  return (
    <div className="grid md:grid-cols-2 gap-4 text-white">
      <Metric label="Path Length" aapf={a.pathLength ?? '-'} rl={r.pathLength ?? '-'} />
      <Metric label="Reached Goal" aapf={String(a.reachedGoal ?? '-')} rl={String(r.reachedGoal ?? '-')} />
      <Metric label="Compute (ms)" aapf={a.computeMs?.toFixed?.(2) ?? '-'} rl={r.computeMs?.toFixed?.(2) ?? '-'} />
      <Metric label="Turns" aapf={a.numTurns ?? '-'} rl={r.numTurns ?? '-'} />
      {a.safetyScore !== undefined || r.safetyScore !== undefined ? (
        <Metric label="Safety Score" aapf={a.safetyScore?.toFixed?.(2) ?? '-'} rl={r.safetyScore?.toFixed?.(2) ?? '-'} />
      ) : null}
      {r.totalReward !== undefined ? (
        <div className="bg-slate-800 rounded-xl p-3 shadow">
          <div className="text-slate-300 text-sm">Total Reward (RL)</div>
          <div className="bg-slate-700 rounded p-2 mt-2">
            <span className="font-mono">{r.totalReward?.toFixed?.(2)}</span>
          </div>
        </div>
      ) : null}
    </div>
  )
}
