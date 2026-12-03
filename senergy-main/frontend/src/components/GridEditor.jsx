import React from 'react'

export default function GridEditor({ rows, cols, grid, start, goal, mode, onToggleCell, onSetStart, onSetGoal }) {
  const cellSize = 24
  return (
    <div className="bg-slate-800 rounded-2xl shadow-lg p-4 text-white">
      <div className="overflow-auto">
        <div className="grid max-w-full" style={{ gridTemplateColumns: `repeat(${cols}, ${cellSize}px)` }}>
        {Array.from({ length: rows }).map((_, r) => (
          Array.from({ length: cols }).map((_, c) => {
            const isStart = start && start.row === r && start.col === c
            const isGoal = goal && goal.row === r && goal.col === c
            const isObstacle = grid[r][c] === 1
            let bg = 'bg-slate-600'
            if (isObstacle) bg = 'bg-black'
            if (isStart) bg = 'bg-green-600'
            if (isGoal) bg = 'bg-red-600'
            return (
              <div
                key={`${r}-${c}`}
                className={`w-6 h-6 ${bg} border border-slate-700 cursor-pointer`}
                onClick={() => {
                  if (mode === 'start') onSetStart(r, c)
                  else if (mode === 'goal') onSetGoal(r, c)
                  else if (mode === 'obstacle') onToggleCell(r, c)
                }}
                title={`(${r},${c})`}
              />
            )
          })
        ))}
        </div>
      </div>
    </div>
  )
}
